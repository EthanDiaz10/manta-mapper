"""Full scripted CAD model of design v6 (M6.2): structure, wing, propulsion and every component, to STEP.

The Python recipe stays the CAD source of truth (2026-12-01 workflow): this script builds the frozen v6 from the
same geometry, layout and spar sizing the analysis used, and writes a named, coloured STEP assembly for SolidWorks /
Fusion / Ansys, one STEP per part, STLs of the printed parts, a part list with materials, a check report and
preview images. Earlier iterations (cad/iterations/, cad/v6/ OML export) are untouched.

Units mm; x aft from the pod nose, y to the right wing, z up.

    python tools/cad_v6.py                 # glass flight aircraft -> cad/v6_full/
    python tools/cad_v6.py --build printed # printed + EPP test build (mass dummies) -> cad/v6_printed/
"""
from __future__ import annotations

import json
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

import cadquery as cq
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))

from export_v6_step import cylinder, loft, mirror, wire  # noqa: E402
from manta_mapper import layout as L  # noqa: E402
from manta_mapper import structures as S  # noqa: E402
from manta_mapper.cad import CadSettings, PodShape, _section_mid, fin_sections, outer_section3d  # noqa: E402
from manta_mapper.requirements import MissionRequirements as M  # noqa: E402

MISSION = ROOT / "config/mission_v6.toml"
#: the two v6 models: the glass flight aircraft and the printed test build (same shape, spar and layout)
BUILDS = {"glass": (ROOT / "config/layout_v6.toml", ROOT / "cad/v6_full"),
          "printed": (ROOT / "config/layout_v6_printed.toml", ROOT / "cad/v6_printed")}
BUILD = "glass"
SPEC, OUT = BUILDS[BUILD]
N_AF = 61
ETAS = (0.0, 0.15, 0.3, 0.5, 0.7, 0.9, 1.0)


# --------------------------------------------------------------------------
# Build settings (mm). Datasheet sizes where a part is bought; robust choices elsewhere.
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class V6Cad:
    build: str = "glass"
    shell_mm: float = 1.0  # molded glass shell as modelled (layup ~0.2 mm + belly core; 1 mm keeps the CAD robust)
    hatch_mm: tuple[float, float] = (160.0, 160.0)  # KR260 hatch (layout_v6 settings)
    hatch_x: float = 160.0  # centred on the KR260
    hatch_corner_r: float = 10.0
    vent_slots: int = 5  # fan exhaust louvres in the hatch over the KR260 fan
    vent_mm: tuple[float, float] = (70.0, 5.0)
    imx_window_d: float = 38.0  # belly window for the IMX547 lens (35 mm barrel + 1.5 mm)
    cm3_window_d: float = 16.0
    sleeve_od: float = 16.0  # 16x14 carbon sleeves take the 14x12 root tube (BOM rev 7)
    sleeve_id: float = 14.1
    sleeve_from: float = -112.0  # along the spar line from the panel root face (socket 100 mm + 12)
    sleeve_to: float = 8.0
    rib_t: float = 4.0  # inner rib (PETG/ply) at each sleeve's inboard end
    deck_t: float = 2.0  # G10 deck over the pack carrying the KR260
    rail_w: float = 8.0  # pack rails
    rail_h: float = 4.0
    skid_w: float = 30.0  # sacrificial belly skid (EPP/HDPE), replaceable
    skid_t: float = 5.0
    skid_x: tuple[float, float] = (110.0, 380.0)
    hook_x: float = 218.0  # hi-start tow hook ~23 mm ahead of the forward CG (241 mm)
    nacelle_d: float = 40.0
    nacelle_x: tuple[float, float, float] = (300.0, 380.0, 428.0)
    firewall_t: float = 3.0
    motor_d: float = 35.0  # SunnySky X2820 can
    motor_len: float = 47.0
    prop_d_in: float = 11.0  # folding 11x7
    spinner_d: float = 38.0
    elevon_gap: float = 1.0  # hinge gap (Blenderm tape hinge)
    servo_mm: tuple[float, float, float] = (23.0, 24.0, 11.6)  # ES08MD II laid flat (x, y, z)
    # --- printed test build only --------------------------------------------
    print_wall_mm: float = 0.8  # LW-ASA skin, two 0.4 mm perimeters
    nose_cap_x: float = 25.0  # TPU nose cap ahead of this station
    print_cut_x: float = 200.0  # chordwise cut between the front and rear sections
    spigot_lap_mm: float = 8.0  # each side of a cut
    spigot_t_mm: float = 1.6
    spigot_anchor_mm: float = 4.0  # band length inside its own section (fused to the skin)
    spigot_clear_mm: float = 0.0  # gap between a spigot band and the skin it laps into (0 = glued fit)
    bed_mm: tuple[float, float, float] = (280.0, 280.0, 280.0)  # K2 Pro 300 mm cube less 10 mm margin per side
    kr_deck_x: tuple[float, float] = (90.0, 230.0)  # deck footprint (the KR260 board + 4 mm), both builds


C = V6Cad()
REAL_SKIN_MM = CadSettings().glass_skin_mm  # real topside layup; the belly core is counted in the allowance below
#: weight in the layout build-up that the CAD does not model as solids: (g, x mm, what)
UNMODELLED = [(48.1, 211, "wiring: XT60, 14 AWG, motor leads, servo extensions"),
              (32.5, 210, "hardware: hatch magnets, panel bolts, velcro, glue"),
              (19.2, 12, "replaceable TPU nose cap (part of the shell nose in this model)"),
              (30.0, 200, "belly PVC core + aramid ply + bosses (molded belly sandwich)"),
              (6.6, 493, "elevon stiffeners"), (3.5, 291, "anti-rotation pins"), (1.1, 265, "microSD")]
UNMODELLED_PRINTED = [(48.1, 211, "wiring: XT60, 14 AWG, motor leads, servo extensions"),
                      (32.5, 210, "hardware: hatch magnets, panel bolts, velcro, glue"),
                      (6.6, 493, "elevon stiffeners"), (3.5, 291, "anti-rotation pins"), (1.1, 265, "microSD")]

