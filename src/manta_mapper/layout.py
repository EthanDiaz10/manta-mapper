"""Layout-first concept design (M3.1).

Up to design v4 an optimizer chose the whole aircraft and the payload was checked afterwards against the total floor
area of the pod. The first real 3-D fit of v4 showed that check was too loose: the KV260-size bay, the 3S2P pack and
the centreline camera did not all fit where the CG needed them. From M3.1 the order is reversed
(docs/design_v5_baseline.md):

1. the requirements are frozen;
2. **this module**: the real parts go in as true-size blocks, placed by the designer in a layout file
   (``config/layout_*.toml``), and the centre body is sized around them with stated clearances;
3. the analysis pipeline (``optimize.evaluate``, now used as an analysis, not a search) sizes and checks the wing around
   that pod with margins chosen up front, and runs trade studies;
4. the design is frozen, then detailed in CAD.

What this module checks, all in true 3-D (not floor area):

* every block sits inside the pod's inside skin with ``clear_mm`` all round (floor, roof, sides);
* no two blocks, and no block and the spar carry-through (sleeves, bosses, inner ribs), come closer than ``clear_mm``;
* the camera window is on clear floor (not on the carbon floor strip, not under another block);
* the battery block can slide ``travel_mm`` either way of nominal without touching anything (its whole travel is
  checked as one block);
* every block but the camera fits through a hatch opening of the stated size;
* the CG: the layout's masses at their positions plus the rest of the aircraft from ``weights.build_up``. The pack's
  nominal position is solved to put the CG on the target, and that position must lie inside the pack's travel box.

Run::

    python -m manta_mapper.layout config/layout_v5.toml --report docs/layout_v5_report.txt --plot docs/img/layout_v5.png
"""

from __future__ import annotations

import argparse
import math
import tomllib
from dataclasses import dataclass, field, replace
from pathlib import Path

import numpy as np

from .geometry import BWBGeometry

ROOT = Path(__file__).resolve().parents[2]


# --------------------------------------------------------------------------
# Blocks
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Block:
    """A part as a true-size box. ``x``/``y`` are its centre (mm from the pod nose / centreline); it sits on the
    floor (``z = "floor"``: highest inside-floor point under it + ``floor_gap_mm``) or at an explicit bottom z (mm)."""

    name: str
    size_mm: tuple[float, float, float]  # L (x), W (y), H (z) as placed
    mass_g: float
    x: float
    y: float = 0.0
    z: float | str = "floor"  # "floor", "roof" (glued under the roof/lid), "on:<block>" (on a deck over it), or mm
    replaces: tuple[str, ...] = ()  # weights.py item name prefixes this block stands for
    role: str = ""  # "battery" (trims the CG, slides), "camera" (needs a floor window), "" otherwise
    travel_mm: float = 0.0  # battery: slide either way of nominal
    hatch: bool = True  # must go in through a hatch
    note: str = ""


@dataclass
class Box:
    name: str
    lo: np.ndarray
    hi: np.ndarray

    def gap(self, o: "Box") -> float:
        """Clearance to another box (negative = overlap depth along the least-overlapping axis)."""
        sep = np.maximum(o.lo - self.hi, self.lo - o.hi)  # per axis: > 0 separated
        if np.any(sep > 0):
            return float(np.linalg.norm(np.maximum(sep, 0)))
        return float(np.max(sep))


