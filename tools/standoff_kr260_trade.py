"""M5.0 standoff fire + mapper direction (2026-12-14): can the airframe carry the AMD KR260 kit in flight?

Direction decided with the advisor: crown fire / in-plume sensing is out. The aircraft observes fire from
outside (prescribed burns, local weed burns, perimeter mapping) with the KR260 + IMX547 vision kit and a
small thermal camera, and keeps the original mapping job. So the heavy catapult "fire setup" with ~0.75-1 kg
of in-situ sensors is no longer needed; the question is whether ONE hand-launched aircraft can carry the
KR260 kit and still fly the 100 ha mapping mission.

For each (span, kit) the design mass is iterated to the as-built rule (built <= 85 % of design), then the
full analysis chain runs (optimize.evaluate, full VLM, catalogue m41 so 4S2P packs are allowed). The mapper
mission (config/mission_v5.toml: hand launch, 20 % reserve, 15 % energy margin, 100 ha) is the requirement.

Run from the repo root: python tools/standoff_kr260_trade.py 2.0 kr260 [pod_thickness_scale]   (one case per process; writes docs/standoff/)
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import dual_use_span_trade as D  # noqa: E402

from manta_mapper import optimize as O  # noqa: E402
from manta_mapper.requirements import MissionRequirements as M  # noqa: E402

OUT = Path("docs/standoff")
HAND_LAUNCH_ROBUST = 8.8  # m/s, Ethan's robust hand-launch stall target (limit 9.0 in mission_v5.toml)


def settings(mass: float, kit: str, pod: float = 1.6) -> O.Settings:
    import dataclasses
    return dataclasses.replace(D.settings(mass, "m41"), camera_kit=kit, pod_thickness_scale=pod)


def run(span: float, kit: str, pod: float = 1.6) -> dict:
    x = D.design(span)
    x["pod_thickness_scale"] = pod
    req = M.from_toml("config/mission_v5.toml")
    mass, hist = 1.8, []
    for _ in range(4):
        ev = O.evaluate(x, req, settings(mass, kit, pod))
        built = ev.metrics.get("mass_built_kg", float("nan"))
        hist.append(dict(design_mass_kg=mass, built_kg=round(built, 3)))
        need = math.ceil(built / 0.85 * 20) / 20  # next 50 g step that satisfies the as-built rule
        if need <= mass + 1e-9:
            break
        mass = need
    out = D.summary(ev)
    out["metrics"].update({k: float(ev.metrics[k]) for k in ("cruise_power_w", "mass_built_glass_kg",
                           "mass_built_printed_kg", "ballast_kg", "cost_usd") if k in ev.metrics})
    return dict(span_m=span, kit=kit, pod_thickness_scale=pod, design_mass_kg=mass, iterations=hist,
                hand_launch_ok=out["metrics"].get("stall_speed_m_s", 99) <= HAND_LAUNCH_ROBUST, result=out)


if __name__ == "__main__":
    span, kit = float(sys.argv[1]), sys.argv[2]
    pod = float(sys.argv[3]) if len(sys.argv) > 3 else 1.6
    OUT.mkdir(parents=True, exist_ok=True)
    r = run(span, kit, pod)
    tag = "" if pod == 1.6 else f"_pod{pod:.1f}"
    (OUT / f"span_{span:.2f}_{kit}{tag}.json").write_text(json.dumps(r, indent=1, default=str))
    print(json.dumps(r, indent=1, default=str))
