"""Scaled desk model of the v6 printed test build, to rehearse how it goes together before printing full size.

    python tools/v6_scale_model.py            # 1:3 (750 mm span)
    python tools/v6_scale_model.py --scale 4  # 1:4

Same geometry as `cad_v6.py --build printed`, rebuilt so the scaled parts still print: the skin, spigot bands, sleeves
and ribs are thickened to real printable sizes (set in mm *at model scale*), the spigots get a sliding clearance, and
the carbon spar tubes become printed stepped rods. Everything is PLA/PETG; foam and carbon parts are printed solid.
Output: cad/v6_scale_1toN/ (stl/, assembled STEP, part list, render, README).
"""

from __future__ import annotations

import argparse
import dataclasses as dc
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))

import cadquery as cq  # noqa: E402

import cad_v6 as cv  # noqa: E402
from export_v6_step import cylinder  # noqa: E402
from manta_mapper import layout as L  # noqa: E402
from manta_mapper import structures as S  # noqa: E402
from manta_mapper.cad import CadSettings, PodShape, _section_mid  # noqa: E402
from manta_mapper.requirements import MissionRequirements as M  # noqa: E402

# printable minimums at MODEL scale (mm), 0.4 mm nozzle
WALL = 1.2  # pod skin: 3 perimeters
SPIGOT_T = 1.2
SPIGOT_CLEAR = 0.2  # sliding fit for the glued joints
SLEEVE_WALL = 1.2
RIB_T = 2.0
DECK_T = 1.2
ROD_CLEAR = 0.25  # printed spar rod under the scaled tube OD (bores are OD + 0.3 full size)

#: part name prefix -> (print as, file stem, count note)
PRINT = [("nose cap L", "PLA (TPU at full size)"), ("nose cap R", "PLA (TPU at full size)"),
         ("pod section front L", "PLA"), ("pod section front R", "PLA"), ("pod section rear L", "PLA"),
         ("pod section rear R", "PLA"), ("hatch lid", "PLA"), ("hatch landing ring", "PLA"),
         ("inner rib R", "PLA"), ("inner rib L", "PLA"), ("spar sleeve 16x14 R", "PLA (carbon at full size)"),
         ("spar sleeve 16x14 L", "PLA (carbon at full size)"),
         ("KR260 deck", "PLA (ply at full size)"), ("deck post", "PLA"),
         ("battery 4S2P", "PLA, dummy block"), ("KR260 mass dummy", "PLA, dummy plate"),
         ("wing panel R", "PLA, 2 walls + 10 % infill (EPP at full size)"),
         ("wing panel L", "PLA, 2 walls + 10 % infill (EPP at full size)"),
         ("elevon R", "PLA (EPP at full size)"), ("elevon L", "PLA (EPP at full size)"),
         ("fin R", "PLA (EPP at full size)"), ("fin L", "PLA (EPP at full size)"),
         ("motor SunnySky", "PLA, motor + spinner dummy"), ("spinner", "")]


