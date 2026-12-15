"""Export the frozen design v6 (2.0 m standoff observer + mapper) to STEP for hand CAD (M6.1).

Builds the outer mould line from the same geometry code the analysis uses, plus the spar tubes from the
structures sizing at 3.5 kg and every layout block (KR260, pack, cameras, avionics) where the layout tool
placed them. Earlier CAD iterations (cad/iterations/) are untouched; v6 gets its own folder.

Coordinates are mm: x aft from the pod nose, y to the right wing, z up (same as layout.py / cad.py).

    python tools/export_v6_step.py            # -> cad/v6/
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cadquery as cq
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from manta_mapper import layout as L  # noqa: E402
from manta_mapper import structures as S  # noqa: E402
from manta_mapper.cad import CadSettings, PodShape, _section_mid, fin_sections, outer_section3d  # noqa: E402
from manta_mapper.requirements import MissionRequirements as M  # noqa: E402

SPEC = "config/layout_v6.toml"
MISSION = "config/mission_v6.toml"
OUT = Path("cad/v6")
N_AF = 61  # points per section loop
ETAS = (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)

COLOURS = {  # STEP colours by group, so the assembly reads at a glance in SolidWorks / Fusion
    "pod": (0.85, 0.85, 0.88), "panel": (0.92, 0.92, 0.95), "fin": (0.75, 0.80, 0.90), "spar": (0.15, 0.15, 0.15),
    "kr260": (0.80, 0.20, 0.20), "battery": (0.95, 0.75, 0.10), "camera": (0.20, 0.45, 0.85), "spare": (0.30, 0.75, 0.35),
    "avionics": (0.55, 0.35, 0.70),
}


def wire(P: np.ndarray) -> cq.Wire:
    """Closed section: a spline around the airfoil, a straight segment across the open trailing edge."""
    pts = [cq.Vector(*map(float, p)) for p in P]
    if (pts[0] - pts[-1]).Length < 1e-6:
        pts = pts[:-1]
    spline = cq.Edge.makeSpline(pts)
    te = cq.Edge.makeLine(pts[-1], pts[0])
    return cq.Wire.assembleEdges([spline, te])


def loft(loops: list[np.ndarray], ruled: bool) -> cq.Solid:
    s = cq.Solid.makeLoft([wire(P) for P in loops], ruled)
    if not s.isValid():
        s = s.fix()
    return s


def mirror(shape: cq.Shape) -> cq.Shape:
    return shape.mirror("XZ", (0, 0, 0))


def cylinder(p0: np.ndarray, p1: np.ndarray, od: float, id_: float) -> cq.Solid:
    d = p1 - p0
    h = float(np.linalg.norm(d))
    ax = cq.Vector(*map(float, d / h))
    base = cq.Vector(*map(float, p0))
    outer = cq.Solid.makeCylinder(od / 2, h, base, ax)
    return outer.cut(cq.Solid.makeCylinder(id_ / 2, h, base, ax)) if id_ > 0 else outer


def group(name: str) -> str:
    n = name.lower()
    if "kr260" in n:
        return "kr260"
    if "batt" in n or "4s2p" in n or "pack" in n:
        return "battery"
    if "imx" in n or "camera" in n or "cm3" in n:
        return "camera"
    if "spare" in n:
        return "spare"
    return "avionics"


def build():
    req = M.from_toml(MISSION)
    spec = L.load_spec(SPEC)
    geom = L.make_geom(spec.design)
    lay = L.run(spec, req)
    st = CadSettings(n_airfoil=N_AF)
    pod = PodShape(geom, st)

    parts: list[tuple[str, cq.Shape, str]] = []

    # --- outer mould line --------------------------------------------------
    ys = pod.lofts_y()
    pod_solid = loft([pod.loop3d(y) for y in ys], ruled=True)
    parts.append(("pod_oml", pod_solid, "pod"))

    panel_r = loft([outer_section3d(geom, e, N_AF, st.te_thickness_mm) for e in ETAS], ruled=False)
    parts += [("panel_R", panel_r, "panel"), ("panel_L", mirror(panel_r), "panel")]

    root, tip, _ = fin_sections(geom, N_AF, st.te_thickness_mm)
    fin_r = loft([root, tip], ruled=True)
    parts += [("fin_R", fin_r, "fin"), ("fin_L", mirror(fin_r), "fin")]

    # --- spar (structures sizing at 3.5 kg, the future add-on mass) ----------
    ls = S.LoadSettings(design_mass_kg=3.5, gust_c_m_s=10.0, v_cruise_fast_m_s=20.0, v_dive_m_s=32.0,
                        cat_release_m_s=15.0, cat_stroke_m=2.3)
    spar = S.to_json(S.run(req, geom, ls, progress=lambda *a: None))["spar"]
    p_root = _section_mid(geom, 0.0, geom.spar_chord_fraction)
    p_tip = _section_mid(geom, 1.0, geom.spar_chord_fraction)
    d = (p_tip - p_root) / np.linalg.norm(p_tip - p_root)
    span_len = float(np.linalg.norm(p_tip - p_root))
    for s in spar:
        s0, s1 = s["from_mm"], min(s["to_mm"], span_len - 15.0)
        tube = cylinder(p_root + s0 * d, p_root + s1 * d, s["od_mm"], s["id_mm"])
        tag = s["tube"].split()[0]
        parts += [(f"spar_{tag}_R", tube, "spar"), (f"spar_{tag}_L", mirror(tube), "spar")]

    # --- layout blocks (as placed and CG-solved by the layout tool) -----------
    for name, b in lay.boxes.items():
        size = b.hi - b.lo
        box = cq.Solid.makeBox(*map(float, size), cq.Vector(*map(float, b.lo)))
        safe = "".join(c if c.isalnum() else "_" for c in name).strip("_")
        parts.append((f"blk_{safe}", box, group(name)))

    return spec, geom, lay, spar, parts


def render(parts, path: Path):
    """Two views (iso + top) of the assembly; the skin drawn see-through so the bay layout shows."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    fig = plt.figure(figsize=(15, 6))
    whole = ((-50, 700), (-1150, 1150), (-120, 120))
    bay = ((-10, 430), (-220, 220), (-60, 80))
    views = [(28, -130, "Iso (skin see-through)", whole), (90, -90, "Top", whole), (30, -120, "Pod bay", bay)]
    for i, (el, az, title, lim) in enumerate(views):
        ax = fig.add_subplot(1, 3, i + 1, projection="3d")
        for name, shp, grp in parts:
            if lim is bay and grp in ("panel", "fin"):
                continue
            vs, tris = shp.tessellate(0.8, 0.3)
            V = np.array([v.toTuple() for v in vs])
            skin = grp in ("pod", "panel", "fin")
            pc = Poly3DCollection(V[np.array(tris)], facecolor=COLOURS[grp], edgecolor="none",
                                  alpha=0.18 if skin else 0.95)
            ax.add_collection3d(pc)
        ax.set_xlim(*lim[0]); ax.set_ylim(*lim[1]); ax.set_zlim(*lim[2])
        ax.set_box_aspect([b - a for a, b in lim]); ax.view_init(el, az); ax.set_axis_off(); ax.set_title(title)
        ax.set_proj_type("ortho")
    fig.suptitle("Manta Mapper v6 (2.0 m): KR260 (red), 4S2P pack (yellow), cameras (blue), spare slot (green), spar (black)")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    spec, geom, lay, spar, parts = build()

    asm = cq.Assembly(name="manta_mapper_v6")
    summary = []
    for name, shp, grp in parts:
        asm.add(shp, name=name, color=cq.Color(*COLOURS[grp]))
        bb = shp.BoundingBox()
        summary.append(dict(name=name, group=grp, valid=bool(shp.isValid()), volume_cm3=round(shp.Volume() / 1000, 2),
                            bbox_mm=[round(v, 1) for v in (bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax)]))
    asm.save(str(OUT / "manta_mapper_v6.step"), exportType="STEP")

    oml = cq.Compound.makeCompound([p for n, p, g in parts if g in ("pod", "panel", "fin")])
    cq.exporters.export(oml, str(OUT / "manta_mapper_v6_oml.step"))
    cq.exporters.export(oml, str(OUT / "manta_mapper_v6_oml.stl"), tolerance=0.2, angularTolerance=0.2)

    bb = oml.BoundingBox()
    meta = dict(design=spec.name, span_mm=round(bb.ymax - bb.ymin, 1), length_mm=round(bb.xmax - bb.xmin, 1),
                height_mm=round(bb.zmax - bb.zmin, 1), cg_x_mm=lay.cg.get("cg_x"), cg_band_mm=lay.cg.get("band"),
                built_mass_g=round(lay.cg.get("mass_g", 0)), fits=lay.ok, spar=spar,
                axes="mm; x aft from pod nose, y right wing, z up", parts=summary)
    (OUT / "manta_mapper_v6_parts.json").write_text(json.dumps(meta, indent=1, default=float))
    print(json.dumps({k: v for k, v in meta.items() if k != "parts"}, indent=1, default=float))
    render(parts, OUT / "manta_mapper_v6.png")
    bad = [p["name"] for p in summary if not p["valid"]]
    print(f"{len(summary)} parts, invalid: {bad or 'none'}")


if __name__ == "__main__":
    main()