MATERIALS = {  # name -> (density g/cm^3, colour)
    "glass shell": (1.85, (0.88, 0.88, 0.90)),
    "LW-ASA": (0.70, (0.95, 0.95, 0.93)),  # foamed at ~65 % flow (M2.4 calibration target)
    "TPU": (1.20, (0.15, 0.15, 0.17)),
    "EPP + film": (0.044, (0.93, 0.95, 0.98)),  # layout: 199 g EPP cores + 41 g film over 5,420 cm^3
    "steel dummy": (7.85, (0.55, 0.55, 0.58)),
    "glass hatch": (1.85, (0.80, 0.82, 0.86)),
    "XPS core + glass": (0.061, (0.93, 0.93, 0.96)),  # foam core with thin skins, smeared
    "carbon": (1.55, (0.12, 0.12, 0.12)),
    "G10": (1.85, (0.55, 0.65, 0.45)),
    "lite ply": (0.45, (0.80, 0.68, 0.45)),
    "PETG": (1.27, (0.25, 0.35, 0.55)),
    "HDPE": (0.95, (0.20, 0.20, 0.22)),
    "EPP + HDPE strip": (0.50, (0.22, 0.22, 0.24)),
    "steel": (7.85, (0.60, 0.60, 0.62)),
    "aluminium": (2.70, (0.70, 0.72, 0.75)),
    "nylon": (1.15, (0.15, 0.15, 0.15)),
    "pcb": (1.85, (0.10, 0.45, 0.20)),
    "electronics": (1.50, (0.30, 0.30, 0.32)),
    "cells": (2.60, (0.20, 0.45, 0.80)),
    "KR260": (1.50, (0.75, 0.15, 0.15)),
    "camera": (1.50, (0.15, 0.15, 0.18)),
    "glass lens": (2.50, (0.30, 0.55, 0.80)),
    "spare": (0.0, (0.30, 0.75, 0.35)),
}


@dataclass
class Part:
    name: str
    shape: cq.Shape
    material: str
    group: str
    bought: bool = False
    printed: bool = False
    note: str = ""
    mass_g: float | None = None  # known (datasheet / layout) mass; else from volume x density


@dataclass
class Model:
    parts: list[Part] = field(default_factory=list)
    checks: list[tuple[str, bool, str]] = field(default_factory=list)
    info: dict = field(default_factory=dict)

    def add(self, *a, **k) -> Part:
        p = Part(*a, **k)
        self.parts.append(p)
        return p

    def check(self, name: str, ok: bool, detail: str):
        self.checks.append((name, bool(ok), detail))


# --------------------------------------------------------------------------
# Small shape helpers
# --------------------------------------------------------------------------
def V(p) -> cq.Vector:
    return cq.Vector(*map(float, p))


def box(lo, hi, fillet: float = 0.0) -> cq.Shape:
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    s = cq.Workplane("XY").box(*(hi - lo), centered=False).translate(V(lo))
    if fillet > 0:
        try:
            s = s.edges().fillet(min(fillet, 0.45 * float(min(hi - lo))))
        except Exception:  # noqa: BLE001 - a fillet that fails just leaves sharp edges
            pass
    return s.val()


def cbox(c, size, fillet: float = 0.0) -> cq.Shape:
    c, size = np.asarray(c, float), np.asarray(size, float)
    return box(c - size / 2, c + size / 2, fillet)


def cyl_z(cx, cy, z0, z1, d) -> cq.Shape:
    return cq.Solid.makeCylinder(d / 2, z1 - z0, V((cx, cy, z0)), V((0, 0, 1)))


def cyl_x(x0, x1, cy, cz, d) -> cq.Shape:
    return cq.Solid.makeCylinder(d / 2, x1 - x0, V((x0, cy, cz)), V((1, 0, 0)))


def cyl_y(cx, y0, y1, cz, d) -> cq.Shape:
    return cq.Solid.makeCylinder(d / 2, y1 - y0, V((cx, y0, cz)), V((0, 1, 0)))


def fuse(*shapes) -> cq.Shape:
    s = shapes[0]
    for t in shapes[1:]:
        s = s.fuse(t)
    return s.clean()


def circle_wire(x, cz, d) -> cq.Wire:
    return cq.Wire.makeCircle(d / 2, V((x, 0, cz)), V((1, 0, 0)))


