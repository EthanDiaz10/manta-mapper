"""Full-size print pack for the v6 printed test-build pod: per-part STLs in print orientation, bed plates and a
settings sheet, made from the same model as `cad_v6.py --build printed`.

    python tools/v6_print_pack.py   ->  cad/v6_printed/print_pack/

Print fits are applied here (not in the design model): a sliding clearance on the spigot laps and an oversize bore in
the inner ribs for the 16 mm carbon sleeve. Wing panels, elevons and fins are hot-wired EPP (see wing_guide/), and the
belly skid is EPP + HDPE, so they are not in the pack.
"""

from __future__ import annotations

import dataclasses as dc
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))

import cad_v6 as cv  # noqa: E402
import cadquery as cq  # noqa: E402
from export_v6_step import cylinder  # noqa: E402
from manta_mapper import layout as L  # noqa: E402
from manta_mapper.cad import CadSettings, PodShape, _section_mid  # noqa: E402
from manta_mapper.requirements import MissionRequirements as M  # noqa: E402
from v6_scale_model import _orient, _pack, _plate_png, safe  # noqa: E402

BED = 250.0  # fits both the K2 Pro (300 mm) and a Bambu X1 Carbon (256 mm)

OUT = ROOT / "cad/v6_printed/print_pack"
SPIGOT_CLEAR = 0.2  # mm, glue gap on each spigot lap (the design model has 0)
RIB_BORE_CLEAR = 0.4  # mm over the 16 mm sleeve OD

#: (part prefix, material, plate)
PARTS = [("pod section front L", "LW-ASA", "A_front_sections_LW-ASA"),
         ("pod section front R", "LW-ASA", "A_front_sections_LW-ASA"),
         ("pod section rear L", "LW-ASA", "B_rear_sections_LW-ASA"),
         ("pod section rear R", "LW-ASA", "B_rear_sections_LW-ASA"),
         ("hatch lid", "LW-ASA", "C1_hatch_lid_LW-ASA"), ("hatch landing ring", "LW-ASA", "C2_hatch_ring_LW-ASA"),
         ("nose cap L", "TPU", "D_nose_cap_TPU"), ("nose cap R", "TPU", "D_nose_cap_TPU"),
         ("inner rib", "PETG", "E_small_parts_PETG"), ("pack rail", "PETG", "E_small_parts_PETG"),
         ("deck post", "PETG", "E_small_parts_PETG")]


def build():
    cv.BUILD = "printed"
    spec_path, _ = cv.BUILDS["printed"]
    cv.C = dc.replace(cv.V6Cad(), build="printed", spigot_clear_mm=SPIGOT_CLEAR)
    req = M.from_toml(cv.MISSION)
    spec = L.load_spec(spec_path)
    geom = L.make_geom(spec.design)
    lay = L.run(spec, req)
    pod = PodShape(geom, CadSettings(n_airfoil=cv.N_AF))
    p0 = _section_mid(geom, 0.0, geom.spar_chord_fraction)
    p1 = _section_mid(geom, 1.0, geom.spar_chord_fraction)
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    m = cv.Model()
    cv.build_pod(m, geom, lay, pod, (p0, d))
    # rib bores opened up for the sleeve
    for p in m.parts:
        if p.name.startswith("inner rib"):
            side = -1 if p.name.endswith("L") else 1
            a = (p0 + (cv.C.sleeve_from - 10) * d) * [1, side, 1]
            b = (p0 + (cv.C.sleeve_from + 20) * d) * [1, side, 1]
            p.shape = p.shape.cut(cylinder(a, b, cv.C.sleeve_od + RIB_BORE_CLEAR, 0)).clean()
    # trim overlaps that are glue laps in the model but would stop printed parts going together
    part = {p.name: p for p in m.parts}
    secs = [n for n in part if n.startswith("pod section")]

    def cut_by(name, others):
        sh = part[name].shape
        for o in others:
            sh = sh.cut(part[o].shape)
        part[name].shape = cv._clean(sh)

    cut_by("pod section front R", ["pod section front L"])
    for n in [n for n in part if n.startswith(("hatch landing ring", "deck post", "pack rail"))]:
        cut_by(n, secs)
    return m


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "stl").mkdir(exist_ok=True)
    (OUT / "plates").mkdir(exist_ok=True)
    m = build()
    rows, plates = [], {}
    for p in m.parts:
        hit = next((x for x in PARTS if p.name.startswith(x[0])), None)
        if hit is None:
            continue
        _, mat, plate = hit
        s = _orient(p.name, p.shape)
        bb = s.BoundingBox()
        s = s.translate(cq.Vector(-bb.xmin, -bb.ymin, -bb.zmin))
        bb = s.BoundingBox()
        stem = safe(p.name)
        cq.exporters.export(s, str(OUT / "stl" / f"{stem}.stl"), tolerance=0.05, angularTolerance=0.1)
        rho = cv.MATERIALS.get(mat, (1.0,))[0] if mat in cv.MATERIALS else {"TPU": 1.2, "PETG": 1.27}[mat]
        rows.append(dict(part=p.name, file=f"stl/{stem}.stl", material=mat, plate=plate,
                         size_mm=[round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)],
                         volume_cm3=round(s.Volume() / 1000, 1), est_mass_g=round(s.Volume() / 1000 * rho, 1),
                         fits_bed=bool(bb.xlen <= BED and bb.ylen <= BED and bb.zlen <= BED), valid=bool(s.isValid())))
        plates.setdefault(plate, []).append((p.name, s))
    summary = {}
    for pname, items in plates.items():
        placed = _pack(items, bed=BED)
        comp = cq.Compound.makeCompound([s for _, s in placed])
        bb = comp.BoundingBox()
        assert bb.xmax <= BED + 0.5 and bb.ymax <= BED + 0.5 and bb.zmax <= BED, pname
        with open(OUT / "plates" / f"{pname}.3mf", "wb") as f:
            from cadquery.occ_impl.exporters.threemf import ThreeMFWriter
            ThreeMFWriter(comp, 0.05, 0.1).write3mf(f)
        cq.exporters.export(comp, str(OUT / "plates" / f"{pname}.stl"), tolerance=0.05, angularTolerance=0.1)
        summary[pname] = dict(parts=[n for n, _ in placed], footprint_mm=[round(bb.xlen), round(bb.ylen)],
                              height_mm=round(bb.zlen))
    _plate_png(OUT / "plates", summary)
    (OUT / "parts.json").write_text(json.dumps(dict(parts=rows, plates=summary), indent=1))
    for r in rows:
        print(f"{r['part']:40s} {r['material']:7s} {r['size_mm']}  {r['est_mass_g']:6.1f} g  "
              f"{'fits' if r['fits_bed'] else 'TOO BIG'}  {'ok' if r['valid'] else 'INVALID'}")
    for k, v in summary.items():
        print(k, v["footprint_mm"], v["height_mm"], len(v["parts"]))


if __name__ == "__main__":
    main()
