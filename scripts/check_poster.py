"""Automated poster gates G01-G18 from MISSION.md section 15.2.

Plain words: this script is the robot proofreader for the HOSA poster and the ISEF
board. Before a person spends time judging how the poster looks, this checks the
mechanical rules: page size, fonts, text sizes, word limits, overflow, margins,
alignment, figure registration, evidence chips, number provenance, citations,
banned wording, placeholders, contrast, preview renders, file weight,
reproducibility and privacy. It prints one line per gate and exits 1 if any gate
fails, so CI and the build script can refuse a broken poster.

Every number printed on a poster must come from mission/NUMBERS.json, every figure
from mission/FIGURES.md, and every reference from a verified file in
research/literature/ (MISSION.md 5.2, 5.3 and 11.3). A gate is deliberately strict:
a FAIL is a question for the poster author, not a suggestion.

Usage:
    python scripts/check_poster.py deliverables/poster/v2/Vascera-HOSA-v2.pptx \
        deliverables/poster/v2/Vascera-HOSA-v2.pdf
    python scripts/check_poster.py --pdf-file deliverables/poster/Vascera-poster-v1-FALLBACK.pdf
    python scripts/check_poster.py <pptx> <pdf> --baseline previous.pdf --json report.json

Gates that need the v2 shape naming (`title`, `sec:*`, `fig:*`, `chip:*`, `stat:*`,
`panel:*`) report SKIP on the v1 poster, which was built before MISSION.md existed.
"""

from __future__ import annotations

import argparse
import io
import json
import math
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------- constants
G01_PAGE_W_PT = 3456.0
G01_PAGE_H_PT = 2592.0
G01_TOLERANCE_PT = 1.0

ALLOWED_FONT_STEMS = ("bahnschrift", "segoeui", "segoeu", "consola", "consolas")

# MISSION.md 12.3: (target words, hard limit words). None target = no warning.
WORD_RULES = {
    "title": ((15, 22), 100),
    "sec:abstract": ((150, 180), 250),
    "sec:problem": ((70, 90), None),
    "sec:question": ((50, 70), None),
    "sec:methods": ((120, 150), 200),
    "sec:results": ((110, 140), 200),
    "sec:conclusions": ((90, 120), 200),
    "sec:impact": ((40, 60), None),
    "sec:refs": ((0, 100), 100),
    "sec:acks": ((15, 30), None),
}

BANNED_PHRASES = [
    "detects pulmonary embolism",
    "diagnoses pulmonary embolism",
    "diagnoses",
    "clinically validated",
    "accuracy for pe",
    "first ever",
    "world's first",
    "no one has done this",
    "will save",
    "saves lives",
    "ai proves",
    "the model knows",
    "clot detector",
]

PLACEHOLDER_PATTERNS = [
    r"\bTODO\b", r"\bFIXME\b", r"\bTBD\b", r"\bXXX+\b", r"lorem ipsum",
    r"\[INSERT[^\]]*\]", r"<insert[^>]*>", r"\[placeholder[^\]]*\]",
]
APPROVED_PLACEHOLDERS = [
    "[TEAM NAMES]", "[DIVISION]", "[CHAPTER #]", "[SCHOOL]", "[FLORIDA HOSA]",
]

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
EMAIL_OK_RE = re.compile(r"noreply|no-reply|example\.(com|org|net)|@users\.noreply\.github\.com", re.I)
PHONE_RE = re.compile(r"(?<![\d.])(?:\+?1[ .-]?)?\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}(?![\d.])")
NUMBER_RE = re.compile(r"(?<![\w.])(\d[\d,]*(?:\.\d+)?)(?![\w.])")
DOI_RE = re.compile(r"10\.\d{4,9}/[^\s;,)\]]+")
PMID_RE = re.compile(r"PMID[:\s]*(\d+)", re.I)

EVIDENCE_CLASSES = ("MEASURED", "SIMULATED", "MODELED", "MODELLED", "PUBLIC DATA",
                    "PROJECTED", "CONCEPT")
NUMBER_WHITELIST = {
    "1", "2", "3", "4", "5", "6", "7", "8", "9", "10",
    "48", "36", "2020", "2021", "2022", "2023", "2024", "2025", "2026", "2027",
}
V2_NAME_PREFIXES = ("sec:", "fig:", "chip:", "stat:", "panel:", "callout:", "bg")


# ---------------------------------------------------------------- data model
@dataclass
class Span:
    text: str
    size: float
    font: str
    color: int | None


@dataclass
class PdfPage:
    width: float
    height: float
    text: str
    spans: list[Span] = field(default_factory=list)


@dataclass
class PdfInfo:
    path: Path
    pages: list[PdfPage]
    fonts: list[tuple[str, bool]]  # (basefont, embedded)
    size_bytes: int
    metadata: dict


@dataclass
class Run:
    text: str
    size: float | None
    color: str | None
    bold: bool
    font: str | None