@dataclass
class LayoutSpec:
    """A layout file: the pod it assumes, the clearances, the CG rule and the blocks."""

    name: str
    design: dict  # geometry variables (as in optimizer results) or {"result": "<path to optimizer JSON>"}
    blocks: list[Block]
    clear_mm: float = 3.0
    floor_gap_mm: float = 2.5
    deck_mm: float = 2.0  # printed/ply deck a stacked block sits on
    wall_mm: float = 1.0  # inside-skin offset used for the fit (glass shell + bond / printed wall)
    hatch_mm: tuple[float, float] = (150.0, 150.0)  # opening length x width
    static_margin_fwd: float = 0.10  # CG target = forward end of the band (first flights)
    static_margin_aft: float = 0.05
    #: shift of the aero CG band, mm (negative = forward): v5 holds the VSPAERO neutral point, 12 mm ahead of the VLM's
    np_shift_mm: float = 0.0
    camera_kit: str = "pi5"  # weights.py camera kit (mass/power of the computer)
    telemetry_radio: bool = True
    propulsion: dict = field(default_factory=lambda: dict(DEFAULT_PROPULSION))
    build: str = "glass"  # weights build for the CG (glass / printed)
    notes: list[str] = field(default_factory=list)


#: v5 baseline propulsion (smaller-aircraft trade, M3.1): 4S1P Molicel P45B on an X2814 900KV and a folding 10x7
DEFAULT_PROPULSION = dict(catalogue="m31", motor="SunnySky X2814 900KV", prop="folding 10x7", cell="Molicel P45B",
                          series=4, parallel=1, esc_a=60)


def propulsion_set(d: dict):
    """The weights.py propulsion set named in a layout file's [propulsion] table."""
    from . import propulsion as P

    motors, props, packs, escs = P.catalogue(d["catalogue"])
    return P.PropulsionSet(next(m for m in motors if m.name == d["motor"]),
                           next(p for p in props if p.name.startswith(d["prop"])),
                           next(k for k in packs if k.cell.name == d["cell"] and k.series == d["series"]
                                and k.parallel == d["parallel"]),
                           next(e for e in escs if e.max_current_a == d["esc_a"]))


def load_spec(path: str | Path) -> LayoutSpec:
    d = tomllib.loads(Path(path).read_text())
    blocks = []
    for b in d["block"]:
        size = tuple(float(v) for v in b["size_mm"])
        if b.get("turned"):
            size = (size[1], size[0], size[2])
        blocks.append(Block(b["name"], size, float(b["mass_g"]), float(b["x"]), float(b.get("y", 0.0)),
                            b.get("z", "floor"), tuple(b.get("replaces", ())), b.get("role", ""),
                            float(b.get("travel_mm", 0.0)), bool(b.get("hatch", True)), b.get("note", "")))
        if b.get("mirror"):
            blocks.append(replace(blocks[-1], name=b["mirror"], y=-blocks[-1].y))
    s = d.get("settings", {})
    return LayoutSpec(d.get("name", Path(path).stem), d["design"], blocks,
                      clear_mm=s.get("clear_mm", 3.0), floor_gap_mm=s.get("floor_gap_mm", 2.5), deck_mm=s.get("deck_mm", 2.0),
                      wall_mm=s.get("wall_mm", 1.0), hatch_mm=tuple(s.get("hatch_mm", (150.0, 150.0))),
                      static_margin_fwd=s.get("static_margin_fwd", 0.10), static_margin_aft=s.get("static_margin_aft", 0.05),
                      np_shift_mm=s.get("np_shift_mm", 0.0),
                      camera_kit=s.get("camera_kit", "pi5"), telemetry_radio=s.get("telemetry_radio", True),
                      propulsion=dict(DEFAULT_PROPULSION, **d.get("propulsion", {})),
                      build=s.get("build", "glass"), notes=d.get("notes", []))


def make_geom(design: dict) -> BWBGeometry:
    from .optimize import make_geometry

    if "result" in design:
        import json

        x = json.loads((ROOT / design["result"]).read_text())["best"]["x"]
        x = {**x, **{k: v for k, v in design.items() if k != "result"}}
    else:
        x = dict(design)
    return make_geometry(x)


# --------------------------------------------------------------------------
# The pod's inside, and the spar carry-through
# --------------------------------------------------------------------------


