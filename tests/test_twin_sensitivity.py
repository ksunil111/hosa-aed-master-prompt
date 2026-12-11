"""Checks for the VasceraTwin magnetic loss-sensitivity kernel."""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
TWIN_DIR = ROOT / "research" / "ml" / "twin"
ANALYSIS_DIR = ROOT / "research" / "analysis"
sys.path.insert(0, str(TWIN_DIR))
sys.path.insert(0, str(ANALYSIS_DIR))

from coil import loop_vector_potential_phi  # noqa: E402
import signal_estimate  # noqa: E402
from sensitivity import (  # noqa: E402
    added_series_resistance_ohm,
    build_spiral_sensitivity_map,
    build_voxel_sensitivity_map,
    integrate_axisymmetric_loss_power_w,
    integrate_voxel_loss_power_w,
    load_voxel_sensitivity_map,
    load_sensitivity_map,
    loss_sensitivity_density,
    save_voxel_sensitivity_map,
    save_sensitivity_map,
    spiral_loss_sensitivity_density,
)


def test_density_is_zero_on_axis_and_scales_as_frequency_squared_and_current_squared():
    rho = np.array([0.0, 0.02])
    z = 0.05
    base = spiral_loss_sensitivity_density(rho, z, 2e6, current_peak_a=1.0)
    twice_frequency = spiral_loss_sensitivity_density(rho, z, 4e6, current_peak_a=1.0)
    twice_current = spiral_loss_sensitivity_density(rho, z, 2e6, current_peak_a=2.0)

    assert base[0] == 0.0
    assert base[1] > 0.0
    np.testing.assert_allclose(twice_frequency, 4.0 * base, rtol=1e-12)
    np.testing.assert_allclose(twice_current, 4.0 * base, rtol=1e-12)


def test_axisymmetric_integral_uses_cylindrical_cell_volumes():
    rho = np.array([0.5, 1.5])
    rho_grid = rho[:, None]
    density = np.full((2, 2), 2.0)
    conductivity = np.full((2, 2), 3.0)
    power = integrate_axisymmetric_loss_power_w(
        density, conductivity, rho_grid, drho_m=1.0, dz_m=0.25
    )
    expected_volume = 2.0 * np.pi * np.sum(rho) * 1.0 * 0.25 * 2
    assert power == pytest.approx(6.0 * expected_volume)


def test_loss_kernel_matches_legacy_sphere_estimate_with_local_field_limit():
    """The legacy script assumes the coil field is uniform across its sphere."""
    frequency_hz = 4e6
    coil_radius_m = 0.025
    sphere_radius_m = 0.015
    sigma_s_per_m = signal_estimate.saline_sigma(0.45)
    spacing_m = 1.25e-4
    rho = (np.arange(int(sphere_radius_m / spacing_m)) + 0.5) * spacing_m
    z_offsets = (np.arange(int(2 * sphere_radius_m / spacing_m)) + 0.5) * spacing_m
    relative_errors = []

    for depth_m in (0.03, 0.05, 0.07):
        z = depth_m - sphere_radius_m + z_offsets
        rho_grid, z_grid = np.meshgrid(rho, z, indexing="ij")
        in_sphere = rho_grid**2 + (z_grid - depth_m)**2 <= sphere_radius_m**2
        a_phi = loop_vector_potential_phi(rho_grid, z_grid, coil_radius_m)
        density = loss_sensitivity_density(frequency_hz, a_phi)
        conductivity = np.where(in_sphere, sigma_s_per_m, 0.0)
        power = integrate_axisymmetric_loss_power_w(
            density, conductivity, rho_grid, spacing_m, spacing_m
        )
        twin_resistance_ohm = added_series_resistance_ohm(power, current_peak_a=1.0)
        reference_resistance_ohm = signal_estimate.drs_sphere(
            sigma_s_per_m, frequency_hz, coil_radius_m, depth_m, sphere_radius_m
        )
        relative_errors.append(
            abs(twin_resistance_ohm - reference_resistance_ohm) / reference_resistance_ohm
        )

    # The exact integral differs by about 12% at 3 cm because the 15 mm sphere
    # spans a steep field gradient; the center-field approximation is within 10%
    # at 5 and 7 cm. The model-form difference is not hidden by a fitted scale.
    assert 0.10 < relative_errors[0] < 0.14
    assert max(relative_errors[1:]) < 0.10


