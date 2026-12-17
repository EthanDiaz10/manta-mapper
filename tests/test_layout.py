"""M3.1 layout-first tool: the v5 Pi 5 layout packs and balances; the checks catch a clash."""
from dataclasses import replace

import pytest

from manta_mapper import layout as L
from manta_mapper.requirements import MissionRequirements

SPEC = "config/layout_v5.toml"


@pytest.fixture(scope="module")
def req():
    return MissionRequirements.from_toml("config/mission_v5.toml")


def test_v5_layout_fits_and_balances(req):
    r = L.run(L.load_spec(SPEC), req)
    bad = [c.name for c in r.checks if not c.ok]
    assert not bad, bad
    lo, hi = r.cg["band"]
    assert lo - 0.5 <= r.cg["cg_x"] <= hi


def test_overlap_is_caught(req):
    spec = L.load_spec(SPEC)
    pi = next(b for b in spec.blocks if b.name.startswith("Raspberry"))
    bat = next(b for b in spec.blocks if b.role == "battery")
    blocks = [replace(b, x=bat.x) if b is pi else b for b in spec.blocks]
    r = L.run(replace(spec, blocks=blocks), req)
    assert any(not c.ok and "Raspberry" in c.name and "battery" in c.name for c in r.checks)


def test_propulsion_set_is_v5_pick():
    p = L.propulsion_set(dict(L.DEFAULT_PROPULSION))
    assert (p.pack.series, p.pack.parallel, p.pack.cell.name) == (4, 1, "Molicel P45B")


def test_v5b_fits_with_forward_band(req):
    spec = L.load_spec("config/layout_v5b.toml")
    assert spec.np_shift_mm == -12.0
    r = L.run(spec, req)
    assert not [c.name for c in r.checks if not c.ok]
    assert r.cg["band"][0] == pytest.approx(L.run(L.load_spec(SPEC), req).cg["band"][0] - 12.0)
