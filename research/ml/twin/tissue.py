"""Tissue electrical properties for VasceraTwin (M-11). MODELED, not measured.

Plain-language explanation (for judges)
    The coil's changing magnetic field pushes tiny eddy currents around inside
    any body tissue that conducts electricity. How much energy those currents
    waste depends on how well each tissue conducts at the coil's frequency.
    Blood conducts well, muscle a bit less, fat and bone poorly, air not at all.
    We do not guess these values: we use the standard published model of tissue
    properties (Gabriel and Gabriel, 1996), and a test checks our code against
    the official online calculator that serves the same model.

    The lung is a sponge of air and wet tissue, so it gets a mixing rule:
    more air lowers its conductivity, and the extra blood that each heartbeat
    pushes into the lung raises it slightly. That small rise is the pulse the
    pad listens for. How strongly air bubbles block current (the mixing
    exponent) is not known exactly, so it is a swept assumption.

Model
    Gabriel et al. 1996 (part III), equation 3, four Cole-Cole dispersions:
        eps(w) = eps_inf + sum_n d_eps_n / (1 + (j w tau_n)^(1 - alpha_n))
                 + sigma_i / (j w eps0)
    Conductivity sigma = w eps0 eps'' and relative permittivity eps' come from
    the complex value eps = eps' - j eps''. For the twin's induction physics the
    useful quantity is the admittivity contrast against empty space,
        Y = sigma + j w eps0 (eps' - 1)   [S/m]
    Re(Y) drives eddy-current loss (the Rp channel); Im(Y) is the in-phase
    displacement current that slightly raises the coil inductance (L channel).

Sources (DOIs verified with scripts/research.py doi; notes in research/literature/)
    - Gabriel S, Lau RW, Gabriel C. Dielectric properties of biological
      tissues III: parametric models. Phys Med Biol 1996.
      doi:10.1088/0031-9155/41/11/003
    - Parameter table: Gabriel C, Gabriel S. Compilation of the dielectric
      properties of body tissues at RF and microwave frequencies. Report
      AL/OE-TR-1996-0037, Brooks AFB, 1996, Appendix C, as served by IFAC-CNR
      (https://webnir.eu/04-Dosimetry/01-webapp.php, CC BY 4.0, accessed
      2026-12-09). tests/test_twin_tissue.py reproduces the IFAC-CNR
      calculator's output within 0.1%.
    - Archie GE. Trans AIME 1942. doi:10.2118/942054-G (power-law mixing).
    - Bruggeman DAG. Ann Phys 1935. doi:10.1002/andp.19354160705 (effective
      medium; an exponent of 1.5 corresponds to non-conducting spheres).
    - Nopp P et al. Phys Med Biol 1993. doi:10.1088/0031-9155/38/6/005 and
      Med Biol Eng Comput 1997. doi:10.1007/BF02510980 (lung conductivity
      falls as air content rises; supports the sign of the mixing rule).

Run ``python research/ml/twin/tissue.py`` to print a property table.
"""
from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray

EPS0_F_PER_M = 8.8541878128e-12
MU0_H_PER_M = 4.0e-7 * math.pi