def test_sensitivity_map_cache_round_trip(tmp_path):
    sensitivity_map = build_spiral_sensitivity_map(
        rho_centers_m=np.array([0.005, 0.015]),
        z_centers_m=np.array([0.03, 0.05, 0.07]),
        frequency_hz=4e6,
    )
    cache_path = save_sensitivity_map(tmp_path / "sensitivity-MODELED.npz", sensitivity_map)
    loaded = load_sensitivity_map(cache_path)

    np.testing.assert_array_equal(loaded.rho_centers_m, sensitivity_map.rho_centers_m)
    np.testing.assert_array_equal(loaded.z_centers_m, sensitivity_map.z_centers_m)
    np.testing.assert_array_equal(
        loaded.density_w_per_m3_per_s_per_m,
        sensitivity_map.density_w_per_m3_per_s_per_m,
    )
    assert loaded.frequency_hz == sensitivity_map.frequency_hz
    assert loaded.total_turns == sensitivity_map.total_turns


def test_voxel_map_samples_each_voxel_from_the_located_coil():
    x = np.array([0.01, 0.03])
    y = np.array([-0.01, 0.0])
    z = np.array([0.03, 0.05])
    coil_x, coil_y = 0.01, 0.0
    voxel_map = build_voxel_sensitivity_map(
        x, y, z, 4e6, coil_center_x_m=coil_x, coil_center_y_m=coil_y
    )

    assert voxel_map.density_w_per_m3_per_s_per_m.shape == (2, 2, 2)
    assert voxel_map.density_w_per_m3_per_s_per_m[0, 1, 0] == 0.0
    for i, x_center in enumerate(x):
        for j, y_center in enumerate(y):
            rho = np.hypot(x_center - coil_x, y_center - coil_y)
            expected = spiral_loss_sensitivity_density(rho, z, 4e6)
            np.testing.assert_allclose(
                voxel_map.density_w_per_m3_per_s_per_m[i, j, :], expected, rtol=1e-12
            )


def test_voxel_power_integral_multiplies_density_conductivity_and_volume():
    density = np.array([[[2.0, 3.0]]])
    conductivity = np.array([[[0.5, 1.0]]])
    assert integrate_voxel_loss_power_w(density, conductivity, 0.008) == pytest.approx(0.032)


def test_voxel_sensitivity_cache_round_trip(tmp_path):
    voxel_map = build_voxel_sensitivity_map(
        np.array([-0.01, 0.01]), np.array([0.0]), np.array([0.03, 0.05]),
        4e6, coil_center_x_m=0.01, current_peak_a=0.5,
    )
    cache = save_voxel_sensitivity_map(tmp_path / "F02-sensitivity-MODELED.npz", voxel_map)
    loaded = load_voxel_sensitivity_map(cache)
    np.testing.assert_array_equal(loaded.x_centers_m, voxel_map.x_centers_m)
    np.testing.assert_array_equal(loaded.y_centers_m, voxel_map.y_centers_m)
    np.testing.assert_array_equal(loaded.z_centers_m, voxel_map.z_centers_m)
    np.testing.assert_array_equal(
        loaded.density_w_per_m3_per_s_per_m, voxel_map.density_w_per_m3_per_s_per_m
    )
    assert loaded.coil_center_x_m == voxel_map.coil_center_x_m
    assert loaded.current_peak_a == voxel_map.current_peak_a


@pytest.mark.parametrize("volume", [0.0, -1.0, np.nan])
def test_voxel_power_integral_rejects_invalid_volume(volume):
    with pytest.raises(ValueError):
        integrate_voxel_loss_power_w(1.0, 1.0, volume)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"frequency_hz": 0.0, "a_phi_t_m": 1.0},
        {"frequency_hz": 1e6, "a_phi_t_m": np.nan},
    ],
)
def test_invalid_sensitivity_inputs_fail(kwargs):
    with pytest.raises(ValueError):
        loss_sensitivity_density(**kwargs)
