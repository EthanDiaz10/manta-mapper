"""M2.7b: the BlueMark db120 Remote ID at its real size, pinned beside the battery in both pods (CAD v2.1 and v3.1),
with v2 and v3 kept regenerable byte for byte."""

import json
from pathlib import Path

import pytest

from manta_mapper import cad
from manta_mapper import electronics as E
from manta_mapper.structures import load_geometry

ROOT = Path(__file__).resolve().parents[1]
IT = ROOT / "cad" / "iterations"


@pytest.fixture(scope="module")
def geom():
    return load_geometry()


@pytest.fixture(scope="module")
def built(geom):
    """iteration -> (layout, recipe JSON)"""
    out = {}
    for name in ("v2", "v3", "v2.1", "v3.1"):
        lay = cad.closed_layout(geom, cad.iteration_settings(name))
        rec = cad.build_recipe(lay)
        out[name] = (lay, cad.to_json(lay, rec)["recipe"])
    return out


def _dump(r):
    return json.dumps(r, sort_keys=True)


def _recipe(path):
    return json.loads(path.read_text())["recipe"]


def test_defaults_are_the_db120_iterations():
    st = cad.CadSettings()
    assert (st.remote_id, st.hold_tray) == ("db120", True)
    assert cad.iteration_settings("v3.1") == st
    assert cad.iteration_settings("v2.1") == cad.CadSettings(build="printed")
    with pytest.raises(ValueError):
        cad.payload_specs(cad.CadSettings(remote_id="bogus"))


@pytest.mark.parametrize("name, files", [
    ("v2", [IT / "v2_printed_1p92m" / "manta_cad.json"]),
    ("v3", [IT / "v3_molded" / "manta_cad_molded.json"]),
    ("v2.1", [ROOT / "cad" / "manta_cad.json", IT / "v2_1_printed_rid" / "manta_cad.json"]),
    ("v3.1", [ROOT / "cad" / "manta_cad_molded.json", IT / "v3_1_molded_rid" / "manta_cad_molded.json"]),
])
def test_every_kept_iteration_regenerates_byte_for_byte(built, name, files):
    for f in files:
        assert _dump(built[name][1]) == _dump(_recipe(f)), f"{name}: {f}"


def _closure(solids, name, seen=None):
    """Every solid a solid is built from (its op tree), by name."""
    seen = set() if seen is None else seen
    if name in seen:
        return seen
    seen.add(name)

    def walk(o):
        if isinstance(o, str) and o in solids and o != name:
            _closure(solids, o, seen)
        elif isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(solids[name])
    return seen


@pytest.mark.parametrize("old, new", [("v2", "v2.1"), ("v3", "v3.1")])
def test_no_printed_part_or_mold_changes(built, old, new):
    """Only the electronics move: every printed part (shells, tray, hatches, molds...) is the same solid as before."""
    a, b = built[old][1], built[new][1]
    pa = {p["name"]: p for p in a["parts"] if p["printed"]}
    pb = {p["name"]: p for p in b["parts"] if p["printed"]}
    assert pa.keys() == pb.keys() and pa
    for n in pa:
        ca, cb = _closure(a["solids"], pa[n]["solid"]), _closure(b["solids"], pb[n]["solid"])
        assert {k: a["solids"][k] for k in ca} == {k: b["solids"][k] for k in cb}, n


@pytest.mark.parametrize("name", ["v2.1", "v3.1"])
def test_db120_pinned_beside_the_battery_at_full_size(built, name):
    lay = built[name][0]
    rid = next(p for p in lay.payload if p.name == "Remote ID")
    size = rid.hi - rid.lo
    assert tuple(round(float(v), 6) for v in size) == (38.0, 48.0, 28.0)  # turned: 38 mm along x
    assert 0.5 * (rid.lo[0] + rid.hi[0]) == pytest.approx(172.0)
    assert 0.5 * (rid.lo[1] + rid.hi[1]) == pytest.approx(-66.0)
    bat = next(p for p in lay.payload if p.name == "battery")
    assert rid.hi[1] < bat.lo[1]  # beside the pack, never under its travel
    pl = next(p for p in lay.electronics.placed if p.name == "elec_remote_id")
    assert pl.key == "remote_id_db120" and E.PARTS[pl.key].mass_g == 25


@pytest.mark.parametrize("name", ["v2.1", "v3.1"])
def test_every_check_passes_and_no_remote_id_lead(built, name):
    lay = built[name][0]
    bad = [c.name for c in [*lay.checks, *lay.electronics.checks] if not c.ok]
    assert not bad, bad
    routes = {r.name for r in lay.electronics.routes}
    assert "Remote ID lead" not in routes  # standalone: own battery and GPS
    assert "GPS lead" in routes


@pytest.mark.parametrize("old, new", [("v2", "v2.1"), ("v3", "v3.1")])
def test_tray_camera_and_hatches_stay_put(built, old, new):
    a, b = built[old][0], built[new][0]
    for k in ("x_min", "x_max"):
        assert a.battery[k] == pytest.approx(b.battery[k], abs=1e-9)
    assert a.tray == b.tray
    assert a.camera["x"] == pytest.approx(b.camera["x"]) and a.camera["window"] == b.camera["window"]
    assert [h["magnets"] for h in a.hatches] == [h["magnets"] for h in b.hatches]
    # the heavier module forward moves only the pack, aft inside the same tray
    assert b.battery["x_min"] <= b.battery["x"] <= b.battery["x_max"]
    assert b.battery["x"] > a.battery["x"]


def test_molded_cg_on_target_with_room_left(built):
    c = built["v3.1"][0].electronics.cg
    assert 261.0 <= c["cg_x"] <= 275.0
    assert c["travel_room"] >= 5.0


def test_fusion_folders_for_the_new_iterations():
    for folder, js in (("MantaMapperCAD_v2_1_rid", "manta_cad.json"), ("MantaMapperCAD_v3_1_rid", "manta_cad_molded.json")):
        f = ROOT / "cad" / "fusion" / folder / f"{folder}.py"
        src = f.read_text()
        compile(src, str(f), "exec")
        assert f'_LOCAL_JSON = os.path.join(HERE, "{js}")' in src
    for old in ("MantaMapperCAD/MantaMapperCAD.py", "MantaMapperCAD_v3_molded/MantaMapperCAD_v3_molded.py"):
        assert (ROOT / "cad" / "fusion" / old).exists()
