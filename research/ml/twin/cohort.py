"""Virtual cohort builder for the ML program (M-15). Everything it makes is SIMULATED.

Plain words: this file invents virtual patients. For each one it draws a body (how deep the lungs sit
behind the skin, how far the mattress lifts the back off the pad, how far the body lies off-centre),
a heart and breathing rhythm, sensor noise, and a story: nothing happens (normal), one lung region
loses part of its heartbeat blood pulse (perfusion loss, the "PE" class), or something that only
LOOKS like a problem happens (a hard negative: the whole heart output drops, the patient shifts,
moves, the sensor jumps, breathing changes, or the back settles into the mattress). It then runs the
twin (signals.py) and saves what the 4 coils would report, 100 times a second.

Rules it follows (research/ml/PREREG.md section 2, MISSION.md 8.6):
- The first 2 minutes of every record are event-free: that is the patient's self-baseline.
- Onsets are uniform from max(2:00, 30% of the record) to 2:30 before the end, so the last 60 s
  (the ML-2 decision window) always starts at least 90 s after onset. In 10-min records: 3:00-7:30.
- Patients are split by patient (never by window). Every patient's draws come from its own seed
  stream, SeedSequence(cohort seed, spawn_key=(index,)), so patient 17 is the same patient whether
  the cohort has 200 or 2,000 members.
- Labels and simulator-only settings (lift-off, true depth, noise level, coverage, ...) are saved in
  the manifest for analysis only. They are never features (PREREG section 1, leakage rule c).

Speed: the coil weights depend only on the anatomy, so they are cached on a grid (depth, lift-off,
lateral offset) and computed on 4 mm voxels; the 4 mm weights agree with the 2 mm default within
about 0.3% for the lung and muscle (pinned by a test). A 10-minute record then takes about 0.2 s.

Run: python research/ml/twin/cohort.py --fast            (200 x 5 min main + 60 x 5 min stress)
     python research/ml/twin/cohort.py --full            (2,000 x 10 min main + 700 x 10 min stress)
     python research/ml/twin/cohort.py --full --cohort stress60,monitoring   (manifests only)
Output: research/ml/cohort/<cohort>-<fast|full>-SIMULATED/ with manifest.csv and one .npz per
patient (gitignored; regenerate with the command above). The long cohorts (stress60: 400 x 60 min;
monitoring: 200 patient-days of 24 h) are regenerated on demand from `cohort_specs`.
"""

from __future__ import annotations

import argparse
import csv
import time
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path

import numpy as np

import artifacts as A
import physiology as P
import signals as S
from phantom import BackGeometry, build_phantom

OUT_ROOT = Path(__file__).resolve().parents[1] / "cohort"
BASELINE_S = 120.0                 # event-free self-baseline (PREREG 2.1)
DECISION_S = 60.0                  # ML-2 decision window at the end of the record (PREREG 3.1)
MIN_AFTER_ONSET_S = 90.0           # decision window starts at least this long after onset
TYPES = ("normal", "perfusion_loss", "hard_negative")
HARD_NEGATIVES = ("low_cardiac_output", "posture_shift", "motion_burst", "drift_step",
                  "breathing_change", "lift_off_change")
FREQ_RATIOS = (1.0, 1.2, 1.425, 1.7)  # coil plan 15-20% apart (MISSION 8.2), base f0 is drawn
DEFAULT_DEPTH_MM = 40.0            # BackGeometry default: skin 2 + fat 10 + muscle 18 + ribs 10


@dataclass(frozen=True)
class CohortConfig:
    """One cohort's recipe. Ranges are team assumptions (ASSUMPTIONS.md, "Cohort (M-15)")."""

    name: str
    n: int
    duration_s: float
    seed: int                                       # PREREG section 1 cohort seeds
    type_shares: tuple[float, float, float]         # normal, perfusion loss, hard negative
    depth_cm: tuple[float, float] = (2.0, 8.0)      # tissue depth, skin to pleura (PREREG 1)
    lift_off_cm: tuple[float, float] = (1.0, 4.0)
    posture_dx_cm: tuple[float, float] = (-1.0, 1.0)  # body off-centre on the pad
    severities: tuple[float, ...] = P.SEVERITIES
    noise_mult: float = 1.0                         # x the patient's sensor noise level
    bcg_mm: tuple[float, float] = (0.05, 0.10)
    redistribution: tuple[float, float] = (0.0, 0.3)
    grid_mm: float = 5.0                            # anatomy grid step (depth, lift-off, offset)
    voxel_m: float = 0.004
    splits: tuple[tuple[str, float], ...] = (("train", 0.6), ("calibration", 0.2), ("test", 0.2))
    onset_s: float | None = None                    # fixed onset (60-min subset); None = uniform
    severity_cycle: bool = False                    # severity = severities[index % k] (exact shares)
    hard_negatives_per_hour: float = 0.0            # monitoring days: look-alike events per hour


