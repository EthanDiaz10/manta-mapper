"""M2.7 molded pod: layout, glass shell, printed internals, mold tiles, and the printed build kept as its own iteration."""

import json
import re
from pathlib import Path

import numpy as np
import pytest

from manta_mapper import cad, cad_molds
from manta_mapper.structures import load_geometry

ROOT = Path(__file__).resolve().parents[1]
FUSION_V3 = ROOT / "cad" / "fusion" / "MantaMapperCAD_v3_molded" / "MantaMapperCAD_v3_molded.py"


@pytest.fixture(scope="module")
def geom():
    return load_geometry()


@pytest.fixture(scope="module")
def lay(geom):
    return cad.closed_layout(geom)


@pytest.fixture(scope="module")
def printed(geom):
    return cad.layout(geom, cad.CadSettings(build="printed"))


@pytest.fixture(scope="module")
def recipe(lay):
    return cad.build_recipe(lay)


@pytest.fixture(scope="module")
def built(recipe):
    pytest.importorskip("manifold3d")
    from manta_mapper import cad_mesh

    return cad_mesh.build(recipe)


# --- the build switch ----------------------------------------------------------------


def test_molded_is_the_default_and_matches_weights():
    from manta_mapper import weights as W

    assert cad.CadSettings().build == "molded"
    assert cad.cad_build_choices().pod_construction == W.BuildChoices().pod_construction == "molded"
    assert cad.cad_build_choices("printed").pod_construction == "printed"
    with pytest.raises(ValueError):
        cad.cad_build_choices("carbon")


def test_printed_build_is_unchanged(printed):
    """The printed pod is the EPP test build's iteration: its recipe is byte for byte the M1.6b one."""
    rec = cad.build_recipe(printed)
    now = json.dumps(cad.to_json(printed, rec)["recipe"], sort_keys=True)
    for f in (ROOT / "cad" / "manta_cad.json", ROOT / "cad" / "iterations" / "v2_printed_1p92m" / "manta_cad.json"):
        assert now == json.dumps(json.loads(f.read_text())["recipe"], sort_keys=True), f


def test_iterations_are_kept():
    it = ROOT / "cad" / "iterations"
    for v in ("v1_printed_1p84m", "v2_printed_1p92m"):
        d = json.loads((it / v / "manta_cad.json").read_text())
        assert any(p["name"] == "pod_front_L" for p in d["recipe"]["parts"])
    assert (ROOT / "cad" / "fusion" / "MantaMapperCAD" / "MantaMapperCAD.py").exists()
    assert "v3" in (it / "README.md").read_text()


# --- layout ---------------------------------------------------------------------------


def test_every_check_passes(lay):
    bad = [f"{c.name}: {c.value:.2f} vs {c.sense} {c.limit}" for c in lay.checks if not c.ok]
    assert not bad, bad


def test_pack_forward_camera_aft_of_it(lay, printed):
    b, cam = lay.battery, lay.camera["block"]
    assert printed.battery["x"] - b["x"] > 35  # M2.6 said about 50 mm forward on paper; the CAD masses put back ~15
    assert cam["x0"] > b["x_max"] + b["L"] / 2  # the pack never slides over the camera
    assert cam["x0"] > lay.strip["x"] + lay.st.strip_w_mm / 2  # camera window behind the floor strip
    assert cam["x1"] < lay.nacelle["tongue"]["x0"]
    assert not lay.cuts_x and not lay.sections  # one shell, no print sections


def test_belly_sandwich_floor(lay):
    pod, st = lay.pod, lay.st
    x0, x1, hw = pod.belly
    xm = 0.5 * (x0 + x1)
    sand = st.glass_skin_mm + st.belly_core_mm + st.belly_face_mm
    assert pod.floor_wall(xm, 0) == pytest.approx(sand)
    assert pod.floor_wall(x1 + 10, 0) == pytest.approx(st.glass_skin_mm)
    assert pod.floor_wall(xm, hw + 5) == pytest.approx(st.glass_skin_mm)
    assert pod.z_in(xm, 0)[1] == pytest.approx(pod.z_out(xm, 0)[1] - st.glass_skin_mm)


def test_parting_plane_splits_every_section(lay):
    pl = lay.molds["plane"]
    pod = lay.pod
    for y in np.linspace(0, pod.root_y, 9):
        s = pod.station(y)
        for x in np.linspace(s.le_x + 3, pod.c0 - 1, 50):
            zl, zu = pod.z_out(x, y)
            assert zl < cad_molds.plane_z(pl, x) < zu
    assert abs(lay.molds["plane_deg"]) < 0.5


