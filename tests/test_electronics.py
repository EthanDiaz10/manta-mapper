"""M2.5 detailed electronics: placement, wiring, fit, CG, elevons and the STEP hand-off."""

from pathlib import Path

import numpy as np
import pytest

from manta_mapper import cad
from manta_mapper import electronics as E
from manta_mapper.structures import load_geometry

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def lay():
    return cad.layout(load_geometry(), cad.CadSettings(build="printed"))


@pytest.fixture(scope="module")
def recipe(lay):
    return cad.build_recipe(lay)


@pytest.fixture(scope="module")
def built(recipe):
    cad_mesh = pytest.importorskip("manta_mapper.cad_mesh")
    pytest.importorskip("manifold3d")
    return cad_mesh.build(recipe)


def test_every_electronics_check_passes(lay, recipe):
    bad = [c for c in lay.electronics.checks if not c.ok]
    assert not bad, bad


def test_every_bought_part_is_placed_and_in_the_recipe(lay, recipe):
    names = {p["name"] for p in recipe.parts}
    placed = {p.name for p in lay.electronics.placed}
    v4_only = set(E.PAYLOAD_KEYS_V4.values()) | set(E.KIT_KEYS["v4"].values())  # the design v4 kit (M2.10)
    keys = {key for key in E.PARTS if key not in E.REMOTE_ID_KEYS.values() and key not in v4_only} | {"remote_id"}
    assert {p.key for p in lay.electronics.placed if p.name == "elec_remote_id"} == {E.REMOTE_ID_KEYS[lay.st.remote_id]}
    for key in sorted(keys):
        if key == "servo":
            assert {"elec_servo_left", "elec_servo_right"} <= placed
        else:
            assert f"elec_{key}" in placed
    assert placed <= names
    for p in recipe.parts:
        if p.get("group") == "electronics" and p["name"].startswith("elec_"):
            assert not p["printed"]
            pl = p["place"]
            assert len(pl["t"]) == 3 and len(pl["local_lo"]) == 3


def test_payload_models_sit_in_the_packed_boxes(lay):
    boxes = {b.name: b for b in lay.payload}
    for pname in E.PAYLOAD_KEYS:
        key = E.payload_key(pname, lay.st)
        if key == "camera_module_3":
            continue
        b = boxes[pname]
        pl = next(p for p in lay.electronics.placed if p.key == key)
        c = 0.5 * (pl.box.lo + pl.box.hi)
        assert b.lo[0] - 2 < c[0] < b.hi[0] + 2 and b.lo[1] - 2 < c[1] < b.hi[1] + 2


def test_upright_servo_would_not_fit_but_on_its_side_does(lay):
    """The M2.3 pocket assumed an upright 24 mm servo; the panel is far thinner than that."""
    depth = E.panel_depth_at(lay, E.SERVO_ETA, E.SERVO_FRAC)
    assert depth < E.PARTS["servo"].size_mm[2]
    assert depth - E.PARTS["servo"].size_mm[1] >= 4.0


def test_camera_lens_uses_the_datasheet_length(lay):
    st = lay.st
    assert st.lens_drop_mm == pytest.approx(10.5)
    tip = lay.camera["lens_tip"]
    assert tip[2] - lay.pod.z_out(tip[0], 0)[0] >= 3.0


def test_supplied_leads_cover_every_route(lay):
    for r in lay.electronics.routes:
        if r.supplied:
            assert E.SUPPLIED_LEN_MM[r.supplied] >= r.length + 15, r.name


def test_cg_with_cad_masses_inside_band_and_travel(lay):
    c = lay.electronics.cg
    assert c["printed_g"] and c["printed_g"] > 300
    assert c["target"] <= c["cg_x"] <= c["target"] + 14
    assert abs(c["battery_shift"]) <= c["travel"]


def test_battery_stops_are_counted_at_the_pack_not_the_origin(lay, recipe, built):
    from manta_mapper import cad_mesh

    stats = cad_mesh.part_stats(recipe, built, lay.st)
    fb = cad.mass_feedback(lay, stats)
    assert abs(fb["battery_shift_mm"] - lay.electronics.cg["battery_shift"]) < 5


def test_all_bought_parts_and_wires_are_single_closed_solids(recipe, built):
    for p in recipe.parts:
        if p.get("group") in ("electronics", "wiring") or p["name"] in ("panel_R", "elevon_R"):
            m = built[p["solid"]]
            assert m.status().name == "NoError" and m.num_tri() > 0, p["name"]
            assert len(m.decompose()) == 1, p["name"]


def test_no_part_or_wire_cuts_into_the_airframe(recipe, built):
    airframe = [p for p in recipe.parts if p["name"].startswith(("pod_", "nose_cap", "hatch_", "nacelle", "camera_mount",
                                                                 "panel_R", "elevon_R", "skid_rail", "sleeve"))]
    mine = [p for p in recipe.parts if p.get("group") in ("electronics", "wiring")]
    for a in mine:
        for b in airframe:
            v = (built[a["solid"]] ^ built[b["solid"]]).volume()
            assert v < 1.0, (a["name"], b["name"], v)


def test_bought_parts_do_not_overlap_each_other(recipe, built):
    elec = [p for p in recipe.parts if p.get("group") == "electronics" and p["name"].startswith("elec_")]
    for i, a in enumerate(elec):
        for b in elec[i + 1:]:
            assert (built[a["solid"]] ^ built[b["solid"]]).volume() < 0.5, (a["name"], b["name"])


def test_elevon_is_cut_free_of_the_panel(recipe, built):
    panel, elevon = built["panel_R_ref"], built["elevon_R"]
    fixed = built[next(p["solid"] for p in recipe.parts if p["name"] == "panel_R")]
    assert (fixed ^ elevon).volume() < 1e-3
    assert 0.03 < elevon.volume() / panel.volume() < 0.10
    h0, h1 = cad.hinge_line(load_geometry())
    assert elevon.bounding_box()[0] >= min(h0[0], h1[0]) - 0.5


def test_no_step_files_are_committed_and_licences_are_listed():
    folder = ROOT / "cad" / "electronics_step"
    assert not list(folder.glob("*.st*p")) and not list(folder.glob("*.zip"))
    assert (folder / "README.md").exists() and (folder / "fetch_step.py").exists()
    for p in E.PARTS.values():
        if p.step:
            assert not p.step.redistribute
            assert p.step.file.endswith(".step") and p.step.licence
    assert "camera_module_3.step" in E.steps_table()


def test_fusion_script_knows_the_step_hand_off():
    src = (ROOT / "cad" / "fusion" / "MantaMapperCAD" / "MantaMapperCAD.py").read_text()
    assert "createSTEPImportOptions" in src and "electronics_step" in src and "overrides.json" in src


def test_report_mentions_every_route(lay):
    txt = E.report(lay, lay.electronics)
    for r in lay.electronics.routes:
        assert r.name in txt
    assert np.isfinite(lay.electronics.cg["cg_x"])
