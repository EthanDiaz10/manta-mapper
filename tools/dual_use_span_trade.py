"""M4.1 dual-use span trade: one airframe, two setups (mapper = hand launch, fire = catapult).

For each span the pod is kept (same parts) and the outer panels scale (span, root chord, fin length by
span / 1.80 m). Each span is checked twice with the full analysis chain (optimize.evaluate, full VLM):
  * mapper: config/mission_v5.toml at the 1.8 kg design mass, catalogue m31 (stall limit 9.0 m/s);
  * fire: config/mission_fire.toml at the design mass where the model stall reaches FIRE_STALL, catalogue m41;
and the spar (structures.run) at the fire mass with a 10 m/s plume gust and a 15 m/s catapult.
Sensor room = 85 % of the fire design mass - fire as-built mass without sensors (the as-built rule).

Run from the repo root: python tools/dual_use_span_trade.py 2.0   (one span per process; writes docs/dual_use/)
"""
import json
import sys
from pathlib import Path

from manta_mapper import layout as L
from manta_mapper import optimize as O
from manta_mapper import structures as S
from manta_mapper.requirements import MissionRequirements as M

FIRE_STALL = 11.0  # model m/s: 0.5 m/s inside the 11.5 catapult limit (robust margin)
MAPPER_MASS = 1.8
OUT = Path("docs/dual_use")


def design(span: float) -> dict:
    d = dict(L.load_spec("config/layout_v5.toml").design)
    k = span / d["span_m"]
    for n in ("span_m", "root_chord_m", "fin_length_m"):
        d[n] = d[n] * k
    return d


def settings(mass: float, cat: str) -> O.Settings:
    return O.Settings(design_mass_kg=mass, camera_kit="pi5", telemetry_radio=True, pod_thickness_scale=1.6,
                      catalogue=cat, fidelity="full", extra_variables=(O.POD_THICKNESS,), builds=("glass", "printed"))


def summary(ev) -> dict:
    keep = ("stall_speed_m_s", "dutch_roll_damping", "spiral_rate_per_s", "short_period_damping", "mass_built_kg",
            "wing_loading_kg_m2", "cruise_elevon_sm5_deg", "cruise_elevon_sm10_deg", "tip_stall_margin", "cn_beta",
            "window_low_m_s", "propulsion_fails")
    return dict(error=ev.error, propulsion=str(ev.propulsion), feasible=ev.feasible,
                metrics={k: float(ev.metrics[k]) for k in keep if k in ev.metrics},
                failed=[f"{k}: {c[0]:.3f} vs {c[1]:.3f}" for k, c in ev.constraints.items() if c[3] > 0])


def run(span: float) -> dict:
    x = design(span)
    x["pod_thickness_scale"] = 1.6
    mapper = O.evaluate(x, M.from_toml("config/mission_v5.toml"), settings(MAPPER_MASS, "m31"))
    vs = mapper.metrics["stall_speed_m_s"]
    m_fire = round(MAPPER_MASS * (FIRE_STALL / vs) ** 2, 2)
    fire_req = M.from_toml("config/mission_fire.toml")
    fire = O.evaluate(x, fire_req, settings(m_fire, "m41"))
    geom = L.make_geom(x)
    ls = S.LoadSettings(design_mass_kg=m_fire, gust_c_m_s=10.0, v_cruise_fast_m_s=20.0, v_dive_m_s=32.0,
                        cat_release_m_s=15.0, cat_stroke_m=2.3)
    try:
        sp = S.to_json(S.run(fire_req, geom, ls, progress=lambda *a: None))
        spar = dict(layout=[s["tube"] for s in sp["spar"]], mass_g=sp["spar_mass_g_both"],
                    checks={c["name"]: [c["value"], c["limit"], c["ok"]] for c in sp["checks"]})
    except RuntimeError as e:
        spar = dict(error=str(e))
    built_fire = fire.metrics.get("mass_built_kg", float("nan"))
    return dict(span_m=span, area_m2=float(geom.area_m2) if hasattr(geom, "area_m2") else None,
                mapper=summary(mapper), fire_design_mass_kg=m_fire, fire=summary(fire),
                sensor_room_kg=round(0.85 * m_fire - built_fire, 3), spar=spar)


if __name__ == "__main__":
    span = float(sys.argv[1])
    OUT.mkdir(parents=True, exist_ok=True)
    r = run(span)
    (OUT / f"span_{span:.2f}.json").write_text(json.dumps(r, indent=1, default=str))
    print(json.dumps(r, indent=1, default=str))
