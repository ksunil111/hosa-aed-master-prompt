"""Tests for the F02 tissue-weighted sensitivity data and MISSION 8.8 item 3 (MODELED)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research" / "ml" / "twin"))
sys.path.insert(0, str(ROOT / "research" / "analysis"))

import signal_estimate  # noqa: E402
from coil import loop_vector_potential_phi  # noqa: E402
from f02_data import build_f02_data, load_f02_npz, save_f02_data, summary  # noqa: E402
from phantom import LUNG_REGIONS, BackGeometry, build_phantom  # noqa: E402
from sensitivity import (  # noqa: E402
    added_series_resistance_ohm,
    integrate_axisymmetric_loss_power_w,
    loss_sensitivity_density,
)


def _twin_vs_legacy(sphere_radius_m: float, depth_m: float, spacing_m: float) -> float:
    """Relative difference between the exact |A|^2 integral and signal_estimate.drs_sphere."""
    f_hz, coil_radius_m = 4e6, 0.025
    sigma = signal_estimate.saline_sigma(0.45)
    rho = (np.arange(int(round(sphere_radius_m / spacing_m))) + 0.5) * spacing_m
    z = depth_m - sphere_radius_m + (np.arange(int(round(2 * sphere_radius_m / spacing_m))) + 0.5) * spacing_m
    rr, zz = np.meshgrid(rho, z, indexing="ij")
    inside = rr**2 + (zz - depth_m) ** 2 <= sphere_radius_m**2
    density = loss_sensitivity_density(f_hz, loop_vector_potential_phi(rr, zz, coil_radius_m))
    power = integrate_axisymmetric_loss_power_w(density, np.where(inside, sigma, 0.0), rr, spacing_m, spacing_m)
    twin = added_series_resistance_ohm(power)
    legacy = signal_estimate.drs_sphere(sigma, f_hz, coil_radius_m, depth_m, sphere_radius_m)
    return abs(twin - legacy) / legacy


@pytest.mark.parametrize("depth_m", [0.03, 0.05, 0.07])
def test_item3_agrees_with_signal_estimate_where_its_uniform_field_assumption_holds(depth_m):
    # MISSION 8.8 item 3. signal_estimate.drs_sphere uses the field at the sphere centre for the
    # whole sphere (sigma w^2 B^2 2 pi a^5 / 15). For a sphere small next to the field's length
    # scale that is exact, so the twin's |A|^2 integral must agree closely; the 12% gap seen with
    # the script's own 15 mm sphere at 3 cm is the legacy approximation, not the twin kernel.
    assert _twin_vs_legacy(0.003, depth_m, 5e-5) < 0.01


def test_item3_gap_shrinks_as_the_sphere_shrinks():
    gaps = [_twin_vs_legacy(a, 0.03, a / 60) for a in (0.015, 0.008, 0.004)]
    assert gaps[0] > gaps[1] > gaps[2]
    assert gaps[0] < 0.14  # documented in ASSUMPTIONS.md: about 12% at 3 cm with the 15 mm sphere


@pytest.fixture(scope="module")
def coarse():
    return build_f02_data(build_phantom(BackGeometry(voxel_m=0.004)))


def test_shares_sum_to_one_and_muscle_dominates(coarse):
    share = coarse.compartment_share
    assert sum(share.values()) == pytest.approx(1.0, abs=1e-9)
    assert all(v >= 0.0 for v in share.values())
    assert "air" not in share
    assert max(share, key=share.get) == "muscle"
    lung = sum(v for k, v in share.items() if k in LUNG_REGIONS)
    assert 0.0 < lung < 0.05  # the lung is a small part of what the coil feels (ASSUMPTIONS.md)
    # the coil sits under the left lung, so the left lung outweighs the right
    left = share["lung_left_upper"] + share["lung_left_lower"]
    assert left > share["lung_right_upper"] + share["lung_right_lower"]


def test_slice_is_zero_in_air_and_lung_outline_is_present(coarse):
    gap = coarse.z_m < coarse.skin_surface_z_m
    assert np.all(coarse.loss_xz[:, gap] == 0.0)
    assert np.all(coarse.loss_xz >= 0.0)
    assert coarse.lung_fraction_xz.max() > 0.5
    assert np.all(coarse.lung_fraction_xz[:, coarse.z_m < coarse.lung_back_z_m] < 1e-6)


def test_sensitivity_falls_with_depth_on_the_winding_ring(coarse):
    # MISSION 8.8 item 4 on the F02 slice: above the mean winding radius, deeper is weaker.
    i = int(np.argmin(np.abs(coarse.x_m - (coarse.coil_x_m + 0.037))))
    col = coarse.sensitivity_xz[i]
    assert np.all(np.diff(col[coarse.z_m > coarse.skin_surface_z_m]) < 0.0)


def test_depth_shares_are_ordered_and_reach_below_the_lung_surface(coarse):
    d50, d90 = (coarse.depth_below_skin_for_share(s) for s in (0.5, 0.9))
    assert 0.0 < d50 < d90
    assert d50 < coarse.lung_back_z_m - coarse.skin_surface_z_m < 0.15
    cum = coarse.cumulative_depth_share
    assert np.all(np.diff(cum) >= -1e-12) and cum[-1] == pytest.approx(1.0)
    with pytest.raises(ValueError):
        coarse.depth_below_skin_for_share(1.0)


def test_save_round_trip_and_summary_is_labeled(coarse, tmp_path):
    npz, js = tmp_path / "MODELED-F02.npz", tmp_path / "MODELED-F02.json"
    save_f02_data(coarse, npz, js)
    loaded = load_f02_npz(npz)
    assert np.allclose(loaded["loss_xz"], coarse.loss_xz, rtol=1e-6, atol=0)
    assert np.array_equal(loaded["x_m"], coarse.x_m)
    meta = json.loads(js.read_text(encoding="utf-8"))
    assert meta["label"] == "MODELED"
    assert meta == json.loads(json.dumps(summary(coarse)))


def test_deterministic(coarse):
    again = build_f02_data(build_phantom(BackGeometry(voxel_m=0.004)))
    assert np.array_equal(again.loss_xz, coarse.loss_xz)
    assert again.compartment_share == coarse.compartment_share