def safe(name: str) -> str:
    return "".join(ch if ch.isalnum() else "_" for ch in name.replace("+", "p").replace("-", "m")).strip("_")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--scale", type=float, default=3.0, help="1:N, default 3")
    a = ap.parse_args(argv)
    n = a.scale
    k = 1.0 / n
    out = ROOT / f"cad/v6_scale_1to{n:g}"
    (out / "stl").mkdir(parents=True, exist_ok=True)

    # full-size build with the thin features thickened so they come out printable after scaling by 1/N
    cv.BUILD = "printed"
    spec_path, _ = cv.BUILDS["printed"]
    base = cv.V6Cad()
    cv.C = dc.replace(base, build="printed", sleeve_to=0.0, print_wall_mm=WALL * n, spigot_t_mm=SPIGOT_T * n,
                      spigot_clear_mm=SPIGOT_CLEAR * n, shell_mm=WALL * n, rib_t=max(base.rib_t, RIB_T * n),
                      sleeve_od=base.sleeve_id + 2 * SLEEVE_WALL * n,
                      deck_t=max(base.deck_t, DECK_T * n))
    req = M.from_toml(cv.MISSION)
    spec = L.load_spec(spec_path)
    geom = L.make_geom(spec.design)
    lay = L.run(spec, req)
    pod = PodShape(geom, CadSettings(n_airfoil=cv.N_AF))
    ls = S.LoadSettings(design_mass_kg=3.5, gust_c_m_s=10.0, v_cruise_fast_m_s=20.0, v_dive_m_s=32.0,
                        cat_release_m_s=15.0, cat_stroke_m=2.3)
    spar = S.to_json(S.run(req, geom, ls, progress=lambda *a: None))["spar"]
    p0 = _section_mid(geom, 0.0, geom.spar_chord_fraction)
    p1 = _section_mid(geom, 1.0, geom.spar_chord_fraction)
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    m = cv.Model()
    cv.build_pod(m, geom, lay, pod, (p0, d))
    cv.build_wing(m, geom, spar, (p0, d))
    cv.build_propulsion(m)
    cv.build_components(m, lay)

    # printed stepped spar rod per side (replaces the three carbon tubes)
    span_len = float(np.linalg.norm(p1 - p0))
    rods = {}
    for side, tag in ((1, "R"), (-1, "L")):
        segs = [cylinder(p0 + s["from_mm"] * d, p0 + min(s["to_mm"], span_len - 15.0) * d, s["od_mm"] - ROD_CLEAR * n, 0)
                for s in spar]
        rod = cv.fuse(*segs)
        rods[tag] = rod if side > 0 else cv.mirror(rod)

    # tidy overlaps that are harmless glue laps full size but would stop printed parts going together
    part = {p.name: p for p in m.parts}

    def cut_by(name, *others):
        sh = part[name].shape
        for o in others:
            sh = sh.cut(part[o].shape if isinstance(o, str) else o)
        part[name].shape = sh.clean()

    secs = [nm for nm in part if nm.startswith("pod section")]
    cut_by("pod section front R", "pod section front L")  # nose spigot vs centreline spigot corner
    ring = next(nm for nm in part if nm.startswith("hatch landing ring"))
    cut_by(ring, *secs)
    for nm in [nm for nm in part if nm.startswith(("deck post", "battery 4S2P"))]:
        cut_by(nm, *secs)
    for tag in ("R", "L"):  # sleeve end flush with the root face (its end is square to the swept spar)
        cut_by(f"spar sleeve 16x14 {tag}", f"wing panel {tag}")
    mot = next(nm for nm in part if nm.startswith("motor SunnySky"))
    spn = next(nm for nm in part if nm.startswith("spinner"))
    part[mot].shape = cv.fuse(part[mot].shape, part[spn].shape)

    shapes, rows = [], []
    for prefix, mat in PRINT:
        if prefix == "spinner":
            continue  # printed as one piece with the motor dummy
        for p in m.parts:
            if p.name.startswith(prefix):
                shapes.append((p.name, mat, p.shape))
    for tag, rod in rods.items():
        shapes.append((f"spar rod {tag} (stepped, replaces the 3 carbon tubes)", "PLA or PETG, print lying flat", rod))

    asm = cq.Assembly(name=f"manta_mapper_v6_scale_1to{n:g}")
    for i, (name, mat, shp) in enumerate(shapes):
        s = shp.scale(k)
        bb = s.BoundingBox()
        stem = f"{i + 1:02d}_{safe(name)}"
        cq.exporters.export(s, str(out / "stl" / f"{stem}.stl"), tolerance=0.02, angularTolerance=0.1)
        asm.add(s, name=stem)
        rows.append(dict(file=f"stl/{stem}.stl", part=name, print_as=mat, size_mm=[round(bb.xlen, 1), round(bb.ylen, 1),
                    round(bb.zlen, 1)], volume_cm3=round(s.Volume() / 1000.0, 2), valid=bool(s.isValid())))
    asm.save(str(out / f"manta_mapper_v6_scale_1to{n:g}.step"), exportType="STEP")
    allb = cq.Compound.makeCompound([r for _, _, r in shapes]).scale(k).BoundingBox()
    info = dict(scale=f"1:{n:g}", overall_mm=[round(allb.xlen, 1), round(allb.ylen, 1), round(allb.zlen, 1)],
                printable_minimums_mm=dict(skin=WALL, spigot=SPIGOT_T, spigot_clearance=SPIGOT_CLEAR, sleeve_wall=SLEEVE_WALL,
                                           rib=RIB_T, rod_clearance=ROD_CLEAR), parts=rows,
                largest_part_mm=max((r["size_mm"] for r in rows), key=lambda v: max(v)))
    (out / "parts.json").write_text(json.dumps(info, indent=1))
    print(json.dumps({kk: v for kk, v in info.items() if kk != "parts"}, indent=1))
    for r in rows:
        print(f"{r['file']:60s} {r['size_mm']}  {r['volume_cm3']:7.2f} cm3  {'ok' if r['valid'] else 'INVALID'}")
    render(shapes, k, out / f"manta_mapper_v6_scale_1to{n:g}.png", n)
    make_plates(shapes, k, out)
    make_shell_kit(shapes, k, out)
    return out, shapes, k


