"""Checks for the analytic Vascera twin coil model.

These tests verify the exact field of a loop, the spiral's radial sampling, and
the sign of a conductive load. They do not claim that the full sensor response
has been measured or clinically validated.
"""
import sys
from pathlib import Path

import numpy as np
import pytest

TWIN_DIR = Path(__file__).resolve().parent.parent / "research" / "ml" / "twin"
sys.path.insert(0, str(TWIN_DIR))
from coil import (  # noqa: E402
    MU0_H_PER_M,
    loop_field,
    loop_vector_potential_phi,
    parallel_resistance_change_from_added_conductance,
    spiral_field,
    spiral_radii,
    spiral_vector_potential_phi,
)


def test_single_loop_on_axis_matches_closed_form():
    radius_m = 0.031
    current_a = 0.8
    z_values = np.array([0.0, 0.03, 0.05, 0.07])

    b_rho, b_z = loop_field(0.0, z_values, radius_m, current_a)
    expected_b_z = (
        MU0_H_PER_M * current_a * radius_m**2
        / (2.0 * (radius_m**2 + z_values**2) ** 1.5)
    )

    assert np.all(b_rho == 0.0)
    np.testing.assert_allclose(b_z, expected_b_z, rtol=0.005, atol=0.0)


def test_off_axis_field_matches_direct_biot_savart_sum():
    radius_m = 0.034
    current_a = 0.7
    rho_m, z_m = 0.023, 0.041
    theta = np.linspace(0.0, 2.0 * np.pi, 20_000, endpoint=False)
    d_theta = 2.0 * np.pi / theta.size
    source = np.column_stack((radius_m * np.cos(theta), radius_m * np.sin(theta),
                              np.zeros_like(theta)))
    dl = radius_m * d_theta * np.column_stack((-np.sin(theta), np.cos(theta),
                                                np.zeros_like(theta)))
    target = np.array([rho_m, 0.0, z_m])
    displacement = target - source
    cross_products = np.cross(dl, displacement)
    distances_cubed = np.linalg.norm(displacement, axis=1) ** 3
    expected = MU0_H_PER_M * current_a / (4.0 * np.pi) * np.sum(
        cross_products / distances_cubed[:, None], axis=0
    )

    b_rho, b_z = loop_field(rho_m, z_m, radius_m, current_a)
    np.testing.assert_allclose([b_rho, b_z], expected[[0, 2]], rtol=1e-7, atol=1e-14)


def test_spiral_sampling_is_linear_and_converges_from_15_to_30_loops():
    radii = spiral_radii()
    assert radii[0] == pytest.approx(0.027)
    assert radii[-1] == pytest.approx(0.0465)
    assert np.all(np.diff(radii) > 0.0)

    rho_grid, z_grid = np.meshgrid(
        (0.0, 0.015, 0.03), (0.03, 0.05, 0.07), indexing="ij"
    )
    coarse_rho, coarse_z = spiral_field(rho_grid, z_grid, samples=15)
    fine_rho, fine_z = spiral_field(rho_grid, z_grid, samples=30)
    coarse_magnitude = np.hypot(coarse_rho, coarse_z)
    fine_magnitude = np.hypot(fine_rho, fine_z)
    relative_change = np.abs(fine_magnitude - coarse_magnitude) / coarse_magnitude
    assert np.max(relative_change) < 0.02

    nonzero_rho_grid, nonzero_z_grid = np.meshgrid(
        (0.005, 0.015, 0.03), (0.03, 0.05, 0.07), indexing="ij"
    )
    coarse_potential = spiral_vector_potential_phi(
        nonzero_rho_grid, nonzero_z_grid, samples=15
    )
    fine_potential = spiral_vector_potential_phi(
        nonzero_rho_grid, nonzero_z_grid, samples=30
    )
    potential_change = np.abs(fine_potential - coarse_potential) / np.abs(coarse_potential)
    assert np.max(potential_change) < 0.02


def test_vector_potential_is_zero_on_axis_and_finite_off_axis():
    assert loop_vector_potential_phi(0.0, 0.04, 0.04) == 0.0
    assert loop_vector_potential_phi(1e-8, 0.04, 0.04) > 0.0
    assert np.isfinite(spiral_vector_potential_phi(0.025, 0.04))


def test_vector_potential_curl_matches_loop_field_off_axis():
    radius_m = 0.034
    current_a = 0.7
    rho_m, z_m = 0.023, 0.041
    step_m = 1e-6
    potential_rho_plus = loop_vector_potential_phi(rho_m + step_m, z_m, radius_m, current_a)
    potential_rho_minus = loop_vector_potential_phi(rho_m - step_m, z_m, radius_m, current_a)
    potential_z_plus = loop_vector_potential_phi(rho_m, z_m + step_m, radius_m, current_a)
    potential_z_minus = loop_vector_potential_phi(rho_m, z_m - step_m, radius_m, current_a)
    expected_b_z = (
        (rho_m + step_m) * potential_rho_plus
        - (rho_m - step_m) * potential_rho_minus
    ) / (2.0 * step_m * rho_m)
    expected_b_rho = -(potential_z_plus - potential_z_minus) / (2.0 * step_m)

    b_rho, b_z = loop_field(rho_m, z_m, radius_m, current_a)
    np.testing.assert_allclose([b_rho, b_z], [expected_b_rho, expected_b_z],
                               rtol=1e-6, atol=1e-14)


def test_ideal_loop_rejects_singular_wire_location():
    with pytest.raises(ValueError, match="singular"):
        loop_field(0.04, 0.0, 0.04)
    with pytest.raises(ValueError, match="singular"):
        loop_vector_potential_phi(0.04, 0.0, 0.04)


def test_added_conductance_lowers_parallel_rp():
    change = parallel_resistance_change_from_added_conductance(10_000.0, 2e-5)
    assert change < 0.0
    assert 10_000.0 + change < 10_000.0
    assert parallel_resistance_change_from_added_conductance(10_000.0, 0.0) == 0.0