class Inside:
    """Inside surfaces of the centre body, in mm (constant section across the pod, blending out to the panel root)."""

    def __init__(self, geom: BWBGeometry, wall_mm: float):
        from .cad import CadSettings, PodShape

        self.pod = PodShape(geom, CadSettings(build="printed", wall_mm=wall_mm))
        self.wall = wall_mm
        self.c0, self.w, self.root_y = self.pod.c0, self.pod.w, self.pod.root_y

    def floor_roof(self, x: float, y: float) -> tuple[float, float] | None:
        return self.pod.z_in(x, y)

    def envelope(self, lo, hi, n: int = 9) -> tuple[float, float]:
        """(highest floor, lowest roof) under a footprint; (inf, -inf) if any of it is off the pod."""
        f, r = -np.inf, np.inf
        for x in np.linspace(lo[0], hi[0], n):
            for y in np.linspace(lo[1], hi[1], n):
                z = self.floor_roof(x, y)
                if z is None:
                    return np.inf, -np.inf
                f, r = max(f, z[0]), min(r, z[1])
        return f, r


def spar_structure(geom: BWBGeometry) -> list[Box]:
    """Spar sleeves with their bosses and the inner ribs, both sides (the M2.2 carry-through, as cad.py lays it out)."""
    from .cad import CadSettings, _section_mid, _sleeve_boxes, _mirror_box, Box3

    st = CadSettings()
    p_root = _section_mid(geom, 0.0, geom.spar_chord_fraction)
    p_tip = _section_mid(geom, 1.0, geom.spar_chord_fraction)
    d = (p_tip - p_root) / np.linalg.norm(p_tip - p_root)

    def on(s):
        return p_root + s * d

    out: list[Box3] = []
    ic = on(-st.socket_mm)
    rib = Box3("inner rib R", np.array([ic[0] - st.inner_rib_half_len_mm, ic[1] - st.rib_web_mm / 2, -999]),
               np.array([ic[0] + st.inner_rib_half_len_mm, ic[1] + st.rib_web_mm / 2, 999]))
    for b in [rib, *_sleeve_boxes(on, st)]:
        out += [b, _mirror_box(b, b.name[:-1] + "L")]
    strip_x = float(ic[0])
    boxes = [Box(b.name, b.lo, b.hi) for b in out]
    boxes.append(Box("floor strip", np.array([strip_x - 6.0, -ic[1] - 80, -999]), np.array([strip_x + 6.0, ic[1] + 80, -999])))
    return boxes


# --------------------------------------------------------------------------
# Fit
# --------------------------------------------------------------------------


@dataclass
class Check:
    name: str
    value: float
    limit: float
    unit: str = "mm"
    note: str = ""

    @property
    def ok(self) -> bool:
        return self.value >= self.limit - 1e-9


@dataclass
class Result:
    spec: LayoutSpec
    geom: BWBGeometry
    boxes: dict[str, Box]
    structure: list[Box]
    checks: list[Check]
    cg: dict = field(default_factory=dict)
    aero: dict = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return all(c.ok for c in self.checks)


def place(spec: LayoutSpec, inside: Inside, battery_x: float | None = None) -> dict[str, Box]:
    boxes: dict[str, Box] = {}
    for b in spec.blocks:
        x = battery_x if (b.role == "battery" and battery_x is not None) else b.x
        L, W, H = b.size_mm
        lo = np.array([x - L / 2, b.y - W / 2, 0.0])
        hi = np.array([x + L / 2, b.y + W / 2, 0.0])
        if b.z == "floor":
            f, _ = inside.envelope(lo, hi)
            z0 = f + spec.floor_gap_mm
        elif b.z == "roof":  # glued under the hatch lid / roof skin
            _, r = inside.envelope(lo, hi)
            z0 = r - 1.0 - H
        elif isinstance(b.z, str) and b.z.startswith("on:"):  # stacked on another block (a deck)
            z0 = boxes[b.z[3:]].hi[2] + spec.deck_mm + 1.0
        else:
            z0 = float(b.z)
        lo[2], hi[2] = z0, z0 + H
        boxes[b.name] = Box(b.name, lo, hi)
    return boxes