# Four-dispersion Cole-Cole parameters (Gabriel 1996 Appendix C via IFAC-CNR).
# Each entry: (eps_inf, sigma_ionic [S/m], ((d_eps, tau [s], alpha) x 4)).
# Relaxation times are converted from the table's ps / ns / us / ms columns.
GABRIEL_1996: dict[str, tuple[float, float, tuple[tuple[float, float, float], ...]]] = {
    "blood": (4.0, 0.7, ((56.0, 8.377e-12, 0.1), (5200.0, 132.63e-9, 0.1),
                         (0.0, 159.16e-6, 0.2), (0.0, 15.915e-3, 0.0))),
    "bone_cancellous": (2.5, 0.07, ((18.0, 13.263e-12, 0.22), (300.0, 79.577e-9, 0.25),
                                    (2.0e4, 159.16e-6, 0.2), (2.0e7, 15.915e-3, 0.0))),
    "bone_cortical": (2.5, 0.02, ((10.0, 13.263e-12, 0.2), (180.0, 79.577e-9, 0.2),
                                  (5.0e3, 159.16e-6, 0.2), (1.0e5, 15.915e-3, 0.0))),
    "fat": (2.5, 0.01, ((3.0, 7.958e-12, 0.2), (15.0, 15.915e-9, 0.1),
                        (3.3e4, 159.16e-6, 0.05), (1.0e7, 7.958e-3, 0.01))),
    "heart": (4.0, 0.05, ((50.0, 7.958e-12, 0.1), (1200.0, 159.16e-9, 0.05),
                          (4.5e5, 72.343e-6, 0.22), (2.5e7, 4.547e-3, 0.0))),
    "lung_deflated": (4.0, 0.2, ((45.0, 7.958e-12, 0.1), (1000.0, 159.16e-9, 0.1),
                                 (5.0e5, 159.16e-6, 0.2), (1.0e7, 15.915e-3, 0.0))),
    "lung_inflated": (2.5, 0.03, ((18.0, 7.958e-12, 0.1), (500.0, 63.662e-9, 0.1),
                                  (2.5e5, 159.16e-6, 0.2), (4.0e7, 7.958e-3, 0.0))),
    "muscle": (4.0, 0.2, ((50.0, 7.234e-12, 0.1), (7000.0, 353.68e-9, 0.1),
                          (1.2e6, 318.31e-6, 0.1), (2.5e7, 2.274e-3, 0.0))),
    "skin_dry": (4.0, 0.0002, ((32.0, 7.234e-12, 0.0), (1100.0, 32.481e-9, 0.2),
                               (0.0, 159.16e-6, 0.2), (0.0, 15.915e-3, 0.2))),
    "skin_wet": (4.0, 0.0004, ((39.0, 7.958e-12, 0.1), (280.0, 79.577e-9, 0.0),
                               (3.0e4, 1.592e-6, 0.16), (3.0e4, 1.592e-3, 0.2))),
    "spinal_cord": (4.0, 0.006, ((26.0, 7.958e-12, 0.1), (500.0, 106.1e-9, 0.15),
                                 (7.0e4, 15.915e-6, 0.2), (4.0e7, 15.915e-3, 0.0))),
}

# Lung mixture defaults. These are swept assumptions, not cited values: see
# research/ml/twin/ASSUMPTIONS.md ("Tissue properties (M-11)").
LUNG_AIR_FRACTION = 0.75
LUNG_AIR_FRACTION_RANGE = (0.60, 0.85)
LUNG_MIXING_EXPONENT = 1.5
LUNG_MIXING_EXPONENT_RANGE = (1.0, 2.0)


def _frequency(f_hz: ArrayLike) -> NDArray[np.float64]:
    """Return frequencies as a float array, rejecting zero, negative or non-finite values."""
    f = np.asarray(f_hz, dtype=float)
    if not np.all(np.isfinite(f)) or np.any(f <= 0.0):
        raise ValueError("frequency must be finite and positive (Hz)")
    return f


def _parameters(tissue: str):
    try:
        return GABRIEL_1996[tissue]
    except KeyError:
        known = ", ".join(sorted(GABRIEL_1996))
        raise ValueError(f"unknown tissue {tissue!r}; known: air, {known}") from None


def complex_permittivity(tissue: str, f_hz: ArrayLike) -> NDArray[np.complex128]:
    """Complex relative permittivity eps' - j eps'' (Gabriel 1996 equation 3)."""
    f = _frequency(f_hz)
    if tissue == "air":
        return np.ones_like(f, dtype=complex)
    eps_inf, sigma_ionic, dispersions = _parameters(tissue)
    omega = 2.0 * math.pi * f
    eps = np.full_like(f, eps_inf, dtype=complex)
    for d_eps, tau_s, alpha in dispersions:
        eps += d_eps / (1.0 + (1j * omega * tau_s) ** (1.0 - alpha))
    return eps + sigma_ionic / (1j * omega * EPS0_F_PER_M)


def conductivity(tissue: str, f_hz: ArrayLike) -> NDArray[np.float64]:
    """Total conductivity sigma = w eps0 eps'' in S/m (ionic plus dielectric loss)."""
    f = _frequency(f_hz)
    eps = complex_permittivity(tissue, f)
    return -2.0 * math.pi * f * EPS0_F_PER_M * eps.imag