# --------------------------------------------------------------------------
# Structure: pod
# --------------------------------------------------------------------------
def build_pod(m: Model, geom, lay, pod: PodShape, spar_line):
    outer = loft([pod.loop3d(y) for y in pod.lofts_y()], ruled=True)
    wall = C.print_wall_mm if C.build == "printed" else C.shell_mm
    inner = loft([pod.loop3d(y, wall) for y in pod.lofts_y(wall)], ruled=True)
    m.info["pod_inner"] = inner
    m.info["pod_outer"] = outer

    # motor nacelle moulded into the shell: circles faired into the pod trailing edge, motor axis on z = 0
    nx = C.nacelle_x
    nac = cq.Solid.makeLoft([circle_wire(nx[0], 0.0, 0.7 * C.nacelle_d), circle_wire(nx[1], 0.0, C.nacelle_d),
                             circle_wire(nx[2], 0.0, C.nacelle_d)], False)
    nac_in = cq.Solid.makeLoft([circle_wire(nx[0] + 5, 0.0, 0.7 * C.nacelle_d - 6), circle_wire(nx[1], 0.0, C.nacelle_d - 6),
                                circle_wire(nx[2] - C.shell_mm, 0.0, C.nacelle_d - 6)], False)
    shell = outer.fuse(nac).cut(inner).cut(nac_in).clean()

    # spar sockets through the end walls
    p0, d = spar_line
    for side in (1, -1):
        a = p0 + C.sleeve_from * d
        b = p0 + (C.sleeve_to + 20) * d
        if side < 0:
            a, b = a * [1, -1, 1], b * [1, -1, 1]
        shell = shell.cut(cylinder(a, b, C.sleeve_od + 0.4, 0))

    # belly windows for the two cameras
    boxes = lay.boxes
    imx = boxes[next(k for k in boxes if k.startswith("IMX547"))]
    cm3 = boxes["Camera Module 3 + mount"]
    ic = (imx.lo + imx.hi) / 2
    cc = (cm3.lo + cm3.hi) / 2
    shell = shell.cut(cyl_z(ic[0], ic[1], -80, 0, C.imx_window_d)).cut(cyl_z(cc[0], cc[1], -80, 0, C.cm3_window_d))

    # main hatch over the KR260: cut from the roof with rounded corners; the cut piece becomes the lid
    hx, hy = C.hatch_mm
    cutter = (cq.Workplane("XY").workplane(offset=5.0).center(C.hatch_x, 0).rect(hx, hy)
              .extrude(120).edges("|Z").fillet(C.hatch_corner_r).val())
    lid = shell.intersect(cutter)
    shell = shell.cut(cutter.translate(V((0, 0, 0))))
    # fan louvres in the lid over the KR260 SOM/fan
    kr = boxes[next(k for k in boxes if "KR260" in k)]  # the board (glass) or its mass dummy (printed)
    kc = np.array([C.hatch_x, 0.0, 0.0])
    for i in range(C.vent_slots):
        y = (i - (C.vent_slots - 1) / 2) * 12.0
        lid = lid.cut(cbox((kc[0] + 10, y, 60), (C.vent_mm[0], C.vent_mm[1], 80)))
    # lid flange: a 10 mm landing ring bonded under the opening edge
    ring = (cq.Workplane("XY").workplane(offset=0).center(C.hatch_x, 0).rect(hx + 20, hy + 20).extrude(120)
            .edges("|Z").fillet(C.hatch_corner_r + 10).val()).cut(cutter)
    flange = inner.cut(inner.translate(V((0, 0, -C.shell_mm * 2)))).intersect(ring)

    big = 2000.0
    if C.build == "printed":
        split_printed(m, shell, inner, pod, cutter, lid, flange, boxes)
    else:
        # split the shell at z = 0 into the two mould halves (upper / lower), as laid up
        upper = shell.intersect(box((-50, -big, 0), (big, big, 200)))
        lower = shell.intersect(box((-50, -big, -200), (big, big, 0)))
        m.add("pod shell upper", upper, "glass shell", "structure", note="moulded glass, top half; hatch cut out")
        m.add("pod shell lower", lower, "glass shell", "structure", note="moulded glass + aramid belly ply, camera windows")
        m.add("hatch lid (KR260, louvred)", lid, "glass hatch", "structure", note="cut from the shell; magnets + tab")
        if flange.Volume() > 1:
            m.add("hatch landing flange", flange, "glass shell", "structure")

    # inner ribs at the inboard sleeve ends (clipped to the inside skin), sleeves, carry-through strip
    for side, tag in ((1, "R"), (-1, "L")):
        sc = p0 + (C.sleeve_from + C.rib_t / 2) * d
        rib = cbox((sc[0], side * sc[1], 0), (50.0, C.rib_t, 200)).intersect(inner)
        rib = rib.cut(cylinder(p0 * [1, side, 1] + C.sleeve_from * d * [1, side, 1] - 5 * d * [1, side, 1],
                               p0 * [1, side, 1] + (C.sleeve_from + 20) * d * [1, side, 1], C.sleeve_od, 0))
        m.add(f"inner rib {tag}", rib, "PETG", "structure", printed=True, note="bonded to the shell; holds the sleeve")
        a, b = p0 + C.sleeve_from * d, p0 + C.sleeve_to * d
        if side < 0:
            a, b = a * [1, -1, 1], b * [1, -1, 1]
        m.add(f"spar sleeve 16x14 {tag}", cylinder(a, b, C.sleeve_od, C.sleeve_id), "carbon", "structure", bought=True)
    ic_ = p0 + C.sleeve_from * d
    zf = pod.z_in(ic_[0], 0)[0]
    m.add("carry-through strip 10x1 (floor)", box((ic_[0] - 5, -ic_[1] - 20, zf), (ic_[0] + 5, ic_[1] + 20, zf + 1.0)),
          "carbon", "structure", bought=True, note="bonded across the floor between the inner ribs")

    # battery rails + KR260 deck (G10) on four posts
    bat = boxes["battery 4S2P P45B (flat)"]
    trav = 10.0
    for y in (-35.0, 35.0):
        zf = max(pod.z_in(x, y)[0] for x in np.linspace(bat.lo[0] - trav, bat.hi[0] + trav, 9))
        m.add(f"pack rail y{y:+.0f}", box((bat.lo[0] - trav, y - C.rail_w / 2, zf), (bat.hi[0] + trav, y + C.rail_w / 2, bat.lo[2])),
              "PETG", "structure", printed=True, note="pack slides +-10 mm on these to trim the CG")
    zd = kr.lo[2] - C.deck_t
    deck = box((C.kr_deck_x[0], -80.0, zd), (C.kr_deck_x[1], 80.0, kr.lo[2]), fillet=0.0)
    m.add("KR260 deck (lite ply 2 mm)", deck, "lite ply", "structure", note="bolted to 4 posts; KR260 on M3 standoffs")
    # posts stand outboard of the pack (|y| 76) so the pack slides out under the deck
    for sx in (C.kr_deck_x[0] + 16, C.kr_deck_x[1] - 16):
        for sy in (-76.0, 76.0):
            zf = pod.z_in(sx, sy)
            if zf is None:
                continue
            m.add(f"deck post x{sx:.0f} y{sy:+.0f}", cyl_z(sx, sy, zf[0], zd, 8.0), "PETG", "structure", printed=True)

    # belly skid following the lower surface + hi-start tow hook
    xs = np.linspace(C.skid_x[0], C.skid_x[1], 28)
    zl = np.array([pod.z_out(x, 0)[0] for x in xs])
    pts = [(float(x), float(z)) for x, z in zip(xs, zl)] + [(float(x), float(z - C.skid_t)) for x, z in zip(xs[::-1], zl[::-1])]
    skid = cq.Workplane("XZ").polyline(pts).close().extrude(C.skid_w / 2, both=True).val()
    m.add("belly skid (replaceable)", skid, "EPP + HDPE strip", "structure", note="sacrificial; net recovery is primary")
    zh = pod.z_out(C.hook_x, 0)[0] - C.skid_t
    hook = fuse(box((C.hook_x - 12, -4, zh - 3), (C.hook_x + 12, 4, zh)),
                box((C.hook_x + 4, -2.5, zh - 12), (C.hook_x + 8, 2.5, zh - 3)),
                box((C.hook_x - 6, -2.5, zh - 15), (C.hook_x + 8, 2.5, zh - 12)))
    m.add("hi-start tow hook", hook, "aluminium", "structure",
          note=f"x {C.hook_x:.0f} mm, ~23 mm ahead of the forward CG; ring hooks on from the front, drops at release")
    m.info["shell"] = shell