BED = 280.0  # K2 Pro usable (300 mm less 10 mm a side)
GAP = 6.0


FILL = 2.0  # mm under a curved part that is filled solid


def _level_and_shave(s: cq.Shape, shave: float = 0.3) -> cq.Shape:
    """Tilt a curved part (panel, elevon, fin) so the most of its bottom sits near the bed, then shave `shave` mm off
    the low side so the first layer is a solid patch instead of a line (the part then needs supports only at its
    edges)."""
    vs, _ = s.tessellate(0.05, 0.1)
    P = np.array([(v.x, v.y, v.z) for v in vs])
    c = P.mean(0)
    best = (-1, 0.0, 0.0)
    for ax in np.arange(-10.0, 10.01, 0.5):
        for ay in np.arange(-10.0, 10.01, 0.5):
            a, b = np.radians(ax), np.radians(ay)
            # z after rotating about X by ax then Y by ay (about the centroid)
            y1 = (P[:, 1] - c[1]) * np.cos(a) - (P[:, 2] - c[2]) * np.sin(a)
            z1 = (P[:, 1] - c[1]) * np.sin(a) + (P[:, 2] - c[2]) * np.cos(a)
            z2 = -(P[:, 0] - c[0]) * np.sin(b) + z1 * np.cos(b)
            n = int(np.sum(z2 < z2.min() + shave + 0.4))
            if n > best[0]:
                best = (n, ax, ay)
    o = cq.Vector(*c)
    r = s.rotate(o, o + cq.Vector(1, 0, 0), best[1]).rotate(o, o + cq.Vector(0, 1, 0), best[2])
    bb = r.BoundingBox()
    r = r.cut(cq.Solid.makeBox(bb.xlen + 20, bb.ylen + 20, shave, cq.Vector(bb.xmin - 10, bb.ymin - 10, bb.zmin))).clean()
    # fill the thin wedge under the part (bottom less than FILL mm above the bed) solid: too low for supports, so it
    # would otherwise print as sagging strands the nozzle snags. The section at FILL mm is extruded down to the bed.
    bb = r.BoundingBox()
    z = bb.zmin + FILL
    cut = r.intersect(cq.Solid.makeBox(bb.xlen + 20, bb.ylen + 20, 0.01, cq.Vector(bb.xmin - 10, bb.ymin - 10, z)))
    faces = [f for f in cut.Faces() if abs(f.Center().z - z) < 1e-3 and f.normalAt().z < -0.5]
    if faces:
        fill = cq.Compound.makeCompound([cq.Solid.extrudeLinear(f, cq.Vector(0, 0, -(z - bb.zmin))) for f in faces])
        r = r.fuse(fill).clean()
    return r


def _orient(name: str, s: cq.Shape) -> cq.Shape:
    """Turn a part (model scale, aircraft axes) to its print orientation: a flat cut face on the bed."""
    X, Y = cq.Vector(1, 0, 0), cq.Vector(0, 1, 0)
    o = cq.Vector(0, 0, 0)
    # wing panels and elevons print flat in their flying attitude (bottom down, ~12 mm tall): layers run along the
    # span so the panel is strong in bending, and nothing tall can be knocked over; tree supports under the bottom
    if name.startswith(("wing panel", "elevon", "fin")):
        return _level_and_shave(s)
    if name.startswith("inner rib"):
        return s.rotate(o, X, 90)  # flat
    if name.startswith("nose cap"):
        return s.rotate(o, Y, 90)  # its cut face down
    if name.startswith("pod section") and name.endswith("R"):
        return s.rotate(o, X, -90)  # flat outer end wall (where the panel root butts) down: least overhang
    if name.startswith("pod section") and name.endswith("L"):
        return s.rotate(o, X, 90)
    if name.startswith("spar rod"):
        bb = s.BoundingBox()
        d = np.array([bb.xlen, bb.ylen, 0.0])
        ax = np.cross([0, 0, 1], d)  # lay the rod flat: remove its dihedral tilt about a horizontal axis
        ang = float(np.degrees(np.arctan2(bb.zlen, np.linalg.norm(d))))
        s2 = s.rotate(o, cq.Vector(*ax), ang)
        return s2 if s2.BoundingBox().zlen < s.BoundingBox().zlen else s.rotate(o, cq.Vector(*ax), -ang)
    return s


