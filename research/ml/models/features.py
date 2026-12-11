"""ML-2 features: turn raw pad signals into the 6 physical numbers the primary model uses (PREREG 3.2).

Plain words (for the team and judges):
    Each coil gives a signal 100 times a second. Hidden in it are two rhythms: breathing (slow,
    about 0.1-0.6 beats per second) and the heartbeat (faster, about 0.8-3 per second).
    1. Beat clock: the middle reference coil sits over the aorta, where the heartbeat is strongest,
       so we read the heart rate from IT. The pad supplies its own clock, with no ECG needed.
    2. Band amplitude: how strong a coil's signal is near the heart rate (heartbeat band) or in the
       breathing range (breathing band). We measure it from the power spectrum, the same idea as an
       equalizer display on a music player.
    3. Self-baseline: we compare each amplitude NOW with the same coil's amplitude in the patient's
       own first minutes. That cancels "this patient is just thicker" or "this coil is a bit weaker".
    4. Reference normalization: we divide by the same now/baseline change on the reference coil. If
       the whole heart pumps less (low cardiac output), every coil drops together and the ratio stays
       near 0. Only a LOCAL loss of pulse moves it. This is the team's hypothesis turned into a number.
    5. Logs: we use log ratios, so a 75% drop is log(0.25) = -1.39 and "no change" is 0.
    6. Arrow, not just size: the heartbeat part is also measured as an arrow (size and timing) with a
       lock-in. The whole body jolts with every beat (BCG) in the same rhythm; if that jolt is big
       and the lung pulse is out of step with it, losing the lung pulse barely changes the SIZE but
       clearly turns the ARROW.

All features use pad signals only: never the label, the severity, the onset time or any simulator
setting (PREREG section 1, leakage rule c). Tests: tests/test_ml_features.py (SIMULATED test signals).
"""
from __future__ import annotations

import numpy as np
from scipy import signal

HR_BAND = (0.7, 3.0)          # Hz: 42-180 beats/min searched for the heart rate
BREATH_BAND = (0.08, 0.6)     # Hz: about 5-36 breaths/min
HB_HALF_WIDTH = 0.2           # Hz: heartbeat band = heart rate +/- this (tolerates normal HRV)
_trapz = getattr(np, "trapezoid", None) or np.trapz  # numpy 2 renamed trapz
# Same order as PREREG section 3.2 (v0.2).
PRIMARY_FEATURES = ("hb_norm_change_rp", "hb_complex_change_rp", "hb_norm_change_l", "br_norm_change_rp",
                    "lr_asym_rp", "coh_change_rp")


