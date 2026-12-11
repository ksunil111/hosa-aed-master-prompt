"""Idealized voxel model of a patient's upper back on the Vascera pad (VasceraTwin M-11).

Plain-language explanation (for judges)
    To predict what each coil "sees", we need a 3D map of what lies above it: a
    thin gap of sheet and clothing, then skin, fat, back muscle, ribs, the two
    lungs, the spine, the aorta and the heart. We cut the space above the pad
    into small cubes ("voxels", 2 mm on a side) and record how much of each cube
    is filled by each tissue. A cube on a boundary is part one tissue and part
    another; that keeps the answer steady when we change the cube size, which
    the convergence test checks. The anatomy is deliberately simple (a flat
    back, smooth lungs). Every size is a parameter, so the virtual cohort can
    vary it, and every result built on it is MODELED or SIMULATED.

Coordinates (the same frame as coil.py)
    x: toward the patient's left (+) or right (-); 0 is the spine midline.
    y: toward the head (+) or feet (-); 0 is the pad centre line.
    z: 0 at the coil face, positive up into the patient's back.

This file is the voxel half of MISSION.md 8.3; tissue.py holds the tissue
properties. Every default below is a swept team assumption listed in
ASSUMPTIONS.md ("Back geometry (M-11)").
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

import numpy as np
from numpy.typing import NDArray

from tissue import (
    LUNG_AIR_FRACTION,
    LUNG_MIXING_EXPONENT,
    admittivity_contrast,
    lung_admittivity_contrast,
)

LUNG_REGIONS = ("lung_left_upper", "lung_left_lower", "lung_right_upper", "lung_right_lower")
# Compartment -> Gabriel tissue used for its properties (lung regions use the mixture model).
COMPARTMENT_TISSUE = {
    "air": "air",
    "fat": "fat",
    "muscle": "muscle",
    "bone": "bone_cancellous",
    "spinal_canal": "spinal_cord",
    "heart": "heart",
    "aorta_blood": "blood",
}


@dataclass(frozen=True)
class BackGeometry:
    """Sizes in metres. Depths of deep structures are measured from the lungs' back surface."""

    voxel_m: float = 0.002
    x_range_m: tuple[float, float] = (-0.15, 0.15)
    y_range_m: tuple[float, float] = (-0.12, 0.12)
    z_range_m: tuple[float, float] = (0.0, 0.20)
    supersample: int = 3
    lift_off_m: float = 0.020
    skin_m: float = 0.002
    fat_m: float = 0.010
    muscle_m: float = 0.018
    rib_layer_m: float = 0.010
    rib_pitch_m: float = 0.027
    rib_height_m: float = 0.012
    skin_tissue: str = "skin_wet"
    lung_center_x_m: float = 0.088
    lung_semi_axes_m: tuple[float, float, float] = (0.058, 0.13, 0.075)
    lung_shape_exponent: float = 3.0
    lung_split_y_m: float = 0.0
    spine_half_width_m: float = 0.025
    canal_radius_m: float = 0.0075
    canal_offset_m: float = 0.0
    vertebra_radius_m: float = 0.017
    vertebra_offset_m: float = 0.025
    aorta_radius_m: float = 0.0125
    aorta_x_m: float = 0.025
    aorta_offset_m: float = 0.045
    heart_center_m: tuple[float, float, float] = (0.02, -0.03, 0.10)
    heart_semi_axes_m: tuple[float, float, float] = (0.06, 0.06, 0.045)

    @property
    def skin_surface_z_m(self) -> float:
        return self.lift_off_m

    @property
    def depth_to_lung_m(self) -> float:
        """Skin surface to the lungs' back surface (MISSION 8.6: about 2-8 cm)."""
        return self.skin_m + self.fat_m + self.muscle_m + self.rib_layer_m

    @property
    def lung_back_z_m(self) -> float:
        return self.lift_off_m + self.depth_to_lung_m


def _edges(lo: float, hi: float, h: float) -> NDArray[np.float64]:
    """Voxel edges from lo, extended up to a whole number of voxels that covers [lo, hi]."""
    if not (np.isfinite(h) and h > 0.0 and hi > lo):
        raise ValueError("voxel size must be positive and each range must have hi > lo")
    n = int(np.ceil((hi - lo) / h - 1e-9))
    return lo + h * np.arange(n + 1)


def _overlap(edges: NDArray[np.float64], a: float, b: float) -> NDArray[np.float64]:
    """Fraction of each 1D cell [e_i, e_i+1) that lies inside [a, b)."""
    lo = np.maximum(edges[:-1], a)
    hi = np.minimum(edges[1:], b)
    return np.clip(hi - lo, 0.0, None) / np.diff(edges)