def _pack(items, bed=BED, gap=GAP):
    """Shelf packing of (name, shape) footprints on one bed; returns placed shapes or raises if they don't fit."""
    items = sorted(items, key=lambda it: -it[1].BoundingBox().ylen)
    placed, x, y, row = [], 0.0, 0.0, 0.0
    for name, s in items:
        bb = s.BoundingBox()
        if bb.xlen > bb.ylen and bb.xlen > bed - x and bb.ylen <= bed - x and y + bb.xlen <= bed:
            s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 90)  # turn a long part to fit the row
            bb = s.BoundingBox()
        if x + bb.xlen > bed:
            x, y, row = 0.0, y + row + gap, 0.0
        if y + bb.ylen > bed or bb.xlen > bed:
            raise ValueError(f"{name} does not fit the plate")
        placed.append((name, s.translate(cq.Vector(x - bb.xmin, y - bb.ymin, -bb.zmin))))
        x += bb.xlen + gap
        row = max(row, bb.ylen)
    return placed


def make_plates(shapes, k, out: Path):
    from cadquery.occ_impl.exporters.threemf import ThreeMFWriter

    parts = [(nm, _orient(nm, s.scale(k))) for nm, _, s in shapes]
    # one STEP per part, in print orientation, sitting on z = 0 at the origin
    (out / "parts_step").mkdir(exist_ok=True)
    for i, (nm, s) in enumerate(parts):
        bb = s.BoundingBox()
        cq.exporters.export(s.translate(cq.Vector(-bb.xmin, -bb.ymin, -bb.zmin)),
                            str(out / "parts_step" / f"{i + 1:02d}_{safe(nm)}.step"))
    wing = ("wing panel", "elevon", "fin")
    pod = ("pod section", "nose cap", "hatch", "inner rib", "spar sleeve")
    plates = {"plate_1_pod": [p for p in parts if p[0].startswith(pod)],
              "plate_2_wing_R": [p for p in parts if p[0].startswith(wing) and p[0].endswith("R")],
              "plate_3_wing_L": [p for p in parts if p[0].startswith(wing) and p[0].endswith("L")],
              "plate_4_spar_rods_PETG": [p for p in parts if p[0].startswith("spar rod")],
              "plate_5_internals_optional": [p for p in parts if not p[0].startswith(pod + wing + ("spar rod",))]}
    (out / "plates").mkdir(exist_ok=True)
    summary = {}
    for pname, items in plates.items():
        if pname.startswith("plate_4"):  # 318 mm rods: lay them along the bed diagonal, side by side
            placed = []
            for i, (nm, s) in enumerate(items):
                bb = s.BoundingBox()
                ang = -float(np.degrees(np.arctan2(bb.ylen, bb.xlen))) * (1 if bb.ymax > 0 else -1)
                r = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), ang + 45.0)
                rb = r.BoundingBox()
                if rb.xlen > BED or rb.ylen > BED:
                    r = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), -ang + 45.0)
                    rb = r.BoundingBox()
                off = 14.0 * i
                placed.append((nm, r.translate(cq.Vector(BED / 2 - (rb.xmin + rb.xmax) / 2 + off,
                                                       BED / 2 - (rb.ymin + rb.ymax) / 2 - off, -rb.zmin))))
        elif "wing" in pname:  # panel, then the elevon beside it and the fin above the elevon
            by = {nm.split()[0] + " " + nm.split()[1] if nm.startswith("wing") else nm.split()[0]: (nm, sh) for nm, sh in items}
            pnl, elv, fin = by["wing panel"], by["elevon"], by["fin"]
            placed, x = [], 0.0
            for (nm, sh), (px, py) in ((pnl, (0.0, 0.0)), (elv, (None, 0.0)), (fin, (None, None))):
                bb = sh.BoundingBox()
                if px is None:
                    px = placed[0][1].BoundingBox().xmax + GAP
                if py is None:
                    py = placed[1][1].BoundingBox().ymax + GAP
                placed.append((nm, sh.translate(cq.Vector(px - bb.xmin, py - bb.ymin, -bb.zmin))))
        else:
            placed = _pack(items)
        comp = cq.Compound.makeCompound([s for _, s in placed])
        bb = comp.BoundingBox()
        assert bb.xmin > -0.5 and bb.ymin > -0.5 and bb.xmax < BED + 0.5 and bb.ymax < BED + 0.5 and bb.zmax < BED, pname
        with open(out / "plates" / f"{pname}.3mf", "wb") as f:
            ThreeMFWriter(comp, 0.02, 0.1).write3mf(f)
        cq.exporters.export(comp, str(out / "plates" / f"{pname}.stl"), tolerance=0.02, angularTolerance=0.1)
        summary[pname] = dict(parts=[nm for nm, _ in placed], footprint_mm=[round(bb.xlen), round(bb.ylen)],
                              height_mm=round(bb.zlen))
        print(pname, summary[pname]["footprint_mm"], summary[pname]["height_mm"], len(placed), "parts")
    (out / "plates" / "plates.json").write_text(json.dumps(summary, indent=1))
    _plate_png(plates_dir=out / "plates", summary=summary)


