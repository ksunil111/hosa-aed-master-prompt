"""Checks for VasceraTwin tissue properties (M-11). All values are MODELED.

The reference rows below were computed by the IFAC-CNR online calculator for
the Gabriel 1996 tissue model (https://webnir.eu/04-Dosimetry/01-webapp.php,
CC BY 4.0, queried 2026-12-09). Matching them shows that our code and the
parameter table were typed in correctly; it is not a measurement of any patient.
"""
import math
import sys
from pathlib import Path

import numpy as np
import pytest

TWIN_DIR = Path(__file__).resolve().parent.parent / "research" / "ml" / "twin"
sys.path.insert(0, str(TWIN_DIR))
from tissue import (  # noqa: E402
    EPS0_F_PER_M,
    GABRIEL_1996,
    admittivity_contrast,
    complex_permittivity,
    conductivity,
    lung_admittivity_contrast,
    relative_permittivity,
    skin_depth_m,
)

# (tissue, frequency Hz, conductivity S/m, relative permittivity) from IFAC-CNR.
IFAC_REFERENCE = [
    ("blood", 1e6, 0.822111, 3026.3), ("blood", 4e6, 1.0169, 773.449), ("blood", 1e7, 1.09674, 280.033),
    ("bone_cancellous", 1e6, 0.0903986, 248.971), ("bone_cancellous", 1e7, 0.122816, 70.7792),
    ("bone_cortical", 1e6, 0.024353, 144.51), ("bone_cortical", 1e7, 0.042822, 36.7718),
    ("fat", 1e6, 0.0250787, 27.222), ("fat", 4e6, 0.0264272, 19.429), ("fat", 1e7, 0.0291522, 13.7675),
    ("heart", 1e6, 0.327527, 1967.32), ("heart", 1e7, 0.501368, 293.47),
    ("lung_deflated", 1e6, 0.334377, 1170.49), ("lung_deflated", 4e6, 0.39826, 361.272),
    ("lung_deflated", 1e7, 0.437992, 180.324),
    ("lung_inflated", 1e6, 0.136092, 733.185), ("lung_inflated", 4e6, 0.187986, 284.964),
    ("lung_inflated", 1e7, 0.225238, 123.656),
    ("muscle", 1e6, 0.502681, 1836.42), ("muscle", 4e6, 0.580829, 384.858), ("muscle", 1e7, 0.616829, 170.732),
    ("skin_dry", 1e6, 0.0132369, 990.755), ("skin_dry", 1e7, 0.197317, 361.662),
    ("skin_wet", 1e6, 0.221403, 1832.79), ("skin_wet", 1e7, 0.366005, 221.809),
    ("spinal_cord", 1e6, 0.130262, 926.138), ("spinal_cord", 1e7, 0.222953, 155.095),
]


@pytest.mark.parametrize("tissue, f_hz, sigma_ref, eps_ref", IFAC_REFERENCE)
def test_gabriel_model_matches_ifac_calculator(tissue, f_hz, sigma_ref, eps_ref):
    assert conductivity(tissue, f_hz) == pytest.approx(sigma_ref, rel=1e-3)
    assert relative_permittivity(tissue, f_hz) == pytest.approx(eps_ref, rel=1e-3)


def test_every_table_tissue_has_a_reference_row():
    assert {row[0] for row in IFAC_REFERENCE} == set(GABRIEL_1996)


@pytest.mark.parametrize("tissue", sorted(GABRIEL_1996))
def test_dispersion_is_physical_across_the_ldc1101_band(tissue):
    f = np.geomspace(0.5e6, 10e6, 40)
    sigma = conductivity(tissue, f)
    eps = relative_permittivity(tissue, f)
    assert np.all(sigma > 0.0) and np.all(eps > 1.0)
    # A passive dispersive material gains loss and loses permittivity as f rises.
    assert np.all(np.diff(sigma) >= 0.0)
    assert np.all(np.diff(eps) <= 0.0)


def test_admittivity_contrast_splits_into_loss_and_displacement_parts():
    f = np.array([2e6, 6e6])
    y = admittivity_contrast("muscle", f)
    assert np.allclose(y.real, conductivity("muscle", f))
    expected_imag = 2 * math.pi * f * EPS0_F_PER_M * (relative_permittivity("muscle", f) - 1.0)
    assert np.allclose(y.imag, expected_imag)
    assert np.all(admittivity_contrast("air", f) == 0.0)
    assert np.all(complex_permittivity("air", f) == 1.0)


def test_lung_mixture_limits():
    f = 4e6
    deflated = admittivity_contrast("lung_deflated", f)
    blood = admittivity_contrast("blood", f)
    assert lung_admittivity_contrast(f, 0.0, 0.0) == pytest.approx(deflated)
    assert lung_admittivity_contrast(f, 0.0, 1.0) == pytest.approx(blood)
    assert lung_admittivity_contrast(f, 1.0, 0.0) == 0.0
    # Exponent 1 is the parallel (Wiener) upper bound; larger exponents sit below it.
    air = np.linspace(0.05, 0.95, 19)
    parallel = lung_admittivity_contrast(f, air, 0.0, exponent=1.0)
    assert np.allclose(parallel, (1.0 - air) * deflated)
    for exponent in (1.25, 1.5, 2.0):
        assert np.all(lung_admittivity_contrast(f, air, 0.0, exponent).real < parallel.real)


@pytest.mark.parametrize("exponent", [1.0, 1.5, 2.0])
def test_lung_mixture_moves_the_right_way(exponent):
    f = np.array([1e6, 4e6, 10e6])
    base = lung_admittivity_contrast(f, 0.75, 0.0, exponent).real
    breath_in = lung_admittivity_contrast(f, 0.80, 0.0, exponent).real
    beat_displaces_air = lung_admittivity_contrast(f, 0.745, 0.005, exponent).real
    beat_replaces_tissue = lung_admittivity_contrast(f, 0.75, 0.005, exponent).real
    assert np.all(breath_in < base)  # more air conducts less (Nopp 1993, 1997)
    assert np.all(beat_displaces_air > base)  # the heartbeat pulse raises conductivity
    assert np.all(beat_replaces_tissue > base)


def test_gabriel_inflated_lung_is_a_partly_aerated_mixture():
    # Solve (1 - air) ** 1.5 = sigma_inflated / sigma_deflated at each frequency.
    f = np.array([1e6, 4e6, 10e6])
    ratio = conductivity("lung_inflated", f) / conductivity("lung_deflated", f)
    air = 1.0 - ratio ** (1.0 / 1.5)
    assert np.all((air > 0.3) & (air < 0.5))


def test_weak_coupling_skin_depth_statement():
    # MISSION.md 8.2: about 19 cm at 10 MHz for 0.7 S/m, so 3-7 cm targets sit well inside one skin depth.
    assert skin_depth_m(10e6, 0.7) == pytest.approx(0.19, abs=0.005)
    assert np.all(0.07 / skin_depth_m(np.array([2e6, 4e6, 6e6, 8e6, 10e6]), 0.7) < 0.4)


def test_invalid_inputs_are_rejected():
    with pytest.raises(ValueError):
        conductivity("liver_typo", 1e6)
    with pytest.raises(ValueError):
        conductivity("blood", 0.0)
    with pytest.raises(ValueError):
        lung_admittivity_contrast(1e6, 0.75, 0.0, exponent=0.9)
    with pytest.raises(ValueError):
        lung_admittivity_contrast(1e6, 0.9, 0.2)