def _subcenters(edges: NDArray[np.float64], s: int) -> NDArray[np.float64]:
    """(n_cells, s) sub-sample coordinates inside each cell."""
    h = np.diff(edges)[:, None]
    return edges[:-1, None] + h * (np.arange(s)[None, :] + 0.5) / s


@dataclass
class Phantom:
    geometry: BackGeometry
    edges: tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.float64]]
    fractions: dict[str, NDArray[np.float32]] = field(default_factory=dict)

    @property
    def shape(self) -> tuple[int, int, int]:
        return tuple(len(e) - 1 for e in self.edges)

    @property
    def centers(self) -> tuple[NDArray[np.float64], ...]:
        return tuple((e[:-1] + e[1:]) / 2.0 for e in self.edges)

    @property
    def voxel_volume_m3(self) -> float:
        return self.geometry.voxel_m**3

    def volume_m3(self, name: str) -> float:
        return float(self.fractions[name].sum(dtype=np.float64)) * self.voxel_volume_m3

    def paint(self, name: str, frac: NDArray[np.float64], box: tuple[slice, slice, slice]) -> None:
        """Fill a share `frac` of each voxel in `box` with `name`, displacing what was there."""
        frac = np.asarray(frac, dtype=np.float32)
        for other in self.fractions.values():
            other[box] *= 1.0 - frac
        target = self.fractions.setdefault(name, np.zeros(self.shape, dtype=np.float32))
        target[box] += frac

    def admittivity(
        self,
        f_hz: float,
        lung_air_fraction: float | dict[str, float] = LUNG_AIR_FRACTION,
        lung_blood_fraction: float | dict[str, float] = 0.0,
        lung_exponent: float = LUNG_MIXING_EXPONENT,
    ) -> NDArray[np.complex64]:
        """Voxel admittivity contrast sigma + j w eps0 (eps' - 1) in S/m (MODELED)."""
        def pick(value, region):
            return value[region] if isinstance(value, dict) else value

        tissue_of = dict(COMPARTMENT_TISSUE, skin=self.geometry.skin_tissue)
        out = np.zeros(self.shape, dtype=np.complex64)
        for name, frac in self.fractions.items():
            if name in LUNG_REGIONS:
                y = lung_admittivity_contrast(
                    f_hz, pick(lung_air_fraction, name), pick(lung_blood_fraction, name), lung_exponent
                )
            else:
                y = admittivity_contrast(tissue_of[name], f_hz)
            out += frac * np.complex64(complex(y))
        return out


def _shape_fraction(
    phantom: Phantom,
    inside: Callable[..., NDArray[np.bool_]],
    bounds: tuple[tuple[float, float], tuple[float, float], tuple[float, float]],
) -> tuple[tuple[slice, slice, slice], NDArray[np.float64], NDArray[np.float64]] | None:
    """Supersampled occupancy of a 3D shape inside its bounding box.

    Returns (box, fraction, fraction of the sub-samples with y below the lung split) so
    lung regions can be split exactly at the sub-sample level.
    """
    s = phantom.geometry.supersample
    slices, subs = [], []
    for edges, (lo, hi) in zip(phantom.edges, bounds):
        i0 = int(np.clip(np.searchsorted(edges, lo, side="right") - 1, 0, len(edges) - 1))
        i1 = int(np.clip(np.searchsorted(edges, hi, side="left"), 0, len(edges) - 1))
        if i1 <= i0:
            return None
        slices.append(slice(i0, i1))
        subs.append(_subcenters(edges[i0:i1 + 1], s))
    xs, ys, zs = subs
    frac = np.zeros((len(xs), len(ys), len(zs)))
    lower = np.zeros_like(frac)
    below = (ys < phantom.geometry.lung_split_y_m)[None, :, :, None, None]
    for i, x_row in enumerate(xs):
        hit = inside(x_row[:, None, None, None, None], ys[None, :, :, None, None], zs[None, None, None, :, :])
        hit = np.broadcast_to(hit, (s, len(ys), s, len(zs), s))
        frac[i] = hit.mean(axis=(0, 2, 4))
        lower[i] = (hit & below).mean(axis=(0, 2, 4))
    return tuple(slices), frac, lower


