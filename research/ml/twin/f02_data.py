"""F02 data: where one Vascera coil can "see" inside the twin's back phantom (MODELED).

Plain-language explanation (for judges)
    The coil's magnetic field makes small electric currents flow in the tissue
    above it. Tissue that carries more of those currents changes the coil's
    signal more. This script combines two things the twin already has: how
    strong the coil's push is at each point (the sensitivity map, which depends
    only on the coil) and how well each bit of tissue conducts (the voxel back
    phantom). Their product is the loss density: a map of where the signal
    comes from. We save one depth slice through the coil centre (the F02
    heatmap), the lung outline on that slice, how the signal is shared between
    tissues, and how much of it comes from each depth. Everything here is
    MODELED: an idealized back, literature conductivities, no measurement.

Physics
    Loss density q(r) = 0.5 * sigma(r) * (2*pi*f)^2 * |A_phi(r)|^2 per 1 A peak
    coil current (sensitivity.py), with sigma the real part of the voxel
    admittivity contrast (phantom.py / tissue.py, Gabriel 1996 Cole-Cole and
    the lung mixture rule). The E = -j*omega*A approximation and its limits are
    in ASSUMPTIONS.md ("F02 tissue-weighted map").

Run: python research/ml/twin/f02_data.py   (writes results/MODELED-F02-sensitivity.npz + .json)
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from coil import (
    DEFAULT_INNER_RADIUS_M,
    DEFAULT_OUTER_RADIUS_M,
    DEFAULT_TURNS,
    spiral_vector_potential_phi,
)
from phantom import COMPARTMENT_TISSUE, LUNG_REGIONS, BackGeometry, Phantom, build_phantom
from sensitivity import loss_sensitivity_density
from tissue import LUNG_AIR_FRACTION, LUNG_MIXING_EXPONENT, admittivity_contrast, lung_admittivity_contrast

DEFAULT_FREQUENCY_HZ = 4.0e6  # first coil of the multi-coil plan (MISSION 8.2)
RHO_STEP_M = 0.25e-3          # radial table step for |A|^2, interpolated onto voxel centres
RESULTS_DIR = Path(__file__).resolve().parent / "results"
OUT_NPZ = RESULTS_DIR / "MODELED-F02-sensitivity.npz"
OUT_JSON = RESULTS_DIR / "MODELED-F02-sensitivity.json"


@dataclass
class F02Data:
    """Everything VIZ needs for F02. Units: metres, S/m, W/m^3 and W per 1 A peak coil current."""

    frequency_hz: float
    coil_x_m: float
    coil_y_m: float
    voxel_m: float
    skin_surface_z_m: float
    lung_back_z_m: float
    x_m: NDArray[np.float64]                 # slice axis (voxel centres)
    z_m: NDArray[np.float64]                 # depth axis (voxel centres), z = 0 at the coil face
    slice_y_m: float                         # y of the voxel row used for the tissue slice
    sensitivity_xz: NDArray[np.float64]      # 0.5 w^2 |A|^2 at y = coil_y, per unit conductivity
    conductivity_xz: NDArray[np.float64]     # sigma on the slice (0 in air)
    loss_xz: NDArray[np.float64]             # sigma * sensitivity: the F02 heatmap
    lung_fraction_xz: NDArray[np.float64]    # 0..1 lung share of each voxel (outline contour at 0.5)
    loss_per_depth_w: NDArray[np.float64]    # 3D loss summed over each z slab
    compartment_share: dict[str, float] = field(default_factory=dict)

    @property
    def cumulative_depth_share(self) -> NDArray[np.float64]:
        total = self.loss_per_depth_w.sum()
        return np.cumsum(self.loss_per_depth_w) / total

    def depth_below_skin_for_share(self, share: float) -> float:
        """Depth below the skin surface (m) above which `share` of the coil's tissue loss lies."""
        if not 0.0 < share < 1.0:
            raise ValueError("share must be between 0 and 1")
        cum = self.cumulative_depth_share
        z_top = self.z_m + self.voxel_m / 2.0  # each slab's loss is complete at its top face
        z = float(np.interp(share, np.concatenate(([0.0], cum)),
                            np.concatenate(([z_top[0] - self.voxel_m], z_top))))
        return max(z - self.skin_surface_z_m, 0.0)