def config(name: str, fast: bool) -> CohortConfig:
    """The pre-registered cohorts. --fast is a code check only; only --full results are reported."""
    grid = 10.0 if fast else 5.0
    if name == "main":
        return CohortConfig("main", 200 if fast else 2000, 300.0 if fast else 600.0, 1,
                            (0.4, 0.4, 0.2), grid_mm=grid)
    if name == "stress":
        # Held out entirely (PREREG 2.2): deeper tissue, 2x noise, BCG at the top of its range,
        # 40% hard negatives; positives all at the primary severity 0.75. Full: 315 positives,
        # 385 negative patients (280 hard negatives) expected; drawn per patient: 332 / 368 (274).
        return CohortConfig("stress", 60 if fast else 700, 300.0 if fast else 600.0, 3,
                            (0.15, 0.45, 0.40), depth_cm=(5.0, 8.0), severities=(0.75,),
                            noise_mult=2.0, bcg_mm=(0.10, 0.10), grid_mm=grid,
                            splits=(("stress", 1.0),))
    if name == "stress60":
        # PREREG 4 / 5: 60-min perfusion-loss records under stress conditions, onset at 15 min,
        # 100 events per severity (exact, by cycling), for time to alarm and sensitivity at the
        # alarm budget. Seed 5 (PREREG section 1 has no seed for it yet; logged in ASSUMPTIONS.md).
        return CohortConfig("stress60", 8 if fast else 400, 1200.0 if fast else 3600.0, 5,
                            (0.0, 1.0, 0.0), depth_cm=(5.0, 8.0), noise_mult=2.0,
                            bcg_mm=(0.10, 0.10), grid_mm=grid, splits=(("stress", 1.0),),
                            onset_s=600.0 if fast else 900.0, severity_cycle=True)
    if name == "monitoring":
        # PREREG 2.3: event-free monitoring days (normal + hard-negative patients) for the alarm
        # budget. Generated on demand in 1-h chunks by `monitoring_day` (never stored at 100 Hz).
        return CohortConfig("monitoring", 4 if fast else 200, 7200.0 if fast else 86400.0, 4,
                            (0.5, 0.0, 0.5), grid_mm=grid,
                            splits=(("calibration", 0.5), ("test", 0.5)),
                            hard_negatives_per_hour=0.5)
    raise ValueError(f"unknown cohort {name!r} (main, stress, stress60, monitoring)")


def onset_window(duration_s: float) -> tuple[float, float]:
    lo, hi = max(BASELINE_S, 0.3 * duration_s), duration_s - DECISION_S - MIN_AFTER_ONSET_S
    if hi < lo:
        raise ValueError(f"a {duration_s:.0f}-s record is too short for a baseline, onset and window")
    return lo, hi


def _snap(x: float, step: float) -> float:
    return float(np.round(x / step) * step)