def build_phantom(geometry: BackGeometry | None = None) -> Phantom:
    """Voxelize the idealized back. Paint order sets which tissue wins an overlap."""
    g = geometry or BackGeometry()
    if g.supersample < 1:
        raise ValueError("supersample must be at least 1")
    edges = tuple(_edges(lo, hi, g.voxel_m) for lo, hi in (g.x_range_m, g.y_range_m, g.z_range_m))
    ph = Phantom(g, edges)
    full = (slice(None),) * 3
    ex, ey, ez = edges

    # 1. Planar layers along z: exact partial volumes.
    z_skin = g.skin_surface_z_m
    z_fat = z_skin + g.skin_m
    z_muscle = z_fat + g.fat_m
    for name, a, b in (("air", -np.inf, z_skin), ("skin", z_skin, z_fat), ("fat", z_fat, z_muscle),
                       ("muscle", z_muscle, np.inf)):
        ph.fractions[name] = np.broadcast_to(
            _overlap(ez, a, b)[None, None, :], ph.shape).astype(np.float32)

    # 2. Ribs: bands along y inside the rib layer, lateral to the spine (exact box products).
    z_rib = z_muscle + g.muscle_m
    fx = _overlap(ex, -np.inf, -g.spine_half_width_m) + _overlap(ex, g.spine_half_width_m, np.inf)
    first = np.floor(ey[0] / g.rib_pitch_m) - 1
    fy = sum(_overlap(ey, k * g.rib_pitch_m, k * g.rib_pitch_m + g.rib_height_m)
             for k in np.arange(first, np.ceil(ey[-1] / g.rib_pitch_m) + 1))
    fz = _overlap(ez, z_rib, z_rib + g.rib_layer_m)
    ph.paint("bone", fx[:, None, None] * fy[None, :, None] * fz[None, None, :], full)

    # 3. Lungs: superellipsoids whose back surface touches the rib layer on the coil line.
    ax, ay, az = g.lung_semi_axes_m
    p = g.lung_shape_exponent
    zc = g.lung_back_z_m + az
    for side, xc in (("left", g.lung_center_x_m), ("right", -g.lung_center_x_m)):
        def inside_lung(x, y, z, xc=xc):
            return (np.abs((x - xc) / ax) ** p + np.abs(y / ay) ** p + np.abs((z - zc) / az) ** p) <= 1.0

        got = _shape_fraction(ph, inside_lung, ((xc - ax, xc + ax), (-ay, ay), (zc - az, zc + az)))
        if got is not None:
            box, frac, lower = got
            ph.paint(f"lung_{side}_upper", frac - lower, box)
            ph.paint(f"lung_{side}_lower", lower, box)

    # 4. Spine on the midline: posterior arch (box), canal and vertebral body (cylinders along y).
    zl = g.lung_back_z_m
    z_canal = zl + g.canal_offset_m
    arch = (_overlap(ex, -g.spine_half_width_m, g.spine_half_width_m)[:, None, None]
            * _overlap(ez, z_muscle + 0.01, z_canal)[None, None, :])
    ph.paint("bone", np.broadcast_to(arch, ph.shape), full)
    for name, x0, z0, r in (("spinal_canal", 0.0, z_canal, g.canal_radius_m),
                            ("bone", 0.0, zl + g.vertebra_offset_m, g.vertebra_radius_m)):
        _paint_cylinder_y(ph, name, x0, z0, r)

    # 5. Heart (ellipsoid), then the descending aorta (cylinder along y) on top.
    hx, hy, hz = g.heart_center_m
    hz = zl + hz
    ra, rb, rc = g.heart_semi_axes_m

    def inside_heart(x, y, z):
        return ((x - hx) / ra) ** 2 + ((y - hy) / rb) ** 2 + ((z - hz) / rc) ** 2 <= 1.0

    got = _shape_fraction(ph, inside_heart, ((hx - ra, hx + ra), (hy - rb, hy + rb), (hz - rc, hz + rc)))
    if got is not None:
        ph.paint("heart", got[1], got[0])
    _paint_cylinder_y(ph, "aorta_blood", g.aorta_x_m, zl + g.aorta_offset_m, g.aorta_radius_m)
    return ph


def _paint_cylinder_y(ph: Phantom, name: str, x0: float, z0: float, r: float) -> None:
    """Paint an infinite cylinder along y using (x, z) sub-sampling."""
    got = _shape_fraction(
        ph, lambda x, y, z: (x - x0) ** 2 + (z - z0) ** 2 + 0.0 * y <= r * r,
        ((x0 - r, x0 + r), (ph.edges[1][0], ph.edges[1][-1]), (z0 - r, z0 + r)),
    )
    if got is not None:
        ph.paint(name, got[1], got[0])
