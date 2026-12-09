"""Analytic magnetic field and vector potential for Vascera's coil.

The 93 mm spiral is approximated as evenly spaced circular wire turns. This lets
us calculate where its magnetic field reaches without a heavy 3D solver. It is
an ideal thin-wire, quasi-static model; it does not include coil winding width,
nearby metal, or frequency-dependent shielding.
"""
from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.special import ellipe, ellipk

MU0_H_PER_M = 4.0 * math.pi * 1e-7
DEFAULT_INNER_RADIUS_M = 0.027
DEFAULT_OUTER_RADIUS_M = 0.0465
DEFAULT_TURNS = 15


def _as_broadcast_arrays(*values: ArrayLike) -> tuple[NDArray[np.float64], ...]:
    """Convert numeric inputs to matching float arrays and reject non-finite values."""
    arrays = np.broadcast_arrays(*(np.asarray(value, dtype=float) for value in values))
    if not all(np.all(np.isfinite(array)) for array in arrays):
        raise ValueError("coil coordinates and settings must be finite")
    return tuple(arrays)


def spiral_radii(
    samples: int = DEFAULT_TURNS,
    inner_radius_m: float = DEFAULT_INNER_RADIUS_M,
    outer_radius_m: float = DEFAULT_OUTER_RADIUS_M,
) -> NDArray[np.float64]:
    """Return evenly spaced radii for a spiral's ideal circular-loop model."""
    if isinstance(samples, bool) or not isinstance(samples, int) or samples < 1:
        raise ValueError("samples must be a positive integer")
    if not math.isfinite(inner_radius_m) or not math.isfinite(outer_radius_m):
        raise ValueError("coil radii must be finite")
    if inner_radius_m <= 0.0 or outer_radius_m < inner_radius_m:
        raise ValueError("radii must satisfy 0 < inner_radius <= outer_radius")
    if samples == 1:
        return np.array([(inner_radius_m + outer_radius_m) / 2.0], dtype=float)
    return np.linspace(inner_radius_m, outer_radius_m, samples, dtype=float)