def test_eight_tiles_cover_the_mold_and_fit(lay):
    mo, st = lay.molds, lay.st
    assert len(mo["tiles"]) == 8
    use = cad._usable(st)
    for t in mo["tiles"]:
        assert np.all(np.sort(t["bbox"]) <= use)
    xs = sorted({t["x0"] for t in mo["tiles"]} | {t["x1"] for t in mo["tiles"]})
    assert xs[0] == -st.mold_flange_mm and xs[-1] == pytest.approx(lay.pod.c0 + st.mold_flange_mm)
    assert max(t["y1"] for t in mo["tiles"]) == pytest.approx(lay.pod.root_y + st.mold_trim_mm)
    # keys and bolts mirror across the centreline and stay off the part
    for pts in (mo["keys"], mo["bolts"]):
        assert sorted(pts) == sorted((x, -y) for x, y in pts)
        for x, y in pts:
            assert lay.pod.z_out(x, min(abs(y), lay.pod.root_y)) is None


def test_glass_masses(lay):
    m = {n.split(":")[0]: g for n, g, _ in cad_molds.shell_masses(lay)}
    a = cad_molds.shell_areas(lay)
    assert 0.2 < a["shell_m2"] < 0.35
    assert 70 < m["glass shell"] < 130
    assert 0 < m["belly sandwich"] < 20


# --- recipe ---------------------------------------------------------------------------


def test_recipe_parts(recipe):
    names = {p["name"]: p for p in recipe.parts}
    for need in ("rib_root_R", "rib_root_L", "rib_inner_R", "rib_inner_L", "battery_tray", "hatch_front_frame",
                 "hatch_front_lid_frame", "hatch_rear_frame", "hatch_rear_lid_frame", "nose_ring", "nose_cap", "nacelle",
                 "camera_mount", "battery_stop"):
        assert names[need]["printed"], need
    for ref in ("pod_shell_glass", "pod_belly_core", "hatch_front_lid_glass", "strip_floor", "strip_roof"):
        assert not names[ref]["printed"], ref
    molds = [n for n in names if n.startswith("mold_")]
    assert len(molds) == 8 and all(names[n]["material"] == "PETG" for n in molds)
    assert not any(n.startswith(("pod_front", "pod_rear")) for n in names)


def test_fusion_v3_script_knows_every_op_and_reads_the_molded_recipe(recipe):
    src = FUSION_V3.read_text()
    compile(src, str(FUSION_V3), "exec")
    known = set(re.findall(r'op == "(\w+)"', src)) | set(re.findall(r'op in \(([^)]*)\)', src)[0].replace('"', "").replace(" ", "").split(","))
    used = {d["op"] for d in recipe.solids.values()}
    assert used <= known, used - known
    assert "manta_cad_molded.json" in src


def test_committed_molded_recipe_is_current(lay, recipe):
    f = ROOT / "cad" / "manta_cad_molded.json"
    now = json.dumps(cad.to_json(lay, recipe)["recipe"], sort_keys=True)
    assert now == json.dumps(json.loads(f.read_text())["recipe"], sort_keys=True), \
        "regenerate: python -m manta_mapper.cad --json cad/manta_cad_molded.json"


# --- meshes ---------------------------------------------------------------------------


def test_printed_parts_are_single_closed_solids_that_fit(recipe, built, lay):
    from manta_mapper import cad_mesh

    stats = cad_mesh.part_stats(recipe, built, lay.st)
    for n, s in stats.items():
        assert s["watertight"] and s["pieces"] == 1, n
        assert s["fits"], n


def test_molds_are_clear_of_the_part_and_of_each_other(recipe, built, lay):
    names = {p["name"]: p["solid"] for p in recipe.parts}
    oml = built["mold_oml"]
    tops = [built[s] for n, s in names.items() if n.startswith("mold_top")]
    bots = [built[s] for n, s in names.items() if n.startswith("mold_bot")]
    for t in tops + bots:
        assert (t ^ oml).volume() < 1.0  # mm^3: the mold face is the part's surface, nothing inside it
    for t in tops:
        for b in bots:
            assert (t ^ b).volume() < 1.0  # keys sit in sockets with clearance
    # the two halves and the part fill the mold block (no gap anywhere on the mold face)
    import manifold3d as m3

    mo = lay.molds
    block = m3.Manifold.cube((60.0, 60.0, mo["z_top"] - mo["z_bot"])).translate((150.0, 20.0, mo["z_bot"]))
    filled = m3.Manifold.batch_boolean([*tops, *bots, oml], m3.OpType.Add) ^ block
    assert filled.volume() == pytest.approx(block.volume(), rel=2e-3)


def test_molded_electronics_and_cg(lay, recipe):
    e = lay.electronics
    bad = [f"{c.name}: {c.value:.1f} {c.note}" for c in e.checks if not c.ok]
    assert not bad, bad
    assert e.cg["target"] <= e.cg["cg_x"] <= e.cg["target"] + 14