def sample_patient(cfg: CohortConfig, index: int) -> dict:
    """All settings of one virtual patient (a flat dict = one manifest row)."""
    ss = np.random.SeedSequence(cfg.seed, spawn_key=(index,))
    rng = np.random.default_rng(ss.spawn(1)[0])
    g = cfg.grid_mm
    kind = TYPES[int(rng.choice(3, p=cfg.type_shares))]
    spec = dict(patient_id=f"{cfg.name}-{index:05d}", cohort=cfg.name, index=index, type=kind,
                duration_s=cfg.duration_s, sim_seed=int(ss.generate_state(1)[0]),
                depth_mm=_snap(rng.uniform(*cfg.depth_cm) * 10, g),
                lift_off_mm=_snap(rng.uniform(*cfg.lift_off_cm) * 10, g),
                posture_dx_mm=_snap(rng.uniform(*cfg.posture_dx_cm) * 10, g),
                f0_hz=float(rng.uniform(3.0e6, 5.0e6)), q_loaded=float(rng.uniform(15, 60)),
                noise_u=float(rng.uniform(0, 1)), noise_mult=cfg.noise_mult,
                chest_wall_blood_frac=float(rng.uniform(0, 0.005)),
                aorta_area_pulse=float(rng.uniform(0.05, 0.20)),
                bcg_m=float(rng.uniform(*cfg.bcg_mm)) * 1e-3,
                breath_motion_m=float(rng.uniform(0.5, 3.0)) * 1e-3,
                temp_coupling_sd=float(rng.uniform(0.0, 0.5)))
    spec.update({f"phys_{k}": v for k, v in asdict(P.sample_params(rng)).items() if k != "apnea_s"})
    u = rng.uniform()  # drawn in every cohort, so a fixed onset does not shift later draws
    if cfg.onset_s is None:
        lo, hi = onset_window(cfg.duration_s)
        onset = float(lo + u * (hi - lo))
    else:
        onset = float(cfg.onset_s)
    ev = dict(hard_negative=None, region=None, side=None, severity=0.0, onset_s=None, ramp_s=0.0,
              redistribution=0.0, hn_size=0.0, hn_extra=0.0)
    if kind == "perfusion_loss":
        region = P.LUNG_REGIONS[int(rng.integers(4))]
        ev.update(region=region, side=region.split("_")[1], onset_s=onset,
                  severity=float(rng.choice(cfg.severities)) if not cfg.severity_cycle
                  else cfg.severities[index % len(cfg.severities)],
                  ramp_s=float(rng.uniform(0, 30)),
                  redistribution=float(rng.uniform(*cfg.redistribution)))
    elif kind == "hard_negative":
        hn = HARD_NEGATIVES[int(rng.integers(len(HARD_NEGATIVES)))]
        sign = float(rng.choice([-1.0, 1.0]))
        size, extra = {
            "low_cardiac_output": (rng.uniform(0.25, 0.75), rng.uniform(30, 120)),  # drop, ramp s
            "posture_shift": (sign * _snap(rng.uniform(10, 30), g), rng.uniform(1, 5)),  # dx mm, ramp
            "motion_burst": (rng.uniform(1e3, 2e4), rng.uniform(5, 30)),        # ppm, duration s
            "drift_step": (sign * rng.uniform(50, 400), 0.0),                   # codes
            "breathing_change": (rng.uniform(0.6, 1.6), rng.uniform(0.5, 1.5)),  # rate, depth factor
            "lift_off_change": (sign * rng.uniform(2, 4), rng.uniform(1, 5)),   # mm (4 mm tested)
        }[hn]
        ev.update(hard_negative=hn, onset_s=onset, hn_size=float(size), hn_extra=float(extra))
    spec.update(ev)
    # Background sensor events for every patient (same rates in all classes), after the baseline.
    bg = A.sample_events(cfg.duration_s - BASELINE_S, rng)
    spec["background_events"] = ";".join(
        f"{type(e).__name__}@{e.time_s + BASELINE_S:.2f}" for e in bg)
    spec["_bg"] = [replace(e, time_s=e.time_s + BASELINE_S) for e in bg]
    return spec


@dataclass
class AnatomyCache:
    """Coil weights per (tissue depth, lift-off, lateral offset), computed once per cohort run."""

    voxel_m: float = 0.004
    _weights: dict = field(default_factory=dict)

    @staticmethod
    def geometry(depth_mm: float, lift_off_mm: float, voxel_m: float) -> BackGeometry:
        """Depth above 4 cm adds fat (a BMI proxy); below 4 cm every layer shrinks in proportion."""
        g = BackGeometry(voxel_m=voxel_m, lift_off_m=lift_off_mm * 1e-3)
        if depth_mm >= DEFAULT_DEPTH_MM:
            return replace(g, fat_m=g.fat_m + (depth_mm - DEFAULT_DEPTH_MM) * 1e-3)
        k = depth_mm / DEFAULT_DEPTH_MM
        return replace(g, skin_m=g.skin_m * k, fat_m=g.fat_m * k, muscle_m=g.muscle_m * k,
                       rib_layer_m=g.rib_layer_m * k)

    def weights(self, depth_mm: float, lift_off_mm: float, dx_mm: float) -> dict:
        key = (depth_mm, lift_off_mm, dx_mm)
        if key not in self._weights:
            ph = build_phantom(self.geometry(depth_mm, lift_off_mm, self.voxel_m))
            base = S.PadConfig()
            # The body moving +dx is the coils moving -dx (the drift coil faces away anyway).
            pad = replace(base, coil_x_m=tuple(x - dx_mm * 1e-3 for x in base.coil_x_m))
            self._weights[key] = (ph, S.coil_weights(ph, pad))
        return self._weights[key][1]

    def phantom(self, depth_mm: float, lift_off_mm: float, dx_mm: float):
        self.weights(depth_mm, lift_off_mm, dx_mm)
        return self._weights[(depth_mm, lift_off_mm, dx_mm)][0]