def _clean(s):
    try:
        return s.clean()
    except Exception:  # OCC's upgrader fails on some seam curves; the unclean solid is still valid
        return s


def split_printed(m: Model, shell, inner, pod: PodShape, cutter, lid, flange, boxes):
    """Printed test build: TPU nose cap + four LW-ASA sections (front/rear x L/R), each with a spigot band that laps
    8 mm into its neighbour inside the skin (glued). Sections must fit the K2 Pro bed."""
    big = 2000.0
    t = C.spigot_t_mm
    w0, w1 = C.print_wall_mm + C.spigot_clear_mm, C.print_wall_mm + C.spigot_clear_mm + t
    inset = loft([pod.loop3d(y, w1) for y in pod.lofts_y(w1)], ruled=True)
    outer_band = inner if C.spigot_clear_mm <= 0 else loft([pod.loop3d(y, w0) for y in pod.lofts_y(w0)], ruled=True)
    ring = outer_band.cut(inset)  # the protruding band layer just inside the skin (glue/slide gap outside it)
    # anchor: the same band inside the section's OWN skin, overlapping the skin by 0.3 mm so it fuses to one solid
    # (a protruding band alone touches its section only along a line)
    wa = max(C.print_wall_mm - 0.3, 0.1)
    ring_a = loft([pod.loop3d(y, wa) for y in pod.lofts_y(wa)], ruled=True).cut(inset)
    anc = C.spigot_anchor_mm
    xn, xc, lap = C.nose_cap_x, C.print_cut_x, C.spigot_lap_mm
    nose = shell.intersect(box((-50, -big, -200), (xn, big, 200)))
    for tag, ylo, yhi in (("L", -big, 0.0), ("R", 0.0, big)):  # 300 mm wide: two halves to fit the bed
        m.add(f"nose cap {tag} (TPU, replaceable)", nose.intersect(box((-50, ylo, -200), (xn, yhi, 200))), "TPU",
              "structure", printed=True, note="pitot passes through the left half; bolts to the front sections")
    body = shell.cut(box((-50, -big, -200), (xn, big, 200)))
    no_hatch = cutter
    # chordwise joint: carried by the rear sections, protrudes forward into the fronts
    band_x = ring.intersect(box((xc - lap, -big, -200), (xc, big, 200))).cut(no_hatch)
    anch_x = ring_a.intersect(box((xc, -big, -200), (xc + anc, big, 200))).cut(no_hatch)
    # centreline joint: carried by the right sections, protrudes into the left ones (clear of the chordwise joint)
    keep_y = box((xn + 2, -lap, -200), (big, anc, 200))
    gap_x = box((xc - lap - 2, -big, -200), (xc + anc + 2, big, 200))
    band_y = ring.intersect(keep_y).intersect(box((-big, -lap, -200), (big, 0.0, 200))).cut(no_hatch).cut(gap_x)
    anch_y = ring_a.intersect(keep_y).intersect(box((-big, 0.0, -200), (big, anc, 200))).cut(no_hatch).cut(gap_x)
    for tag, ylo, yhi in (("L", -big, 0.0), ("R", 0.0, big)):
        front = body.intersect(box((xn, ylo, -200), (xc, yhi, 200)))
        rear = body.intersect(box((xc, ylo, -200), (big, yhi, 200)))
        rear = rear.fuse(band_x.intersect(box((xc - lap, ylo, -200), (xc, yhi, 200))),
                         anch_x.intersect(box((xc, ylo, -200), (xc + anc, yhi, 200))))
        if tag == "R":
            front = front.fuse(band_y.intersect(box((xn, -big, -200), (xc, big, 200))),
                               anch_y.intersect(box((xn, -big, -200), (xc, big, 200))))
            rear = rear.fuse(band_y.intersect(box((xc, -big, -200), (big, big, 200))),
                             anch_y.intersect(box((xc, -big, -200), (big, big, 200))))
        m.add(f"pod section front {tag}", _clean(front), "LW-ASA", "structure", printed=True,
              note="LW-ASA 0.8 mm; glued at the spigots; holes print horizontal")
        m.add(f"pod section rear {tag}", _clean(rear), "LW-ASA", "structure", printed=True,
              note="LW-ASA 0.8 mm; nacelle printed in; motor mount bolts here")
    m.add("hatch lid (KR260, louvred, printed)", lid, "LW-ASA", "structure", printed=True, note="magnets + front tab")
    if flange.Volume() > 1:
        m.add("hatch landing ring (printed)", flange, "LW-ASA", "structure", printed=True)


# --------------------------------------------------------------------------
# Wing: panels, elevons, servos, fins, spar
# --------------------------------------------------------------------------
def hinge_xz(geom, eta):
    le, c, tw = geom._outer_station(eta)
    h = 1 - geom.elevon_chord_fraction
    t = math.radians(tw)
    x = le[0] + h * c * math.cos(t)
    z = le[2] - h * c * math.sin(t)
    return np.array([x, le[1], z]) * 1000


