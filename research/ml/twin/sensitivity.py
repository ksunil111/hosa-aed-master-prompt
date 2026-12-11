"""Per-coil magnetic loss-sensitivity maps for the VasceraTwin.

Plain-language summary: the coil's changing magnetic field creates an electric
field in nearby tissue. This module maps how much power each voxel could absorb
per unit conductivity. Multiplying by tissue conductivity and voxel volume gives
the modeled loss. The map is axisymmetric because the modeled spiral coil is
circular; a later tissue grid can sample it at each voxel's radial distance.

For peak coil current and vector potential A_phi in tesla-metres, the
time-averaged loss density is 0.5 * sigma * (2*pi*f)^2 * |A_phi|^2. This is
MODELED physics, not a calibrated LDC1101 code or a measured tissue response.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import ArrayLike, NDArray

from coil import (
    DEFAULT_INNER_RADIUS_M,
    DEFAULT_OUTER_RADIUS_M,
    DEFAULT_TURNS,
    spiral_vector_potential_phi,
)


@dataclass(frozen=True)
class SensitivityMap:
    """Axisymmetric density map, indexed as ``[rho, z]``.

    ``density_w_per_m3_per_s_per_m`` multiplies conductivity (S/m) to obtain
    average loss density (W/m^3). Coordinates use metres; z=0 is the coil face
    and positive z points into the back, matching MISSION.md.
    """

    rho_centers_m: NDArray[np.float64]
    z_centers_m: NDArray[np.float64]
    density_w_per_m3_per_s_per_m: NDArray[np.float64]
    frequency_hz: float
    current_peak_a: float
    samples: int
    total_turns: float
    inner_radius_m: float
    outer_radius_m: float


@dataclass(frozen=True)
class VoxelSensitivityMap:
    """Cartesian sensitivity map indexed as ``[x, y, z]`` for a located coil."""

    x_centers_m: NDArray[np.float64]
    y_centers_m: NDArray[np.float64]
    z_centers_m: NDArray[np.float64]
    density_w_per_m3_per_s_per_m: NDArray[np.float64]
    frequency_hz: float
    current_peak_a: float
    coil_center_x_m: float
    coil_center_y_m: float
    samples: int
    total_turns: float
    inner_radius_m: float
    outer_radius_m: float


def loss_sensitivity_density(
    frequency_hz: float,
    a_phi_t_m: ArrayLike,
) -> NDArray[np.float64]:
    """Return ``0.5 * omega**2 * |A_phi|**2`` per unit conductivity."""
    if (isinstance(frequency_hz, bool) or not np.isfinite(frequency_hz)
            or frequency_hz <= 0.0):
        raise ValueError("frequency_hz must be finite and positive")
    potential = np.asarray(a_phi_t_m, dtype=float)
    if not np.all(np.isfinite(potential)):
        raise ValueError("vector potential must contain only finite values")
    omega = 2.0 * np.pi * float(frequency_hz)
    return np.asarray(0.5 * omega**2 * np.square(potential), dtype=float)


def spiral_loss_sensitivity_density(
    rho_m: ArrayLike,
    z_m: ArrayLike,
    frequency_hz: float,
    *,
    samples: int = DEFAULT_TURNS,
    total_turns: float = DEFAULT_TURNS,
    current_peak_a: float = 1.0,
    inner_radius_m: float = DEFAULT_INNER_RADIUS_M,
    outer_radius_m: float = DEFAULT_OUTER_RADIUS_M,
) -> NDArray[np.float64]:
    """Calculate the Vascera spiral's axisymmetric loss-sensitivity density."""
    if not np.isfinite(current_peak_a):
        raise ValueError("current_peak_a must be finite")
    a_phi = spiral_vector_potential_phi(
        rho_m,
        z_m,
        samples=samples,
        total_turns=total_turns,
        current_a=current_peak_a,
        inner_radius_m=inner_radius_m,
        outer_radius_m=outer_radius_m,
    )
    return loss_sensitivity_density(frequency_hz, a_phi)


