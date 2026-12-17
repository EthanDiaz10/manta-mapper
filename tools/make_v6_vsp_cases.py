"""Write docs/design_v6_result.json: v6 baseline + two spiral-fix variants, in the optimizer-result format that
``python -m manta_mapper.vspaero prepare`` reads (finalists evaluated with the full chain at the v6 design mass).

Run from the repo root: python tools/make_v6_vsp_cases.py
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import analyse_v6 as V  # noqa: E402

from manta_mapper import layout as L  # noqa: E402
from manta_mapper import optimize as O  # noqa: E402
from manta_mapper.requirements import MissionRequirements as M  # noqa: E402

MASS = 2.65
VARIANTS = [("F1 v6 baseline", {}), ("F2 dihedral 2.0 deg", {"dihedral_deg": 2.0}), ("F3 fin droop 8 deg", {"fin_droop_deg": 8.0})]


def one(args):
    label, d = args
    spec = L.load_spec("config/layout_v6.toml")
    x = dict(spec.design, **d)
    ev = O.evaluate(x, M.from_toml(V.MISSION), V.settings(spec, MASS))
    return dict(label=label, x=x, feasible=ev.feasible, propulsion=str(ev.propulsion),
                metrics={k: float(v) for k, v in ev.metrics.items() if isinstance(v, (int, float))})


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex:
        fin = list(ex.map(one, VARIANTS))
    out = dict(milestone="M6 v6 (layout first); finalists = baseline + two spiral-fix variants for VSPAERO",
               settings=dict(design_mass_kg=MASS, mission=V.MISSION), best=fin[0], finalists=fin)
    Path("docs/design_v6_result.json").write_text(json.dumps(out, indent=1))
    for f in fin:
        m = f["metrics"]
        print(f["label"], {k: round(m[k], 4) for k in ("stall_speed_m_s", "dutch_roll_damping", "spiral_rate_per_s",
                                                         "np_pct_mac", "tip_strike_bank_deg", "fin_clearance_m")})