def build_wing(m: Model, geom, spar_rows, spar_line):
    st = CadSettings(n_airfoil=N_AF)
    panel = loft([outer_section3d(geom, e, N_AF, st.te_thickness_mm) for e in ETAS], ruled=False)

    # elevon: everything aft of the hinge line between elevon_start and elevon_end
    def cutter(gap):
        secs = []
        for eta, dy in ((geom.elevon_start, -0.0), (geom.elevon_end, 0.0)):
            h = hinge_xz(geom, eta)
            x, y, z = h[0] - gap, h[1] + dy, h[2]
            secs.append(cq.Wire.makePolygon([V((x, y, z - 60)), V((x + 400, y, z - 60)), V((x + 400, y, z + 60)),
                                             V((x, y, z + 60))], close=True))
        return cq.Solid.makeLoft(secs, True)

    cut_full = cutter(0.0)
    elevon = panel.intersect(cut_full)
    # hinge gap: trim the elevon's leading edge back by the gap
    elevon = elevon.cut(cutter(0.0).cut(cutter(-C.elevon_gap)))
    panel = panel.cut(cut_full)

    # spar bores + tubes
    p0, d = spar_line
    span_len = float(np.linalg.norm(_section_mid(geom, 1.0, geom.spar_chord_fraction) - p0))
    tubes = []
    for s in spar_rows:
        s0, s1 = s["from_mm"], min(s["to_mm"], span_len - 15.0)
        tubes.append((s, cylinder(p0 + s0 * d, p0 + s1 * d, s["od_mm"], s["id_mm"])))
        # from 30 mm outside the root face: the swept tube crosses the root face plane at an angle
        panel = panel.cut(cylinder(p0 + (s0 if s0 > 0 else -30.0) * d, p0 + s1 * d, s["od_mm"] + 0.3, 0))

    # servo pocket (servo laid flat ahead of the hinge, 35 % along the elevon) + horn + pushrod
    eta_s = geom.elevon_start + 0.3 * (geom.elevon_end - geom.elevon_start)
    h = hinge_xz(geom, eta_s)
    sx, sy, sz = C.servo_mm
    sc = np.array([h[0] - 30.0, h[1], h[2] + 1.0])
    servo = cbox(sc, (sx, sy, sz), fillet=1.0)
    panel = panel.cut(cbox(sc, (sx + 1, sy + 1, sz + 8)))  # pocket open to the bottom for the cover
    # control horn under the elevon, 12 mm behind the hinge; pushrod from the servo arm
    le_e, c_e, tw_e = geom._outer_station(eta_s)
    zl_h = h[2] - 8.0
    horn = box((h[0] + 6, h[1] + sy / 2 - 1, zl_h - 12), (h[0] + 20, h[1] + sy / 2 + 1, zl_h + 2))
    rod = cylinder(np.array([sc[0] + 6, h[1] + sy / 2, zl_h - 6]), np.array([h[0] + 16, h[1] + sy / 2, zl_h - 6]), 1.5, 0)

    root, tip, _ = fin_sections(geom, N_AF, st.te_thickness_mm)
    fin = loft([root, tip], ruled=True)

    wm, wn = (("EPP + film", "hot-wired EPP 1.9 lb/ft3 under laminating film") if C.build == "printed"
              else ("XPS core + glass", "XPS 250 core, bagged glass skins"))
    for side, tag, f in ((1, "R", lambda s: s), (-1, "L", mirror)):
        m.add(f"wing panel {tag}", f(panel), wm, "wing", note=wn)
        m.add(f"elevon {tag}", f(elevon), wm, "wing", note="tape hinge, 1 mm gap")
        m.add(f"fin {tag}", f(fin), wm, "wing", note="drooped 16 deg, 20 N breakaway")
        m.add(f"elevon servo ES08MD II {tag}", f(servo), "electronics", "avionics", bought=True, mass_g=12.0)
        m.add(f"control horn {tag}", f(horn), "nylon", "wing", bought=True)
        m.add(f"pushrod {tag}", f(rod), "steel", "wing", bought=True)
        for s, t in tubes:
            m.add(f"spar {s['tube'].split()[0]} {tag}", f(t), "carbon", "wing", bought=True)
    m.info["panel_R"] = panel
    m.info["servo_R"] = servo


# --------------------------------------------------------------------------
# Propulsion
# --------------------------------------------------------------------------
def build_propulsion(m: Model):
    x0 = C.nacelle_x[2]
    m.add("motor mount / firewall (G10 3 mm)", cyl_x(x0, x0 + C.firewall_t, 0, 0, C.nacelle_d - 2), "G10", "propulsion")
    xm = x0 + C.firewall_t
    motor = fuse(cyl_x(xm, xm + 6, 0, 0, 30.0),  # X-mount
                 cyl_x(xm + 6, xm + C.motor_len, 0, 0, C.motor_d),  # can
                 cyl_x(xm + C.motor_len, xm + C.motor_len + 14, 0, 0, 5.0))  # shaft
    m.add("motor SunnySky X2820 920KV", motor, "electronics", "propulsion", bought=True, mass_g=145.0,
          note="pusher; 11x7 folding; 80 A ESC")
    xp = xm + C.motor_len + 4
    sp = cq.Solid.makeCone(C.spinner_d / 2, 3.0, 30.0, V((xp, 0, 0)), V((1, 0, 0)))
    m.add("spinner + folding hub", sp, "aluminium", "propulsion", bought=True, mass_g=6.0)
    R = C.prop_d_in * 25.4 / 2
    blade = []
    for sgn in (1, -1):
        r0, r1 = 18.0, R
        sec = []
        for r, cw, tk, tw in ((r0, 24.0, 4.0, 35.0), (0.7 * R, 20.0, 2.2, 14.0), (r1, 8.0, 1.0, 9.0)):
            a = math.radians(tw)
            # blade section: a thin rectangle in the plane normal to the blade's span (y)
            pts = [(-cw / 2, -tk / 2), (cw / 2, -tk / 2), (cw / 2, tk / 2), (-cw / 2, tk / 2)]
            rot = [(u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)) for u, v in pts]
            sec.append(cq.Wire.makePolygon([V((xp + 12 + v, sgn * r, u)) for u, v in rot], close=True))
        blade.append(cq.Solid.makeLoft(sec, True))
    m.add("propeller blades 11x7 folding", fuse(*blade), "nylon", "propulsion", bought=True, mass_g=18.0,
          note=f"disc {2 * R:.0f} mm at x {xp + 12:.0f}")
    m.info["prop_x"] = xp + 12
    m.info["prop_R"] = R


# --------------------------------------------------------------------------
# Components at datasheet size, at the layout tool's CG-solved positions
# --------------------------------------------------------------------------
def build_components(m: Model, lay):
    B = lay.boxes
    blk = {k: ((b.lo + b.hi) / 2, b.lo, b.hi) for k, b in B.items()}

    # 4S2P P45B: 8 x 21700 cells, axes across (y), 4 along x, 2 across, one layer
    c, lo, hi = blk["battery 4S2P P45B (flat)"]
    cells = []
    for i in range(4):
        for j in range(2):
            x = lo[0] + 11.0 + i * 22.0
            y0 = lo[1] + j * 70.0
            cells.append(cyl_y(x, y0, y0 + 70.0, lo[2] + 11.5, 21.4))
    m.add("battery 4S2P Molicel P45B", fuse(*cells), "cells", "payload", bought=True, mass_g=590.0,
          note="slides on the rails: x 187-207 mm trims the CG")

    if "KR260 mass dummy (steel plate)" in blk:  # printed test build: mass dummies until launches are proven
        for key, name, mass in (("KR260 mass dummy (steel plate)", "KR260 mass dummy (235 g steel plate)", 235.0),
                                ("IMX547 mass dummy", "IMX547 mass dummy (60 g, lens envelope)", 60.0),
                                ("Pi 4 mass dummy", "Pi 4 mass dummy (55 g plate)", 55.0)):
            c, lo, hi = blk[key]
            shp = (cyl_z(c[0], c[1], lo[2], hi[2], 35.0) if key.startswith("IMX") else
                   box(lo, (hi[0], hi[1], lo[2] + (6.0 if key.startswith("Pi") else hi[2] - lo[2])), fillet=1.0))
            m.add(name, shp, "steel dummy", "payload", mass_g=mass, note="swap for the real part once launches are proven")
    else:
        build_vision_kit(m, blk)
    _rest_of_components(m, blk)