def build_spiral_sensitivity_map(
    rho_centers_m: ArrayLike,
    z_centers_m: ArrayLike,
    frequency_hz: float,
    *,
    samples: int = DEFAULT_TURNS,
    total_turns: float = DEFAULT_TURNS,
    current_peak_a: float = 1.0,
    inner_radius_m: float = DEFAULT_INNER_RADIUS_M,
    outer_radius_m: float = DEFAULT_OUTER_RADIUS_M,
) -> SensitivityMap:
    """Build a ``[rho, z]`` sensitivity map from voxel-centre coordinates."""
    rho = np.asarray(rho_centers_m, dtype=float)
    z = np.asarray(z_centers_m, dtype=float)
    if rho.ndim != 1 or z.ndim != 1 or rho.size == 0 or z.size == 0:
        raise ValueError("rho_centers_m and z_centers_m must be non-empty 1-D arrays")
    if not np.all(np.isfinite(rho)) or not np.all(np.isfinite(z)):
        raise ValueError("sensitivity-map coordinates must be finite")
    if np.any(rho < 0.0):
        raise ValueError("radial coordinates must be non-negative")
    rho_grid, z_grid = np.meshgrid(rho, z, indexing="ij")
    density = spiral_loss_sensitivity_density(
        rho_grid,
        z_grid,
        frequency_hz,
        samples=samples,
        total_turns=total_turns,
        current_peak_a=current_peak_a,
        inner_radius_m=inner_radius_m,
        outer_radius_m=outer_radius_m,
    )
    return SensitivityMap(
        rho_centers_m=rho,
        z_centers_m=z,
        density_w_per_m3_per_s_per_m=density,
        frequency_hz=float(frequency_hz),
        current_peak_a=float(current_peak_a),
        samples=samples,
        total_turns=float(total_turns),
        inner_radius_m=float(inner_radius_m),
        outer_radius_m=float(outer_radius_m),
    )


def integrate_axisymmetric_loss_power_w(
    sensitivity_density_w_per_m3_per_s_per_m: ArrayLike,
    conductivity_s_per_m: ArrayLike,
    rho_grid_m: ArrayLike,
    drho_m: float,
    dz_m: float,
) -> float:
    """Integrate cylindrical cell-centred grids to average watts.

    Each voxel has volume ``2*pi*rho*drho*dz`` after integrating over angle.
    Conductivity may be scalar or broadcastable to the sensitivity map.
    """
    if (not np.isfinite(drho_m) or drho_m <= 0.0
            or not np.isfinite(dz_m) or dz_m <= 0.0):
        raise ValueError("drho_m and dz_m must be finite and positive")
    sensitivity, conductivity, rho = np.broadcast_arrays(
        np.asarray(sensitivity_density_w_per_m3_per_s_per_m, dtype=float),
        np.asarray(conductivity_s_per_m, dtype=float),
        np.asarray(rho_grid_m, dtype=float),
    )
    if not (np.all(np.isfinite(sensitivity)) and np.all(np.isfinite(conductivity))
            and np.all(np.isfinite(rho))):
        raise ValueError("sensitivity, conductivity, and radius grids must be finite")
    if np.any(sensitivity < 0.0) or np.any(conductivity < 0.0) or np.any(rho < 0.0):
        raise ValueError("sensitivity, conductivity, and radial coordinates must be non-negative")
    voxel_volume_m3 = 2.0 * np.pi * rho * float(drho_m) * float(dz_m)
    power_w = float(np.sum(sensitivity * conductivity * voxel_volume_m3))
    if not np.isfinite(power_w):
        raise ValueError("integrated loss power is not finite")
    return power_w