def fit_checks(spec: LayoutSpec, inside: Inside, boxes: dict[str, Box], structure: list[Box]) -> list[Check]:
    ch: list[Check] = []
    c = spec.clear_mm
    by = {b.name: b for b in spec.blocks}
    # the battery as its whole travel
    swept = dict(boxes)
    for b in spec.blocks:
        if b.role == "battery" and b.travel_mm:
            bx = boxes[b.name]
            swept[b.name] = Box(b.name + " (whole travel)", bx.lo - [b.travel_mm, 0, 0], bx.hi + [b.travel_mm, 0, 0])
    # 1. inside the skin
    for n, bx in swept.items():
        f, r = inside.envelope(bx.lo, bx.hi)
        if not np.isfinite(f):
            ch.append(Check(f"{n}: inside the pod planform", -1.0, 0.0, note="part of it is outside the pod"))
            continue
        if by[n].z == "roof":
            continue
        ch.append(Check(f"{n}: roof clearance", float(r - bx.hi[2]), c))
        if by[n].z != "floor":
            ch.append(Check(f"{n}: floor clearance", float(bx.lo[2] - f), c))
    # 2. block to block, block to structure
    names = list(swept)
    worst = {}
    stacked = {(b.name, b.z[3:]) for b in spec.blocks if isinstance(b.z, str) and b.z.startswith("on:")}
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if (a, b) in stacked or (b, a) in stacked:  # separated by the deck: checked below
                continue
            worst[(a, b)] = swept[a].gap(swept[b])
        for s in structure:
            if s.name == "floor strip":
                continue
            worst[(a, s.name)] = min(worst.get((a, s.name), 99.0), swept[a].gap(s))
    for (a, b), g in sorted(worst.items(), key=lambda kv: kv[1]):
        if g < 3 * c:  # report the close pairs only
            ch.append(Check(f"{a} to {b}", g, c))
    for a, b in stacked:
        ch.append(Check(f"{a}: deck over the {b} (room for a {spec.deck_mm:g} mm deck + 1 mm)",
                        float(boxes[a].lo[2] - boxes[b].hi[2]), spec.deck_mm + 1.0))
    # 3. camera window: clear floor below the lens, off the floor strip
    for b in spec.blocks:
        if b.role == "camera":
            bx = boxes[b.name]
            strip = next(s for s in structure if s.name == "floor strip")
            dx = max(strip.lo[0] - bx.hi[0], bx.lo[0] - strip.hi[0])
            ch.append(Check(f"{b.name}: window clear of the floor carbon strip", float(dx), 5.0))
            # nothing else may sit under the camera footprint
            under = [o for o in swept.values() if o.name != b.name and o.hi[2] <= bx.lo[2] + 1
                     and not (o.hi[0] < bx.lo[0] or o.lo[0] > bx.hi[0] or o.hi[1] < bx.lo[1] or o.lo[1] > bx.hi[1])]
            ch.append(Check(f"{b.name}: nothing between it and the floor", -float(len(under)), 0.0, unit="parts"))
    # 4. hatches
    hl, hw = spec.hatch_mm
    for b in spec.blocks:
        if b.hatch:
            L, W = sorted(b.size_mm[:2], reverse=True)
            ch.append(Check(f"{b.name}: goes in through a {hl:.0f} x {hw:.0f} mm hatch", min(hl - L, hw - W), 2.0))
    return ch


# --------------------------------------------------------------------------
# CG
# --------------------------------------------------------------------------