def _tuned(weights: dict, spec: dict) -> dict:
    """The cached weights with this patient's tank frequencies and Q."""
    return {name: replace(cw, frequency_hz=spec["f0_hz"] * FREQ_RATIOS[i], q_loaded=spec["q_loaded"])
            for i, (name, cw) in enumerate(weights.items())}


def patient_events(spec: dict):
    """(physiology events, body events, sensor events) for one patient."""
    phys, body, sensor = [], list(spec.get("_body", ())), list(spec["_bg"])
    t0, hn = spec["onset_s"], spec["hard_negative"]
    if spec["type"] == "perfusion_loss":
        phys.append(P.PerfusionLoss(spec["region"], spec["severity"], t0, spec["ramp_s"],
                                    spec["redistribution"]))
    elif hn == "low_cardiac_output":
        phys.append(P.LowCardiacOutput(spec["hn_size"], t0, spec["hn_extra"]))
    elif hn == "breathing_change":
        phys.append(P.BreathingChange(t0, spec["hn_size"], spec["hn_extra"]))
    elif hn == "lift_off_change":
        body.append(S.LiftOffChange(t0, spec["hn_size"] * 1e-3, spec["hn_extra"]))
    elif hn == "motion_burst":
        sensor.append(A.MotionBurst(t0, spec["hn_extra"], spec["hn_size"]))
    elif hn == "drift_step":
        sensor.append(A.DriftStep(t0, spec["hn_size"]))
    return phys, body, sensor


def coverage(weights: dict, region: str | None) -> dict:
    """Share of each lung coil's lung sensitivity that lies inside the affected region (PREREG 2.1).
    Analysis only, never a feature."""
    out = {}
    for coil in ("left", "right"):
        w = weights[coil].weights[1]
        total = sum(w[r] for r in P.LUNG_REGIONS)
        out[f"coverage_{coil}"] = (w[region] / total) if (region and total > 0) else 0.0
    return out


def simulate_patient(spec: dict, cache: AnatomyCache) -> S.PadRecord:
    """Run the twin for one patient. A posture shift is two runs of the same seed (before and after
    the body moves sideways) blended over the shift ramp, plus the resting-level step between them."""
    w = _tuned(cache.weights(spec["depth_mm"], spec["lift_off_mm"], spec["posture_dx_mm"]), spec)
    noise = A.noise_level(spec["noise_u"])
    m = spec["noise_mult"]
    noise = replace(noise, white_ppm=noise.white_ppm * m, pink_ppm=noise.pink_ppm * m,
                    walk_ppm_per_sqrt_s=noise.walk_ppm_per_sqrt_s * m, temp_ppm=noise.temp_ppm * m)
    coupling = replace(S.CouplingParams(), **{k: spec[k] for k in (
        "chest_wall_blood_frac", "aorta_area_pulse", "bcg_m", "breath_motion_m", "temp_coupling_sd")})
    params = replace(P.PhysiologyParams(), **{k[5:]: v for k, v in spec.items() if k.startswith("phys_")})
    phys_ev, body_ev, sensor_ev = patient_events(spec)
    kw = dict(duration_s=spec["duration_s"], seed=spec["sim_seed"], phys_params=params,
              phys_events=phys_ev, body_events=body_ev, sensor_events=sensor_ev, scenario=noise,
              coupling=coupling, quantize=False)
    phantom = cache.phantom(spec["depth_mm"], spec["lift_off_mm"], spec["posture_dx_mm"])
    rec = S.simulate_pad(phantom, w, **kw)
    if spec["hard_negative"] == "posture_shift":
        w2 = _tuned(cache.weights(spec["depth_mm"], spec["lift_off_mm"],
                                  spec["posture_dx_mm"] + spec["hn_size"]), spec)
        after = S.simulate_pad(phantom, w2, **kw)
        g = np.clip((rec.t - spec["onset_s"]) / spec["hn_extra"], 0.0, 1.0)
        for name in S.COILS:
            d_rp, d_lhr = S.rest_readout_shift(w[name], w2[name], params)
            for attr, step in (("rp_frac", d_rp), ("clean_rp_frac", d_rp),
                               ("lhr_frac", d_lhr), ("clean_lhr_frac", d_lhr)):
                a, b = getattr(rec, attr)[name], getattr(after, attr)[name]
                getattr(rec, attr)[name] = (1.0 - g) * a + g * (b + step)
    for name in S.COILS:
        rec.rp_frac[name] = A.quantize(rec.rp_frac[name], noise.rp0_code)
    return rec


