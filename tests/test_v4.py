"""M1.10 (v4): payload-driven sizing options in the optimizer, the M1.10 catalogue and mission."""

import json
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("aerosandbox")
pytest.importorskip("scipy")

from manta_mapper import optimize as O  # noqa: E402
from manta_mapper import propulsion as P  # noqa: E402
from manta_mapper import weights as W  # noqa: E402
from manta_mapper.requirements import MissionRequirements  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
REQ4 = MissionRequirements.from_toml(ROOT / "config" / "mission_v4.toml")
V4 = O.Settings(camera_kit="pi5_bay", design_mass_kg=2.0, telemetry_radio=True, catalogue="m110",
                builds=("glass", "printed"), extra_variables=(O.POD_THICKNESS,),
                bound_overrides=(("pod_chord_m", 0.38, 0.60), ("pod_half_width_m", 0.085, 0.15)), **O.ROBUST)


def test_mission_v4_numbers():
    assert REQ4.survey.area_stretch_ha == 100.0 and REQ4.survey.area_min_ha == 50.0
    assert REQ4.limits.energy_design_margin == pytest.approx(1.15)
    assert REQ4.limits.battery_reserve == pytest.approx(0.30)


def test_default_settings_keep_the_old_variables():
    assert [v.name for v in O.variables()] == list(O.NAMES)
    assert P.catalogue() == (P.MOTORS, P.PROPS, P.PACKS, P.ESCS)


def test_v4_variables_round_trip_with_pod_thickness_and_wide_pod():
    vs = {v.name: v for v in O.variables(V4)}
    assert "pod_thickness_scale" in vs
    assert (vs["pod_chord_m"].lo, vs["pod_chord_m"].hi) == (0.38, 0.60)
    x = json.loads((ROOT / "docs" / "optimizer_v4_result.json").read_text())["best"]["x"]
    u = O.to_unit(x, V4)
    assert np.all((u >= 0) & (u <= 1))
    back = O.from_unit(u, V4)
    for k in vs:
        assert back[k] == pytest.approx(x[k])
    g = O.make_geometry(x, V4.template())
    assert "*" in g.pod_airfoil  # thickness-scaled MH 78


def test_m110_catalogue_adds_the_bigger_parts():
    motors, props, packs, escs = P.catalogue("m110")
    names = " ".join(m.name for m in motors)
    assert "2814" in names
    assert any("3S2P" in p.name for p in packs) and any("3S3P" in p.name for p in packs)
    assert max(e.max_current_a for e in escs) >= 60


def test_printed_build_is_heavier_than_glass():
    x = json.loads((ROOT / "docs" / "optimizer_v4_result.json").read_text())["best"]["x"]
    g = O.make_geometry(x, V4.template())
    ps = W.default_propulsion()
    glass = W.build_up(g, ps, V4.build("glass")).mass_kg()
    printed = W.build_up(g, ps, V4.build("printed")).mass_kg()
    assert printed > glass


def test_pi5_bay_is_kv260_sized_with_pi5_mass():
    kit = W.CAMERA_KITS["pi5_bay"]["computer"]
    assert sorted(kit.size_m) == sorted((0.119, 0.140, 0.036))
    assert kit.mass_kg == pytest.approx(W.CAMERA_KITS["pi5"]["computer"].mass_kg)