def cg_solve(spec: LayoutSpec, geom: BWBGeometry, boxes: dict[str, Box], target_mm: float) -> dict:
    """Aircraft CG with the layout's blocks at their positions and the rest from weights.py (as built); the pack's
    nominal x that puts the CG on ``target_mm``."""
    from . import weights as W
    kw = {} if spec.build == "glass" else dict(W.FOAM_PRINTED)
    choices = W.BuildChoices(**kw, camera_kit=spec.camera_kit, telemetry_radio=spec.telemetry_radio,
                             cg_target_x_m=target_mm / 1000)
    bu = W.build_up(geom, propulsion_set(spec.propulsion), choices)
    prefixes = [p for b in spec.blocks for p in b.replaces]
    rows = []
    for it in bu.items:
        if any(it.name.startswith(p) for p in prefixes) or it.movable:
            continue
        rows.append((it.mass_as_built_kg * 1000, it.cg[0] * 1000, it.name))
    bat = next(b for b in spec.blocks if b.role == "battery")
    for b in spec.blocks:
        if b is bat:
            continue
        bx = boxes[b.name]
        rows.append((b.mass_g, 0.5 * (bx.lo[0] + bx.hi[0]), b.name))
    m_o = sum(r[0] for r in rows)
    mx_o = sum(r[0] * r[1] for r in rows)
    x_bat = (target_mm * (m_o + bat.mass_g) - mx_o) / bat.mass_g
    x_now = (mx_o + bat.mass_g * bat.x) / (m_o + bat.mass_g)
    return dict(mass_g=m_o + bat.mass_g, cg_at_nominal=x_now, battery_x_needed=x_bat, battery_x_nominal=bat.x,
                travel=bat.travel_mm, shift=x_bat - bat.x, rows=rows)


def aero_band(geom: BWBGeometry, req, sm_fwd: float, sm_aft: float) -> dict:
    from . import aero as A

    model = A.longitudinal_model(geom, A.cruise_flight(req))
    return dict(x_np=model.neutral_point_x_m * 1000, mac=geom.mac_m * 1000,
                fwd=model.cg_for_static_margin(sm_fwd) * 1000, aft=model.cg_for_static_margin(sm_aft) * 1000)


def run(spec: LayoutSpec, req=None, band: tuple[float, float] | None = None) -> Result:
    """Place the blocks, check the fit, and solve the pack position for the CG (aero NP from the VLM model unless
    ``band`` = (forward, aft) CG limits in mm is given)."""
    geom = make_geom(spec.design)
    inside = Inside(geom, spec.wall_mm)
    structure = spar_structure(geom)
    aero = {}
    if band is None:
        aero = aero_band(geom, req, spec.static_margin_fwd, spec.static_margin_aft)
        band = (aero["fwd"] + spec.np_shift_mm, aero["aft"] + spec.np_shift_mm)
    boxes = place(spec, inside)
    cg = cg_solve(spec, geom, boxes, band[0])
    # put the pack where the CG needs it, if its travel allows, and check the fit there
    bat = next(b for b in spec.blocks if b.role == "battery")
    x_use = float(np.clip(cg["battery_x_needed"], bat.x - bat.travel_mm, bat.x + bat.travel_mm))
    checks = fit_checks(spec, inside, boxes, structure)
    cg_use = cg_solve(spec, geom, place(spec, inside, battery_x=x_use), band[0])
    cg_x = (sum(r[0] * r[1] for r in cg_use["rows"]) + bat.mass_g * x_use) / cg_use["mass_g"]
    cg.update(battery_x_used=x_use, cg_x=cg_x, band=band)
    checks.append(Check("pack position for the forward CG lies inside its travel", bat.travel_mm - abs(cg["shift"]), 0.0,
                        note=f"needs {cg['battery_x_needed']:.0f} mm, nominal {bat.x:.0f} +- {bat.travel_mm:.0f} mm"))
    checks.append(Check("CG inside the band with the pack in reach", min(cg_x - band[0], band[1] - cg_x), -0.5,
                        note=f"CG {cg_x:.1f} mm, band {band[0]:.1f}-{band[1]:.1f} mm"))
    return Result(spec, geom, boxes, structure, checks, cg, aero)


# --------------------------------------------------------------------------
# Sizing helper: the thinnest pod that holds the layout
# --------------------------------------------------------------------------


