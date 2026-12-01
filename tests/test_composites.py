"""M2.6 composite skins: laminate theory, wrinkling, and the checks on the 1.84 m design."""

import pytest

from manta_mapper import composites as C
from manta_mapper import weights as W
from manta_mapper.requirements import MissionRequirements
from manta_mapper.structures import load_geometry


def test_quasi_isotropic_woven_ply_properties():
    lam0 = C.Laminate("0/90", ((C.GLASS_2OZ, 0.0),))
    lam45 = C.Laminate("45", ((C.GLASS_2OZ, 45.0),))
    m0, m45 = lam0.moduli(), lam45.moduli()
    assert m0["Ex"] == pytest.approx(C.GLASS_2OZ.E1, rel=0.03)
    assert m0["Gxy"] == pytest.approx(C.GLASS_2OZ.G12, rel=1e-6)
    # rotating a balanced woven ply 45 deg trades axial stiffness for shear stiffness
    assert m45["Gxy"] > 2 * m0["Gxy"] and m45["Ex"] < m0["Ex"]


def test_ply_thickness_and_mass():
    p = C.GLASS_2OZ
    assert p.t == pytest.approx(0.068 / 2540 / 0.35, rel=1e-9)
    assert 0.11 < p.areal_kg_m2 < 0.14  # ~125 g/m^2 bagged


def test_wrinkling_drops_with_softer_core_and_stiffer_face():
    l1, l3 = C.LAYUPS["L1"], C.LAYUPS["L3"]
    eps, xps = C.CORES["EPS 1.5 lb"], C.CORES["XPS 250"]
    assert l1.wrinkling_strain(xps) > l1.wrinkling_strain(eps)
    assert l3.wrinkling_strain(eps) < l1.wrinkling_strain(eps)  # stiffer face wrinkles at lower strain


@pytest.fixture(scope="module")
def result():
    return C.run(MissionRequirements(), load_geometry(), use_vlm=False, progress=lambda *a: None)


def test_every_composite_check_passes(result):
    bad = [c for c in result.checks if not c.ok]
    assert not bad, bad


def test_glass_skin_raises_reversal_and_unloads_the_spar(result):
    lr = result.layups["L1"]
    assert lr.reversal_m_s > 2 * result.reversal_film_m_s
    assert lr.spar_util < result.spar_util_m22


def test_eps_core_would_wrinkle_at_the_m22_tip_force(result):
    lr = result.layups["L1"]
    assert lr.strain_tip.max() / result.tip_scale > lr.wrinkle["EPS 1.5 lb"]


def test_solid_pod_floor_fails_sandwich_passes(result):
    assert result.pod["sigma_solid_mpa"] > 250
    assert result.pod["sigma_face_mpa"] < 100


def test_composite_build_is_the_weights_default():
    g = load_geometry()
    ps = W.default_propulsion()
    comp = W.build_up(g, ps)
    old = W.build_up(g, ps, W.BuildChoices(**W.FOAM_PRINTED))
    names = " ".join(i.name for i in comp.items)
    assert "fiberglass skin" in names and "molded fiberglass" in names
    assert comp.mass_kg(True) < old.mass_kg(True)  # molded pod saves more than the skin adds
    assert not comp.fit_problems
