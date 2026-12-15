"""v6 wing build guide + full-size templates (EPP test build, also valid for the glass build's XPS cores).

Everything is measured from the frozen v6 geometry (config/layout_v6_printed.toml) and the CAD settings in
tools/cad_v6.py, so the paper templates, the CAD and the analysis agree.

Writes to cad/v6_printed/wing_guide/:
  Manta_Mapper_v6_Wing_Build_Guide.pdf   guide pages, then every template 1:1 tiled on US-letter pages
  fullsize_*.pdf                         each template on one exact-size page (plotter / print shop)
  *.dxf                                  same drawings for a laser / CNC / CAD (mm, 1:1)
  hotwire_*_PETG.stl                     printable 3 mm PETG hot-wire templates (edge them with foil tape)
  wing_dimensions.json                   every number used

    python tools/v6_wing_guide.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from matplotlib.patches import Circle, Polygon, Rectangle  # noqa: E402

from manta_mapper import layout as L  # noqa: E402
from manta_mapper.cad import CadSettings, _section_mid, fin_template_loops, offset_loop, outer_section3d  # noqa: E402
from manta_mapper.cad_templates import DXF  # noqa: E402

SPEC = ROOT / "config/layout_v6_printed.toml"
OUT = ROOT / "cad/v6_printed/wing_guide"
N = 121
IN = 25.4
PAGE = (8.5, 11.0)  # US letter, portrait
MARGIN_IN = 0.5
OVERLAP = 12.0  # mm repeated on neighbouring tiles
EPP_SHEET_MM = 38.1  # 1.5 in EPP sheet
SERVO = dict(body_x=23.0, body_y=24.0, body_z=11.6, ahead_of_hinge=30.0, pocket_clear=0.5)

G = L.make_geom(L.load_spec(SPEC).design)
ST = CadSettings()


# --------------------------------------------------------------------------
# Numbers (all mm; plan frame: origin at the root leading edge, x aft (streamwise), y out from the root face)
# --------------------------------------------------------------------------
def station(eta):
    le, c, tw = G._outer_station(eta)
    return le * 1000, c * 1000, tw


R_LE, R_C, _ = station(0.0)
SEMI = G.outer_semispan_m * 1000


def plan(eta, frac):
    le, c, tw = station(eta)
    return np.array([le[0] + frac * c * math.cos(math.radians(tw)) - R_LE[0], le[1] - R_LE[1]])


def te_dist(eta, frac):
    """Distance forward of the trailing edge, measured streamwise (as on the bench)."""
    return plan(eta, 1.0)[0] - plan(eta, frac)[0]


HF = 1 - G.elevon_chord_fraction
E0, E1 = G.elevon_start, G.elevon_end
ES = E0 + 0.3 * (E1 - E0)  # servo station (same as the CAD)
P0 = _section_mid(G, 0.0, G.spar_chord_fraction)
P1 = _section_mid(G, 1.0, G.spar_chord_fraction)
SPAR_LEN = float(np.linalg.norm(P1 - P0))
SPAR = [dict(tube="14x12", od=14.0, s0=-100.0, s1=368.05), dict(tube="12x10", od=12.0, s0=318.05, s1=538.2),
        dict(tube="10x8", od=10.0, s0=488.2, s1=SPAR_LEN - 15.0)]


def spar_plan(s):
    p = P0 + s * (P1 - P0) / SPAR_LEN
    return np.array([p[0] - R_LE[0], p[1] - R_LE[1]]), p[2]


hinge0, hinge1, hinge_s = plan(E0, HF), plan(E1, HF), plan(ES, HF)
servo_c = hinge_s - np.array([SERVO["ahead_of_hinge"], 0.0])
arm = servo_c + np.array([SERVO["body_x"] / 2 - 5.0, SERVO["body_y"] / 2 + 2.0])  # output arm, aft outboard corner
horn = np.array([hinge_s[0] + 12.0, arm[1]])


def lower_z(eta, frac):
    """Lower-surface z (absolute, mm) at a chord fraction."""
    P = outer_section3d(G, eta, N, 0.0)
    le, c, tw = station(eta)
    x = le[0] + frac * c * math.cos(math.radians(tw))
    i = int(np.argmin(P[:, 0]))
    lo = P[i:]
    return float(np.interp(x, lo[:, 0], lo[:, 2]))


def upper_z(eta, frac):
    P = outer_section3d(G, eta, N, 0.0)
    le, c, tw = station(eta)
    x = le[0] + frac * c * math.cos(math.radians(tw))
    i = int(np.argmin(P[:, 0]))
    up = P[:i + 1][::-1]
    return float(np.interp(x, up[:, 0], up[:, 2]))


# block datum: the table under the blank. The whole panel spans z -8.9..27.4 mm; a 38.1 mm sheet leaves ~1 mm each side
ZMIN = min(outer_section3d(G, e, N, 0)[:, 2].min() for e in np.linspace(0, 1, 11))
ZMAX = max(outer_section3d(G, e, N, 0)[:, 2].max() for e in np.linspace(0, 1, 11))
Z_TABLE = ZMIN - 0.5 * (EPP_SHEET_MM - (ZMAX - ZMIN))

DIM = {
    "panel span (root face to tip face)": SEMI,
    "root chord": R_C, "tip chord": station(1.0)[1],
    "tip LE aft of root LE (sweep)": plan(1.0, 0)[0],
    "elevon inboard end, from root face": hinge0[1], "elevon outboard end, from root face": hinge1[1],
    "hinge line at inboard end, forward of TE": te_dist(E0, HF), "hinge line at outboard end, forward of TE": te_dist(E1, HF),
    "hinge line at servo station, forward of TE (check)": te_dist(ES, HF),
    "servo centre, from root face": servo_c[1], "servo centre, forward of TE": plan(ES, 1)[0] - servo_c[0],
    "servo centre, aft of LE": servo_c[0] - plan(ES, 0)[0],
    "servo pocket (x by y, depth from the bottom)": "24 x 25 x 12.5",
    "horn, behind the hinge line": horn[0] - hinge_s[0], "horn, from root face": horn[1],
    "pushrod length (arm hole to horn hole)": horn[0] - arm[0],
    "spar tube at root face, aft of root LE": spar_plan(0)[0][0],
    "spar tube at tip face, aft of tip LE": spar_plan(SPAR_LEN)[0][0] - plan(1.0, 0)[0],
    "14x12 root tube sticks out of the root face (into the pod)": 100.0,
    "14x12 / 12x10 step, from root face (along the spar)": 368.05, "12x10 / 10x8 step (along the spar)": 538.2,
    "anti-rotation pin (3 mm carbon) at root, aft of LE": ST.pin_chord_frac * R_C,
    "magnets 10x3 at root, aft of LE": [f * R_C for f in ST.magnet_chord_fracs],
    "EPP sheet thickness / panel thickness incl. twist + dihedral": [EPP_SHEET_MM, ZMAX - ZMIN],
    "root template datum (spar centre) above the table": P0[2] - Z_TABLE,
    "tip template datum (spar centre) above the table": P1[2] - Z_TABLE,
}


# --------------------------------------------------------------------------
# Drawings in mm (each returns a draw(ax) and its extents)
# --------------------------------------------------------------------------
RED, BLUE, GREY, BLK = "#c0392b", "#1f5fa8", "#888888", "#111111"


def draw_plan(ax, mirror=False, fs=7):
    sgn = -1 if mirror else 1

    def X(p):
        return np.array([p[0], sgn * p[1]])

    out = [plan(0, 0), plan(1, 0), plan(1, 1), plan(0, 1)]
    ax.add_patch(Polygon([X(p) for p in out], closed=True, fill=False, ec=BLK, lw=1.2))
    # elevon
    ev = [hinge0, hinge1, plan(E1, 1), plan(E0, 1)]
    ax.add_patch(Polygon([X(p) for p in ev], closed=True, fc="#e8eefb", ec=BLUE, lw=1.0))
    ax.plot(*np.array([X(hinge0), X(hinge1)]).T, color=RED, lw=1.6)
    # stiffener
    m0, m1 = plan(E0, HF + 0.5 * (1 - HF)), plan(E1, HF + 0.5 * (1 - HF))
    ax.plot(*np.array([X(m0 + [0, 8]), X(m1 - [0, 8])]).T, color=BLK, lw=0.8, ls="--")
    # spar
    for t in SPAR:
        a, _ = spar_plan(max(t["s0"], 0.0))
        b, _ = spar_plan(t["s1"])
        n = (b - a) / np.linalg.norm(b - a)
        w = np.array([-n[1], n[0]]) * t["od"] / 2
        ax.add_patch(Polygon([X(a + w), X(b + w), X(b - w), X(a - w)], closed=True, fc="#d0d0d0", ec=BLK, lw=0.6))
    a, _ = spar_plan(-100.0)
    b, _ = spar_plan(0.0)
    ax.plot(*np.array([X(a), X(b)]).T, color=GREY, lw=7, alpha=0.5, solid_capstyle="butt")
    # servo pocket, arm slot, pushrod, horn, lead channel
    c = servo_c
    ax.add_patch(Rectangle(X(c - [12.0, sgn * 12.5 if mirror else 12.5]) if not mirror else X(c + [-12.0, 12.5]),
                           24.0, 25.0, fc="#555", ec=BLK, alpha=0.85))
    ax.add_patch(Rectangle(X(arm - [2.0, 0]) - [0, 8.0], 4.0, 16.0, fc="none", ec=BLK, lw=0.6))
    ax.plot(*np.array([X(arm), X(horn)]).T, color=BLK, lw=1.0)
    ax.plot(*X(horn), "s", color=BLK, ms=3)
    lead = [X(c - [0, 12.5]), X(np.array([c[0], 0.0]))]
    ax.plot(*np.array(lead).T, color="#6a3d9a", lw=1.0, ls=":")
    # root features
    for f, lab in ((ST.pin_chord_frac, "pin"), *((f, "magnet") for f in ST.magnet_chord_fracs)):
        x = plan(0, f)[0]
        ax.add_patch(Circle(X([x, 4.0]), 1.5 if lab == "pin" else 5.0, fill=False, ec=BLK, lw=0.6))
    # fin pegs at the tip
    for f in ST.fin_peg_fracs:
        x = plan(1, f)[0]
        ax.add_patch(Circle(X([x, SEMI - 4.0]), ST.fin_peg_d_mm / 2, fill=False, ec=BLK, lw=0.6))
    if fs:
        t = ax.text
        t(*X(hinge0 + [-6, 10]), f"HINGE LINE {te_dist(E0, HF):.1f} fwd of TE", color=RED, fontsize=fs, ha="right")
        t(*X(hinge1 + [-6, -14]), f"{te_dist(E1, HF):.1f} fwd of TE", color=RED, fontsize=fs, ha="right")
        t(*X(c + [-16, -3]), f"servo pocket 24x25\n{servo_c[1]:.0f} from root face\n{plan(ES, 1)[0] - servo_c[0]:.0f} fwd of TE",
          fontsize=fs, ha="right", va="center")
        t(*X(horn + [6, 0]), "horn", fontsize=fs, va="center")
        t(*X([c[0] + 3, 40.0]), "servo lead channel", fontsize=fs - 1, color="#6a3d9a", rotation=90 * sgn, va="bottom")
        for tt in SPAR:
            s = 0.5 * (max(tt["s0"], 0.0) + tt["s1"])
            p, _ = spar_plan(s)
            t(*X(p + [-22, 0]), tt["tube"], fontsize=fs, ha="right", va="center")
        a, _ = spar_plan(-60.0)
        t(*X(a + [10, 0]), "14x12 plugs 100 mm into the pod", fontsize=fs - 1, va="center", color=GREY)
        t(*X([plan(0, 0.5)[0], 14.0]), "ROOT FACE (butts the pod)", fontsize=fs, ha="center")
        t(*X([plan(1, 0.5)[0], SEMI - 16.0]), "TIP FACE (fin)", fontsize=fs, ha="center")
        t(*X([plan(0, ST.pin_chord_frac)[0], 9.0]), "pin", fontsize=fs - 1, ha="center")
        for f in ST.magnet_chord_fracs:
            t(*X([plan(0, f)[0], 12.0]), "magnet", fontsize=fs - 1, ha="center")
        mid = 0.5 * (m0 + m1)
        t(*X(mid + [6, 0]), "3x1 carbon strip", fontsize=fs - 1, rotation=-62 * sgn, va="center")


def plan_extent(mirror=False):
    xs = [plan(e, f)[0] for e in (0, 1) for f in (0, 1)]
    y0, y1 = -110.0, SEMI + 10.0
    if mirror:
        y0, y1 = -y1, -y0
    return (min(xs) - 10, max(xs) + 10), (y0, y1)


def plan_shapes(mirror=False):
    """Polygons that must reach paper for a plan: the panel and the root tube stub."""
    sgn = -1 if mirror else 1
    out = np.array([plan(0, 0), plan(1, 0), plan(1, 1), plan(0, 1)])
    a, _ = spar_plan(-100.0)
    b, _ = spar_plan(0.0)
    stub = np.array([a - [8, 0], b - [8, 0], b + [8, 0], a + [8, 0]])
    return [np.column_stack([p[:, 0], sgn * p[:, 1]]) for p in (out, stub)]


def template_shapes(kind):
    _, cut = template_loop(kind)
    x0, z0 = cut[:, 0].min(), cut[:, 1].min()
    label = np.array([[x0 - 25, z0 - 16], [x0 + 170, z0 - 16], [x0 + 170, z0 - 44], [x0 - 25, z0 - 44]])
    return [cut, label]


def template_loop(kind):
    """(profile loop, cut loop, spar centre offset, extras) in a frame with the spar centre at the origin, x aft, z up."""
    if kind.startswith("panel"):
        eta = 0.0 if kind.endswith("root") else 1.0
        P = outer_section3d(G, eta, N, 0.6)
        p = P0 if eta == 0 else P1
        loop = np.column_stack([P[:, 0] - p[0], P[:, 2] - p[2]])
    else:
        r2, t2, fr = fin_template_loops(G, N)
        loop = r2 if kind.endswith("root") else t2
        # chord line level, 30 % chord at the origin (the reference rod)
        le, te = loop[np.argmin(loop[:, 0])], loop[np.argmax(loop[:, 0])]
        a = -math.atan2(te[1] - le[1], te[0] - le[0])
        R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
        loop = (loop - le) @ R.T
        loop = loop - np.array([0.3 * loop[:, 0].max(), 0.0])
    cut = offset_loop(loop, -ST.hotwire_kerf_mm / 2)
    return loop, cut


def draw_template(ax, kind, fs=7):
    loop, cut = template_loop(kind)
    ax.add_patch(Polygon(cut, closed=True, fc="#f6f6f6", ec=BLK, lw=1.0))
    ax.plot(*np.vstack([loop, loop[:1]]).T, color=BLUE, lw=0.5)
    x0, x1 = cut[:, 0].min(), cut[:, 0].max()
    z0 = cut[:, 1].min()
    ax.plot([x0 - 25, x1 + 25], [0, 0], color=RED, lw=0.8)  # datum: level this
    ax.text(x1 + 26, 0, "DATUM\n(level)", color=RED, fontsize=fs - 1, va="center")
    rod = 10.0 if kind.startswith("panel") else 3.0
    ax.add_patch(Circle((0, 0), rod / 2, fill=False, ec=RED, lw=0.8))
    if kind.startswith("panel"):
        eta = 0.0 if kind.endswith("root") else 1.0
        le, c, tw = station(eta)
        p = P0 if eta == 0 else P1
        tube = 14.0 if eta == 0 else 10.0
        ax.add_patch(Circle((0, 0), tube / 2, fill=False, ec=GREY, lw=0.6, ls="--"))
        # sync ticks every 10 % chord, upper and lower, numbered
        for k in range(11):
            f = k / 10
            x = le[0] + f * c * math.cos(math.radians(tw)) - p[0]
            zu, zl = upper_z(eta, f) - p[2], lower_z(eta, f) - p[2]
            ax.plot([x, x], [zu + 0.5, zu + 5], color=BLK, lw=0.6)
            ax.plot([x, x], [zl - 0.5, zl - 5], color=BLK, lw=0.6)
            ax.text(x, zu + 6, str(k), fontsize=fs - 1, ha="center")
            ax.text(x, zl - 9, str(k), fontsize=fs - 1, ha="center")
        xh = le[0] + HF * c * math.cos(math.radians(tw)) - p[0]
        ax.plot([xh, xh], [upper_z(eta, HF) - p[2] + 0.5, upper_z(eta, HF) - p[2] + 11], color=RED, lw=1.2)
        ax.text(xh, upper_z(eta, HF) - p[2] + 12, "hinge", color=RED, fontsize=fs - 1, ha="center")
        if eta == 0:
            xp = le[0] + ST.pin_chord_frac * c - p[0]
            ax.add_patch(Circle((xp, 0.5 * (upper_z(0, ST.pin_chord_frac) + lower_z(0, ST.pin_chord_frac)) - p[2]),
                                ST.pin_d_mm / 2, fill=False, ec=BLK, lw=0.6))
        lab = (f"PANEL {'ROOT' if eta == 0 else 'TIP'} template  1:1 mm   chord {c:.1f}, twist {tw:+.1f} deg (built in), S5010\n"
               f"datum = spar centre: {p[2] - Z_TABLE:.1f} mm above the table.  Red circle: 10 mm alignment rod hole; "
               f"dashed: {tube:.0f} mm spar tube.\nTicks 0-10 = every 10 % chord: call them out so both ends of the wire "
               f"reach the same number together.  Edge = profile grown {ST.hotwire_kerf_mm / 2:.1f} mm for the wire kerf.")
    else:
        lab = (f"FIN {'ROOT' if kind.endswith('root') else 'TIP'} template  1:1 mm   NACA 0009\n"
               f"Cut the fin block 10 mm long, then trim the root end {G.fin_droop_deg:.0f} deg about the chord line so it "
               f"sits flat on the panel tip.\nRed circle: 3 mm reference rod at 30 % chord.")
    ax.text(x0 - 25, z0 - 16, lab, fontsize=fs - 0.5, va="top")


def template_extent(kind):
    _, cut = template_loop(kind)
    return (cut[:, 0].min() - 30, cut[:, 0].max() + 45), (cut[:, 1].min() - 48, cut[:, 1].max() + 22)


# --------------------------------------------------------------------------
# Page helpers
# --------------------------------------------------------------------------
def _tiles(page, xlim, ylim, shapes):
    """Tile origins (i, j, x0, y1) that touch any of the shapes, for one page orientation."""
    from matplotlib.path import Path as MPath
    from matplotlib.transforms import Bbox

    w = (page[0] - 2 * MARGIN_IN) * IN
    h = (page[1] - 2 * MARGIN_IN - 0.5) * IN
    nx = max(1, math.ceil((xlim[1] - xlim[0] - OVERLAP) / (w - OVERLAP)))
    ny = max(1, math.ceil((ylim[1] - ylim[0] - OVERLAP) / (h - OVERLAP)))
    paths = [MPath(np.asarray(s, float), closed=True) for s in shapes]
    out = []
    for j in range(ny):
        for i in range(nx):
            x0 = xlim[0] + i * (w - OVERLAP)
            y1 = ylim[1] - j * (h - OVERLAP)
            bb = Bbox([[x0, y1 - h], [x0 + w, y1]])
            if any(pth.intersects_bbox(bb, filled=True) for pth in paths):
                out.append((i, j, x0, y1))
    return w, h, nx, ny, out


def tiled(pdf, title, draw, xlim, ylim, shapes):
    """Draw at exactly 1:1 on letter pages (print at 100 % / 'actual size'), portrait or landscape (fewer pages wins).
    Tiles that hold nothing are skipped; every page has a key map of where it sits, a 100 mm check bar and its row and
    column. `shapes` are the polygons (mm) that must be printed."""
    best = None
    for page in (PAGE, PAGE[::-1]):
        t = _tiles(page, xlim, ylim, shapes)
        if best is None or len(t[4]) < len(best[1][4]):
            best = (page, t)
    page, (w, h, nx, ny, tiles) = best
    for n, (i, j, x0, y1) in enumerate(tiles, 1):
        fig = plt.figure(figsize=page)
        ax = fig.add_axes([MARGIN_IN / page[0], MARGIN_IN / page[1], w / IN / page[0], h / IN / page[1]])
        draw(ax)
        for t in ax.texts:
            t.set_clip_on(True)
        ax.set_xlim(x0, x0 + w)
        ax.set_ylim(y1 - h, y1)
        ax.set_aspect("equal", adjustable="box")
        for g in np.arange(math.floor(x0 / 50) * 50, x0 + w, 50):
            ax.axvline(g, color="#e4e4e4", lw=0.4, zorder=0)
        for g in np.arange(math.floor((y1 - h) / 50) * 50, y1, 50):
            ax.axhline(g, color="#e4e4e4", lw=0.4, zorder=0)
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color("#bbb"); s.set_linewidth(0.4)
        fig.text(MARGIN_IN / page[0], 1 - 0.3 / page[1], f"{title}   page {n} of {len(tiles)}   row {j + 1}, column {i + 1}",
                 fontsize=8.5, weight="bold", va="center")
        fig.text(MARGIN_IN / page[0], 1 - 0.47 / page[1],
                 f"PRINT AT 100 % (actual size). Neighbouring pages overlap {OVERLAP:.0f} mm: line up the grey 50 mm grid and tape.",
                 fontsize=7, va="center")
        # key map: whole drawing, all printed tiles, this one filled
        km = fig.add_axes([1 - (MARGIN_IN + 1.0) / page[0], 1 - 0.49 / page[1], 1.0 / page[0], 0.42 / page[1]])
        for shp in shapes:
            km.add_patch(Polygon(shp, closed=True, fill=False, ec=BLK, lw=0.5))
        for (ii, jj, a0, b1) in tiles:
            me = (ii, jj) == (i, j)
            km.add_patch(Rectangle((a0, b1 - h), w, h, fc="#f4b183" if me else "none", ec="#999", lw=0.4, zorder=0))
        km.set_xlim(xlim[0], xlim[0] + nx * (w - OVERLAP) + OVERLAP)
        km.set_ylim(ylim[1] - ny * (h - OVERLAP) - OVERLAP, ylim[1])
        km.set_aspect("equal", adjustable="box", anchor="NE"); km.axis("off")
        bar = fig.add_axes([MARGIN_IN / page[0], 0.12 / page[1], 100 / IN / page[0], 0.12 / page[1]])
        bar.add_patch(Rectangle((0, 0), 100, 1, fc="k")); bar.set_xlim(0, 100); bar.set_ylim(0, 1); bar.axis("off")
        fig.text((MARGIN_IN + 100 / IN + 0.1) / page[0], 0.18 / page[1], "this bar must measure 100 mm", fontsize=7, va="center")
        pdf.savefig(fig)
        plt.close(fig)
    return len(tiles)


def fullsize(path, title, draw, xlim, ylim):
    wi, hi = (xlim[1] - xlim[0]) / IN + 1.0, (ylim[1] - ylim[0]) / IN + 1.0
    fig = plt.figure(figsize=(wi, hi))
    ax = fig.add_axes([0.5 / wi, 0.5 / hi, (wi - 1) / wi, (hi - 1) / hi])
    draw(ax)
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect("equal", adjustable="box"); ax.axis("off")
    fig.text(0.5 / wi, 1 - 0.3 / hi, f"{title}  (1:1, page {wi * IN:.0f} x {hi * IN:.0f} mm, print at 100 %)", fontsize=9)
    fig.savefig(path)
    plt.close(fig)


def text_page(pdf, title, blocks, figs=()):
    """A guide page: title, then text blocks and figure callbacks placed by (rect, draw)."""
    fig = plt.figure(figsize=PAGE)
    fig.text(0.07, 0.955, title, fontsize=15, weight="bold", va="top")
    for (x, y), txt, fs in blocks:
        fig.text(x, y, txt, fontsize=fs, va="top", wrap=True, linespacing=1.45)
    for rect, draw in figs:
        ax = fig.add_axes(rect)
        draw(ax)
    pdf.savefig(fig)
    plt.close(fig)


# --------------------------------------------------------------------------
# Guide figures (reduced scale)
# --------------------------------------------------------------------------
def fig_joint_top(ax):
    """Top view: right half of the pod, the panel pulled 130 mm out, root tube lined up with the sleeve."""
    from manta_mapper.cad import PodShape

    pod = PodShape(G, ST)
    w, ry = pod.w, pod.root_y
    outline = [(0, 0), (0, w), (pod.station(ry).le_x, ry), (pod.c0, ry), (pod.c0, 0)]
    ax.add_patch(Polygon(outline, closed=True, fc="#f3efe2", ec=BLK, lw=1))
    gap = 130.0
    s0, _ = spar_plan(0.0)
    s1, _ = spar_plan(100.0)
    d = (s1 - s0) / np.linalg.norm(s1 - s0)
    off = d * gap / d[1]  # pulled out along the spar line, 130 mm sideways
    pts = [plan(0, 0), plan(0.32, 0), plan(0.32, 1), plan(0, 1)]
    ax.add_patch(Polygon([(p[0] + R_LE[0] + off[0], p[1] + R_LE[1] + off[1]) for p in pts], closed=True, fc="#e8eefb",
                         ec=BLK, lw=1))
    a, _ = spar_plan(-100.0)
    b, _ = spar_plan(250.0)
    ax.plot([a[0] + R_LE[0] + off[0], b[0] + R_LE[0] + off[0]], [a[1] + R_LE[1] + off[1], b[1] + R_LE[1] + off[1]],
            color=BLK, lw=3.5, solid_capstyle="butt")
    sa, _ = spar_plan(-112.0)
    sb, _ = spar_plan(8.0)
    ax.plot([sa[0] + R_LE[0], sb[0] + R_LE[0]], [sa[1] + R_LE[1], sb[1] + R_LE[1]], color=BLUE, lw=6, alpha=0.55,
            solid_capstyle="butt")
    rib, _ = spar_plan(-110.0)
    ax.plot([rib[0] + R_LE[0] - 30, rib[0] + R_LE[0] + 30], [rib[1] + R_LE[1]] * 2, color=BLUE, lw=3)
    ax.plot([0, pod.c0 + 40], [ry, ry], color=RED, lw=0.8, ls="--")
    q = np.array([R_LE[0] + 260.0, ry + 4])
    ax.annotate("", xy=q, xytext=q + off * 0.95, arrowprops=dict(arrowstyle="-|>", lw=1.5, color=BLK))
    ax.text(q[0] + off[0] / 2 + 14, q[1] + off[1] / 2, "slides on along\nthe spar line", fontsize=7.5, va="center")
    ax.text(25, 70, "printed pod\n(right half,\ntop view)", fontsize=7.5)
    ax.text(R_LE[0] + off[0] + 230, ry + gap + 75, "EPP outer panel", fontsize=7.5)

    def note(xy, txt, to, **kw):
        ax.annotate(txt, xy=xy, xytext=to, fontsize=7, arrowprops=dict(arrowstyle="-", lw=0.6, color="#555"), **kw)

    tip = (a[0] + R_LE[0] + off[0], a[1] + R_LE[1] + off[1])
    note(tip, "14x12 root tube,\n100 mm out of the panel", (tip[0] - 150, tip[1] + 45))
    note((rib[0] + R_LE[0] + 30, rib[1] + R_LE[1]), "rib + 16x14 sleeve\n(inside the pod)", (pod.c0 - 60, 40), color=BLUE)
    note((pod.c0 + 10, ry), "joint face, y = 210 mm\nfrom the centreline", (pod.c0 - 30, ry - 75), color=RED)
    ax.set_xlim(-10, 620); ax.set_ylim(-10, ry + gap + 150); ax.set_aspect("equal"); ax.axis("off")


def fig_joint_face(ax):
    """Root face of the panel = end wall of the pod: same S5010 section."""
    loop, _ = template_loop("panel_root")
    ax.add_patch(Polygon(loop, closed=True, fc="#e8eefb", ec=BLK, lw=1))
    ax.add_patch(Circle((0, 0), 7.0, fc="#333"))
    items = [(R_LE[0] + G.spar_chord_fraction * R_C - P0[0], 0.0, "14 mm spar tube", None, -1)]
    for f, lab in ((ST.pin_chord_frac, "3 mm pin"), *((f, "10x3 magnet") for f in ST.magnet_chord_fracs)):
        x = R_LE[0] + f * R_C - P0[0]
        z = 0.5 * (upper_z(0, f) + lower_z(0, f)) - P0[2]
        ax.add_patch(Circle((x, z), 1.5 if "pin" in lab else 5.0, fc="none" if "pin" in lab else "#999", ec=BLK))
        items.append((x, z, f"{lab}\n{f * R_C:.0f} mm aft of LE", None, 1 if "magnet" in lab else -1))
    for x, z, lab, _, side in items:
        ax.annotate(lab, xy=(x, z), xytext=(x, 34 * side), fontsize=7, ha="center", va="center",
                    arrowprops=dict(arrowstyle="-", lw=0.6, color="#555"))
    ax.set_xlim(loop[:, 0].min() - 10, loop[:, 0].max() + 10); ax.set_ylim(-44, 44); ax.set_aspect("equal"); ax.axis("off")


def fig_hotwire(ax):
    """Top view of the blank with both templates on the ends and the wire."""
    pts = [plan(0, 0) - [5, 0], plan(1, 0) - [5, 0], plan(1, 1) + [5, 0], plan(0, 1) + [5, 0]]
    ax.add_patch(Polygon(pts, closed=True, fc="#fdf6e3", ec=BLK, lw=1))
    for e, y in ((0, -8), (1, SEMI + 2)):
        a, b = plan(e, 0), plan(e, 1)
        ax.add_patch(Rectangle((a[0], y), b[0] - a[0], 6, fc="#bbb", ec=BLK))
    ax.plot([plan(0, 0.45)[0], plan(1, 0.45)[0]], [-40, SEMI + 40], color=RED, lw=1)
    ax.plot([plan(0, 0.45)[0]] * 2 + [plan(1, 0.45)[0]] * 2, [-40, -70, SEMI + 70, SEMI + 40], color=GREY, lw=1)
    ax.text(plan(0, 0.45)[0] + 8, -60, "bow (wire held taut)", fontsize=7)
    ax.text(plan(1, 0.45)[0] + 10, SEMI / 2 + 60, "hot wire", color=RED, fontsize=8)
    ax.text(plan(0, 0)[0] - 10, -14, "root template\n(nailed to the end)", fontsize=7, ha="right", va="top")
    ax.text(plan(1, 0)[0] - 10, SEMI + 14, "tip template", fontsize=7, ha="right")
    ax.text(plan(0.5, 0.5)[0] + 40, SEMI / 2 - 120, "EPP blank =\nplanform + 5 mm\n(from the plan template)", fontsize=7)
    ax.set_xlim(-60, 620); ax.set_ylim(-90, SEMI + 90); ax.set_aspect("equal"); ax.axis("off")


def fig_hotwire_end(ax):
    """End view: root template on the blank end, datum height above the table."""
    loop, cut = template_loop("panel_root")
    zt = Z_TABLE - P0[2]
    x0, x1 = cut[:, 0].min() - 8, cut[:, 0].max() + 8
    ax.add_patch(Rectangle((x0, zt), x1 - x0, EPP_SHEET_MM, fc="#fdf6e3", ec=BLK))
    ax.add_patch(Polygon(cut, closed=True, fc="#bbb", ec=BLK, alpha=0.9))
    ax.plot([x0 - 30, x1 + 30], [zt, zt], color=BLK, lw=2)
    ax.plot([x0 - 20, x1 + 20], [0, 0], color=RED, lw=0.8)
    ax.annotate("", xy=(x1 + 12, 0), xytext=(x1 + 12, zt), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text(x1 + 18, zt / 2, f"datum height:\n{-zt:.1f} mm at the root,\n{P1[2] - Z_TABLE:.1f} mm at the tip", fontsize=7, va="center")
    ax.text(x0, zt - 3, "table", fontsize=7, va="top")
    ax.text(x0 - 38, 0, "datum", fontsize=7, color=RED, va="center")
    ax.text((x0 + x1) / 2, zt + EPP_SHEET_MM + 2, "38 mm (1.5 in) EPP sheet", fontsize=7, ha="center")
    ax.set_xlim(x0 - 45, x1 + 150); ax.set_ylim(zt - 14, zt + EPP_SHEET_MM + 10); ax.set_aspect("equal"); ax.axis("off")


def fig_plan_small(ax):
    draw_plan(ax, fs=0)

    def note(xy, txt, to, c=BLK):
        ax.annotate(txt, xy=xy, xytext=to, fontsize=6.5, color=c, va="center",
                    arrowprops=dict(arrowstyle="-", lw=0.5, color="#666"))

    note(hinge0, f"hinge line inboard end\n{DIM['elevon inboard end, from root face']:.0f} from root, "
         f"{te_dist(E0, HF):.0f} fwd of TE", (hinge0[0] + 150, hinge0[1] - 60), RED)
    note(hinge1, f"hinge line outboard end\n{DIM['elevon outboard end, from root face']:.0f} from root, "
         f"{te_dist(E1, HF):.0f} fwd of TE", (-220, hinge1[1] + 40), RED)
    note(servo_c, f"servo pocket (bottom)\n{servo_c[1]:.0f} from root", (servo_c[0] + 230, servo_c[1] - 40))
    note(horn, "horn", (horn[0] + 120, horn[1] + 35))
    p, _ = spar_plan(150.0)
    note(p, "spar 14x12 > 12x10 > 10x8", (p[0] - 260, p[1] + 120))
    a, _ = spar_plan(-60.0)
    note(a, "root tube into the pod", (a[0] - 200, a[1] - 20), GREY)
    ax.text(plan(0, 0.5)[0], 10, "root face", fontsize=6.5, ha="center", va="bottom")
    ax.text(plan(1, 0.5)[0], SEMI + 8, "tip face", fontsize=6.5, ha="center", va="bottom")
    ax.text(plan(0.55, 1.0)[0] + 12, 0.55 * SEMI, "elevon", fontsize=6.5, color=BLUE, rotation=67)
    ax.set_xlim(-230, 760); ax.set_ylim(-120, SEMI + 40); ax.set_aspect("equal"); ax.axis("off")


def fig_section(ax):
    """Cut at the servo station, linkage under the wing."""
    P = outer_section3d(G, ES, N, 1.0)
    le, c, tw = station(ES)
    X, Z = P[:, 0] - le[0], P[:, 2]
    i = int(np.argmin(X))
    up, lo = (X[:i + 1][::-1], Z[:i + 1][::-1]), (X[i:], Z[i:])

    def zu(x):
        return np.interp(x, *up)

    def zl(x):
        return np.interp(x, *lo)

    hx = HF * c * math.cos(math.radians(tw))
    xs = np.linspace(0, hx - 1, 160)
    ax.add_patch(Polygon(np.vstack([np.column_stack([xs, zu(xs)]), np.column_stack([xs[::-1], zl(xs[::-1])])]),
                         fc="#e8eefb", ec=BLK, lw=1))
    xe = np.linspace(hx, X.max(), 80)
    el = np.vstack([np.column_stack([xe, zu(xe)]), np.column_stack([xe[::-1], zl(xe[::-1])])[:-4], [[hx + 6, zl(hx + 6)]]])
    ax.add_patch(Polygon(el, fc="#c9d6ef", ec=BLK, lw=1))
    ax.plot([hx - 8, hx + 8], [zu(hx) + 0.6] * 2, color="#d04a02", lw=4)
    sx = hx - SERVO["ahead_of_hinge"]
    zb = zl(sx)
    ax.add_patch(Rectangle((sx - 11.5, zb + 0.6), 23, 11.6, fc="#333"))
    ax.add_patch(Rectangle((sx - 12, zb), 24, 12.5, fill=False, ec=GREY, ls=":"))
    ax.add_patch(Circle((sx + 6.5, zb + 6), 2.0, fc="w", ec="k"))
    ax.plot([sx + 6.5, sx + 6.5], [zb + 6, zb - 9], color="k", lw=2.5)
    hz = zl(hx + 12)
    ax.add_patch(Polygon([[hx + 9, hz], [hx + 15, hz], [hx + 12, hz - 12]], fc="#eee", ec="k"))
    ax.plot([sx + 6.5, hx + 12], [zb - 8, hz - 10], color=GREY, lw=2)
    sp = _section_mid(G, ES, G.spar_chord_fraction)
    ax.add_patch(Circle((sp[0] - le[0], sp[2]), 6.0, fc="k"))

    def note(xy, txt, d):
        ax.annotate(txt, xy=xy, xytext=(xy[0] + d[0], xy[1] + d[1]), fontsize=7, ha="center",
                    arrowprops=dict(arrowstyle="-", lw=0.6, color="#555"))

    note((sp[0] - le[0], sp[2]), "spar", (0, -26))
    note((hx, zu(hx) + 1), "tape hinge on top", (40, 24))
    note((sx, zb + 6), "servo on its side, pocket\n12.5 mm deep from the bottom", (-40, 32))
    note((sx + 6.5, zb - 9), "arm through a slot\nin the bottom skin", (-5, -28))
    note((hx + 12, hz - 12), "horn + pushrod\n(under the wing)", (70, -22))
    note((hx + 3, zl(hx + 3)), "45 deg bevel", (60, 14))
    ax.set_xlim(-10, X.max() + 70); ax.set_ylim(-44, 42); ax.set_aspect("equal"); ax.axis("off")


# --------------------------------------------------------------------------
def write_dxf():
    out = []
    for kind in ("panel_root", "panel_tip", "fin_root", "fin_tip"):
        loop, cut = template_loop(kind)
        d = DXF()
        d.poly(cut, "CUT"); d.poly(loop, "PROFILE")
        d.circle((0, 0), (10.0 if kind.startswith("panel") else 3.0) / 2, "CUT")
        d.line((cut[:, 0].min() - 25, 0), (cut[:, 0].max() + 25, 0), "DATUM")
        if kind.startswith("panel"):
            eta = 0.0 if kind.endswith("root") else 1.0
            le, c, tw = station(eta)
            p = P0 if eta == 0 else P1
            for k in range(11):
                x = le[0] + k / 10 * c * math.cos(math.radians(tw)) - p[0]
                zu, zl = upper_z(eta, k / 10) - p[2], lower_z(eta, k / 10) - p[2]
                d.line((x, zu + 0.5), (x, zu + 5), "TICKS"); d.line((x, zl - 0.5), (x, zl - 5), "TICKS")
                d.text((x - 1, zu + 6), str(k), 2.5)
            xh = le[0] + HF * c * math.cos(math.radians(tw)) - p[0]
            d.line((xh, upper_z(eta, HF) - p[2] + 0.5), (xh, upper_z(eta, HF) - p[2] + 11), "HINGE")
        d.text((cut[:, 0].min(), cut[:, 1].min() - 12), f"Manta Mapper v6 {kind} hot-wire template 1:1 mm", 3.0)
        out.append(d.save(OUT / f"hotwire_{kind}.dxf"))
    for mirror, tag in ((False, "R"), (True, "L")):
        d = DXF()
        s = -1 if mirror else 1

        def X(p, s=s):
            return (float(p[0]), float(s * p[1]))

        d.poly([X(plan(0, 0)), X(plan(1, 0)), X(plan(1, 1)), X(plan(0, 1))], "OUTLINE")
        d.poly([X(hinge0), X(hinge1), X(plan(E1, 1)), X(plan(E0, 1))], "ELEVON")
        d.line(X(hinge0), X(hinge1), "HINGE")
        a, _ = spar_plan(-100.0); b, _ = spar_plan(SPAR_LEN)
        d.line(X(a), X(b), "SPAR")
        c = servo_c
        d.poly([X(c + [-12, -12.5]), X(c + [12, -12.5]), X(c + [12, 12.5]), X(c + [-12, 12.5])], "SERVO")
        d.line(X(arm), X(horn), "LINKAGE")
        d.circle(X(horn), 1.5, "LINKAGE")
        d.line(X(c - [0, 12.5]), X(np.array([c[0], 0.0])), "LEAD")
        for f in (ST.pin_chord_frac, *ST.magnet_chord_fracs):
            d.circle(X([plan(0, f)[0], 4.0]), 1.5 if f == ST.pin_chord_frac else 5.0, "ROOT")
        d.text(X([0, -20]), f"Manta Mapper v6 {tag} panel plan, top view, 1:1 mm, origin = root LE", 4)
        out.append(d.save(OUT / f"plan_panel_{tag}.dxf"))
    return out


def write_stl():
    import cadquery as cq

    out = []
    for kind in ("panel_root", "panel_tip", "fin_root", "fin_tip"):
        _, cut = template_loop(kind)
        wp = cq.Workplane("XY").polyline([tuple(map(float, p)) for p in cut]).close().extrude(3.0)
        rod = 10.0 if kind.startswith("panel") else 3.0
        wp = wp.cut(cq.Workplane("XY").circle(rod / 2).extrude(3.0))
        # datum groove across the face, 0.6 mm deep, so a square/level can be set against it
        wp = wp.cut(cq.Workplane("XY").workplane(offset=2.4).center(float(cut[:, 0].mean()), 0)
                    .rect(float(np.ptp(cut[:, 0])) + 10, 0.8).extrude(0.6))
        # two 2 mm nail holes away from the edge
        xs = (float(cut[:, 0].min()) * 0.5, float(cut[:, 0].max()) * 0.5)
        for x in xs:
            wp = wp.cut(cq.Workplane("XY").center(x, 0).circle(1.0).extrude(3.0))
        p = OUT / f"hotwire_{kind}_PETG.stl"
        cq.exporters.export(wp.val(), str(p), tolerance=0.02, angularTolerance=0.05)
        out.append(p)
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    nums = {k: (round(v, 1) if isinstance(v, float) else v) for k, v in DIM.items()}
    nums = {k: ([round(x, 1) for x in v] if isinstance(v, list) else v) for k, v in nums.items()}
    (OUT / "wing_dimensions.json").write_text(json.dumps(nums, indent=1))
    plt.rcParams.update({"font.family": "DejaVu Sans"})
    pdf_path = OUT / "Manta_Mapper_v6_Wing_Build_Guide.pdf"
    d = nums
    with PdfPages(pdf_path) as pdf:
        # 1 how it joins
        text_page(pdf, "1  How the wing panel joins the pod", [
            ((0.07, 0.915), "The printed pod already includes the blended centre section out to 210 mm each side of the centreline. "
             "Each EPP outer panel starts exactly there: its flat root face has the same S5010 shape as the pod's end wall, "
             "so the two meet flush. Nothing is merged or glued: the panels plug on and come off for transport.", 9.5),
            ((0.07, 0.565), "Right: the root face of the panel and the end wall of the pod are the same S5010 section.\n\nWhat holds a panel on\n"
             "  1. Spar: the 14x12 root tube is glued into the panel and sticks out 100 mm from the root face. It slides into the\n"
             "     16x14 carbon sleeve held by the rib inside the pod. This carries all the lift. The tube is swept with the wing,\n"
             "     so the panel goes on along the spar line, not straight sideways (the pin is drilled parallel to the tube).\n"
             f"  2. Anti-rotation pin: 3 mm carbon rod glued in the panel at {d['anti-rotation pin (3 mm carbon) at root, aft of LE']:.0f} mm aft of the root LE, "
             "30 mm into a hole in the pod end wall.\n     It stops the panel twisting on the tube.\n"
             f"  3. Two 10x3 mm magnets in each face, at {d['magnets 10x3 at root, aft of LE'][0]:.0f} and {d['magnets 10x3 at root, aft of LE'][1]:.0f} mm aft of the LE: "
             "they pull the faces closed and let go\n     in a cartwheel instead of breaking the spar.\n"
             "  4. The servo lead runs in a channel to the root face and plugs into an extension in the pod.\n\n"
             "Not in the CAD model yet: the pin and magnet holes in the pod end wall (drill them through the drawn spots on a\n"
             "paper copy of the root template held against the end wall, so both sides match).", 9),
        ], figs=[([0.04, 0.585, 0.56, 0.265], fig_joint_top), ([0.6, 0.66, 0.37, 0.17], fig_joint_face)])
        # 2 hot wire
        text_page(pdf, "2  Cutting a panel with the hot wire", [
            ((0.07, 0.915), "Templates: print the hot-wire templates in PETG (STL files, 3 mm) or glue the 1:1 paper pages to 3 mm ply "
             "or hardboard and sand to the line. Edge them with aluminium foil tape so the wire slides. One root and one tip "
             "template per panel; the same pair cuts the left panel (flip the block over).", 9.5),
            ((0.07, 0.56),
             "Step by step\n"
             "  1. Blank: tape the 1:1 plan page to the EPP sheet and cut the planform outline 5 mm oversize at the LE and TE\n"
             f"     (a straight wire or a long knife).\n"
             f"     The 1.5 in sheet holds it: with twist and dihedral the panel is {d['EPP sheet thickness / panel thickness incl. twist + dihedral'][1]:.1f} mm deep, so it fits with ~2 mm spare.\n"
             "  2. Nail the ROOT template to the root end and the TIP template to the tip end. Each template's LE sits 5 mm in\n"
             "     from the blank's front edge.\n"
             f"  3. Set the heights: the red DATUM line (spar centre) is {d['root template datum (spar centre) above the table']:.1f} mm above the table at the root and "
             f"{d['tip template datum (spar centre) above the table']:.1f} mm at\n"
             "     the tip, and LEVEL. Twist (washout) and dihedral are drawn into the templates, so level datums give the right wing.\n"
             "  4. Cut the top surface TE to LE, then the bottom LE to TE. The root end has twice the chord of the tip, so the root\n"
             "     end of the wire moves faster: call out the numbered ticks (0 ... 10) so both ends reach each number together.\n"
             "  5. Spar slot: from the plan page, mark the spar line on the bottom; cut a slot up to the spar centre (hot knife or\n"
             "     sharpened tube), glue the stepped tubes in with epoxy, cap with an EPP strip and tape.\n"
             "  6. Fins: same method with the fin templates; trim the root end to the 16 deg droop and peg them on.", 9),
        ], figs=[([0.05, 0.575, 0.45, 0.3], fig_hotwire), ([0.5, 0.64, 0.48, 0.17], fig_hotwire_end)])
        # 3 marking + elevon + servo
        rows = [("Hinge line, inboard end", f"{d['elevon inboard end, from root face']:.1f}", f"{d['hinge line at inboard end, forward of TE']:.1f} fwd of TE"),
                ("Hinge line, outboard end", f"{d['elevon outboard end, from root face']:.1f}", f"{d['hinge line at outboard end, forward of TE']:.1f} fwd of TE"),
                ("Hinge line, check (servo)", f"{d['servo centre, from root face']:.1f}", f"{d['hinge line at servo station, forward of TE (check)']:.1f} fwd of TE"),
                ("Servo pocket centre", f"{d['servo centre, from root face']:.1f}", f"{d['servo centre, forward of TE']:.1f} fwd of TE"),
                ("Horn", f"{d['horn, from root face']:.1f}", f"{d['horn, behind the hinge line']:.0f} behind the hinge"),
                ("Spar centre at root face", "0", f"{d['spar tube at root face, aft of root LE']:.1f} aft of root LE"),
                ("Spar centre at tip face", f"{SEMI:.0f}", f"{d['spar tube at tip face, aft of tip LE']:.1f} aft of tip LE")]

        def table(ax):
            ax.axis("off")
            t = ax.table(cellText=[list(r) for r in rows], colLabels=["What", "From root face", "Chordwise (mm)"],
                         loc="upper left", colWidths=[0.44, 0.21, 0.35], cellLoc="left")
            t.auto_set_font_size(False); t.set_fontsize(7); t.scale(1, 1.4)

        text_page(pdf, "3  Marking the elevon, servo and horn", [
            ((0.07, 0.915), "Use the 1:1 plan page (later in this file): tape it on the panel's top, line it up with the root face and the "
             "trailing edge, and prick through the marks with a pin. Or measure: every number below is from the root face "
             "(spanwise) and the trailing edge (streamwise, parallel to the root chord), the two edges every panel has. "
             "Left panel: same numbers, mirrored.", 9.5),
            ((0.07, 0.34),
             "  1. Prick the two hinge-line points, lay a steel straightedge through them, check the middle point, and cut down\n"
             "     through the foam. Cut the elevon ends square to the hinge. The elevon is the strip behind the line.\n"
             "  2. Bevel the elevon's front edge 45 deg underneath, glue in the 3x1 mm carbon strip, then film, then hinge it on\n"
             "     top with Blenderm tape (1 mm gap).\n"
             "  3. Servo pocket from the BOTTOM: trace the servo on its side (24 x 25 mm), cut 12.5 mm deep, slot the skin for\n"
             "     the arm, run the lead channel straight to the root face.\n"
             "  4. Centre the servo by radio, fit the arm square, glue the horn in line with the arm, set the pushrod so the elevon\n"
             "     sits exactly in line with the wing. Finish trim and travel in ArduPilot.\n"
             "What matters: a straight hinge line and the two panels matching each other. A millimetre or two off does not.", 9),
        ], figs=[([0.03, 0.37, 0.56, 0.45], fig_plan_small),
                 ([0.565, 0.56, 0.42, 0.25], table), ([0.57, 0.36, 0.42, 0.2], fig_section)])
        # 4 template index
        text_page(pdf, "4  The 1:1 pages that follow", [
            ((0.07, 0.915),
             "Print the rest of this file at 100 % (Actual size, no 'fit to page'). Check the 100 mm bar on each page with a ruler.\n"
             "Tiled pages overlap 12 mm: trim one edge, line up the light 50 mm grid, tape.\n\n"
             "  - Right panel plan (top view)      - Left panel plan (mirror)\n"
             "  - Panel root hot-wire template      - Panel tip hot-wire template\n"
             "  - Fin root template                 - Fin tip template\n\n"
             "The same drawings are also in this folder as single full-size PDFs (for a plotter / print shop, a few dollars),\n"
             "DXF files (laser, CNC, CAD), and PETG STLs for the four hot-wire templates.\n\n"
             "Source: tools/v6_wing_guide.py from the frozen v6 geometry; every number is in wing_dimensions.json.", 9.5)])
        px, py = plan_extent()
        n_r = tiled(pdf, "RIGHT panel plan (top view)", lambda ax: draw_plan(ax), px, py, plan_shapes())
        pxl, pyl = plan_extent(True)
        n_l = tiled(pdf, "LEFT panel plan (top view)", lambda ax: draw_plan(ax, mirror=True), pxl, pyl, plan_shapes(True))
        n_t = 0
        for kind, title in (("panel_root", "PANEL ROOT hot-wire template"), ("panel_tip", "PANEL TIP hot-wire template"),
                            ("fin_root", "FIN ROOT template"), ("fin_tip", "FIN TIP template")):
            tx, tz = template_extent(kind)
            n_t += tiled(pdf, title, lambda ax, k=kind: draw_template(ax, k), tx, tz, template_shapes(kind))
    fullsize(OUT / "fullsize_plan_R.pdf", "RIGHT panel plan", lambda ax: draw_plan(ax), px, py)
    fullsize(OUT / "fullsize_plan_L.pdf", "LEFT panel plan", lambda ax: draw_plan(ax, mirror=True), pxl, pyl)
    for kind in ("panel_root", "panel_tip", "fin_root", "fin_tip"):
        tx, tz = template_extent(kind)
        fullsize(OUT / f"fullsize_hotwire_{kind}.pdf", f"{kind} hot-wire template", lambda ax, k=kind: draw_template(ax, k), tx, tz)
    dx = write_dxf()
    stl = write_stl()
    print(json.dumps(nums, indent=1))
    print(f"guide: {pdf_path}  (plan R {n_r} pages, plan L {n_l}, templates {n_t})")
    print("dxf:", [p.name for p in dx]); print("stl:", [p.name for p in stl])


if __name__ == "__main__":
    main()