def integrate_voxel_loss_power_w(
    sensitivity_density_w_per_m3_per_s_per_m: ArrayLike,
    conductivity_s_per_m: ArrayLike,
    voxel_volume_m3: float,
) -> float:
    """Sum conductivity-weighted loss over Cartesian voxels to average watts.

    Plain-language explanation: each voxel contributes its local sensitivity
    times its conductivity and volume. Adding those contributions estimates
    the loss in a modeled tissue volume; it is not an LDC1101 code prediction.
    """
    if (isinstance(voxel_volume_m3, bool) or not np.isfinite(voxel_volume_m3)
            or voxel_volume_m3 <= 0.0):
        raise ValueError("voxel_volume_m3 must be finite and positive")
    sensitivity, conductivity = np.broadcast_arrays(
        np.asarray(sensitivity_density_w_per_m3_per_s_per_m, dtype=float),
        np.asarray(conductivity_s_per_m, dtype=float),
    )
    if not np.all(np.isfinite(sensitivity)) or not np.all(np.isfinite(conductivity)):
        raise ValueError("sensitivity and conductivity grids must be finite")
    if np.any(sensitivity < 0.0) or np.any(conductivity < 0.0):
        raise ValueError("sensitivity and conductivity grids must be non-negative")
    power_w = float(np.sum(sensitivity * conductivity, dtype=np.float64) * voxel_volume_m3)
    if not np.isfinite(power_w):
        raise ValueError("integrated loss power is not finite")
    return power_w


def build_voxel_sensitivity_map(
    x_centers_m: ArrayLike,
    y_centers_m: ArrayLike,
    z_centers_m: ArrayLike,
    frequency_hz: float,
    *,
    coil_center_x_m: float = 0.0,
    coil_center_y_m: float = 0.0,
    samples: int = DEFAULT_TURNS,
    total_turns: float = DEFAULT_TURNS,
    current_peak_a: float = 1.0,
    inner_radius_m: float = DEFAULT_INNER_RADIUS_M,
    outer_radius_m: float = DEFAULT_OUTER_RADIUS_M,
) -> VoxelSensitivityMap:
    """Sample the axisymmetric spiral response on a Cartesian voxel grid.

    The spiral remains circular, but each voxel's radial distance is measured
    from the coil's own x/y centre. This lets a tissue phantom use the same
    kernel for a left, right, or reference coil without moving its anatomy.
    """
    axes = []
    for name, values in (("x_centers_m", x_centers_m), ("y_centers_m", y_centers_m),
                         ("z_centers_m", z_centers_m)):
        axis = np.asarray(values, dtype=float)
        if axis.ndim != 1 or axis.size == 0 or not np.all(np.isfinite(axis)):
            raise ValueError(f"{name} must be a non-empty finite 1-D array")
        axes.append(axis)
    x, y, z = axes
    if not (np.isfinite(coil_center_x_m) and np.isfinite(coil_center_y_m)):
        raise ValueError("coil centre coordinates must be finite")
    rho_xy = np.hypot(x[:, None] - float(coil_center_x_m), y[None, :] - float(coil_center_y_m))
    density = spiral_loss_sensitivity_density(
        rho_xy[:, :, None], z[None, None, :], frequency_hz,
        samples=samples,
        total_turns=total_turns,
        current_peak_a=current_peak_a,
        inner_radius_m=inner_radius_m,
        outer_radius_m=outer_radius_m,
    )
    return VoxelSensitivityMap(
        x_centers_m=x,
        y_centers_m=y,
        z_centers_m=z,
        density_w_per_m3_per_s_per_m=density,
        frequency_hz=float(frequency_hz),
        current_peak_a=float(current_peak_a),
        coil_center_x_m=float(coil_center_x_m),
        coil_center_y_m=float(coil_center_y_m),
        samples=samples,
        total_turns=float(total_turns),
        inner_radius_m=float(inner_radius_m),
        outer_radius_m=float(outer_radius_m),
    )


def added_series_resistance_ohm(power_w: float, current_peak_a: float = 1.0) -> float:
    """Convert average loss power to series resistance, ``2*P/I_peak**2``."""
    if not np.isfinite(power_w) or power_w < 0.0:
        raise ValueError("power_w must be finite and non-negative")
    if not np.isfinite(current_peak_a) or current_peak_a <= 0.0:
        raise ValueError("current_peak_a must be finite and positive")
    return 2.0 * float(power_w) / float(current_peak_a) ** 2