@dataclass
class Shape:
    name: str
    left: float
    top: float
    width: float
    height: float
    runs: list[Run] = field(default_factory=list)
    paragraphs: list[str] = field(default_factory=list)
    para_meta: list[tuple[float | None, float | None]] = field(default_factory=list)
    is_picture: bool = False
    image_px: tuple[int, int] | None = None
    image_blob: bytes | None = None
    fill_rgb: tuple[int, int, int] | None = None
    z: int = 0

    @property
    def right(self) -> float:
        return self.left + self.width

    @property
    def bottom(self) -> float:
        return self.top + self.height

    @property
    def text(self) -> str:
        return "\n".join(self.paragraphs)

    def contains(self, x: float, y: float, pad: float = 0.0) -> bool:
        return (self.left - pad <= x <= self.right + pad
                and self.top - pad <= y <= self.bottom + pad)


@dataclass
class PptxInfo:
    path: Path
    slide_w: float
    slide_h: float
    shapes: list[Shape]

    @property
    def has_v2_names(self) -> bool:
        return any(s.name.startswith(("sec:", "fig:", "chip:", "stat:", "panel:"))
                   for s in self.shapes)

    def by_name(self, name: str) -> Shape | None:
        for shape in self.shapes:
            if shape.name == name:
                return shape
        return None


@dataclass
class Result:
    gate: str
    status: str  # PASS, FAIL, WARN, SKIP
    messages: list[str] = field(default_factory=list)


@dataclass
class Context:
    pptx: PptxInfo | None
    pdf: PdfInfo | None
    figures: dict[str, dict[str, str]]
    numbers: list[dict]
    literature: str
    previews_dir: Path | None
    baseline: Path | None
    max_mb: float
    tokens: dict
    font_dir: Path | None

    @property
    def all_text(self) -> list[tuple[str, str]]:
        """(shape name, text) pairs, or one PDF pseudo-shape."""
        if self.pptx is not None:
            return [(s.name, s.text) for s in self.pptx.shapes if s.text.strip()]
        if self.pdf is not None:
            return [("pdf", "\n".join(p.text for p in self.pdf.pages))]
        return []