def relative_permittivity(tissue: str, f_hz: ArrayLike) -> NDArray[np.float64]:
    """Real relative permittivity eps' (dimensionless)."""
    return complex_permittivity(tissue, f_hz).real


def admittivity_contrast(tissue: str, f_hz: ArrayLike) -> NDArray[np.complex128]:
    """Admittivity contrast against vacuum, sigma + j w eps0 (eps' - 1), in S/m."""
    f = _frequency(f_hz)
    eps = complex_permittivity(tissue, f)
    omega_eps0 = 2.0 * math.pi * f * EPS0_F_PER_M
    return -omega_eps0 * eps.imag + 1j * omega_eps0 * (eps.real - 1.0)


def lung_admittivity_contrast(
    f_hz: ArrayLike,
    air_fraction: ArrayLike = LUNG_AIR_FRACTION,
    blood_fraction: ArrayLike = 0.0,
    exponent: float = LUNG_MIXING_EXPONENT,
) -> NDArray[np.complex128]:
    """Admittivity contrast of lung modeled as air + airless lung tissue + extra blood.

    ``air_fraction`` and ``blood_fraction`` are volume fractions of the whole
    lung region; the rest is airless lung tissue (Gabriel "lung deflated",
    which already holds its resting blood). ``blood_fraction`` is the extra
    blood above that resting state, for example the per-beat pulse. The wet
    part (tissue + blood) is mixed linearly, then air lowers the result by an
    Archie-type power law: Y = Y_wet * (1 - air_fraction) ** exponent.
    ``exponent = 1`` is the parallel (Wiener) upper bound; 1.5 corresponds to
    non-conducting spheres (Bruggeman); larger values mean more tortuous paths.
    """
    f = _frequency(f_hz)
    air = np.asarray(air_fraction, dtype=float)
    blood = np.asarray(blood_fraction, dtype=float)
    if not math.isfinite(exponent) or exponent < 1.0:
        raise ValueError("mixing exponent must be finite and at least 1 (Wiener bound)")
    if np.any(air < 0.0) or np.any(blood < 0.0) or np.any(air + blood > 1.0):
        raise ValueError("air and blood fractions must be non-negative and sum to at most 1")
    wet = 1.0 - air
    with np.errstate(divide="ignore", invalid="ignore"):
        blood_share = np.where(wet > 0.0, blood / np.where(wet > 0.0, wet, 1.0), 0.0)
    wet_admittivity = (1.0 - blood_share) * admittivity_contrast("lung_deflated", f) + (
        blood_share * admittivity_contrast("blood", f)
    )
    return wet_admittivity * wet**exponent


def skin_depth_m(f_hz: ArrayLike, sigma_s_per_m: ArrayLike) -> NDArray[np.float64]:
    """Good-conductor skin depth 1/sqrt(pi f mu0 sigma) in metres."""
    f = _frequency(f_hz)
    sigma = np.asarray(sigma_s_per_m, dtype=float)
    if np.any(sigma <= 0.0):
        raise ValueError("conductivity must be positive")
    return 1.0 / np.sqrt(math.pi * f * MU0_H_PER_M * sigma)


def _print_table() -> None:
    freqs = np.array([1e6, 2e6, 4e6, 6e6, 8e6, 10e6])
    print("MODELED tissue properties (Gabriel 1996 four-Cole-Cole model)")
    print("sigma [S/m] / eps' at " + ", ".join(f"{f / 1e6:g}" for f in freqs) + " MHz")
    for name in sorted(GABRIEL_1996):
        cells = "  ".join(
            f"{s:6.3f}/{e:6.0f}" for s, e in zip(conductivity(name, freqs), relative_permittivity(name, freqs))
        )
        print(f"  {name:16s} {cells}")
    lung = lung_admittivity_contrast(freqs)
    print(f"  {'lung mix (default)':16s} " + "  ".join(f"{y.real:6.3f}" for y in lung) + "  (sigma only)")
    print("Skin depth at sigma = 0.7 S/m: " + ", ".join(
        f"{f / 1e6:g} MHz {d * 100:.0f} cm" for f, d in zip(freqs, skin_depth_m(freqs, 0.7))
    ))


if __name__ == "__main__":
    _print_table()
