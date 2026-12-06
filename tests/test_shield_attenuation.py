"""Tests for research/analysis/shield_attenuation.py (MODELED shield physics)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "analysis"))
import shield_attenuation as sa  # noqa: E402


def test_skin_depth_copper_textbook():
    # Copper at 1 MHz: about 65-66 um (standard textbook value).
    assert abs(sa.skin_depth(1e6, 5.8e7) * 1e6 - 66.1) < 0.5


def test_free_field_matches_loop_formula():
    # Hankel integral of a loop's axial field = a / (a^2 + d^2)^1.5.
    a, d = 0.025, 0.03
    got = sa._axial_field(a, d).real
    assert math.isclose(got, a / (a**2 + d**2) ** 1.5, rel_tol=1e-6)


def test_slab_reduces_to_thin_sheet_limit():
    # For t << skin depth, T -> 1 / (1 + j omega mu0 sigma t / (2k)); corrections ~ t/delta.
    f, sigma, t, k = 2e6, 3.5e7, 1e-6, 40.0
    assert t / sa.skin_depth(f, sigma) < 0.02
    thin = 1 / (1 + 1j * 2 * math.pi * f * sa.MU0 * sigma * t / (2 * k))
    exact = complex(sa.slab_transmission(k, f, sigma, t))
    assert abs(exact - thin) / abs(thin) < 0.03


def test_no_conductor_passes_everything():
    assert math.isclose(sa.field_ratio(2e6, 0.025, 0.03, 1e-9, 1e-5), 1.0, rel_tol=1e-6)


def test_foil_blocks_even_when_thinner_than_skin_depth():
    f, sigma, t = 2e6, 3.5e7, 16e-6
    assert t < sa.skin_depth(f, sigma)  # thinner than one skin depth...
    assert sa.field_ratio(f, 0.025, 0.03, sigma, t) < 0.02  # ...still blocks >98% of field


def test_film_threshold_is_monotonic_in_frequency():
    lo = sa.min_film_resistance(1e6, 0.025, 0.03)
    hi = sa.min_film_resistance(4e6, 0.025, 0.03)
    assert hi > lo