def _compartment_sigma(phantom: Phantom, f_hz: float) -> dict[str, float]:
    """Conductivity (real part of the admittivity contrast, S/m) of each compartment."""
    tissue_of = dict(COMPARTMENT_TISSUE, skin=phantom.geometry.skin_tissue)
    out = {}
    for name in phantom.fractions:
        if name in LUNG_REGIONS:
            y = lung_admittivity_contrast(f_hz, LUNG_AIR_FRACTION, 0.0, LUNG_MIXING_EXPONENT)
        else:
            y = admittivity_contrast(tissue_of[name], f_hz)
        out[name] = float(np.real(complex(y)))
    return out


def _a_squared_on_voxels(phantom: Phantom, coil_x_m: float, coil_y_m: float,
                         z_idx: NDArray[np.intp]) -> NDArray[np.float64]:
    """|A_phi|^2 per 1 A at voxel centres (x, y, z[z_idx]), from a radial table (linear interpolation)."""
    xc, yc, zc = phantom.centers
    rho = np.hypot(xc[:, None] - coil_x_m, yc[None, :] - coil_y_m)
    rho_table = np.arange(0.0, rho.max() + 2 * RHO_STEP_M, RHO_STEP_M)
    a = spiral_vector_potential_phi(rho_table[:, None], zc[z_idx][None, :], samples=DEFAULT_TURNS,
                                    total_turns=DEFAULT_TURNS, current_a=1.0,
                                    inner_radius_m=DEFAULT_INNER_RADIUS_M,
                                    outer_radius_m=DEFAULT_OUTER_RADIUS_M)
    a2 = a * a
    j = rho / RHO_STEP_M
    j0 = np.minimum(j.astype(int), len(rho_table) - 2)
    w = (j - j0)[:, :, None]
    return (1.0 - w) * a2[j0] + w * a2[j0 + 1]


def build_f02_data(phantom: Phantom | None = None, *, frequency_hz: float = DEFAULT_FREQUENCY_HZ,
                   coil_x_m: float | None = None, coil_y_m: float = 0.0) -> F02Data:
    """Tissue-weighted sensitivity of one coil (default: under the left lung centre, 4 MHz)."""
    phantom = phantom or build_phantom()
    geo = phantom.geometry
    coil_x_m = geo.lung_center_x_m if coil_x_m is None else float(coil_x_m)
    xc, yc, zc = phantom.centers
    omega2 = (2.0 * np.pi * frequency_hz) ** 2

    # 3D loss per compartment. Pure-air slabs (the mattress gap) carry no loss and sit next to
    # the coil plane, where |A| is singular on the ideal wire, so they are skipped.
    tissue = np.zeros(len(zc), dtype=bool)
    for name, frac in phantom.fractions.items():
        if name != "air":
            tissue |= np.any(frac > 0, axis=(0, 1))
    if not tissue.any():
        raise ValueError("the phantom has no tissue")
    z_idx = np.flatnonzero(tissue)
    s3 = 0.5 * omega2 * _a_squared_on_voxels(phantom, coil_x_m, coil_y_m, z_idx)
    sigma = _compartment_sigma(phantom, frequency_hz)
    dv = phantom.voxel_volume_m3
    per_comp = {}
    per_depth = np.zeros(len(zc))
    for name, frac in phantom.fractions.items():
        if sigma[name] == 0.0:
            continue
        q = s3 * frac[:, :, z_idx] * sigma[name] * dv
        per_comp[name] = float(q.sum(dtype=np.float64))
        per_depth[z_idx] += q.sum(axis=(0, 1), dtype=np.float64)
    total = sum(per_comp.values())
    share = {name: p / total for name, p in sorted(per_comp.items(), key=lambda kv: -kv[1])}

    # The F02 slice: exact kernel at y = coil_y; tissue from the voxel row nearest to it.
    row = int(np.argmin(np.abs(yc - coil_y_m)))
    a_slice = spiral_vector_potential_phi(np.abs(xc - coil_x_m)[:, None], zc[None, :],
                                          samples=DEFAULT_TURNS, total_turns=DEFAULT_TURNS,
                                          current_a=1.0, inner_radius_m=DEFAULT_INNER_RADIUS_M,
                                          outer_radius_m=DEFAULT_OUTER_RADIUS_M)
    s_xz = loss_sensitivity_density(frequency_hz, a_slice)
    sigma_xz = np.real(phantom.admittivity(frequency_hz)[:, row, :]).astype(np.float64)
    sigma_xz[sigma_xz < 0.0] = 0.0  # float32 rounding only; no compartment has negative sigma
    lung_xz = sum(phantom.fractions[r][:, row, :].astype(np.float64)
                  for r in LUNG_REGIONS if r in phantom.fractions)
    return F02Data(
        frequency_hz=float(frequency_hz), coil_x_m=coil_x_m, coil_y_m=float(coil_y_m),
        voxel_m=geo.voxel_m, skin_surface_z_m=geo.skin_surface_z_m, lung_back_z_m=geo.lung_back_z_m,
        x_m=xc, z_m=zc, slice_y_m=float(yc[row]), sensitivity_xz=s_xz, conductivity_xz=sigma_xz,
        loss_xz=s_xz * sigma_xz, lung_fraction_xz=np.asarray(lung_xz), loss_per_depth_w=per_depth,
        compartment_share=share,
    )