SHELL = ("nose cap", "pod section", "hatch lid", "hatch landing ring", "spar rod")
SPLIT = ("wing panel", "elevon", "fin")
CRADLED = ("nose cap", "hatch lid", "hatch landing ring")


def _mid_plane(s: cq.Shape) -> tuple[cq.Vector, np.ndarray]:
    """Centroid and unit normal (z > 0) of the mid-plane of a thin part: the plane of its two largest inertia axes."""
    c = s.Center()
    I = np.array(cq.Shape.matrixOfInertia(s))
    w, v = np.linalg.eigh(I)
    n = v[:, int(np.argmax(w))]  # largest moment of inertia is about the thickness axis
    return c, n if n[2] > 0 else -n


def _bed_down(s: cq.Shape, n: np.ndarray) -> cq.Shape:
    """Rotate so the direction `n` points straight down (-z), then sit the part on z = 0."""
    a = np.cross(n, [0.0, 0.0, -1.0])
    sa, ca = np.linalg.norm(a), float(np.dot(n, [0.0, 0.0, -1.0]))
    if sa > 1e-9:
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(*(a / sa)), float(np.degrees(np.arctan2(sa, ca))))
    elif ca < 0:
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180)
    bb = s.BoundingBox()
    return s.translate(cq.Vector(-bb.xmin, -bb.ymin, -bb.zmin))


def _fit_bed(s: cq.Shape, bed: float = 250.0) -> cq.Shape:
    """Turn a part about z to the smallest square footprint, so long panels fit a 250 mm bed diagonally."""
    best = None
    for ang in np.arange(0.0, 180.0, 2.5):
        r = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), float(ang))
        bb = r.BoundingBox()
        if best is None or max(bb.xlen, bb.ylen) < best[0]:
            best = (max(bb.xlen, bb.ylen), r)
    bb = best[1].BoundingBox()
    return best[1].translate(cq.Vector(-bb.xmin, -bb.ymin, -bb.zmin))


def split_true_airfoil(s: cq.Shape) -> tuple[cq.Shape, cq.Shape]:
    """Cut a wing panel, elevon or fin on its mid-plane into an upper and a lower half that keep the true airfoil.
    Each half prints with its flat cut face on the bed (no supports, no flattened underside); the halves glue back
    together, and the spar bore becomes two half-channels that line them up on the spar."""
    c, n = _mid_plane(s)
    big = 4 * max(s.BoundingBox().xlen, s.BoundingBox().ylen, s.BoundingBox().zlen)
    pl = cq.Plane(origin=c, xDir=cq.Vector(*np.cross(n, [1.0, 0, 0] if abs(n[0]) < 0.9 else [0, 1.0, 0])), normal=cq.Vector(*n))
    up = cq.Workplane(pl).rect(big, big).extrude(big).val()
    top, bot = s.intersect(up).clean(), s.cut(up).clean()
    return _fit_bed(_bed_down(top, -n)), _fit_bed(_bed_down(bot, n))  # cut face (normal -n / +n) down


CRADLE_GAP = 0.2  # mm, the slicer's support z-gap: the wing lifts off the cradle after printing
CRADLE_MIN = 0.8  # mm, cradle under the lowest point of the wing