def min_thickness_scale(spec: LayoutSpec, lo: float = 1.0, hi: float = 2.2, tol: float = 0.005) -> float | None:
    """Smallest pod thickness scale (x MH 78) at which every roof/floor/planform check passes, the chord and the block
    positions held. None if even ``hi`` fails."""
    def fits(s):
        sp = replace(spec, design={**spec.design, "pod_thickness_scale": s})
        geom = make_geom(sp.design)
        inside = Inside(geom, sp.wall_mm)
        ch = fit_checks(sp, inside, place(sp, inside), spar_structure(geom))
        return all(c.ok for c in ch if ("roof" in c.name or "floor clearance" in c.name or "planform" in c.name))

    if not fits(hi):
        return None
    while hi - lo > tol:
        mid = 0.5 * (lo + hi)
        lo, hi = (lo, mid) if fits(mid) else (mid, hi)
    return hi


# --------------------------------------------------------------------------
# Report and plot
# --------------------------------------------------------------------------


def report(r: Result) -> str:
    g, sp = r.geom, r.spec
    L = [f"Layout {sp.name}: {'FITS' if r.ok else 'DOES NOT FIT'}",
         f"pod chord {g.pod_chord_m*1000:.0f} mm, width {2*g.pod_half_width_m*1000:.0f} mm, section {g.pod_airfoil}; "
         f"span {g.span_m:.3f} m; clearance {sp.clear_mm:g} mm all round"]
    if r.aero:
        a = r.aero
        L.append(f"NP {a['x_np']:.1f} mm, MAC {a['mac']:.1f} mm -> CG band {a['fwd']:.1f} (SM {sp.static_margin_fwd:.0%}) "
                 f"to {a['aft']:.1f} mm (SM {sp.static_margin_aft:.0%})")
        if sp.np_shift_mm:
            L.append(f"band shifted {sp.np_shift_mm:+.0f} mm for the neutral-point uncertainty -> "
                     f"{c_band[0]:.1f} to {c_band[1]:.1f} mm" if (c_band := r.cg.get("band")) else "")
    c = r.cg
    L.append(f"mass {c['mass_g']:.0f} g as built ({sp.build} build); pack needs x = {c['battery_x_needed']:.0f} mm for the "
             f"forward CG (nominal {c['battery_x_nominal']:.0f} +- {c['travel']:.0f}); CG {c['cg_x']:.1f} mm")
    L.append("")
    L.append("Blocks (x, y, z in mm; bottom z):")
    for b in sp.blocks:
        bx = r.boxes[b.name]
        L.append(f"  {b.name:<22s} {b.size_mm[0]:4.0f} x {b.size_mm[1]:4.0f} x {b.size_mm[2]:4.0f}  {b.mass_g:4.0f} g  "
                 f"x {bx.lo[0]:4.0f}-{bx.hi[0]:4.0f}  y {bx.lo[1]:+5.0f}..{bx.hi[1]:+5.0f}  z {bx.lo[2]:+5.1f}..{bx.hi[2]:+5.1f}")
    L.append("")
    L.append("Checks:")
    for ck in r.checks:
        L.append(f"  {'ok  ' if ck.ok else 'FAIL'} {ck.name}: {ck.value:.1f} {ck.unit} (min {ck.limit:g})"
                 + (f"  [{ck.note}]" if ck.note else ""))
    if sp.notes:
        L.append("")
        L += [f"Note: {n}" for n in sp.notes]
    return "\n".join(L)