def summary(data: F02Data) -> dict:
    """Small JSON summary for F02 annotations (MODELED diagnostics, not poster numbers until in NUMBERS.json)."""
    lung = sum(v for k, v in data.compartment_share.items() if k in LUNG_REGIONS)
    return {
        "label": "MODELED",
        "source": "research/ml/twin/f02_data.py",
        "frequency_hz": data.frequency_hz,
        "coil_center_m": [data.coil_x_m, data.coil_y_m],
        "voxel_m": data.voxel_m,
        "lift_off_m": data.skin_surface_z_m,
        "skin_to_lung_m": round(data.lung_back_z_m - data.skin_surface_z_m, 6),
        "loss_share_by_compartment": {k: round(v, 5) for k, v in data.compartment_share.items()},
        "loss_share_lung_total": round(lung, 5),
        "depth_below_skin_m_for_loss_share": {
            str(s): round(data.depth_below_skin_for_share(s), 5) for s in (0.5, 0.9, 0.99)
        },
    }


def save_f02_data(data: F02Data, npz_path: Path = OUT_NPZ, json_path: Path = OUT_JSON) -> None:
    npz_path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        npz_path,
        x_m=data.x_m, z_m=data.z_m,
        sensitivity_xz=data.sensitivity_xz.astype(np.float32),
        conductivity_xz=data.conductivity_xz.astype(np.float32),
        loss_xz=data.loss_xz.astype(np.float32),
        lung_fraction_xz=data.lung_fraction_xz.astype(np.float32),
        loss_per_depth_w=data.loss_per_depth_w,
        scalars=np.array([data.frequency_hz, data.coil_x_m, data.coil_y_m, data.voxel_m,
                          data.skin_surface_z_m, data.lung_back_z_m, data.slice_y_m]),
    )
    json_path.write_text(json.dumps(summary(data), indent=2) + "\n", encoding="utf-8")


def load_f02_npz(npz_path: Path = OUT_NPZ) -> dict[str, NDArray]:
    with np.load(npz_path, allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


if __name__ == "__main__":
    d = build_f02_data()
    save_f02_data(d)
    print(json.dumps(summary(d), indent=2))
    print(f"wrote {OUT_NPZ.relative_to(Path.cwd()) if OUT_NPZ.is_relative_to(Path.cwd()) else OUT_NPZ}")
