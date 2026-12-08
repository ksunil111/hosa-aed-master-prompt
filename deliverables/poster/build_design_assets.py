"""Build high-resolution, transparent design assets for the HOSA poster.

These are schematic design elements, not photographs or measured results.
The device illustration is explicitly labeled as a research schematic.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


OUT = Path(__file__).parent / "figures"
NAVY = "#102744"
CORAL = "#E85D5D"
PALE = "#EAF0F6"
MID = "#66809A"
WHITE = "#FFFFFF"
INK = "#17324D"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        Path("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"),
        Path("C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size)
    return ImageFont.load_default()


def canvas(size: tuple[int, int], scale: int = 2) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    image = Image.new("RGBA", (size[0] * scale, size[1] * scale), (255, 255, 255, 0))
    return image, ImageDraw.Draw(image)


def S(n: int) -> int:
    return n * 2


def save(image: Image.Image, name: str) -> None:
    image.save(OUT / name, optimize=True, dpi=(300, 300))


def device_diagram() -> None:
    image, d = canvas((1800, 1100))
    # Research phantom and soft mattress cross-section.
    d.rounded_rectangle((S(100), S(365), S(1700), S(550)), radius=S(42), fill=WHITE, outline=MID, width=S(5))
    d.line((S(130), S(425), S(1670), S(425)), fill="#C8D5E1", width=S(3))
    d.rounded_rectangle((S(635), S(405), S(1165), S(510)), radius=S(48), fill="#FCE9E8", outline=CORAL, width=S(5))
    d.text((S(900), S(458)), "SALINE PHANTOM TUBE", fill=INK, font=font(S(25), True), anchor="mm")

    # Mattress cross-section.
    d.rounded_rectangle((S(100), S(550), S(1700), S(705)), radius=S(26), fill="#E8EDF2", outline="#9BAFC1", width=S(4))
    for x in range(155, 1665, 120):
        d.arc((S(x), S(590), S(x + 90), S(680)), 15, 165, fill="#BCC9D5", width=S(3))
    d.text((S(170), S(625)), "MATTRESS", fill=NAVY, font=font(S(32), True), anchor="lm")

    # Pad below mattress, with stacked coil loops.
    d.rounded_rectangle((S(545), S(755), S(1255), S(920)), radius=S(26), fill=PALE, outline=NAVY, width=S(5))
    for inset in (0, 18, 36, 54):
        d.rounded_rectangle((S(740 + inset), S(780 + inset), S(1060 - inset), S(895 - inset)), radius=S(45), outline=CORAL if inset == 0 else NAVY, width=S(4))
    d.text((S(900), S(945)), "EXTERNAL COIL PAD", fill=NAVY, font=font(S(31), True), anchor="mm")
    d.line((S(900), S(755), S(900), S(705)), fill=CORAL, width=S(5))
    d.polygon([(S(900), S(705)), (S(889), S(725)), (S(911), S(725))], fill=CORAL)

    # Reader electronics and cable.
    d.rounded_rectangle((S(1300), S(790), S(1660), S(920)), radius=S(18), fill=NAVY)
    d.text((S(1480), S(836)), "LDC1101", fill=WHITE, font=font(S(33), True), anchor="mm")
    d.text((S(1480), S(880)), "+ ESP32", fill="#DCE7F1", font=font(S(26)), anchor="mm")
    d.line((S(1255), S(850), S(1300), S(850)), fill=NAVY, width=S(7))
    d.arc((S(1160), S(810), S(1260), S(910)), 190, 350, fill=NAVY, width=S(6))

    # Labels and schematic scale note.
    d.text((S(900), S(125)), "RESEARCH SETUP (SCHEMATIC)", fill=NAVY, font=font(S(48), True), anchor="mm")
    d.text((S(900), S(190)), "External coil pad below mattress; saline phantom above", fill=MID, font=font(S(31)), anchor="mm")
    d.line((S(900), S(265), S(900), S(350)), fill=CORAL, width=S(4))
    d.polygon([(S(900), S(350)), (S(890), S(331)), (S(910), S(331))], fill=CORAL)
    d.text((S(1460), S(1020)), "RESEARCH SCHEMATIC • NOT TO SCALE", fill=MID, font=font(S(20), True), anchor="mm")
    save(image, "REAL-SCHEMATIC-device-pad-coils.png")


def icon(name: str, kind: str) -> None:
    image, d = canvas((220, 220), 2)
    cx = cy = S(110)
    w = S(7)
    # Simple consistent round stroke icons, intentionally with no text.
    if kind == "question":
        d.ellipse((S(55), S(42), S(137), S(124)), outline=NAVY, width=w)
        d.line((S(118), S(115), S(172), S(170)), fill=CORAL, width=S(12))
        d.arc((S(78), S(62), S(116), S(105)), 195, 505, fill=NAVY, width=w)
        d.ellipse((S(94), S(101), S(103), S(110)), fill=NAVY)
    elif kind == "method":
        d.ellipse((S(81), S(81), S(139), S(139)), outline=NAVY, width=w)
        import math
        for angle in range(0, 360, 45):
            a = math.radians(angle)
            x1, y1 = cx + int(31 * math.cos(a)), cy + int(31 * math.sin(a))
            x2, y2 = cx + int(54 * math.cos(a)), cy + int(54 * math.sin(a))
            d.line((x1, y1, x2, y2), fill=CORAL if angle == 0 else NAVY, width=S(11))
        d.ellipse((S(100), S(100), S(120), S(120)), fill=PALE, outline=NAVY, width=S(4))
    elif kind == "results":
        d.line((S(54), S(166), S(174), S(166)), fill=NAVY, width=w)
        d.line((S(54), S(166), S(54), S(54)), fill=NAVY, width=w)
        d.rectangle((S(72), S(117), S(94), S(164)), fill=CORAL)
        d.rectangle((S(108), S(91), S(130), S(164)), fill=NAVY)
        d.rectangle((S(144), S(67), S(166), S(164)), fill=CORAL)
    elif kind == "conclusion":
        d.rounded_rectangle((S(69), S(54), S(151), S(142)), radius=S(38), outline=NAVY, width=w)
        d.line((S(88), S(145), S(80), S(171), S(110), S(153)), fill=NAVY, width=w, joint="curve")
        d.line((S(110), S(83), S(110), S(116)), fill=CORAL, width=S(9))
        d.ellipse((S(105), S(123), S(115), S(133)), fill=CORAL)
        for x, y in ((110, 28), (48, 80), (172, 80), (64, 157), (158, 157)):
            d.line((S(x), S(y), S(x), S(y + 12)), fill=CORAL, width=S(5))
    elif kind == "references":
        d.rounded_rectangle((S(54), S(53), S(166), S(167)), radius=S(8), outline=NAVY, width=w)
        d.line((S(110), S(55), S(110), S(165)), fill=CORAL, width=S(6))
        d.line((S(70), S(82), S(96), S(82)), fill=NAVY, width=S(5))
        d.line((S(70), S(105), S(96), S(105)), fill=NAVY, width=S(5))
        d.line((S(124), S(82), S(150), S(82)), fill=NAVY, width=S(5))
        d.line((S(124), S(105), S(150), S(105)), fill=NAVY, width=S(5))
    save(image, f"REAL-ICON-{name}.png")


def title_ecg() -> None:
    image, d = canvas((2400, 300))
    points = [(0, 165), (470, 165), (510, 155), (540, 165), (575, 165), (600, 65),
              (625, 250), (654, 120), (680, 165), (785, 165), (820, 150), (850, 165),
              (880, 165), (905, 75), (930, 235), (958, 125), (985, 165), (1250, 165),
              (1280, 155), (1310, 165), (1345, 165), (1370, 72), (1398, 240),
              (1425, 122), (1455, 165), (2400, 165)]
    scaled = [(S(x), S(y)) for x, y in points]
    d.line(scaled, fill=CORAL, width=S(8), joint="curve")
    save(image, "REAL-DECOR-ECG-title-line.png")


def lungs() -> None:
    image, d = canvas((900, 1000))
    # Trachea and branching bronchi.
    d.rounded_rectangle((S(414), S(115), S(486), S(445)), radius=S(26), outline=NAVY, width=S(10))
    d.line((S(450), S(420), S(330), S(520)), fill=CORAL, width=S(12))
    d.line((S(450), S(420), S(570), S(520)), fill=CORAL, width=S(12))
    # Paired lung contours, stylized as clean line art.
    left = [(430, 425), (365, 415), (290, 450), (220, 525), (175, 645), (168, 770), (195, 865), (255, 900), (325, 872), (365, 802), (392, 690), (425, 570)]
    right = [(470, 425), (535, 415), (610, 450), (680, 525), (725, 645), (732, 770), (705, 865), (645, 900), (575, 872), (535, 802), (508, 690), (475, 570)]
    d.line([(S(x), S(y)) for x, y in left], fill=NAVY, width=S(10), joint="curve")
    d.line([(S(x), S(y)) for x, y in right], fill=NAVY, width=S(10), joint="curve")
    d.line((S(450), S(415), S(450), S(880)), fill=MID, width=S(5))
    # Minimal branching vessel motif near the base, not an anatomical claim.
    d.line((S(450), S(690), S(370), S(765), S(315), S(820)), fill=CORAL, width=S(8), joint="curve")
    d.line((S(370), S(765), S(380), S(835)), fill=CORAL, width=S(6))
    d.line((S(450), S(690), S(530), S(765), S(585), S(820)), fill=CORAL, width=S(8), joint="curve")
    d.line((S(530), S(765), S(520), S(835)), fill=CORAL, width=S(6))
    save(image, "REAL-DECOR-lung-vessel-line-art.png")
    # Recolor dark navy strokes for the dark title banner while keeping the
    # coral vessel motif and transparent background intact.
    banner = image.copy()
    recolored = []
    for red, green, blue, alpha in banner.getdata():
        if alpha and (red, green, blue) == (16, 39, 68):
            recolored.append((255, 255, 255, alpha))
        elif alpha and (red, green, blue) == (102, 128, 154):
            recolored.append((220, 231, 241, alpha))
        else:
            recolored.append((red, green, blue, alpha))
    banner.putdata(recolored)
    save(banner, "REAL-DECOR-lung-vessel-line-art-banner.png")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    device_diagram()
    for label, shape in (("question", "question"), ("method", "method"),
                         ("results", "results"), ("conclusion", "conclusion"),
                         ("references", "references")):
        icon(label, shape)
    title_ecg()
    lungs()


if __name__ == "__main__":
    main()
