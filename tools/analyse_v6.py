"""M6 analysis pass on the v6 layout (2026-12-14): the analysis chain run on the layout-first pod, not a search.

1. layout fit + CG (config/layout_v6.toml), as-built mass from the layout;
2. design mass = as-built / 0.85, rounded up to 50 g (Ethan's as-built rule);
3. optimize.evaluate at that mass (stall, trim, Dutch roll, spiral, tip stall, fit) against config/mission_v6.toml;
4. the layout's FIXED propulsion set (bought up front for add-ons) checked at that mass and at 3.5 kg (future add-ons);
5. spar sizing at 3.5 kg with a 10 m/s gust and a 15 m/s launch.

Run from the repo root: python tools/analyse_v6.py [layout.toml] (writes docs/v6/analysis_v6.json + .txt)
"""
import dataclasses
import json
import math
import sys
from pathlib import Path

import numpy as np

from manta_mapper import aero as A
from manta_mapper import layout as L
from manta_mapper import optimize as O
from manta_mapper import propulsion as P
from manta_mapper import structures as S
from manta_mapper import weights as W
from manta_mapper.requirements import MissionRequirements as M

MISSION = "config/mission_v6.toml"
FUTURE_MASS = 3.5
OUT = Path("docs/v6")


def settings(spec, mass):
    return O.Settings(design_mass_kg=mass, camera_kit=spec.camera_kit, telemetry_radio=spec.telemetry_radio,
                      pod_thickness_scale=spec.design["pod_thickness_scale"], catalogue=spec.propulsion["catalogue"],
                      fidelity="full", extra_variables=(O.POD_THICKNESS,), builds=("glass", "printed"))


def fixed_propulsion(spec, x, req, mass, stall):
    g = L.make_geom(spec.design)
    fl = A.cruise_flight(req)
    model = A.longitudinal_model(g, fl)
    x75 = model.cg_for_static_margin(0.075)
    pts = A.trimmed_polar(g, model, x75, fl, mass, np.linspace(max(1.1 * stall, 9.0), 24.0, 13))
    polar = P.QuadraticPolar.fit([p.cl for p in pts], [p.cd for p in pts])
    av = W.build_up(g, W.default_propulsion(), dataclasses.replace(settings(spec, mass)).build()).avionics_power_w
    cond = P.conditions(req, mass, g.reference_area_m2, stall, av)
    perf = P.evaluate(L.propulsion_set(spec.propulsion), cond, req, polar)
    return dict(mass_kg=mass, avionics_w=round(av, 1), feasible=perf.feasible,
                cruise_power_w=round(perf.cruise.electrical_power_w, 1), static_tw=round(perf.static_thrust_to_weight, 2),
                climb_m_s=round(perf.climb_rate_m_s, 2), top_speed_m_s=round(perf.top_speed_m_s, 1),
                checks={k: [bool(ok), msg] for k, (ok, msg) in perf.checks.items()})


def main(path="config/layout_v6.toml"):
    req = M.from_toml(MISSION)
    spec = L.load_spec(path)
    lay = L.run(spec, req)
    built = lay.cg["mass_g"] / 1000
    mass = math.ceil(built / 0.85 * 20) / 20
    x = dict(spec.design)
    ev = O.evaluate(x, req, settings(spec, mass))
    keep = ("stall_speed_m_s", "dutch_roll_damping", "spiral_rate_per_s", "short_period_damping", "tip_stall_margin",
            "cn_beta", "cruise_elevon_sm5_deg", "cruise_elevon_sm10_deg", "wing_loading_kg_m2", "window_low_m_s",
            "cruise_ld", "best_ld_model", "mass_built_glass_kg", "mass_built_printed_kg", "area_m2", "aspect_ratio")
    stall = float(ev.metrics["stall_speed_m_s"])
    today = fixed_propulsion(spec, x, req, mass, stall)
    stall_f = stall * math.sqrt(FUTURE_MASS / mass)
    future = fixed_propulsion(spec, x, req, FUTURE_MASS, stall_f)
    ls = S.LoadSettings(design_mass_kg=FUTURE_MASS, gust_c_m_s=10.0, v_cruise_fast_m_s=20.0, v_dive_m_s=32.0,
                        cat_release_m_s=15.0, cat_stroke_m=2.3)
    try:
        sp = S.to_json(S.run(req, L.make_geom(spec.design), ls, progress=lambda *a: None))
        spar = dict(layout=[s["tube"] for s in sp["spar"]], mass_g=sp["spar_mass_g_both"],
                    checks={c["name"]: [c["value"], c["limit"], bool(c["ok"])] for c in sp["checks"]})
    except RuntimeError as e:
        spar = dict(error=str(e))
    r = dict(layout=dict(name=spec.name, fits=lay.ok, built_layout_kg=round(built, 3), cg=lay.cg.get("cg_x"),
                         band=lay.cg.get("band"), failed=[c.name for c in lay.checks if not c.ok]),
             design_mass_kg=mass,
             evaluate=dict(metrics={k: float(ev.metrics[k]) for k in keep if k in ev.metrics},
                           failed=[f"{k}: {c[0]:.3f} vs {c[1]:.3f}" for k, c in ev.constraints.items() if c[3] > 0],
                           error=ev.error),
             propulsion_today=today, future_addons=dict(stall_est_m_s=round(stall_f, 2), propulsion=future), spar=spar)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "analysis_v6.json").write_text(json.dumps(r, indent=1, default=str))
    print(json.dumps(r, indent=1, default=str))


if __name__ == "__main__":
    main(*sys.argv[1:])