def monitoring_day(spec: dict, cfg: CohortConfig, cache: AnatomyCache, chunk_s: float = 3600.0):
    """One long event-free monitoring record (PREREG 2.3), yielded as (start_s, PadRecord) chunks so
    a 24-h day at 100 Hz never sits in memory. ML computes its 10-s feature stream chunk by chunk.

    Continuity across chunks: the sensor noise, drift and drift steps carry over (each chunk's noise
    starts where the last one ended), a posture shift keeps the body in its new place (the resting
    level step is carried), and a lift-off change stays until the next one (kept within the tested
    +/-4 mm). The heart and breathing rhythm restart at each chunk edge (a sub-second glitch once
    an hour). Hard-negative patients get one look-alike event in an hour with probability
    `cfg.hard_negatives_per_hour` (kinds as in the main cohort); every patient gets the background
    sensor events. The first 2 minutes of the day are event-free."""
    rng = np.random.default_rng(np.random.SeedSequence(spec["sim_seed"], spawn_key=(1,)))
    dx0 = dx = spec["posture_dx_mm"]
    w0 = _tuned(cache.weights(spec["depth_mm"], spec["lift_off_mm"], dx0), spec)
    params = replace(P.PhysiologyParams(), **{k[5:]: v for k, v in spec.items() if k.startswith("phys_")})
    lift_mm, prev_end = 0.0, {}
    start = 0.0
    while start < spec["duration_s"] - 1e-9:
        dur = min(chunk_s, spec["duration_s"] - start)
        quiet = BASELINE_S if start == 0.0 else 0.0
        bg = [replace(e, time_s=e.time_s + quiet) for e in A.sample_events(dur - quiet, rng)]
        chunk = dict(spec, duration_s=dur, type="normal", hard_negative=None, region=None,
                     severity=0.0, posture_dx_mm=dx, _bg=bg,
                     sim_seed=int(np.random.SeedSequence(spec["sim_seed"], spawn_key=(2, int(start)))
                                  .generate_state(1)[0]),
                     _body=[S.LiftOffChange(0.0, lift_mm * 1e-3, 0.0)] if lift_mm else [])
        if spec["type"] == "hard_negative" and dur > 600 and rng.uniform() < cfg.hard_negatives_per_hour:
            # Draw the look-alike (kind and size) exactly as the main cohort does.
            probe = sample_patient(replace(cfg, type_shares=(0.0, 0.0, 1.0)), int(rng.integers(2**31)))
            kind, size, extra = probe["hard_negative"], probe["hn_size"], probe["hn_extra"]
            if kind == "posture_shift" and abs(dx + size) > 30.0:
                size = -size
            if kind == "lift_off_change":
                size = -np.sign(lift_mm) * abs(size) if lift_mm else size  # stay within +/-4 mm
            chunk.update(type="hard_negative", hard_negative=kind, hn_size=float(size),
                         hn_extra=float(extra), onset_s=float(rng.uniform(300.0, dur - 300.0)))
            if kind == "lift_off_change":
                lift_mm += size
        rec = simulate_patient(chunk, cache)
        w = _tuned(cache.weights(spec["depth_mm"], spec["lift_off_mm"], dx), spec)
        for c in S.COILS:
            base_rp, base_lhr = S.rest_readout_shift(w0[c], w[c], params) if dx != dx0 else (0.0, 0.0)
            for raw, clean, base in (("rp_frac", "clean_rp_frac", base_rp),
                                     ("lhr_frac", "clean_lhr_frac", base_lhr)):
                x, y = getattr(rec, raw)[c], getattr(rec, clean)[c]
                noise = x - y
                ok = np.flatnonzero(np.isfinite(noise))
                carry = prev_end[(raw, c)] - noise[ok[0]] if (raw, c) in prev_end and len(ok) else 0.0
                getattr(rec, clean)[c] = y + base
                getattr(rec, raw)[c] = x + base + carry
                if len(ok):
                    prev_end[(raw, c)] = (x + carry - y)[ok[-1]]
            rec.rp_frac[c] = A.quantize(rec.rp_frac[c], A.RP0_CODE)
        if chunk["hard_negative"] == "posture_shift":
            dx = dx + chunk["hn_size"]
        rec.t = rec.t + start
        yield start, rec
        start += dur