def loop_field(
    rho_m: ArrayLike,
    z_m: ArrayLike,
    radius_m: float,
    current_a: float = 1.0,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Return one circular loop's cylindrical ``(B_rho, B_z)`` field in tesla.

    ``rho_m`` is distance from the loop axis and ``z_m`` is distance from its
    plane. The exact on-axis limit is used to avoid a division by zero. The
    ideal filament field is singular on the wire itself, so that point is
    rejected rather than replaced by an arbitrary finite value.
    """
    if not math.isfinite(radius_m) or radius_m <= 0.0:
        raise ValueError("loop radius must be finite and positive")
    if not math.isfinite(current_a):
        raise ValueError("current must be finite")

    rho, z = _as_broadcast_arrays(rho_m, z_m)
    if np.any(rho < 0.0):
        raise ValueError("rho must be a non-negative distance from the axis")

    alpha_sq = (radius_m - rho) ** 2 + z**2
    beta_sq = (radius_m + rho) ** 2 + z**2
    if np.any(alpha_sq == 0.0):
        raise ValueError("field is singular on an ideal zero-thickness wire")

    parameter = np.clip(4.0 * radius_m * rho / beta_sq, 0.0, 1.0)
    first_kind = ellipk(parameter)
    second_kind = ellipe(parameter)
    root_beta = np.sqrt(beta_sq)

    with np.errstate(divide="ignore", invalid="ignore"):
        b_rho = (
            MU0_H_PER_M
            * current_a
            * z
            / (2.0 * math.pi * rho * root_beta)
            * (
                -first_kind
                + (radius_m**2 + rho**2 + z**2) / alpha_sq * second_kind
            )
        )
    b_z = (
        MU0_H_PER_M
        * current_a
        / (2.0 * math.pi * root_beta)
        * (
            first_kind
            + (radius_m**2 - rho**2 - z**2) / alpha_sq * second_kind
        )
    )

    on_axis = rho == 0.0
    b_rho = np.where(on_axis, 0.0, b_rho)
    b_z = np.where(
        on_axis,
        MU0_H_PER_M * current_a * radius_m**2 / (2.0 * (radius_m**2 + z**2) ** 1.5),
        b_z,
    )
    return np.asarray(b_rho, dtype=float), np.asarray(b_z, dtype=float)


def loop_vector_potential_phi(
    rho_m: ArrayLike,
    z_m: ArrayLike,
    radius_m: float,
    current_a: float = 1.0,
) -> NDArray[np.float64]:
    """Return one loop's azimuthal vector potential in tesla-metres.

    The elliptic-integral expression is evaluated with SciPy's parameter
    convention (argument ``m = k**2``). A series avoids cancellation close to
    the axis, where the potential tends smoothly to zero.
    """
    if not math.isfinite(radius_m) or radius_m <= 0.0:
        raise ValueError("loop radius must be finite and positive")
    if not math.isfinite(current_a):
        raise ValueError("current must be finite")

    rho, z = _as_broadcast_arrays(rho_m, z_m)
    if np.any(rho < 0.0):
        raise ValueError("rho must be a non-negative distance from the axis")
    if np.any((rho == radius_m) & (z == 0.0)):
        raise ValueError("vector potential is singular on an ideal zero-thickness wire")

    beta_sq = (radius_m + rho) ** 2 + z**2
    parameter = np.clip(4.0 * radius_m * rho / beta_sq, 0.0, 1.0)
    safe_parameter = np.where(parameter == 0.0, 1.0, parameter)
    regular = (
        (1.0 - parameter / 2.0) * ellipk(parameter) - ellipe(parameter)
    )
    # (1-m/2)K(m)-E(m) = pi*m^2/32 + O(m^3).
    near_axis = math.pi * parameter**2 / 32.0
    elliptic_difference = np.where(parameter < 1e-5, near_axis, regular)
    with np.errstate(divide="ignore", invalid="ignore"):
        potential = (
            MU0_H_PER_M
            * current_a
            / (math.pi * np.sqrt(safe_parameter))
            * np.sqrt(radius_m / np.where(rho == 0.0, 1.0, rho))
            * elliptic_difference
        )
    return np.asarray(np.where(rho == 0.0, 0.0, potential), dtype=float)


def spiral_field(
    rho_m: ArrayLike,
    z_m: ArrayLike,
    *,
    samples: int = DEFAULT_TURNS,
    total_turns: float = DEFAULT_TURNS,
    current_a: float = 1.0,
    inner_radius_m: float = DEFAULT_INNER_RADIUS_M,
    outer_radius_m: float = DEFAULT_OUTER_RADIUS_M,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Sum a spiral's field while keeping total ampere-turns fixed.

    ``samples`` controls how finely the spiral's radial span is approximated;
    ``total_turns`` controls its physical turn count. This distinction makes a
    15-sample versus 30-sample convergence check meaningful.
    """
    if not math.isfinite(total_turns) or total_turns <= 0.0:
        raise ValueError("total_turns must be finite and positive")
    if not math.isfinite(current_a):
        raise ValueError("current must be finite")
    radii = spiral_radii(samples, inner_radius_m, outer_radius_m)
    current_per_sample = current_a * total_turns / samples
    rho_array, z_array = _as_broadcast_arrays(rho_m, z_m)
    b_rho = np.zeros_like(rho_array, dtype=float)
    b_z = np.zeros_like(z_array, dtype=float)
    for radius_m in radii:
        loop_b_rho, loop_b_z = loop_field(rho_array, z_array, radius_m, current_per_sample)
        b_rho += loop_b_rho
        b_z += loop_b_z
    return b_rho, b_z


def spiral_vector_potential_phi(
    rho_m: ArrayLike,
    z_m: ArrayLike,
    *,
    samples: int = DEFAULT_TURNS,
    total_turns: float = DEFAULT_TURNS,
    current_a: float = 1.0,
    inner_radius_m: float = DEFAULT_INNER_RADIUS_M,
    outer_radius_m: float = DEFAULT_OUTER_RADIUS_M,
) -> NDArray[np.float64]:
    """Sum the azimuthal vector potential of an idealized spiral coil."""
    if not math.isfinite(total_turns) or total_turns <= 0.0:
        raise ValueError("total_turns must be finite and positive")
    if not math.isfinite(current_a):
        raise ValueError("current must be finite")
    radii = spiral_radii(samples, inner_radius_m, outer_radius_m)
    current_per_sample = current_a * total_turns / samples
    rho_array, z_array = _as_broadcast_arrays(rho_m, z_m)
    potential = np.zeros_like(rho_array, dtype=float)
    for radius_m in radii:
        potential += loop_vector_potential_phi(
            rho_array, z_array, radius_m, current_per_sample
        )
    return potential


def parallel_resistance_change_from_added_conductance(
    rp_ohm: float,
    added_conductance_s: float,
) -> float:
    """Return the Rp change after a conductive target adds parallel loss.

    A conductive target adds positive conductance across the coil's parallel
    resistance. The combined resistance is therefore lower, matching the
    direction the LDC1101's Rp channel should report for additional eddy loss.
    """
    if not math.isfinite(rp_ohm) or rp_ohm <= 0.0:
        raise ValueError("rp_ohm must be finite and positive")
    if not math.isfinite(added_conductance_s) or added_conductance_s < 0.0:
        raise ValueError("added_conductance_s must be finite and non-negative")
    loaded_rp = 1.0 / (1.0 / rp_ohm + added_conductance_s)
    return loaded_rp - rp_ohm