def build_vision_kit(m: Model, blk):
    # KR260: carrier board on standoffs, K26 SOM + heatsink + fan, connectors along one edge
    c, lo, hi = blk["AMD KR260 + fan (4 mm duct gap)"]
    zb = lo[2] + 6.0
    kr = [box((lo[0], lo[1], zb), (hi[0], hi[1], zb + 1.6))]
    kr += [cyl_z(x, y, lo[2], zb, 5.0) for x in (lo[0] + 5, hi[0] - 5) for y in (lo[1] + 5, hi[1] - 5)]
    kr.append(cbox((c[0] + 10, c[1], zb + 1.6 + 4.0), (77.0, 60.0, 8.0), fillet=1.0))  # SOM
    kr.append(cbox((c[0] + 10, c[1], zb + 1.6 + 8.0 + 6.0), (60.0, 60.0, 12.0), fillet=1.0))  # heatsink + fan
    for k in range(4):  # RJ45 / USB stack on the aft edge
        kr.append(box((hi[0] - 22, lo[1] + 8 + k * 32, zb + 1.6), (hi[0], lo[1] + 26 + k * 32, zb + 1.6 + 14)))
    m.add("AMD Kria KR260 (SK-KR260-G)", fuse(*kr), "KR260", "payload", bought=True, mass_g=235.0,
          note="132 x 140 x 36 mm, 12 V; 4 mm duct gap under the louvred lid")

    # IMX547 camera kit: 28 mm cube sensor head on top, 35 mm lens barrel looking down through the window
    c, lo, hi = blk["IMX547 camera + lens"]
    imx = fuse(cbox((c[0], c[1], hi[2] - 14), (28, 28, 28), fillet=1.5), cyl_z(c[0], c[1], lo[2], hi[2] - 28, 35.0))
    m.add("AMD IMX547 camera kit + lens", imx, "camera", "payload", bought=True, mass_g=60.0,
          note="35 mm dia x 66 mm with lens; 150 mm flex to the KR260")

    # Pi 4 (turned) + Camera Module 3
    c, lo, hi = blk["Pi 4 + CM3 colour camera"]
    pcb_z = lo[2] + 3.0
    pi = [box((lo[0], lo[1], pcb_z), (hi[0], hi[1], pcb_z + 1.4), fillet=0.0)]
    pi.append(cbox((c[0], c[1] + 10, pcb_z + 1.4 + 5), (30, 30, 10), fillet=1.0))  # heatsink
    pi.append(box((lo[0], hi[1] - 22, pcb_z + 1.4), (lo[0] + 54, hi[1], pcb_z + 1.4 + 16)))  # USB/RJ45 block
    m.add("Raspberry Pi 4 8 GB + heatsink", fuse(*pi), "pcb", "payload", bought=True, mass_g=55.0)


def _rest_of_components(m: Model, blk):
    c, lo, hi = blk["Camera Module 3 + mount"]
    cm3 = fuse(cbox((c[0], c[1], lo[2] + 12), (25, 24, 1.2)), cyl_z(c[0], c[1], lo[2], lo[2] + 12, 8.5),
               box((lo[0], lo[1], lo[2] + 12.6), (hi[0], hi[1], lo[2] + 15)))
    m.add("Camera Module 3 + printed mount", cm3, "camera", "payload", bought=True, mass_g=12.0)

    # everything else: rounded boxes at datasheet size
    simple = {
        "12 V buck-boost (KR260)": ("Pololu S18V20F12 12 V buck-boost", "electronics", 25.0),
        "spare add-on slot (future sensor)": ("spare add-on slot (12 V + 5 V rails)", "spare", 0.0),
        "airspeed sensor": ("airspeed sensor", "electronics", 5.0),
        "GPS (under front lid)": ("GPS / compass", "electronics", 15.0),
        "flight controller": ("flight controller SpeedyBee F405 WING", "electronics", 30.0),
        "ESC 80 A": ("ESC 80 A", "electronics", 70.0),
        "Remote ID db120": ("Remote ID BlueMark db120", "electronics", 25.0),
        "SiK radio": ("SiK telemetry radio", "electronics", 20.0),
        "BEC 5 V 3 A (Pi 4)": ("BEC 5 V 3 A (Pi 4)", "electronics", 10.0),
        "receiver": ("ELRS receiver", "electronics", 2.0),
    }
    for key, (name, mat, mass) in simple.items():
        if key not in blk:
            continue
        c, lo, hi = blk[key]
        if key.startswith("GPS"):
            shp = fuse(cbox(c, hi - lo, 1.0), cyl_z(c[0], c[1], hi[2] - 1, hi[2], 14.0))
        else:
            shp = box(lo, hi, fillet=1.5)
        m.add(name, shp, mat, "payload" if mat == "spare" else "avionics", bought=mat != "spare", mass_g=mass,
              note="reserved volume" if mat == "spare" else "")

    # pitot: the airspeed sensor's probe out through the nose, 3 mm brass tube
    c, lo, hi = blk["airspeed sensor"]
    m.add("pitot probe", cylinder(np.array([-30.0, c[1], 6.0]), np.array([25.0, c[1], 6.0]), 3.0, 1.6),
          "aluminium", "avionics", bought=True, mass_g=3.0, note="through the nose; silicone line aft to the sensor")


# --------------------------------------------------------------------------
# Checks
# --------------------------------------------------------------------------
def cut_vol(shape, *tools) -> float:
    """Volume of ``shape`` left after cutting ``tools`` (0 when nothing is left)."""
    try:
        for t in tools:
            shape = shape.cut(t)
        return float(shape.Volume())
    except ValueError:  # OCC returns a null shape when the cut removes everything
        return 0.0