def cohort_specs(cfg: CohortConfig) -> list[dict]:
    """Every patient of a cohort with its split: regenerate any record on demand from these."""
    specs = [sample_patient(cfg, i) for i in range(cfg.n)]
    assign_splits(specs, cfg)
    return specs


def assign_splits(specs: list[dict], cfg: CohortConfig) -> None:
    """Stratified by patient type, by patient (PREREG section 1)."""
    rng = np.random.default_rng(np.random.SeedSequence(cfg.seed, spawn_key=(10**9,)))
    for kind in TYPES:
        group = [s for s in specs if s["type"] == kind]
        order = rng.permutation(len(group))
        edges = np.cumsum([0.0] + [f for _, f in cfg.splits]) * len(group)
        for rank, i in enumerate(order):
            k = int(np.searchsorted(edges, rank, side="right") - 1)
            group[i]["split"] = cfg.splits[min(k, len(cfg.splits) - 1)][0]


def write_cohort(cfg: CohortConfig, out_dir: Path, cache: AnatomyCache | None = None,
                 records: bool = True) -> Path:
    """Write manifest.csv (labels and settings) and, if `records`, one compressed .npz per patient
    (float32, NaN = reset gap). The long cohorts (stress60, monitoring) are manifest-only: ML
    regenerates each record on demand (`simulate_patient`, `monitoring_day`), because 60-min and
    24-h records at 100 Hz would take gigabytes. Returns the manifest path."""
    cache = cache or AnatomyCache(cfg.voxel_m)
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for spec in cohort_specs(cfg):
        row = {k: v for k, v in spec.items() if not k.startswith("_")}
        row.update(coverage(cache.weights(spec["depth_mm"], spec["lift_off_mm"], spec["posture_dx_mm"]),
                            spec["region"]), file="")
        if records:
            rec = simulate_patient(spec, cache)
            arrays = {f"{ch}_{c}": getattr(rec, f"{ch}_frac")[c].astype(np.float32)
                      for ch in ("rp", "lhr") for c in S.COILS}
            row["file"] = f"{spec['patient_id']}-SIMULATED.npz"
            np.savez_compressed(out_dir / row["file"], fs_hz=np.float32(S.FS_HZ), **arrays)
        rows.append(row)
    manifest = out_dir / "manifest.csv"
    with manifest.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return manifest


def load_record(path: Path) -> dict:
    """{'fs_hz': 100.0, 'rp_left': array, ..., 'lhr_drift': array} for one patient file."""
    with np.load(path) as z:
        return {k: (float(z[k]) if k == "fs_hz" else z[k].astype(np.float64)) for k in z.files}


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--fast", action="store_true")
    mode.add_argument("--full", action="store_true")
    ap.add_argument("--cohort", default="main,stress")
    ap.add_argument("--n", type=int, help="override the cohort size (testing only; not reported)")
    ap.add_argument("--out", type=Path, default=OUT_ROOT)
    args = ap.parse_args(argv)
    tag = "fast" if args.fast else "full"
    cache = AnatomyCache()
    for name in args.cohort.split(","):
        cfg = config(name, args.fast)
        if args.n:
            cfg = replace(cfg, n=args.n)
        t = time.time()
        path = write_cohort(cfg, args.out / f"{name}-{tag}-SIMULATED", cache,
                            records=name in ("main", "stress"))
        print(f"{name}: {cfg.n} patients x {cfg.duration_s / 60:.0f} min -> {path} "
              f"({time.time() - t:.0f} s, {len(cache._weights)} anatomies cached)")


if __name__ == "__main__":
    main()
