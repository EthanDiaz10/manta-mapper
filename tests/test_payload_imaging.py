"""M1.8 payload-driven centre body and M1.9 imaging margin: fast checks (no VLM runs)."""

import math
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("aerosandbox")

from manta_mapper import imaging as I  # noqa: E402
from manta_mapper import payload as PL  # noqa: E402
from manta_mapper import weights as W  # noqa: E402
from manta_mapper.geometry import (  # noqa: E402
    _load_airfoil,
    airfoil_max_thickness,
    baseline,
    split_key,
    thickened_key,
)
from manta_mapper.optimize import Settings, make_geometry  # noqa: E402
from manta_mapper.requirements import MissionRequirements  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
REQ = MissionRequirements.from_toml(ROOT / "config" / "mission.toml")


def test_thickened_section_keeps_camber_and_scales_thickness():
    assert thickened_key("mh78", 1.0) == "mh78"
    assert split_key(thickened_key("mh78", 1.3)) == ("mh78", 1.3)
    base, thick = _load_airfoil("mh78"), _load_airfoil("mh78*1.300")
    assert airfoil_max_thickness("mh78*1.300") == pytest.approx(1.3 * airfoil_max_thickness("mh78"), rel=0.01)
    x = np.linspace(0.05, 0.95, 10)
    assert np.allclose(base.local_camber(x), thick.local_camber(x), atol=5e-4)  # reflex kept


def test_default_settings_keep_old_designs_identical():
    """Pi Zero, MH 78 and no radio: the template is the plain geometry, so M1.6b results are unchanged."""
    assert Settings().template() == type(Settings().template())()
    g = baseline(REQ, 1.5)
    a = W.build_up(g, W.default_propulsion())
    b = W.build_up(g, W.default_propulsion(), W.BuildChoices(camera_kit="pi_zero", telemetry_radio=False))
    assert a.mass_kg() == b.mass_kg() and a.avionics_power_w == b.avionics_power_w


def test_kits_add_mass_and_power():
    g = baseline(REQ, 1.5)
    ps = W.default_propulsion()
    m = {k: W.build_up(g, ps, W.BuildChoices(camera_kit=k)) for k in ("pi_zero", "pi5", "kv260")}
    assert m["pi_zero"].mass_kg() < m["pi5"].mass_kg() < m["kv260"].mass_kg()
    assert m["pi_zero"].avionics_power_w < m["pi5"].avionics_power_w < m["kv260"].avionics_power_w
    sik = W.build_up(g, ps, W.BuildChoices(telemetry_radio=True))
    assert sik.mass_kg() > m["pi_zero"].mass_kg()


def test_thicker_centre_body_makes_room_for_the_kv260():
    import json

    x = json.loads(PL.OPT_JSON.read_text())["best"]["x"]
    thin = make_geometry(x, Settings(camera_kit="kv260").template())
    thick = make_geometry(x, Settings(camera_kit="kv260", pod_thickness_scale=1.6).template())
    assert thin.payload_fit()["floor_available_m2"] < thin.payload_fit()["floor_needed_m2"]  # today: no room
    assert thick.payload_fit()["fits"] and PL.board_room(thick, "kv260")["fits"]
    assert PL.board_room(thick, "kv260")["run_mm"] > PL.board_room(thin, "kv260")["run_mm"]


def test_resolution_numbers():
    assert I.ifov_rad(REQ) == pytest.approx(1.4e-6 / 4.74e-3)
    rows = I.altitude_cases(REQ)
    assert rows[0].altitude_m == pytest.approx(101.6, abs=0.1)  # 333 ft for 3 cm/px
    assert rows[2].gsd_nominal_cm == pytest.approx(3.6, abs=0.01)  # 400 ft
    assert rows[1].gsd_worst_cm == pytest.approx(3.0, abs=0.01)
    assert I.hyperfocal_m(REQ) < 10  # infinity focus is sharp at survey height
    assert 19 * I.SHUTTER_S / 0.03 < REQ.survey.max_blur_px


def test_dryden_and_vlos():
    sv, Lv, sw = I.dryden(101.6, 15 * I.KT)
    assert sw == pytest.approx(0.1 * 15 * I.KT)
    assert sv > sw and 200 < Lv < 330
    assert I.vlos_area_ha(1000) == pytest.approx(200)


def test_gust_rms_open_loop_reports_rates_only():
    """A 4-state (open-loop) model has no held bank or heading, so only rates come back."""
    lat = I.Lateral(A=np.diag([-1.0, -2.0, -3.0, -4.0]), B_ail=np.zeros(4), B_vg=np.array([0, 1.0, 0, 0]),
                    B_pg=np.zeros(4), V=14.0, span_m=1.9, derivs={})
    g = I.gust_rms(lat, lat.A, 100.0, 15 * I.KT)
    assert math.isnan(g.phi_deg)  # 4-state (open loop): bank not reported
    assert g.p_deg_s > 0