# ---------------------------------------------------------------- parsing
def _hex_to_rgb(value) -> tuple[int, int, int] | None:
    try:
        text = str(value).lstrip("#")
        return tuple(int(text[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]
    except (TypeError, ValueError):
        return None


def _int_to_rgb(value: int) -> tuple[int, int, int]:
    return ((value >> 16) & 255, (value >> 8) & 255, value & 255)


def _norm_font(name: str) -> str:
    name = re.sub(r"^[A-Z]{6}\+", "", name or "")
    return re.sub(r"[^a-z0-9]", "", name.lower())


def font_allowed(name: str) -> bool:
    return any(_norm_font(name).startswith(stem) for stem in ALLOWED_FONT_STEMS)


def parse_pdf(path: Path) -> PdfInfo:
    import pymupdf

    pages: list[PdfPage] = []
    fonts: list[tuple[str, bool]] = []
    with pymupdf.open(path) as doc:
        for page in doc:
            raw = page.get_text("dict")
            spans: list[Span] = []
            texts: list[str] = []
            for block in raw.get("blocks", []):
                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        text = span.get("text", "")
                        if text.strip():
                            spans.append(Span(text, float(span.get("size", 0) or 0),
                                              span.get("font", ""), span.get("color")))
                            texts.append(text)
            pages.append(PdfPage(float(page.rect.width), float(page.rect.height),
                                 "\n".join(texts), spans))
        for page in doc:
            for font_info in page.get_fonts(full=True):
                xref, ext, basefont = font_info[0], font_info[1], font_info[3]
                embedded = bool(xref) and ext not in ("n/a", "", "none", None)
                fonts.append((basefont or "", bool(embedded)))
        metadata = doc.metadata or {}
    # de-duplicate fonts by basefont
    seen: dict[str, bool] = {}
    for base, embedded in fonts:
        seen[base] = seen.get(base, False) or embedded
    return PdfInfo(Path(path), pages, sorted(seen.items()), path.stat().st_size, metadata)


def _run_color(run) -> str | None:
    try:
        if run.font.color is None or run.font.color.type is None:
            return None
        return "#" + str(run.font.color.rgb)
    except (AttributeError, ValueError, TypeError):
        return None


def parse_pptx(path: Path) -> PptxInfo:
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE

    prs = Presentation(str(path))
    slide = prs.slides[0]
    shapes: list[Shape] = []
    for z, shp in enumerate(slide.shapes):
        left = shp.left / 914400 if shp.left is not None else 0.0
        top = shp.top / 914400 if shp.top is not None else 0.0
        width = shp.width / 914400 if shp.width is not None else 0.0
        height = shp.height / 914400 if shp.height is not None else 0.0
        runs: list[Run] = []
        paragraphs: list[str] = []
        para_meta: list[tuple[float | None, float | None]] = []
        if getattr(shp, "has_text_frame", False) and shp.has_text_frame:
            for paragraph in shp.text_frame.paragraphs:
                paragraphs.append("".join(r.text for r in paragraph.runs))
                try:
                    spacing = float(paragraph.line_spacing) if paragraph.line_spacing else None
                except (TypeError, ValueError):
                    spacing = None
                try:
                    space_after = (paragraph.space_after.pt
                                   if paragraph.space_after is not None else None)
                except (AttributeError, TypeError, ValueError):
                    space_after = None
                para_meta.append((spacing, space_after))
                for run in paragraph.runs:
                    if not run.text:
                        continue
                    size = run.font.size.pt if run.font.size is not None else None
                    font = run.font.name
                    runs.append(Run(run.text, size, _run_color(run),
                                    bool(run.font.bold), font))
        is_picture = shp.shape_type == MSO_SHAPE_TYPE.PICTURE
        image_px = None
        image_blob = None
        if is_picture:
            try:
                image_blob = shp.image.blob
                image_px = shp.image.size  # (width, height) in pixels
            except (AttributeError, ValueError):
                pass
        fill = None
        try:
            if shp.fill.type == 1:  # MSO_FILL.SOLID
                fill = (int(shp.fill.fore_color.rgb[0:2], 16),
                        int(shp.fill.fore_color.rgb[2:4], 16),
                        int(shp.fill.fore_color.rgb[4:6], 16))
        except (AttributeError, ValueError, TypeError):
            pass
        shapes.append(Shape(shp.name, left, top, width, height, runs, paragraphs,
                            para_meta, is_picture, image_px, image_blob, fill, z))
    return PptxInfo(Path(path), prs.slide_width / 914400, prs.slide_height / 914400,
                    shapes)


def load_figures(path: Path) -> dict[str, dict[str, str]]:
    """Read mission/FIGURES.md into {F-id: {column: value}}."""
    rows: dict[str, dict[str, str]] = {}
    if not path.is_file():
        return rows
    headers: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if not headers:
            headers = [cell.lower() for cell in cells]
            continue
        if set("".join(cells)) <= {"-", ":"}:
            continue
        record = dict(zip(headers, cells))
        fid = record.get("f-id", "")
        if re.fullmatch(r"F\d{2}", fid):
            rows[fid] = record
    return rows


def load_numbers(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if isinstance(data, dict):
        data = data.get("numbers", [])
    return list(data) if isinstance(data, list) else []


def load_tokens(path: Path) -> dict:
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError:
        return {}


# ---------------------------------------------------------------- helpers
def _lum(rgb: tuple[int, int, int]) -> float:
    def channel(value: int) -> float:
        c = value / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(a: tuple[int, int, int], b: tuple[int, int, int]) -> float:
    la, lb = _lum(a), _lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def words(text: str) -> int:
    return len(re.findall(r"\S+", text))


def _evidence_class(text: str) -> str | None:
    upper = (text or "").upper()
    for name in EVIDENCE_CLASSES:
        if name in upper:
            return name
    return None


def _overlap_area(a: Shape, b: Shape) -> float:
    dx = min(a.right, b.right) - max(a.left, b.left)
    dy = min(a.bottom, b.bottom) - max(a.top, b.top)
    return dx * dy if dx > 0 and dy > 0 else 0.0


def _find_font_file(font_dir: Path, family: str | None, bold: bool) -> Path | None:
    stem = _norm_font(family or "segoeui")
    candidates: list[str] = []
    if stem.startswith("bahnschrift"):
        candidates = ["bahnschrift.ttf"]
    elif stem.startswith("segoeu"):
        candidates = ["segoeuib.ttf", "segoeui.ttf"] if bold else ["segoeui.ttf"]
    elif stem.startswith("consol"):
        candidates = ["consolab.ttf", "consola.ttf"] if bold else ["consola.ttf"]
    elif stem.startswith("arial"):
        candidates = ["arialbd.ttf", "arial.ttf"] if bold else ["arial.ttf"]
    for name in candidates:
        path = font_dir / name
        if path.is_file():
            return path
    return None


# ---------------------------------------------------------------- gates
def gate_g01_page(ctx: Context) -> Result:
    if ctx.pdf is None:
        return Result("G01", "SKIP", ["no PDF supplied"])
    if len(ctx.pdf.pages) != 1:
        return Result("G01", "FAIL", [f"PDF has {len(ctx.pdf.pages)} pages; HOSA Round One needs 1"])
    page = ctx.pdf.pages[0]
    if (abs(page.width - G01_PAGE_W_PT) > G01_TOLERANCE_PT
            or abs(page.height - G01_PAGE_H_PT) > G01_TOLERANCE_PT):
        return Result("G01", "FAIL", [
            f"PDF page is {page.width:.0f} x {page.height:.0f} pt; "
            f"expected {G01_PAGE_W_PT:.0f} x {G01_PAGE_H_PT:.0f} pt (48 x 36 in)"])
    return Result("G01", "PASS", [])


def gate_g02_fonts(ctx: Context) -> Result:
    if ctx.pdf is None:
        return Result("G02", "SKIP", ["no PDF supplied"])
    problems = []
    for base, embedded in ctx.pdf.fonts:
        if not embedded:
            problems.append(f"font not embedded: {base}")
        if not font_allowed(base):
            problems.append(f"font outside token set (Bahnschrift/Segoe UI/Consolas): {base}")
    if problems:
        return Result("G02", "FAIL", problems)
    return Result("G02", "PASS", [f"{len(ctx.pdf.fonts)} font families embedded and on-system"])


def gate_g03_sizes(ctx: Context) -> Result:
    problems: list[str] = []
    notes: list[str] = []
    if ctx.pdf is not None:
        for page in ctx.pdf.pages:
            for span in page.spans:
                if not re.search(r"[A-Za-z0-9]", span.text):
                    continue
                if re.fullmatch(r"\[\s*\d+\s*\]", span.text.strip()):
                    continue  # superscript reference marker
                if span.size < 18.0 - 0.01:
                    problems.append(f"PDF text at {span.size:.1f} pt (<18 pt): {span.text[:40]!r}")
                    if len(problems) >= 8:
                        break
    if ctx.pptx is not None:
        named = ctx.pptx.has_v2_names
        for shape in ctx.pptx.shapes:
            if not shape.runs:
                continue
            name = shape.name
            if name == "title":
                floor, named = 65.0, True
            elif name.startswith("sec:"):
                floor, named = 48.0, True
            elif name.startswith(("chip:", "caption:", "callout:", "footer")):
                floor, named = 18.0, True
            elif named:
                floor = 24.0
            else:
                floor = 18.0  # v1 has no shape taxonomy; only the caption floor can be proven
            for run in shape.runs:
                size = run.size if run.size is not None else floor
                if size < floor - 0.01:
                    problems.append(f"{name}: {size:.0f} pt below {floor:.0f} pt floor: {run.text[:36]!r}")
        if not named:
            notes.append("PPTX shape naming absent (v1); PDF floors applied only")
    if problems:
        return Result("G03", "FAIL", problems[:10])
    return Result("G03", "PASS", notes)


def gate_g04_words(ctx: Context) -> Result:
    if ctx.pptx is None:
        return Result("G04", "SKIP", ["no PPTX supplied"])
    present = [name for name in WORD_RULES if ctx.pptx.by_name(name) is not None]
    if not present:
        return Result("G04", "SKIP", ["v2 shape naming absent; word limits apply to named section shapes"])
    problems: list[str] = []
    warnings: list[str] = []
    for name in present:
        count = words(ctx.pptx.by_name(name).text)
        (low, high), limit = WORD_RULES[name]
        if limit is not None and count > limit:
            problems.append(f"{name}: {count} words over hard limit {limit}")
        if name == "sec:refs":
            if count == 0:
                problems.append("sec:refs is empty")
        elif low and count < low:
            warnings.append(f"{name}: {count} words below target {low}-{high}")
        elif high and count > high:
            warnings.append(f"{name}: {count} words above target {low}-{high}")
    if problems:
        return Result("G04", "FAIL", problems)
    return Result("G04", "WARN" if warnings else "PASS", warnings)


def gate_g05_fit(ctx: Context) -> Result:
    if ctx.pptx is None:
        return Result("G05", "SKIP", ["no PPTX supplied"])
    font_dir = ctx.font_dir
    if font_dir is None or not font_dir.is_dir():
        return Result("G05", "SKIP", ["system font folder not available; textfit runs on the build machine"])
    from PIL import ImageFont

    problems: list[str] = []
    checked = 0
    for shape in ctx.pptx.shapes:
        if not any(part.strip() for part in shape.paragraphs):
            continue  # decoration/panel shapes have empty text frames
        if shape.width <= 0.02 or shape.height <= 0.02:
            continue
        needed_pt = 0.0
        usable_w_pt = (shape.width - 0.12) * 72.0
        if usable_w_pt <= 1:
            continue
        largest = max(shape.runs, key=lambda r: r.size or 0.0) if shape.runs else None
        size = (largest.size if largest and largest.size else 24.0)
        font_path = _find_font_file(font_dir, largest.font if largest else None,
                                    bool(largest.bold) if largest else False)
        if font_path is None:
            continue
        try:
            font = ImageFont.truetype(str(font_path), max(8, int(round(size))))
        except OSError:
            continue
        for index, paragraph in enumerate(shape.paragraphs):
            spacing, space_after = shape.para_meta[index] if index < len(shape.para_meta) else (None, None)
            line_height = size * (spacing if spacing else 1.2)
            needed_pt += max(0.0, space_after or 0.0)
            if not paragraph:
                needed_pt += line_height
                continue
            line = ""
            lines = 0
            for word in paragraph.split():
                trial = f"{line} {word}".strip()
                if font.getlength(trial) <= usable_w_pt or not line:
                    line = trial
                else:
                    lines += 1
                    line = word
            lines += 1
            needed_pt += lines * line_height
        checked += 1
        available_pt = (shape.height - 0.10) * 72.0
        if needed_pt > available_pt + 1.0:
            problems.append(
                f"{shape.name}: text needs about {needed_pt/72:.2f} in, box has "
                f"{shape.height:.2f} in (margins removed)")
    if problems:
        return Result("G05", "FAIL", problems[:8])
    return Result("G05", "PASS", [f"{checked} text boxes measured, no overflow"] if checked else [])


def gate_g06_layout(ctx: Context) -> Result:
    if ctx.pptx is None:
        return Result("G06", "SKIP", ["no PPTX supplied"])
    problems: list[str] = []
    slide_area = ctx.pptx.slide_w * ctx.pptx.slide_h
    content = []
    for shape in ctx.pptx.shapes:
        area = shape.width * shape.height
        is_bg = (shape.name.startswith(("bg", "background"))
                 or (slide_area and area >= 0.995 * slide_area))
        if is_bg:
            continue
        content.append(shape)
        if (shape.left < 1.0 - 0.02 or shape.top < 1.0 - 0.02
                or shape.right > ctx.pptx.slide_w - 1.0 + 0.02
                or shape.bottom > ctx.pptx.slide_h - 1.0 + 0.02):
            problems.append(f"{shape.name}: outside the 1.0 in safe margin")
    for i, a in enumerate(content):
        for b in content[i + 1:]:
            area = _overlap_area(a, b)
            if area < 0.02:
                continue
            whitelisted = False
            if a.name.startswith("chip:") and b.name.startswith(("fig:", "stat:")):
                whitelisted = True
            if b.name.startswith("chip:") and a.name.startswith(("fig:", "stat:")):
                whitelisted = True
            if a.name.startswith("callout:") and b.name.startswith("fig:"):
                whitelisted = True
            if b.name.startswith("callout:") and a.name.startswith("fig:"):
                whitelisted = True
            for outer, inner in ((a, b), (b, a)):
                if outer.name.startswith(("panel:", "bg")) and (
                        inner.left >= outer.left - 0.01 and inner.top >= outer.top - 0.01
                        and inner.right <= outer.right + 0.01
                        and inner.bottom <= outer.bottom + 0.01):
                    whitelisted = True
            if not whitelisted:
                problems.append(f"overlap: {a.name} and {b.name} ({area:.2f} sq in)")
            if len(problems) >= 10:
                break
        if len(problems) >= 10:
            break
    if problems:
        return Result("G06", "FAIL", problems)
    return Result("G06", "PASS", [])


def gate_g07_grid(ctx: Context) -> Result:
    if ctx.pptx is None or not ctx.pptx.has_v2_names:
        return Result("G07", "SKIP", ["v2 shape naming absent; grid snapping applies to the v2 layout"])
    tol = 0.05
    xs: list[float] = []
    for k in range(12):
        left = 1.0 + k * (3.375 + 0.5)
        xs.extend([left, left + 3.375])
    ys = [1.0 + 0.25 * n for n in range(int((ctx.pptx.slide_h - 2.0) / 0.25) + 1)]
    problems: list[str] = []
    for shape in ctx.pptx.shapes:
        if shape.name.startswith("bleed:") or shape.width * shape.height >= 0.99 * ctx.pptx.slide_w * ctx.pptx.slide_h:
            continue
        for edge, value, lines in (("left", shape.left, xs), ("right", shape.right, xs),
                                   ("top", shape.top, ys), ("bottom", shape.bottom, ys)):
            if min(abs(value - line) for line in lines) > tol:
                problems.append(f"{shape.name}: {edge} edge at {value:.3f} in is off the grid")
                break
    if problems:
        return Result("G07", "FAIL", problems[:10])
    return Result("G07", "PASS", [])


def gate_g08_figures(ctx: Context) -> Result:
    if ctx.pptx is None:
        return Result("G08", "SKIP", ["no PPTX supplied"])
    shapes = [s for s in ctx.pptx.shapes if s.name.startswith("fig:")]
    if not shapes:
        return Result("G08", "SKIP", ["no fig:* shapes (v2 naming absent)"])
    problems: list[str] = []
    warnings: list[str] = []
    for shape in shapes:
        fid = shape.name.split(":", 1)[1]
        row = ctx.figures.get(fid)
        if row is None:
            problems.append(f"{fid}: shape present but no FIGURES.md row")
            continue
        status = row.get("status", "").lower()
        if status in ("planned", "cut", ""):
            problems.append(f"{fid}: FIGURES.md status is {status or 'blank'}, not a delivered figure")
        if shape.is_picture and shape.image_px and shape.width > 0 and shape.height > 0:
            dpi = min(shape.image_px[0] / shape.width, shape.image_px[1] / shape.height)
            if dpi < 200:
                problems.append(f"{fid}: effective {dpi:.0f} dpi is below 200")
            elif dpi < 300:
                warnings.append(f"{fid}: effective {dpi:.0f} dpi is below 300")
    if problems:
        return Result("G08", "FAIL", problems)
    return Result("G08", "WARN" if warnings else "PASS", warnings)


def gate_g09_chips(ctx: Context) -> Result:
    if ctx.pptx is None:
        return Result("G09", "SKIP", ["no PPTX supplied"])
    targets = [s for s in ctx.pptx.shapes
               if s.name.startswith("fig:") or s.name.startswith("stat:")]
    if not targets:
        return Result("G09", "SKIP", ["no fig:*/stat:* shapes (v2 naming absent)"])
    problems: list[str] = []
    numbers = {str(entry.get("id", "")): entry for entry in ctx.numbers}
    for shape in targets:
        kind, key = shape.name.split(":", 1)
        chip = ctx.pptx.by_name(f"chip:{key}")
        if chip is None:
            problems.append(f"{shape.name}: missing chip:{key}")
            continue
        chip_text = chip.text.upper()
        if kind == "fig":
            expected = (ctx.figures.get(key, {}).get("evidence chip", "")
                        or ctx.figures.get(key, {}).get("evidence", ""))
        else:
            entry = numbers.get(key)
            if entry is None:
                problems.append(f"stat:{key}: id not found in NUMBERS.json")
                continue
            expected = str(entry.get("evidence", ""))
        wanted = _evidence_class(expected)
        got = _evidence_class(chip_text)
        if wanted is None:
            problems.append(f"{shape.name}: FIGURES.md/NUMBERS.json evidence is blank; cannot verify chip")
        elif got is None:
            problems.append(f"{shape.name}: chip text has no evidence class: {chip.text[:48]!r}")
        elif got != wanted:
            problems.append(f"{shape.name}: chip says {got}, source says {wanted}")
    if problems:
        return Result("G09", "FAIL", problems)
    return Result("G09", "PASS", [])


def gate_g10_numbers(ctx: Context) -> Result:
    if ctx.pptx is None:
        return Result("G10", "SKIP", ["no PPTX supplied; number provenance is checked on the editable file"])
    allowed: set[str] = set(NUMBER_WHITELIST)
    for entry in ctx.numbers:
        display = str(entry.get("display", ""))
        for match in NUMBER_RE.finditer(display):
            allowed.add(match.group(1).replace(",", ""))
        value = entry.get("value")
        if isinstance(value, (int, float)):
            allowed.add(str(value))
    orphans: list[str] = []
    skipped = {"sec:refs", "idstrip", "footer"}
    for shape in ctx.pptx.shapes:
        if not shape.text or shape.name in skipped:
            continue
        for match in NUMBER_RE.finditer(shape.text):
            token = match.group(1).replace(",", "")
            if token not in allowed:
                orphans.append(f"{shape.name}: {token!r} is not a NUMBERS.json display value")
    if orphans:
        if not ctx.numbers:
            orphans.insert(0, "NUMBERS.json is empty (M-28 pending); every displayed number is unprovenanced")
        return Result("G10", "FAIL", orphans[:10])
    return Result("G10", "PASS", [])


def gate_g11_citations(ctx: Context) -> Result:
    if ctx.pptx is None:
        return Result("G11", "SKIP", ["no PPTX supplied"])
    refs = ctx.pptx.by_name("sec:refs")
    if refs is None:
        return Result("G11", "SKIP", ["no sec:refs shape (v2 naming absent)"])
    definitions = {}
    for paragraph in refs.paragraphs:
        match = re.match(r"\s*\[(\d+)\]", paragraph)
        if match:
            definitions[match.group(1)] = paragraph
    used: dict[str, str] = {}
    for shape in ctx.pptx.shapes:
        if shape.name == "sec:refs":
            continue
        for match in re.finditer(r"\[(\d+)\]", shape.text):
            used[match.group(1)] = shape.name
    problems: list[str] = []
    for number, where in sorted(used.items(), key=lambda item: int(item[0])):
        if number not in definitions:
            problems.append(f"[{number}] used in {where} but missing from sec:refs")
            continue
        entry = definitions[number]
        doi = DOI_RE.search(entry)
        pmid = PMID_RE.search(entry)
        if doi is None and pmid is None:
            problems.append(f"[{number}]: no DOI or PMID, so it cannot be verified")
            continue
        needle = (doi.group(0).rstrip(".,;") if doi else pmid.group(1)).lower()
        if ctx.literature and needle and needle not in ctx.literature:
            problems.append(f"[{number}]: {needle} not found under research/literature/")
    if problems:
        return Result("G11", "FAIL", problems[:10])
    return Result("G11", "PASS", [f"{len(used)} citation markers verified"])


def gate_g12_banned(ctx: Context) -> Result:
    hits: list[str] = []
    for name, text in ctx.all_text:
        low = text.lower()
        for phrase in BANNED_PHRASES:
            if phrase in low:
                hits.append(f"{name}: banned claim {phrase!r}")
    if hits:
        return Result("G12", "FAIL", sorted(set(hits))[:10])
    return Result("G12", "PASS", [])


def gate_g13_placeholders(ctx: Context) -> Result:
    hits: list[str] = []
    for name, text in ctx.all_text:
        cleaned = text
        for approved in APPROVED_PLACEHOLDERS:
            cleaned = cleaned.replace(approved, "")
        for pattern in PLACEHOLDER_PATTERNS:
            for match in re.finditer(pattern, cleaned, re.I):
                hits.append(f"{name}: placeholder {match.group(0)!r}")
    if hits:
        return Result("G13", "FAIL", sorted(set(hits))[:10])
    return Result("G13", "PASS", [])


def gate_g14_contrast(ctx: Context) -> Result:
    if ctx.pptx is None:
        return Result("G14", "SKIP", ["no PPTX supplied"])
    default_bg = _hex_to_rgb(
        ctx.tokens.get("color", {}).get("bg_deep", "#FFFFFF")) or (255, 255, 255)
    problems: list[str] = []
    ordered = sorted(ctx.pptx.shapes, key=lambda s: s.z)
    for shape in ctx.pptx.shapes:
        if not shape.runs or shape.width <= 0 or shape.height <= 0:
            continue
        cx, cy = shape.left + shape.width / 2, shape.top + shape.height / 2
        bg = None
        for other in ordered:
            if other is shape or other.z >= shape.z:
                continue
            if other.fill_rgb and other.contains(cx, cy):
                bg = other.fill_rgb
        if bg is None:
            bg = default_bg
        floor = 7.0 if (shape.name == "title" or shape.name.startswith("sec:")) else 4.5
        for run in shape.runs:
            rgb = _hex_to_rgb(run.color) if run.color else None
            if rgb is None:
                continue
            ratio = contrast_ratio(rgb, bg)
            if ratio < floor:
                problems.append(f"{shape.name}: contrast {ratio:.1f}:1 below {floor:.1f}:1")
                break
    if problems:
        return Result("G14", "FAIL", problems[:10])
    return Result("G14", "PASS", [])


def gate_g15_previews(ctx: Context) -> Result:
    if ctx.pdf is None:
        return Result("G15", "SKIP", ["no PDF supplied"])
    directory = ctx.previews_dir
    if directory is None or not directory.is_dir():
        return Result("G15", "SKIP", ["no previews folder; run scripts/render_preview.py"])
    stem = ctx.pdf.path.stem
    suffixes = ["full", "15ft", "3ft-q1", "3ft-q2", "3ft-q3", "3ft-q4",
                "squint", "gray", "deut", "prot"]
    missing = [suffix for suffix in suffixes
               if not (directory / f"{stem}-preview-{suffix}.png").is_file()]
    if missing:
        return Result("G15", "FAIL", [f"missing preview renders: {', '.join(missing)}"])
    return Result("G15", "PASS", [])


def gate_g16_weight(ctx: Context) -> Result:
    if ctx.pdf is None:
        return Result("G16", "SKIP", ["no PDF supplied"])
    size_mb = ctx.pdf.size_bytes / (1024 * 1024)
    if size_mb > ctx.max_mb:
        return Result("G16", "FAIL", [f"PDF is {size_mb:.1f} MB; limit is {ctx.max_mb:.0f} MB"])
    return Result("G16", "PASS", [f"{size_mb:.1f} MB"])


def gate_g17_reproducible(ctx: Context) -> Result:
    problems: list[str] = []
    for entry in ctx.numbers:
        missing = [key for key in ("id", "value", "unit", "display", "evidence", "source",
                                   "generated_at", "commit")
                   if entry.get(key) in (None, "")]
        if missing:
            problems.append(f"NUMBERS.json entry {entry.get('id', '?')} missing {', '.join(missing)}")
    if ctx.baseline is not None:
        if ctx.pdf is None:
            problems.append("baseline diff needs a PDF")
        elif not ctx.baseline.is_file():
            problems.append(f"baseline not found: {ctx.baseline}")
        else:
            try:
                import numpy as np
                import pymupdf

                with pymupdf.open(ctx.pdf.path) as new_doc, pymupdf.open(ctx.baseline) as old_doc:
                    if len(new_doc) != len(old_doc):
                        problems.append("baseline page count differs")
                    else:
                        for index, (new_page, old_page) in enumerate(zip(new_doc, old_doc)):
                            new_pix = new_page.get_pixmap(dpi=50)
                            old_pix = old_page.get_pixmap(dpi=50)
                            if (new_pix.width, new_pix.height) != (old_pix.width, old_pix.height):
                                problems.append(f"page {index + 1}: render size differs from baseline")
                                continue
                            new_arr = np.frombuffer(new_pix.samples, dtype=np.uint8).reshape(
                                new_pix.height, new_pix.width, new_pix.n)
                            old_arr = np.frombuffer(old_pix.samples, dtype=np.uint8).reshape(
                                old_pix.height, old_pix.width, old_pix.n)
                            changed = np.any(
                                np.abs(new_arr.astype(np.int16) - old_arr.astype(np.int16)) > 8,
                                axis=2)
                            fraction = float(changed.mean())
                            if fraction > 0.005:
                                problems.append(
                                    f"page {index + 1}: {fraction * 100:.2f}% of pixels differ "
                                    "from baseline (limit 0.50%)")
            except Exception as exc:  # noqa: BLE001 - report, do not crash the gate
                problems.append(f"baseline diff failed: {exc}")
    if problems:
        return Result("G17", "FAIL", problems[:8])
    notes = ["no --baseline given; pixel diff skipped"] if ctx.baseline is None else []
    if not ctx.numbers:
        notes.append("NUMBERS.json empty (M-28 pending)")
    return Result("G17", "PASS", notes)


def gate_g18_privacy(ctx: Context) -> Result:
    problems: list[str] = []
    for name, text in ctx.all_text:
        for match in EMAIL_RE.finditer(text):
            if not EMAIL_OK_RE.search(match.group(0)):
                problems.append(f"{name}: email address {match.group(0)!r}")
        for match in PHONE_RE.finditer(text):
            problems.append(f"{name}: phone number {match.group(0)!r}")
    if ctx.pdf is not None:
        for key in ("author", "subject", "keywords", "title", "creator", "producer"):
            value = str(ctx.pdf.metadata.get(key) or "")
            for match in EMAIL_RE.finditer(value):
                if not EMAIL_OK_RE.search(match.group(0)):
                    problems.append(f"PDF metadata {key}: email address {match.group(0)!r}")
            for match in PHONE_RE.finditer(value):
                problems.append(f"PDF metadata {key}: phone number {match.group(0)!r}")
    if ctx.pptx is not None:
        from PIL import Image

        for shape in ctx.pptx.shapes:
            if not shape.image_blob:
                continue
            try:
                with Image.open(io.BytesIO(shape.image_blob)) as image:
                    exif = image.getexif()
                    if exif and any(str(exif.get(tag, "")).strip()
                                    for tag in (271, 272, 315, 33432)):  # make/model/artist/copyright
                        problems.append(f"{shape.name}: image carries identifying EXIF")
            except Exception:  # noqa: BLE001 - a broken image is caught by G08
                continue
    if problems:
        return Result("G18", "FAIL", sorted(set(problems))[:10])
    return Result("G18", "PASS", [])


GATES = [
    gate_g01_page, gate_g02_fonts, gate_g03_sizes, gate_g04_words, gate_g05_fit,
    gate_g06_layout, gate_g07_grid, gate_g08_figures, gate_g09_chips,
    gate_g10_numbers, gate_g11_citations, gate_g12_banned, gate_g13_placeholders,
    gate_g14_contrast, gate_g15_previews, gate_g16_weight, gate_g17_reproducible,
    gate_g18_privacy,
]


def collect_context(args) -> Context:
    pptx = parse_pptx(args.pptx) if args.pptx else None
    pdf = parse_pdf(args.pdf) if args.pdf else None
    literature = ""
    if args.literature.is_dir():
        literature = "\n".join(
            path.read_text(encoding="utf-8", errors="ignore").lower()
            for path in args.literature.rglob("*.md"))
    previews = args.previews
    if previews is None and args.pdf is not None:
        candidate = Path(args.pdf).parent / "previews"
        previews = candidate if candidate.is_dir() else None
    font_dir = args.font_dir
    if font_dir is None:
        windows_fonts = Path("C:/Windows/Fonts")
        font_dir = windows_fonts if windows_fonts.is_dir() else None
    return Context(
        pptx=pptx,
        pdf=pdf,
        figures=load_figures(args.figures),
        numbers=load_numbers(args.numbers),
        literature=literature,
        previews_dir=previews,
        baseline=args.baseline,
        max_mb=args.max_mb,
        tokens=load_tokens(args.tokens),
        font_dir=font_dir,
    )


def run_all(ctx: Context) -> list[Result]:
    return [gate(ctx) for gate in GATES]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Automated poster gates G01-G18 (MISSION.md 15.2).")
    parser.add_argument("pptx", nargs="?", type=Path, help="editable poster .pptx")
    parser.add_argument("pdf", nargs="?", type=Path, help="exported poster .pdf")
    parser.add_argument("--pptx-file", dest="pptx_opt", type=Path, default=None,
                        help="alternative to the first positional (nice for --pdf-only runs)")
    parser.add_argument("--pdf-file", dest="pdf_opt", type=Path, default=None,
                        help="alternative to the second positional")
    parser.add_argument("--figures", type=Path, default=ROOT / "mission" / "FIGURES.md")
    parser.add_argument("--numbers", type=Path, default=ROOT / "mission" / "NUMBERS.json")
    parser.add_argument("--literature", type=Path, default=ROOT / "research" / "literature")
    parser.add_argument("--previews", type=Path, default=None,
                        help="preview folder (default: <pdf folder>/previews)")
    parser.add_argument("--baseline", type=Path, default=None,
                        help="previous approved PDF for the G17 pixel diff")
    parser.add_argument("--max-mb", type=float, default=25.0)
    parser.add_argument("--tokens", type=Path, default=ROOT / "design" / "tokens.json")
    parser.add_argument("--font-dir", type=Path, default=None)
    parser.add_argument("--json", type=Path, default=None, help="write a JSON report")
    parser.add_argument("--only", default=None, help="comma-separated gate ids, e.g. G01,G12")
    args = parser.parse_args(argv)
    args.pptx = args.pptx_opt or args.pptx
    args.pdf = args.pdf_opt or args.pdf
    if args.pptx is None and args.pdf is None:
        parser.error("give at least one of PPTX or PDF")

    ctx = collect_context(args)
    wanted = {part.strip().upper() for part in args.only.split(",")} if args.only else None
    results = [result for result in run_all(ctx)
               if wanted is None or result.gate in wanted]
    failures = warns = passes = skips = 0
    for result in results:
        if result.status == "FAIL":
            failures += 1
        elif result.status == "WARN":
            warns += 1
        elif result.status == "PASS":
            passes += 1
        else:
            skips += 1
        print(f"{result.gate} {result.status}")
        for message in result.messages:
            print(f"    {message}")
    print(f"\nSUMMARY: {passes} pass, {warns} warn, {failures} fail, {skips} skip")
    if args.json:
        args.json.write_text(json.dumps(
            {"results": [{"gate": r.gate, "status": r.status, "messages": r.messages}
                         for r in results],
             "summary": {"pass": passes, "warn": warns, "fail": failures, "skip": skips}},
            indent=2), encoding="utf-8")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