def _level(s: cq.Shape) -> cq.Shape:
    """`_level_and_shave` without the shave/fill: the tilt that puts most of the lower surface near the bed."""
    vs, _ = s.tessellate(0.05, 0.1)
    P = np.array([(v.x, v.y, v.z) for v in vs])
    c = P.mean(0)
    best = (-1, 0.0, 0.0)
    for ax in np.arange(-10.0, 10.01, 0.5):
        for ay in np.arange(-10.0, 10.01, 0.5):
            a, b = np.radians(ax), np.radians(ay)
            y1 = (P[:, 1] - c[1]) * np.cos(a) - (P[:, 2] - c[2]) * np.sin(a)
            z1 = (P[:, 1] - c[1]) * np.sin(a) + (P[:, 2] - c[2]) * np.cos(a)
            z2 = -(P[:, 0] - c[0]) * np.sin(b) + z1 * np.cos(b)
            n = int(np.sum(z2 < z2.min() + 0.7))
            if n > best[0]:
                best = (n, ax, ay)
    o = cq.Vector(*c)
    return s.rotate(o, o + cq.Vector(1, 0, 0), best[1]).rotate(o, o + cq.Vector(0, 1, 0), best[2])


def cradle_mesh(T: np.ndarray, cell: float = 1.0, sub: int = 2, min_h: float = 0.4) -> np.ndarray:
    """Height-field print cradle for a part placed on the bed (triangles T, (n, 3, 3)): flat on the bed, its top
    CRADLE_GAP under every downward-facing surface the part has over open air (like a support interface, with no
    trees to pick off). Cells where the part already sits on the bed, or lower than `min_h`, are left empty.
    Corners take the lowest neighbouring cell, so the top never rises into the part. Returns triangles."""
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]
    T = T[n < 0]  # faces looking down
    hi = T[:, :, :2].max(axis=(0, 1))
    nx, ny = int(np.ceil(hi[0] / cell)) + 2, int(np.ceil(hi[1] / cell)) + 2
    d = cell / sub  # lowest part z on a fine sample grid, then the minimum per cradle cell
    zs = np.full((nx * sub, ny * sub), np.inf)
    for t in T:
        (x0, y0), (x1, y1) = t[:, :2].min(0), t[:, :2].max(0)
        i0, i1, j0, j1 = int(np.floor(x0 / d)), int(np.ceil(x1 / d)), int(np.floor(y0 / d)), int(np.ceil(y1 / d))
        i0, j0 = max(i0, 0), max(j0, 0)
        gx, gy = np.meshgrid((np.arange(i0, i1 + 1) + 0.5) * d, (np.arange(j0, j1 + 1) + 0.5) * d, indexing="ij")
        a, b2, c = t
        den = (b2[1] - c[1]) * (a[0] - c[0]) + (c[0] - b2[0]) * (a[1] - c[1])
        if abs(den) < 1e-12:
            continue
        l1 = ((b2[1] - c[1]) * (gx - c[0]) + (c[0] - b2[0]) * (gy - c[1])) / den
        l2 = ((c[1] - a[1]) * (gx - c[0]) + (a[0] - c[0]) * (gy - c[1])) / den
        l3 = 1 - l1 - l2
        inside = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6)
        z = l1 * a[2] + l2 * b2[2] + l3 * c[2]
        sl = zs[i0:i1 + 1, j0:j1 + 1]
        zz = np.where(inside, z, np.inf)[: sl.shape[0], : sl.shape[1]]
        np.minimum(sl, zz, out=sl)
    h = zs.reshape(nx, sub, ny, sub).min(axis=(1, 3)) - CRADLE_GAP  # cell height
    ok = np.isfinite(h) & (h >= min_h)
    hp = np.pad(np.where(ok, h, np.inf), 1, constant_values=np.inf)
    hv = np.minimum.reduce([hp[:-1, :-1], hp[1:, :-1], hp[:-1, 1:], hp[1:, 1:]])
    # a corner shared with an empty cell (part on the bed there) would drop to that cell: use the cell's own height
    tri = []
    for i, j in zip(*np.nonzero(ok)):
        x0, x1, y0, y1 = i * cell, (i + 1) * cell, j * cell, (j + 1) * cell
        hc = [hv[i, j], hv[i + 1, j], hv[i + 1, j + 1], hv[i, j + 1]]
        hc = [min(v, h[i, j]) if np.isfinite(v) else h[i, j] for v in hc]
        q = [(x0, y0, hc[0]), (x1, y0, hc[1]), (x1, y1, hc[2]), (x0, y1, hc[3])]
        tri += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]  # top, facing up
        b = [(x, y, 0.0) for x, y, _ in q]
        tri += [(b[0], b[2], b[1]), (b[0], b[3], b[2])]  # bottom, facing down
        for (di, dj), (k0, k1) in (((0, -1), (0, 1)), ((1, 0), (1, 2)), ((0, 1), (2, 3)), ((-1, 0), (3, 0))):
            ii, jj = i + di, j + dj
            if 0 <= ii < nx and 0 <= jj < ny and ok[ii, jj]:
                continue
            tri += [(b[k0], b[k1], q[k1]), (b[k0], q[k1], q[k0])]  # wall, facing out
    return np.array(tri, dtype=float).reshape(-1, 3, 3)


