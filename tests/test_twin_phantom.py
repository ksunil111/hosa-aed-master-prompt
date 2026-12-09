"""Checks for the VasceraTwin voxel back model (M-11). The geometry is MODELED, not anatomy data.

The convergence test is MISSION.md 8.8 item 2 for the tissue grid: integrals weighted by the
coil's own field (coil.py) must change by less than 5% between 2 mm and 1.5 mm voxels
(observed: under 0.4%).
"""
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

TWIN_DIR = Path(__file__).resolve().parent.parent / "research" / "ml" / "twin"
sys.path.insert(0, str(TWIN_DIR))
from coil import spiral_vector_potential_phi  # noqa: E402
from phantom import LUNG_REGIONS, BackGeometry, build_phantom  # noqa: E402
from tissue import admittivity_contrast, lung_admittivity_contrast  # noqa: E402

# A box around the left-lung coil keeps the tests fast.
CROP = dict(x_range_m=(0.024, 0.150), y_range_m=(-0.072, 0.072), z_range_m=(0.0, 0.12))


@pytest.fixture(scope="module")
def default_phantom():
    return build_phantom(BackGeometry())


def coil_weighted_contents(ph):
    """Sum of (volume fraction x |A|^2 x voxel volume) per compartment, for a coil under the left lung."""
    x, y, z = ph.centers
    rho = np.hypot(x[:, None, None] - ph.geometry.lung_center_x_m, y[None, :, None])
    a = spiral_vector_potential_phi(rho, z[None, None, :])
    weight = a * a * ph.voxel_volume_m3
    out = {name: float((frac * weight).sum()) for name, frac in ph.fractions.items()}
    out["lung"] = sum(out.get(region, 0.0) for region in LUNG_REGIONS)
    out["loss_4MHz"] = float((ph.admittivity(4e6).real * weight).sum())
    return out


def test_fractions_fill_every_voxel(default_phantom):
    total = sum(f.astype(np.float64) for f in default_phantom.fractions.values())
    assert np.allclose(total, 1.0, atol=1e-5)
    for frac in default_phantom.fractions.values():
        assert frac.min() >= -1e-6 and frac.max() <= 1.0 + 1e-6


@pytest.mark.parametrize("voxel_m", [0.0015, 0.002, 0.003])
def test_planar_layers_are_exact_at_any_voxel_size(voxel_m):
    # Thicknesses that are not whole voxels: partial volumes must still add up exactly.
    g = BackGeometry(voxel_m=voxel_m, lift_off_m=0.0237, fat_m=0.0113, **CROP)
    ph = build_phantom(g)
    column = (len(ph.centers[0]) // 2, len(ph.centers[1]) // 2)
    for name, thickness in (("air", g.lift_off_m), ("skin", g.skin_m), ("fat", g.fat_m)):
        assert ph.fractions[name][column].sum(dtype=np.float64) * voxel_m == pytest.approx(thickness, rel=1e-5)


def test_lungs_start_at_the_configured_depth_on_the_coil_line(default_phantom):
    g = default_phantom.geometry
    x, y, z = default_phantom.centers
    i, j = np.argmin(abs(x - g.lung_center_x_m)), np.argmin(abs(y - 0.001))
    lung = sum(default_phantom.fractions[r][i, j] for r in LUNG_REGIONS)
    assert abs(z[np.flatnonzero(lung > 0.5)[0]] - g.lung_back_z_m) <= g.voxel_m
    assert g.depth_to_lung_m == pytest.approx(0.040)


def test_lung_regions_respect_the_split(default_phantom):
    y = default_phantom.centers[1]
    h = default_phantom.geometry.voxel_m
    upper = default_phantom.fractions["lung_right_upper"]
    lower = default_phantom.fractions["lung_right_lower"]
    assert upper[:, y < -h, :].max() == 0.0 and lower[:, y > h, :].max() == 0.0
    # The right lung has no heart or aorta beside it, so its halves match.
    assert default_phantom.volume_m3("lung_right_upper") == pytest.approx(
        default_phantom.volume_m3("lung_right_lower"), rel=0.01)


def test_admittivity_uses_the_tissue_and_lung_models(default_phantom):
    ph, g = default_phantom, default_phantom.geometry
    y = ph.admittivity(4e6)
    x, yy, z = ph.centers
    i, j = np.argmin(abs(x - g.lung_center_x_m)), len(yy) // 2 + 3
    k_muscle = np.argmin(abs(z - (g.lift_off_m + g.skin_m + g.fat_m + 0.005)))
    k_lung = np.argmin(abs(z - (g.lung_back_z_m + 0.03)))
    assert y[i, j, 0] == 0
    assert y[i, j, k_muscle] == pytest.approx(complex(admittivity_contrast("muscle", 4e6)), rel=1e-5)
    assert y[i, j, k_lung] == pytest.approx(complex(lung_admittivity_contrast(4e6)), rel=1e-5)
    # Extra lung blood changes lung voxels only, and only upward.
    more_blood = ph.admittivity(4e6, lung_air_fraction=0.74, lung_blood_fraction=0.01)
    lung = sum(ph.fractions[r] for r in LUNG_REGIONS)
    changed = more_blood != y
    assert not np.any(changed & (lung == 0))
    assert np.all(changed[lung > 1e-3])
    assert np.all(more_blood.real[lung > 1e-3] > y.real[lung > 1e-3])


def test_coil_weighted_contents_converge_with_voxel_size():
    fine, mid = (coil_weighted_contents(build_phantom(replace(BackGeometry(), voxel_m=h, **CROP)))
                 for h in (0.0015, 0.002))
    for name in ("skin", "fat", "muscle", "bone", "lung", "loss_4MHz"):
        assert fine[name] == pytest.approx(mid[name], rel=0.05), name


def test_deeper_lungs_get_less_coil_weight():
    lung = [coil_weighted_contents(build_phantom(replace(BackGeometry(), voxel_m=0.003, fat_m=fat, **CROP)))["lung"]
            for fat in (0.0, 0.01, 0.03)]
    assert lung[0] > lung[1] > lung[2] > 0.0


def test_grid_covers_the_requested_range_in_whole_voxels():
    g = BackGeometry(voxel_m=0.003, **CROP)
    ph = build_phantom(replace(g, z_range_m=(0.0, 0.1))) # 0.1 m is not a whole number of 3 mm voxels
    z_edges = ph.edges[2]
    assert z_edges[0] == 0.0 and z_edges[-1] >= 0.1 and z_edges[-2] < 0.1
    assert np.allclose(np.diff(z_edges), 0.003)
    with pytest.raises(ValueError):
        build_phantom(BackGeometry(voxel_m=0.0))