def run_checks(m: Model, lay):
    inner = m.info["pod_inner"]
    shell = m.info["shell"]
    insiders = [p for p in m.parts if p.group in ("payload", "avionics") and not p.name.startswith(("elevon servo", "pitot"))]
    # 1 every component inside the pod's inside skin (nothing pokes through the shell)
    worst = max(((cut_vol(p.shape, inner), p.name) for p in insiders))
    m.check("components inside the shell", worst[0] < 5.0, f"worst outside volume {worst[0]:.1f} mm^3 ({worst[1]})")
    # 2 no two components clash
    clashes = []
    for i, a in enumerate(insiders):
        for b in insiders[i + 1:]:
            ba, bb = a.shape.BoundingBox(), b.shape.BoundingBox()
            if ba.xmax < bb.xmin or bb.xmax < ba.xmin or ba.ymax < bb.ymin or bb.ymax < ba.ymin or ba.zmax < bb.zmin or bb.zmax < ba.zmin:
                continue
            v = a.shape.intersect(b.shape).Volume()
            if v > 1.0:
                clashes.append(f"{a.name} x {b.name} ({v:.0f} mm^3)")
    m.check("no component clashes", not clashes, "; ".join(clashes) or "none")
    # 3 structure vs components
    struct = [p for p in m.parts if p.group == "structure" and not p.name.startswith(("pod shell", "hatch", "belly skid", "hi-start"))]
    sc = []
    for a in struct:
        for b in insiders:
            v = a.shape.intersect(b.shape).Volume()
            if v > 1.0:
                sc.append(f"{a.name} x {b.name} ({v:.0f} mm^3)")
    m.check("internal structure clear of components", not sc, "; ".join(sc) or "none")
    # 4 hatch opening clears the KR260 footprint (lift-out)
    ok = C.hatch_mm[0] >= 132 + 10 and C.hatch_mm[1] >= 140 + 10
    m.check("KR260 lifts out through the hatch", ok, f"hatch {C.hatch_mm[0]:.0f} x {C.hatch_mm[1]:.0f} mm vs board 132 x 140 mm")
    if C.build == "printed":
        fits = []
        for p in m.parts:
            if p.printed and p.group == "structure":
                bb = p.shape.BoundingBox()
                dims = sorted((bb.xlen, bb.ylen, bb.zlen))
                if any(d > b for d, b in zip(dims, sorted(C.bed_mm))):
                    fits.append(f"{p.name} {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f}")
        big = max((p for p in m.parts if p.name.startswith("pod section")), key=lambda p: p.shape.BoundingBox().xlen)
        bb = big.shape.BoundingBox()
        m.check("printed parts fit the K2 Pro (280 mm usable)", not fits,
                "; ".join(fits) or f"largest section {big.name}: {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f} mm")
    # 5 servo buried in the panel
    panel, servo = m.info["panel_R"], m.info["servo_R"]
    v = servo.intersect(m.info["panel_R_full"]).Volume() / servo.Volume()
    m.check("elevon servo inside the panel", v > 0.9, f"{v * 100:.0f} % of the servo inside the panel envelope")
    # 6 prop clears the pod and panels (disc vs structure)
    R, xp = m.info["prop_R"], m.info["prop_x"]
    disc = cyl_x(xp - 15, xp + 15, 0, 0, 2 * R + 20)  # +10 mm radial, +-15 mm axial for the blade sweep
    hit = sum(disc.intersect(p.shape).Volume() for p in m.parts if p.group in ("structure", "wing")
              and not p.name.startswith(("motor", "pod shell")))
    hit += disc.intersect(m.info["pod_outer"]).Volume()
    m.check("prop disc clear (10 mm margin)", hit < 1.0, f"overlap {hit:.0f} mm^3")
    # 7 spar tubes buried in the panels
    out = 0.0
    for p in m.parts:
        if p.name.startswith("spar 1") and p.name.endswith("R"):
            out += cut_vol(p.shape, m.info["panel_R_full"], m.info["pod_outer"])
    m.check("spar tubes buried in panel + pod", out < 5.0, f"exposed {out:.1f} mm^3")