def save_sensitivity_map(path: str | Path, sensitivity_map: SensitivityMap) -> Path:
    """Save a deterministic axisymmetric map as a compressed ``.npz`` cache."""
    output = Path(path)
    if output.suffix.lower() != ".npz":
        raise ValueError("sensitivity-map cache path must end in .npz")
    output.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        output,
        rho_centers_m=sensitivity_map.rho_centers_m,
        z_centers_m=sensitivity_map.z_centers_m,
        density_w_per_m3_per_s_per_m=sensitivity_map.density_w_per_m3_per_s_per_m,
        frequency_hz=np.array(sensitivity_map.frequency_hz),
        current_peak_a=np.array(sensitivity_map.current_peak_a),
        samples=np.array(sensitivity_map.samples),
        total_turns=np.array(sensitivity_map.total_turns),
        inner_radius_m=np.array(sensitivity_map.inner_radius_m),
        outer_radius_m=np.array(sensitivity_map.outer_radius_m),
    )
    return output


def load_sensitivity_map(path: str | Path) -> SensitivityMap:
    """Load a cache created by :func:`save_sensitivity_map` without pickle data."""
    with np.load(Path(path), allow_pickle=False) as cache:
        rho = np.asarray(cache["rho_centers_m"], dtype=float)
        z = np.asarray(cache["z_centers_m"], dtype=float)
        density = np.asarray(cache["density_w_per_m3_per_s_per_m"], dtype=float)
        if density.shape != (rho.size, z.size):
            raise ValueError("cached sensitivity density shape does not match its coordinates")
        return SensitivityMap(
            rho_centers_m=rho,
            z_centers_m=z,
            density_w_per_m3_per_s_per_m=density,
            frequency_hz=float(cache["frequency_hz"]),
            current_peak_a=float(cache["current_peak_a"]),
            samples=int(cache["samples"]),
            total_turns=float(cache["total_turns"]),
            inner_radius_m=float(cache["inner_radius_m"]),
            outer_radius_m=float(cache["outer_radius_m"]),
        )


def save_voxel_sensitivity_map(path: str | Path, sensitivity_map: VoxelSensitivityMap) -> Path:
    """Save a deterministic Cartesian map as a compressed, pickle-free ``.npz`` cache."""
    output = Path(path)
    if output.suffix.lower() != ".npz":
        raise ValueError("sensitivity-map cache path must end in .npz")
    output.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        output,
        x_centers_m=sensitivity_map.x_centers_m,
        y_centers_m=sensitivity_map.y_centers_m,
        z_centers_m=sensitivity_map.z_centers_m,
        density_w_per_m3_per_s_per_m=sensitivity_map.density_w_per_m3_per_s_per_m,
        frequency_hz=np.array(sensitivity_map.frequency_hz),
        current_peak_a=np.array(sensitivity_map.current_peak_a),
        coil_center_x_m=np.array(sensitivity_map.coil_center_x_m),
        coil_center_y_m=np.array(sensitivity_map.coil_center_y_m),
        samples=np.array(sensitivity_map.samples),
        total_turns=np.array(sensitivity_map.total_turns),
        inner_radius_m=np.array(sensitivity_map.inner_radius_m),
        outer_radius_m=np.array(sensitivity_map.outer_radius_m),
    )
    return output


def load_voxel_sensitivity_map(path: str | Path) -> VoxelSensitivityMap:
    """Load a Cartesian map saved by :func:`save_voxel_sensitivity_map`."""
    with np.load(Path(path), allow_pickle=False) as cache:
        x = np.asarray(cache["x_centers_m"], dtype=float)
        y = np.asarray(cache["y_centers_m"], dtype=float)
        z = np.asarray(cache["z_centers_m"], dtype=float)
        density = np.asarray(cache["density_w_per_m3_per_s_per_m"], dtype=float)
        if density.shape != (x.size, y.size, z.size):
            raise ValueError("cached voxel sensitivity shape does not match its coordinates")
        return VoxelSensitivityMap(
            x_centers_m=x,
            y_centers_m=y,
            z_centers_m=z,
            density_w_per_m3_per_s_per_m=density,
            frequency_hz=float(cache["frequency_hz"]),
            current_peak_a=float(cache["current_peak_a"]),
            coil_center_x_m=float(cache["coil_center_x_m"]),
            coil_center_y_m=float(cache["coil_center_y_m"]),
            samples=int(cache["samples"]),
            total_turns=float(cache["total_turns"]),
            inner_radius_m=float(cache["inner_radius_m"]),
            outer_radius_m=float(cache["outer_radius_m"]),
        )