def _psd(x, fs):
    """Welch power spectrum of a detrended signal with 20-s segments (0.05 Hz resolution)."""
    x = signal.detrend(np.asarray(x, dtype=float))
    nper = min(len(x), int(20 * fs))
    return signal.welch(x, fs=fs, nperseg=nper, noverlap=nper // 2, detrend="linear")


def heart_rate_hz(ref, fs):
    """Heart rate from the reference coil: the strongest spectral peak in HR_BAND, then refined to
    0.001 Hz by maximizing the lock-in amplitude (a 0.025 Hz error would rotate the phasor by
    about 540 degrees over 60 s and smear it out)."""
    f, p = _psd(ref, fs)
    band = (f >= HR_BAND[0]) & (f <= HR_BAND[1])
    coarse = float(f[band][np.argmax(p[band])])
    grid = np.arange(coarse - 0.05, coarse + 0.05 + 1e-9, 0.001)
    return float(grid[np.argmax([abs(lockin_phasor(ref, fs, g)) for g in grid])])


def lockin_phasor(x, fs, f_hz):
    """Complex amplitude of x at f_hz over the window: size AND timing of the heartbeat wiggle.

    For x = A sin(2 pi f t + phi) this returns about A (as |Z|), with the phase in its angle.
    """
    x = signal.detrend(np.asarray(x, dtype=float))
    t = np.arange(len(x)) / fs
    return complex(2 * np.mean(x * np.exp(-2j * np.pi * f_hz * t)))


def band_amplitude(x, fs, lo, hi):
    """Amplitude of the part of x inside [lo, hi] Hz: sqrt(2 x band power), so a sine of amplitude A gives about A."""
    f, p = _psd(x, fs)
    band = (f >= lo) & (f <= hi)
    return float(np.sqrt(2 * _trapz(p[band], f[band])))


def heartbeat_amplitude(x, fs, hr_hz):
    """Amplitude in the heartbeat band around hr_hz (the fundamental only)."""
    return band_amplitude(x, fs, hr_hz - HB_HALF_WIDTH, hr_hz + HB_HALF_WIDTH)


def breathing_amplitude(x, fs):
    return band_amplitude(x, fs, *BREATH_BAND)


def heartbeat_coherence(x, ref, fs, hr_hz):
    """Mean magnitude-squared coherence between x and the reference coil in the heartbeat band (0-1)."""
    nper = min(len(x), int(10 * fs))
    f, c = signal.coherence(x, ref, fs=fs, nperseg=nper, noverlap=nper // 2)
    band = (f >= hr_hz - HB_HALF_WIDTH) & (f <= hr_hz + HB_HALF_WIDTH)
    return float(c[band].mean())


def drift_fit(x_base, drift_base):
    """Least-squares fit x = a * drift + b on the self-baseline. Returns (a, b)."""
    a, b = np.polyfit(np.asarray(drift_base, float), np.asarray(x_base, float), 1)
    return float(a), float(b)


def drift_correct(x, drift, fit):
    """Remove the drift-coil component found by drift_fit (fit on the baseline, applied later)."""
    a, b = fit
    return np.asarray(x, float) - (a * np.asarray(drift, float) + b)


def _log_ratio(now, base, eps=1e-12):
    return float(np.log((now + eps) / (base + eps)))


def region_features(now, base, fs, use_drift=True):
    """The 6 primary features (plus raw parts) for ONE lung region.

    `now` and `base` are dicts with 1-D arrays at rate fs for one 60-s window and the self-baseline:
        {"rp": region Rp, "l": region L/LHR, "other_rp": other lung's Rp,
         "ref_rp": reference coil Rp, "drift_rp": drift coil Rp}
    The heart rate comes from the reference coil (the pad's own beat clock) in each window.
    """
    def clean(d, key):
        if not use_drift:
            return np.asarray(d[key], float)
        fit = drift_fit(base[key], base["drift_rp"])
        return drift_correct(d[key], d["drift_rp"], fit)

    hr_now, hr_base = heart_rate_hz(now["ref_rp"], fs), heart_rate_hz(base["ref_rp"], fs)
    sig = {w: {k: clean(d, k) for k in ("rp", "l", "other_rp", "ref_rp")} for w, d in (("now", now), ("base", base))}
    hr = {"now": hr_now, "base": hr_base}

    def hb(w, k):
        return heartbeat_amplitude(sig[w][k], fs, hr[w])

    def br(w, k):
        return breathing_amplitude(sig[w][k], fs)

    ref_hb_change = _log_ratio(hb("now", "ref_rp"), hb("base", "ref_rp"))
    ref_br_change = _log_ratio(br("now", "ref_rp"), br("base", "ref_rp"))
    hb_rp = _log_ratio(hb("now", "rp"), hb("base", "rp")) - ref_hb_change
    hb_l = _log_ratio(hb("now", "l"), hb("base", "l")) - ref_hb_change
    hb_other = _log_ratio(hb("now", "other_rp"), hb("base", "other_rp")) - ref_hb_change
    br_rp = _log_ratio(br("now", "rp"), br("base", "rp")) - ref_br_change
    coh = (heartbeat_coherence(sig["now"]["rp"], sig["now"]["ref_rp"], fs, hr_now)
           - heartbeat_coherence(sig["base"]["rp"], sig["base"]["ref_rp"], fs, hr_base))

    # Phasor ratio R = Z_region / Z_ref: dividing by the reference cancels the shared beat timing and a
    # global gain change, so only a LOCAL change in size or timing moves R.
    def ratio(w):
        return (lockin_phasor(sig[w]["rp"], fs, hr[w])
                / (lockin_phasor(sig[w]["ref_rp"], fs, hr[w]) + 1e-12))

    r_now, r_base = ratio("now"), ratio("base")
    complex_change = abs(r_now - r_base) / (abs(r_base) + 1e-12)
    return {
        "hb_norm_change_rp": hb_rp,
        "hb_complex_change_rp": float(complex_change),
        "hb_norm_change_l": hb_l,
        "br_norm_change_rp": br_rp,
        "lr_asym_rp": hb_rp - hb_other,
        "coh_change_rp": coh,
        # parts kept for ablations and the extended (challenger) set
        "hr_now_hz": hr_now,
        "ref_hb_change": ref_hb_change,
        "hb_raw_change_rp": hb_rp + ref_hb_change,     # ablation 1: no reference normalization
        "hb_amp_now_rp": hb("now", "rp"),              # ablation 2: no self-baseline
        "br_amp_now_rp": br("now", "rp"),
    }