# --------------------------------------------------------------------------
# Output
# --------------------------------------------------------------------------
def render(m: Model, path: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    tri = {}
    for p in m.parts:
        vs, tr = p.shape.tessellate(0.6, 0.3)
        if tr:
            tri[p.name] = np.array([v.toTuple() for v in vs])[np.array(tr)]
    skin = ("pod shell", "pod section", "nose cap", "hatch", "wing panel", "elevon ", "fin ")
    whole = ((-60, 700), (-1150, 1150), (-130, 130))
    bay = ((-30, 520), (-230, 230), (-80, 90))
    views = [(25, -130, f"v6 {C.build} model", whole, 0.9, False), (90, -90, "Top, skins see-through", whole, 0.12, False),
             (28, -125, "Pod bay (shell hidden above the floor)" if C.build == "glass" else "Pod bay (printed shell hidden)", bay, 0.15, True)]
    fig = plt.figure(figsize=(18, 7))
    for i, (el, az, title, lim, skin_a, cut) in enumerate(views):
        ax = fig.add_subplot(1, 3, i + 1, projection="3d")
        for p in m.parts:
            if p.name not in tri:
                continue
            is_skin = p.name.startswith(skin)
            if cut and (p.name.startswith(("pod shell upper", "pod section", "nose cap", "hatch", "wing", "elevon", "fin"))):
                continue
            col = MATERIALS[p.material][1]
            ax.add_collection3d(Poly3DCollection(tri[p.name], facecolors=[col], edgecolors=[col], linewidths=0,
                                                 alpha=skin_a if is_skin else 1.0, shade=True))
        ax.set_xlim(*lim[0]); ax.set_ylim(*lim[1]); ax.set_zlim(*lim[2])
        ax.set_box_aspect([b - a for a, b in lim]); ax.view_init(el, az); ax.set_axis_off(); ax.set_title(title)
        ax.set_proj_type("ortho")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def STEM() -> str:
    return "manta_mapper_v6_full" if BUILD == "glass" else "manta_mapper_v6_printed"


def main(argv=None):
    import argparse

    global BUILD, SPEC, OUT, C
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--build", choices=tuple(BUILDS), default="glass")
    a = ap.parse_args(argv)
    BUILD = a.build
    SPEC, OUT = BUILDS[BUILD]
    import dataclasses as _dc
    C = _dc.replace(C, build=BUILD)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "parts").mkdir(exist_ok=True)
    (OUT / "stl").mkdir(exist_ok=True)
    req = M.from_toml(MISSION)
    spec = L.load_spec(SPEC)
    geom = L.make_geom(spec.design)
    lay = L.run(spec, req)
    pod = PodShape(geom, CadSettings(n_airfoil=N_AF))
    ls = S.LoadSettings(design_mass_kg=3.5, gust_c_m_s=10.0, v_cruise_fast_m_s=20.0, v_dive_m_s=32.0,
                        cat_release_m_s=15.0, cat_stroke_m=2.3)
    spar = S.to_json(S.run(req, geom, ls, progress=lambda *a: None))["spar"]
    p0 = _section_mid(geom, 0.0, geom.spar_chord_fraction)
    p1 = _section_mid(geom, 1.0, geom.spar_chord_fraction)
    spar_line = (p0, (p1 - p0) / np.linalg.norm(p1 - p0))

    m = Model()
    build_pod(m, geom, lay, pod, spar_line)
    build_wing(m, geom, spar, spar_line)
    m.info["panel_R_full"] = loft([outer_section3d(geom, e, N_AF, 1.0) for e in ETAS], ruled=False)
    build_propulsion(m)
    build_components(m, lay)
    run_checks(m, lay)

    asm = cq.Assembly(name=STEM())
    subs = {g: cq.Assembly(name=g) for g in ("structure", "wing", "propulsion", "payload", "avionics")}
    rows = []
    for p in m.parts:
        rho, col = MATERIALS[p.material]
        vol = p.shape.Volume() / 1000.0
        mass = p.mass_g if p.mass_g is not None else vol * rho
        if p.material in ("glass shell", "glass hatch"):  # modelled 1 mm thick; the real layup is thinner
            mass *= REAL_SKIN_MM / C.shell_mm
        safe = "".join(ch if ch.isalnum() else "_" for ch in p.name.replace("+", "p").replace("-", "m")).strip("_")
        subs[p.group].add(p.shape, name=safe, color=cq.Color(*col))
        cq.exporters.export(p.shape, str(OUT / "parts" / f"{safe}.step"))
        if p.printed or p.name.startswith(("hatch lid", "belly skid", "inner rib")):
            cq.exporters.export(p.shape, str(OUT / "stl" / f"{safe}.stl"), tolerance=0.05, angularTolerance=0.1)
        bb = p.shape.BoundingBox()
        rows.append(dict(name=p.name, group=p.group, material=p.material, bought=p.bought, printed=p.printed,
                         valid=bool(p.shape.isValid()), volume_cm3=round(vol, 2), mass_g=round(mass, 1),
                         mass_source="datasheet/layout" if p.mass_g is not None else "volume x density",
                         size_mm=[round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)], note=p.note))
    unm = UNMODELLED if C.build == "glass" else UNMODELLED_PRINTED
    mom = sum(r["mass_g"] * p.shape.Center().x for r, p in zip(rows, m.parts))
    tot = sum(r["mass_g"] for r in rows) + sum(u[0] for u in unm)
    mom += sum(u[0] * u[1] for u in unm)
    cgx = mom / tot
    lm, lcg, band = lay.cg["mass_g"], lay.cg["cg_x"], lay.cg["band"]
    m.info["mass"] = dict(total_g=round(tot), cg_x_mm=round(cgx, 1), unmodelled=unm)
    m.check("CAD mass vs layout build-up (within 5 %)", abs(tot - lm) / lm < 0.05,
            f"CAD {tot:.0f} g ({sum(u[0] for u in unm):.0f} g of it wiring/hardware/core not modelled as solids) vs layout {lm:.0f} g")
    m.check("CAD CG inside the band (pack at its layout spot)", band[0] - 5 <= cgx <= band[1] + 5,
            f"CAD CG x {cgx:.1f} mm vs band {band[0]:.1f}-{band[1]:.1f} mm (layout {lcg:.1f} mm); the pack slides +-10 mm to trim")
    for g, s in subs.items():
        asm.add(s, name=g)
    asm.save(str(OUT / f"{STEM()}.step"), exportType="STEP")

    allshape = cq.Compound.makeCompound([p.shape for p in m.parts])
    bb = allshape.BoundingBox()
    report = dict(design=spec.name, parts=len(rows), invalid=[r["name"] for r in rows if not r["valid"]],
                  overall_mm=[round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)],
                  layout=dict(built_mass_g=round(lay.cg["mass_g"]), cg_x_mm=round(lay.cg["cg_x"], 1),
                              band_mm=[round(v, 1) for v in lay.cg["band"]]),
                  checks=[dict(name=n, ok=o, detail=d) for n, o, d in m.checks], part_list=rows, spar=spar)
    (OUT / f"{STEM()}.json").write_text(json.dumps(report, indent=1, default=float))
    render(m, OUT / f"{STEM()}.png")
    if BUILD == "printed":
        # hot-wire templates, 1:1 plans and the build guide come from tools/v6_wing_guide.py (wing_guide/)
        report["templates"] = "wing_guide/ (python tools/v6_wing_guide.py)"

    report["mass"] = m.info["mass"]
    report["checks"] = [dict(name=n, ok=o, detail=d) for n, o, d in m.checks]
    (OUT / f"{STEM()}.json").write_text(json.dumps(report, indent=1, default=float))
    lines = [f"Manta Mapper v6 {BUILD} CAD ({len(rows)} parts), overall {report['overall_mm']} mm", ""]
    lines += [f"[{'PASS' if o else 'FAIL'}] {n}: {d}" for n, o, d in m.checks]
    lines += ["", f"{'part':44s} {'group':10s} {'material':18s} {'mass g':>8s}  size mm"]
    lines += [f"{r['name'][:44]:44s} {r['group']:10s} {r['material'][:18]:18s} {r['mass_g']:8.1f}  {r['size_mm']}" for r in rows]
    (OUT / "report.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:len(m.checks) + 3]))
    print("invalid:", report["invalid"] or "none")


if __name__ == "__main__":
    main()