def _tri(s: cq.Shape) -> np.ndarray:
    vs, tris = s.tessellate(0.02, 0.1)
    P = np.array([(v.x, v.y, v.z) for v in vs])
    return P[np.array(tris)]


def wing_on_cradle(s: cq.Shape):
    """True-shape wing panel lying lower surface down, raised onto a print cradle so no part of the twisted
    (washed-out) panel prints in mid-air. Returns (wing, cradle triangles)."""
    w = _fit_bed(_level(s)).translate(cq.Vector(0, 0, CRADLE_MIN + CRADLE_GAP))
    return w, cradle_mesh(_tri(w))


def _write_stl(path: Path, tri: np.ndarray):
    import struct

    tri = np.asarray(tri, dtype=np.float32)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    rec = np.zeros(len(tri), dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    rec["n"], rec["v"] = n, tri.reshape(-1, 9)
    with open(path, "wb") as f:
        f.write(b"manta mapper".ljust(80, b" ") + struct.pack("<I", len(tri)) + rec.tobytes())


def _clean(s):
    try:
        return s.clean()
    except Exception:
        return s


def make_shell_kit(shapes, k, out: Path):
    """Outer shell only (no internals), for assembly practice and the wind tunnel: pod shell, true-airfoil wing /
    elevon / fin halves, spar rods. One STL + STEP per part, each in print orientation on z = 0."""
    d = out / "shell_kit"
    for sub in ("stl", "step"):
        (d / sub).mkdir(parents=True, exist_ok=True)
        for f in (d / sub).glob("*"):
            f.unlink()
    items, cradles = [], {}
    for nm, _, sh in shapes:
        s = sh.scale(k)
        if nm.startswith("wing panel"):
            w, cr = wing_on_cradle(s)
            items.append((f"{nm} true airfoil", w))
            cradles[len(items)] = cr
        elif nm.startswith(SPLIT):
            top, bot = split_true_airfoil(s)
            items += [(f"{nm} top half", top), (f"{nm} bottom half", bot)]
        elif nm.startswith(SHELL):
            o = _fit_bed(_orient(nm, s))
            items.append((nm, o))
            if nm.startswith(CRADLED):  # domed shells: cradle under the inside instead of tree supports
                cradles[len(items)] = cradle_mesh(_tri(o))
    rows = []
    for i, (nm, s) in enumerate(items):
        stem = f"{i + 1:02d}_{safe(nm)}"
        cq.exporters.export(s, str(d / "stl" / f"{stem}.stl"), tolerance=0.02, angularTolerance=0.1)
        cq.exporters.export(s, str(d / "step" / f"{stem}.step"))
        if i + 1 in cradles:  # wing + cradle as one STL (two bodies, keep together in the slicer), cradle alone too
            cr = cradles[i + 1]
            _write_stl(d / "stl" / f"{stem}_cradle_only.stl", cr)
            _write_stl(d / "stl" / f"{stem}.stl", np.vstack([_read_stl(d / "stl" / f"{stem}.stl"), cr]))
            print(f"   cradle {len(cr)} triangles, top {cr[:, :, 2].max():.1f} mm")
        bb = s.BoundingBox()
        rows.append(dict(file=stem, size_mm=[round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)],
                         solids=len(s.Solids()), valid=bool(s.isValid()), fits_250=bool(max(bb.xlen, bb.ylen) <= 250)))
        print(f"{stem:60s} {rows[-1]['size_mm']} solids={rows[-1]['solids']} valid={rows[-1]['valid']}")
    (d / "shell_kit.json").write_text(json.dumps(rows, indent=1))
    return rows