def plot(r: Result, path: str) -> None:  # pragma: no cover - visual
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    ins = r.spec
    inside = Inside(r.geom, ins.wall_mm)
    c0, w, ry = inside.c0, inside.w, inside.root_y
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(9, 9), gridspec_kw=dict(height_ratios=[1.6, 1]))
    # plan: pod outline
    xs = np.linspace(0, c0, 200)
    ax.plot([0, 0], [-w, w], "k", lw=1)
    st = r.geom
    ax.plot([0, st.root_le_x_m * 1000, st.root_le_x_m * 1000], [w, ry, ry], "k", lw=1)
    ax.plot([0, st.root_le_x_m * 1000], [-w, -ry], "k", lw=1)
    ax.plot([c0, c0], [-ry, ry], "k", lw=1)
    cols = plt.get_cmap("tab10")
    for s in r.structure:
        if s.name == "floor strip":
            ax.axvspan(s.lo[0], s.hi[0], color="0.85", zorder=0)
            continue
        ax.add_patch(Rectangle(s.lo[:2], *(s.hi - s.lo)[:2], fc="0.7", ec="0.5", lw=0.5))
    for i, b in enumerate(ins.blocks):
        q = r.boxes[b.name]
        ax.add_patch(Rectangle(q.lo[:2], *(q.hi - q.lo)[:2], fc=cols(i % 10), alpha=0.35, ec=cols(i % 10)))
        if b.travel_mm:
            ax.add_patch(Rectangle(q.lo[:2] - [b.travel_mm, 0], (q.hi - q.lo)[0] + 2 * b.travel_mm, (q.hi - q.lo)[1],
                                   fill=False, ec=cols(i % 10), ls="--"))
        ax.text(*(0.5 * (q.lo[:2] + q.hi[:2])), b.name, fontsize=7, ha="center", va="center")
    if r.cg:
        lo_b, hi_b = r.cg["band"]
        for a_ in (ax, bx):
            a_.axvspan(lo_b, hi_b, color="green", alpha=0.08)
            a_.axvline(r.cg["cg_x"], color="green", lw=1)
    ax.set_aspect("equal")
    ax.set_title(f"{ins.name}: plan (grey = spar sleeves/ribs, band = floor strip; green = CG band and CG)", fontsize=9)
    ax.set_xlim(-20, c0 + 20)
    # side: centreline section
    zs = np.array([inside.floor_roof(x, 0) or (np.nan, np.nan) for x in xs])
    bx.plot(xs, zs[:, 0], "k", lw=1)
    bx.plot(xs, zs[:, 1], "k", lw=1)
    for i, b in enumerate(ins.blocks):
        q = r.boxes[b.name]
        bx.add_patch(Rectangle((q.lo[0], q.lo[2]), q.hi[0] - q.lo[0], q.hi[2] - q.lo[2], fc=cols(i % 10), alpha=0.35,
                               ec=cols(i % 10)))
    for s in r.structure:
        if s.name.startswith("sleeve") and s.name.endswith("R"):
            bx.add_patch(Rectangle((s.lo[0], s.lo[2]), s.hi[0] - s.lo[0], s.hi[2] - s.lo[2], fc="0.7", ec="0.5", lw=0.5))
    bx.set_aspect("equal")
    bx.set_xlim(-20, c0 + 20)
    bx.set_title("side (inside skin on the centreline; sleeves are off-centre)", fontsize=9)
    fig.tight_layout()
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main(argv: list[str] | None = None) -> None:  # pragma: no cover - CLI
    from .requirements import MissionRequirements

    p = argparse.ArgumentParser(prog="manta_mapper.layout", description="M3.1 layout-first pod check.")
    p.add_argument("layout", help="layout TOML")
    p.add_argument("--mission", default=str(ROOT / "config" / "mission_v5.toml"))
    p.add_argument("--report")
    p.add_argument("--plot")
    p.add_argument("--min-thickness", action="store_true", help="also find the thinnest pod that holds the layout")
    a = p.parse_args(argv)
    spec = load_spec(a.layout)
    r = run(spec, MissionRequirements.from_toml(a.mission))
    txt = report(r)
    if a.min_thickness:
        s = min_thickness_scale(spec)
        txt += f"\n\nThinnest pod holding every block with {spec.clear_mm:g} mm clearance: " + (
            f"{s:.3f} x MH 78" if s else "none up to 2.2 x MH 78")
    print(txt)
    if a.report:
        Path(a.report).write_text(txt + "\n")
    if a.plot:
        plot(r, a.plot)


if __name__ == "__main__":  # pragma: no cover
    main()