def _plate_png(plates_dir: Path, summary):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    fig, axs = plt.subplots(1, len(summary), figsize=(4.6 * len(summary), 5.2))
    for ax, pname in zip(axs, summary):
        tri = _read_stl(plates_dir / f"{pname}.stl")
        ax.add_patch(Rectangle((0, 0), BED, BED, fill=False, ec="#999", ls="--"))
        from matplotlib.collections import PolyCollection
        ax.add_collection(PolyCollection(tri[:, :, :2], facecolors="#c9d6ef", edgecolors="#c9d6ef", linewidths=0.1))
        ax.set_xlim(-5, BED + 5); ax.set_ylim(-5, BED + 5); ax.set_aspect("equal"); ax.axis("off")
        f = summary[pname]
        ax.set_title(f"{pname.replace('_', ' ')}\n{len(f['parts'])} parts, {f['height_mm']} mm tall, 280 x 280 mm bed", fontsize=10)
    fig.tight_layout()
    fig.savefig(plates_dir / "plates_top_view.png", dpi=100)
    plt.close(fig)


def _read_stl(path: Path) -> np.ndarray:
    import struct

    data = path.read_bytes()
    if data[:5] == b"solid" and b"facet" in data[:400]:
        v = [list(map(float, ln.split()[1:4])) for ln in data.decode().splitlines() if ln.strip().startswith("vertex")]
        return np.array(v).reshape(-1, 3, 3)
    n = struct.unpack("<I", data[80:84])[0]
    a = np.frombuffer(data[84:84 + 50 * n], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    return a["v"].reshape(-1, 3, 3).astype(float)


def _offset(name: str) -> tuple[float, float, float]:
    """Exploded-view offset (full-size mm) for a part, so the joints show."""
    sgn = -1.0 if name.rstrip(")").endswith(("L", "L (stepped, replaces the 3 carbon tubes")) or " L " in name or "y-" in name \
        or "ym" in name else 1.0
    if name.startswith("nose cap"):
        return (-160, sgn * 40, 0)
    if name.startswith("pod section front"):
        return (-70, sgn * 40, 0)
    if name.startswith("pod section rear"):
        return (40, sgn * 40, 0)
    if name.startswith("hatch lid"):
        return (0, 0, 230)
    if name.startswith("hatch landing"):
        return (0, 0, 150)
    if name.startswith(("KR260", "deck post", "battery")):
        return (0, 0, 80 if "battery" in name else 110)
    if name.startswith("motor"):
        return (150, 0, 0)
    if name.startswith(("inner rib", "spar sleeve")):
        return (0, sgn * 90, 0)
    if name.startswith("spar rod"):
        return (0, sgn * 200, 0)
    if name.startswith("wing panel"):
        return (0, sgn * 330, 0)
    if name.startswith("elevon"):
        return (120, sgn * 330, 0)
    if name.startswith("fin"):
        return (60, sgn * 420, 60)
    return (0, 0, 0)


def render(shapes, k, path: Path, n: float):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    def col(name):
        if name.startswith(("wing panel", "elevon", "fin")):
            return (0.80, 0.86, 0.96)
        if name.startswith(("spar", "motor")):
            return (0.25, 0.25, 0.27)
        if name.startswith(("KR260", "battery", "deck")):
            return (0.85, 0.45, 0.35)
        if name.startswith("nose cap"):
            return (0.35, 0.35, 0.38)
        return (0.95, 0.93, 0.86)

    fig = plt.figure(figsize=(15, 6))
    for i, exploded in enumerate((False, True)):
        ax = fig.add_subplot(1, 2, i + 1, projection="3d")
        allp = []
        for name, _, shp in shapes:
            off = np.array(_offset(name)) if exploded else np.zeros(3)
            vs, tris = shp.translate(cq.Vector(*off)).scale(k).tessellate(0.15, 0.3)
            P = np.array([(v.x, v.y, v.z) for v in vs])
            allp.append(P)
            pc = Poly3DCollection([P[list(t)] for t in tris], facecolors=[col(name)], edgecolors=[tuple(0.7 * c for c in col(name))],
                                  linewidths=0.05, shade=False)
            ax.add_collection3d(pc)
        A = np.vstack(allp)
        lo, hi = A.min(0), A.max(0)
        ax.set_xlim(lo[0], hi[0]); ax.set_ylim(lo[1], hi[1]); ax.set_zlim(lo[2], hi[2])
        ax.set_box_aspect(tuple(hi - lo), zoom=1.05); ax.view_init(elev=32, azim=-125); ax.set_axis_off()
        ax.set_title("exploded: how the pieces go together" if exploded else f"assembled, 1:{n:g}", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


if __name__ == "__main__":
    main()
