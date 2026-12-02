"""Molded fiberglass pod: glass shell, printed internals and PETG mold tiles (milestone M2.7).

The composite build (M2.6) lays the pod up in printed molds instead of
printing it. This module does the CAD thinking for that, in the same recipe
form as :mod:`manta_mapper.cad` (so the Fusion 360 script and ``cad_mesh``
both build it):

* **Outer mold line.** The same pod + blend surface as the printed build,
  run :attr:`CadSettings.mold_trim_mm` past each root face so the shell can be
  laid up long and trimmed back to the face.
* **Parting plane.** A plane through the pod centre section's leading edge
  and the middle of its trailing edge (it tilts by under 0.1 deg). Every
  section's upper skin lies above it and its lower skin below it, so a top
  and a bottom mold come off straight up and straight down with no
  undercut. The faces only lose their draft right at the leading edge,
  where the plane meets the surface tangentially, as on any wing mold.
* **Mold tiles.** Each half is the outer mold line plus a flat
  :attr:`CadSettings.mold_flange_mm` flange all round, about 470 x 410 mm.
  That doesn't fit a 280 mm printable square in two pieces, so each half is
  split into four (one chordwise cut, one on the centreline): **eight
  tiles**. Tiles are glued together on 4 mm steel dowels, then the joined
  mold face is filled, primed, sanded and waxed as one piece. Cone keys on
  the bottom flange drop into sockets in the top flange; M5 bolts through
  counterbores clamp the halves shut. The ends stay open past the trim
  allowance, so there are no end walls to draft and the bag goes round the
  whole mold.
* **Glass shell.** Topside layup everywhere (4 oz +-45 + 2 oz 0/90,
  ``POD_TOPSIDE``). Under the battery bay and the front of the skid the floor
  is a sandwich: 3 mm PVC core and a 4 oz inner face on top of the skin. The
  belly stops 5 mm ahead of the floor carbon strip, so the strip bonds to
  solid laminate. Hatches are cut out of the cured shell and become the lids.
* **Printed internals** (LW-ASA, bonded in with flox): root plates with the
  sleeve bosses, panel-catch magnets, pin and servo-lead holes; inner ribs
  with the sleeve bosses; the battery tray (a ladder frame); hatch frames
  (pod side: rim + ledge + front slot; lid side: a frame bonded under the cut
  glass with a front tab and the magnets); a nose ring the TPU nose cap
  pushes on. The camera mount, nacelle, nose cap and battery stops are shared
  with the printed build.
"""

from __future__ import annotations

import math

import numpy as np

from .cad import Box3, Check, Layout, Recipe, _mirror_y, _shifter, _usable
from .composites import CORES, DEFAULT as COMPOSITE, GLASS_4OZ, POD_BELLY_FACE, POD_TOPSIDE

BIG = 1000.0
PETG_DENSITY = 1.27  # g/cm^3
FLOX_SEAM_G = 10.0  # flox and resin that bond the printed internals in (estimate; the weigh-in settles it)
SEAM_TAPE_W_MM = 25.0  # 4 oz tape over the inside of the parting-line joint


# --------------------------------------------------------------------------
# Layout: parting plane, tiles, keys, bolts, dowels, checks
# --------------------------------------------------------------------------


def parting_plane(lay: Layout) -> tuple[float, float]:
    """(a, b) of the parting plane z = a + b x: through the pod centre section's LE and its TE midpoint."""
    P = lay.pod.loop2d(0.0)
    m = (len(P) + 1) // 2
    le = P[m - 1]
    te = 0.5 * (P[0] + P[-1])
    b = (te[1] - le[1]) / (te[0] - le[0])
    return float(le[1] - b * le[0]), float(b)


def plane_z(pl: tuple[float, float], x) -> np.ndarray | float:
    return pl[0] + pl[1] * np.asarray(x, float) if np.ndim(x) else pl[0] + pl[1] * float(x)


def mold_ys(lay: Layout) -> list[float]:
    """Loft stations of the mold surface: the pod's, plus the trim allowance past each root face."""
    pod = lay.pod
    ye = pod.root_y + lay.st.mold_trim_mm
    return [-ye, -pod.root_y, -pod.w, pod.w, pod.root_y, ye]


def _le_x(lay: Layout, y: float) -> float:
    return lay.pod.station(min(abs(y), lay.pod.root_y)).le_x


def _surface_grid(lay: Layout, step: float = 2.5):
    """Upper / lower outer surface z on a grid over the (extended) planform; NaN off it."""
    pod = lay.pod
    ye = pod.root_y + lay.st.mold_trim_mm
    xs = np.arange(0.0, pod.c0 + 1e-9, step)
    ys = np.arange(0.0, ye + 1e-9, step)
    zu = np.full((len(ys), len(xs)), np.nan)
    zl = np.full_like(zu, np.nan)
    for j, y in enumerate(ys):
        yy = min(y, pod.root_y)
        for i, x in enumerate(xs):
            z = pod.z_out(x, yy)
            if z is not None:
                zl[j, i], zu[j, i] = z
    return xs, ys, zl, zu


def draft_band_mm(lay: Layout, min_draft_deg: float = 2.0) -> float:
    """How far behind the leading edge (along x) the mold faces still have less than ``min_draft_deg`` of draft
    for a straight pull, worst over the span (top and bottom)."""
    pod = lay.pod
    worst = 0.0
    lim = math.tan(math.radians(90.0 - min_draft_deg))
    for y in np.linspace(0.0, pod.root_y, 13):
        s = pod.station(y)
        x = s.le_x + np.linspace(0.0, 0.25, 801) * s.chord
        z = np.array([pod.z_out(xx, y) for xx in x])
        for k in (0, 1):
            slope = np.abs(np.gradient(z[:, k], x))
            steep = np.flatnonzero(slope > lim)
            if len(steep):
                worst = max(worst, float(x[steep.max()] - s.le_x))
    return worst


def parting_margins(lay: Layout, pl: tuple[float, float]) -> tuple[float, float]:
    """(smallest gap between the plane and either skin more than 3 mm from the LE, worst step at the LE)."""
    pod = lay.pod
    gap, step = 99.0, 0.0
    for y in np.linspace(0.0, pod.root_y, 25):
        s = pod.station(y)
        P = pod.loop2d(y)
        m = (len(P) + 1) // 2
        step = max(step, abs(float(P[m - 1][1] - plane_z(pl, P[m - 1][0]))))
        for x in np.linspace(s.le_x + 3.0, pod.c0 - 0.5, 160):
            zl, zu = pod.z_out(x, y)
            zp = plane_z(pl, x)
            gap = min(gap, zp - zl, zu - zp)
    return float(gap), float(step)


def _flange_points(lay: Layout, xs_split: float, ye: float) -> list[tuple[float, float]]:
    """Points along the middle of the flange (right half; mirrored by the caller), about one pitch apart,
    clear of the tile seams, the tile edges and the part."""
    st, pod = lay.st, lay.pod
    F = st.mold_flange_mm
    r = st.mold_key_r_mm[0] + 3.0
    # front: the leading edge, offset outward (forward, and outboard where it sweeps back) by half the flange
    yy = np.linspace(0.0, ye, 400)
    le = np.array([_le_x(lay, y) for y in yy])
    t = np.column_stack([np.gradient(le), np.gradient(yy)])
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    n = np.column_stack([-t[:, 1], t[:, 0]])  # outward: forward / outboard
    front = np.column_stack([le, yy]) + 0.5 * F * n
    aft = np.column_stack([np.full(200, pod.c0 + 0.5 * F), np.linspace(0.0, ye, 200)])
    pts = []
    for line in (front, aft):
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        for d in np.arange(st.mold_pitch_mm / 2, s[-1], st.mold_pitch_mm):
            x, y = np.interp(d, s, line[:, 0]), np.interp(d, s, line[:, 1])
            if y < 12.0 or y > ye - r or abs(x - xs_split) < 12.0 or x < -F + r or x > pod.c0 + F - r:
                continue
            # clear of the part edge (the outline is the LE / TE line)
            if pod.c0 - 1 > x > _le_x(lay, y) - r:
                continue
            pts.append((float(x), float(y)))
    return pts


def mold_layout(lay: Layout) -> dict:
    st, pod = lay.st, lay.pod
    F = st.mold_flange_mm
    pl = parting_plane(lay)
    ye = pod.root_y + st.mold_trim_mm
    xs, ys, zl, zu = _surface_grid(lay)
    z_top = float(np.nanmax(zu)) + st.mold_back_mm
    z_bot = float(np.nanmin(zl)) - st.mold_back_mm
    x0, x1 = -F, pod.c0 + F
    split = round(0.5 * (x0 + x1), 1)
    use = _usable(st)
    tiles = []
    for half in ("top", "bot"):
        for tag, (a, b) in (("fwd", (x0, split)), ("aft", (split, x1))):
            for side, (ya, yb) in (("L", (-ye, 0.0)), ("R", (0.0, ye))):
                pz = plane_z(pl, [a, b])
                zlo, zhi = (float(min(pz)), z_top) if half == "top" else (z_bot, float(max(pz)))
                dims = [b - a, yb - ya, zhi - zlo]
                tiles.append(dict(name=f"mold_{half}_{tag}_{side}", half=half, x0=a, x1=b, y0=ya, y1=yb, z0=zlo, z1=zhi,
                                  bbox=[round(v, 1) for v in dims], spare=float(np.min(use - np.sort(dims)))))
    # alternate key / bolt along each tile's flange (right half), then mirror: the halves are the same both sides
    keys, bolts = [], []
    pts = _flange_points(lay, split, ye)
    for fwd in (True, False):
        mine = sorted((p for p in pts if (p[0] < split) == fwd), key=lambda p: p[1])
        for i, p in enumerate(mine):
            (keys if i % 2 == 0 else bolts).append(p)
    keys += [(x, -y) for x, y in keys]
    bolts += [(x, -y) for x, y in bolts]
    # dowels: across the centreline seam (axis y) and across the chordwise seam (axis x), in the middle of the solid
    dowels = []
    for half in ("top", "bot"):
        def mid(x, y):
            z = pod.z_out(x, min(abs(y), pod.root_y))
            zp = plane_z(pl, x)
            if half == "top":
                s = zp if z is None else max(z[1], zp)
                return 0.5 * (s + z_top)
            s = zp if z is None else min(z[0], zp)
            return 0.5 * (s + z_bot)

        for x in (x0 + 0.5 * F, split - 20.0, split + 20.0, x1 - 0.5 * F):
            dowels.append(dict(half=half, axis="y", p=(x, 0.0, mid(x, 0.0))))
        for y in (15.0, ye - 20.0, -15.0, -(ye - 20.0)):
            dowels.append(dict(half=half, axis="x", p=(split, y, mid(split, y))))
    gap, step = parting_margins(lay, pl)
    band = draft_band_mm(lay)
    vol, area = _petg_estimate(lay, pl, z_top, z_bot, xs, ys, zl, zu, x0, x1)
    petg_g = PETG_DENSITY * (area * st.petg_wall_mm + st.petg_infill * (vol - area * st.petg_wall_mm)) / 1000.0
    out = dict(plane=pl, plane_deg=math.degrees(math.atan(pl[1])), ye=ye, flange=F, split_x=split, z_top=z_top,
               z_bot=z_bot, tiles=tiles, keys=keys, bolts=bolts, dowels=dowels, parting_gap=gap, le_step=step,
               draft_band=band, petg_solid_cm3=vol / 1000.0, petg_g=petg_g)
    out["checks"] = mold_checks(lay, out)
    return out


def _petg_estimate(lay, pl, z_top, z_bot, xs, ys, zl, zu, x0, x1) -> tuple[float, float]:
    """Solid volume (mm^3) and outside area (mm^2) of all eight tiles, by grid integration."""
    F = lay.st.mold_flange_mm
    ye = ys[-1]
    step = xs[1] - xs[0]
    xg = np.arange(x0, x1 + 1e-9, step)
    vol = 0.0
    surf = 0.0
    for j, y in enumerate(ys):
        for x in xg:
            zp = plane_z(pl, x)
            i = int(round(x / step))
            on = 0 <= x <= lay.pod.c0 and 0 <= i < len(xs) and np.isfinite(zu[j, i])
            top = z_top - (max(zu[j, i], zp) if on else zp)
            bot = (min(zl[j, i], zp) if on else zp) - z_bot
            vol += (top + bot) * step * step
    vol *= 2  # both sides of the centreline
    foot = (x1 - x0) * 2 * ye
    # each tile: back + mold face (face ~ 1.15 x its footprint for the curvature) + its four side walls
    for half_h in (z_top, -z_bot):
        surf += 2.15 * foot + 2 * (2 * (x1 - x0) + 2 * 2 * ye) * half_h
    del F
    return vol, surf


def mold_checks(lay: Layout, mo: dict) -> list[Check]:
    st = lay.st
    ch: list[Check] = []
    for t in mo["tiles"]:
        ch.append(Check(f"{t['name']} fits the printer ({' x '.join(f'{v:.0f}' for v in t['bbox'])} mm)", t["spare"], 0, ">=",
                        note=f"spare inside {_usable(st)[0]:.0f} mm"))
    ch.append(Check("parting plane inside the part away from the LE (skins clear the plane)", mo["parting_gap"], 0.2, ">=",
                    note=f"plane z = {mo['plane'][0]:.2f} {mo['plane'][1]:+.5f} x mm, tilted {mo['plane_deg']:.3f} deg: "
                         "top mold pulls up, bottom down, no undercuts"))
    ch.append(Check("parting plane step at the leading edge (blend LE sits off the plane)", mo["le_step"], 0.2, "<=",
                    note="below the print layer height: sanded out of the mold"))
    ch.append(Check("mold face with < 2 deg draft only right at the LE parting line", mo["draft_band"], 4.0, "<=",
                    note="mm behind the LE; wax + PVA release, as for any wing mold"))
    for name, pts in (("keys", mo["keys"]), ("clamp bolts", mo["bolts"])):
        per = {}
        for x, y in pts:
            k = ("fwd" if x < mo["split_x"] else "aft") + ("R" if y > 0 else "L")
            per[k] = per.get(k, 0) + 1
        ch.append(Check(f"every tile has its {name}", min(per.get(k, 0) for k in ("fwdL", "fwdR", "aftL", "aftR")), 1, ">=",
                        unit="count", note=", ".join(f"{k} {v}" for k, v in sorted(per.items()))))
    return ch


def belly_checks(lay: Layout) -> list[Check]:
    b, bat = lay.pod.belly, lay.battery
    if b is None:
        return []
    fwd = (bat["x_min"] - bat["L"] / 2) - b[0]
    aft = b[1] - (bat["x_max"] + bat["L"] / 2)
    side = b[2] - bat["W"] / 2
    st = lay.st
    return [Check("belly sandwich under the pack over its whole travel (fore / aft / side)", min(fwd, aft, side),
                  st.belly_overlap_mm, ">=", note=f"{fwd:.0f} / {aft:.0f} / {side:.0f} mm; core x {b[0]:.0f}-{b[1]:.0f} mm, "
                                                 f"+-{b[2]:.0f} mm"),
            Check("floor strip on solid laminate (core stops ahead of it)",
                  (lay.strip["x"] - st.strip_w_mm / 2) - b[1], st.belly_edge_mm, ">=")]


# --------------------------------------------------------------------------
# Glass masses (the weights.py pod line, replaced)
# --------------------------------------------------------------------------


def shell_areas(lay: Layout, n_y: int = 61) -> dict:
    """Wetted area of the trimmed shell (behind the nose cap) and of the belly core, in m^2, and their x centroids (mm)."""
    pod, st = lay.pod, lay.st
    ys = np.linspace(-pod.root_y, pod.root_y, n_y)
    per, xc = [], []
    for y in ys:
        P = pod.loop2d(y)
        mid = 0.5 * (P[1:] + P[:-1])
        ds = np.linalg.norm(np.diff(P, axis=0), axis=1)
        keep = mid[:, 0] >= st.nose_len_mm
        per.append(ds[keep].sum())
        xc.append((mid[keep, 0] * ds[keep]).sum() / max(ds[keep].sum(), 1e-9))
    per, xc = np.array(per), np.array(xc)
    area = float(np.trapezoid(per, ys)) / 1e6
    x_shell = float(np.trapezoid(per * xc, ys) / np.trapezoid(per, ys))
    b = pod.belly or (0.0, 0.0, 0.0)
    core = (b[1] - b[0]) * 2 * b[2] / 1e6
    return dict(shell_m2=area, shell_x=x_shell, core_m2=core, core_x=0.5 * (b[0] + b[1]))


def seam_length_mm(lay: Layout) -> float:
    """Parting-line joint: both leading edges (pod front + blend) and the trailing edge."""
    pod = lay.pod
    yy = np.linspace(0, pod.root_y, 100)
    le = np.array([_le_x(lay, y) for y in yy])
    return float(2 * np.sum(np.hypot(np.diff(le), np.diff(yy))) + 2 * pod.root_y)


def shell_masses(lay: Layout) -> list[tuple[str, float, float]]:
    """(item, mass g, x mm) of the glass parts the CAD doesn't print: shell, belly core + face, seam tape, flox."""
    a = shell_areas(lay)
    core = CORES[COMPOSITE.belly_core]
    out = [("glass shell: topside layup all over (lids included)", a["shell_m2"] * POD_TOPSIDE.areal_kg_m2 * 1000, a["shell_x"]),
           ("belly sandwich: PVC core + inner 4 oz face", a["core_m2"] * (core.density * COMPOSITE.belly_core_t_m
                                                                          + POD_BELLY_FACE.areal_kg_m2) * 1000, a["core_x"]),
           ("parting-line seam tape, 4 oz x 25 mm", seam_length_mm(lay) * SEAM_TAPE_W_MM / 1e6 * GLASS_4OZ.areal_kg_m2 * 1000,
            0.5 * lay.pod.c0),
           ("flox and resin bonding the internals", FLOX_SEAM_G, float(lay.strip["x"]))]
    return out


# --------------------------------------------------------------------------
# Recipe: glass pod + printed internals
# --------------------------------------------------------------------------


def glass_pod(R: Recipe, lay: Layout):
    """Reference glass shell, belly core and lid glass, plus the printed internals bonded into the shell.
    Returns (outer, cavity, shifted) for the parts both builds share."""
    st, pod = lay.st, lay.pod
    w = pod.wall
    ys = [-pod.root_y, -pod.w, pod.w, pod.root_y]

    def loft(name, inset):
        return R.loft(name, [pod.loop3d(y, inset) for y in ys])

    outer = loft("pod_outer", 0.0)
    gin = loft("glass_inner", w)
    nose_in = R.loft("nose_inset", [pod.loop3d(y, st.nose_wall_mm) for y in pod.lofts_y(st.nose_wall_mm)])
    nose_clear = R.loft("nose_inset_clear", [pod.loop3d(y, st.nose_wall_mm + st.joint_clear_mm)
                                             for y in pod.lofts_y(st.nose_wall_mm)])
    ring_in = loft("nose_ring_inner", st.nose_wall_mm + st.joint_clear_mm + st.nose_ring_band_mm)
    ring_bond_in = loft("nose_ring_bond_inner", w + st.nose_ring_band_mm)
    b = pod.belly
    t_floor = st.belly_core_mm + st.belly_face_mm
    belly_box = R.box("belly_box", (b[0], -b[2], -BIG), (b[1], b[2], BIG))
    up = R.move("pod_outer_up_skin", outer, (0, 0, w))
    up_core = R.move("pod_outer_up_core", outer, (0, 0, w + st.belly_core_mm))
    up_all = R.move("pod_outer_up_floor", outer, (0, 0, w + t_floor))
    floor_slab = R.inter("belly_floor", [belly_box, R.diff("belly_floor_band", gin, [up_all])])
    cav = R.diff("glass_cavity", gin, [floor_slab])
    shifted = _shifter(R, cav, "gcav")
    shell_raw = R.diff("glass_shell_raw", outer, [gin])
    trim = R.box("glass_trim", (st.nose_len_mm, -BIG, -BIG), (BIG, BIG, BIG))
    shell = R.inter("glass_shell", [shell_raw, trim])
    shell_cuts = []

    # ---- spar joint: root plates and inner ribs, both sides -------------------------
    r_sl = st.sleeve_od_mm / 2
    r_boss = r_sl + st.boss_wall_mm
    sx = lay.strip["x"]
    slot_slab = R.box("strip_notch_slab", (sx - st.strip_w_mm / 2 - 0.3, -BIG, -BIG), (sx + st.strip_w_mm / 2 + 0.3, BIG, BIG))
    tn = st.strip_t_mm + 0.3
    notch = R.union("strip_notches", [R.inter("strip_notch_floor", [slot_slab, R.diff("strip_notch_fband", cav, [shifted(-tn)])]),
                                      R.inter("strip_notch_roof", [slot_slab, R.diff("strip_notch_rband", cav, [shifted(tn)])])])
    for sgn, side in ((1, "R"), (-1, "L")):
        def P(p):
            return np.asarray(p) if sgn > 0 else _mirror_y(p)

        on = lay.point_on_spar
        # inner rib: web + boss, notched for the strips, bored for the sleeve
        ir = lay.inner_rib
        y0, y1 = sorted([sgn * ir["y0"], sgn * ir["y1"]])
        web = R.inter(f"rib_inner_web_{side}", [R.box(f"rib_inner_box_{side}", (ir["x0"], y0, -BIG), (ir["x1"], y1, BIG)), cav])
        bo0, bo1 = ir["boss"]
        boss = R.inter(f"rib_inner_boss_{side}", [R.cyl(f"rib_inner_boss_raw_{side}", P(on(bo0)), P(on(bo1)), r_boss), cav])
        bore = R.cyl(f"rib_sleeve_bore_{side}", P(on(-st.sleeve_len_mm - 5)), P(on(8)), r_sl + st.sleeve_bond_gap_mm)
        rib = R.diff(f"rib_inner_{side}", R.union(f"rib_inner_raw_{side}", [web, boss]), [bore, notch])
        R.part(f"rib_inner_{side}", rib, "LW-ASA", orient="flat side down",
               note="flox to the glass floor and roof; the strips pass through the notches; sleeve epoxied in the boss")
        # root plate: closes the shell's open end (the panel's mating face) + root rib + boss + catch magnets
        rr = lay.root_rib
        yp0, yp1 = sorted([sgn * (pod.root_y - st.root_plate_mm), sgn * pod.root_y])
        plate = R.inter(f"rib_root_plate_{side}", [R.box(f"rib_root_plate_box_{side}", (-BIG, yp0, -BIG), (BIG, yp1, BIG)), cav])
        y0, y1 = sorted([sgn * rr["y0"], sgn * rr["y1"]])
        wd = rr["window"]
        web = R.diff(f"rib_root_web_{side}", R.inter(f"rib_root_web_raw_{side}",
                                                    [R.box(f"rib_root_box_{side}", (rr["x0"], y0, -BIG), (rr["x1"], y1, BIG)), cav]),
                     [R.box(f"rib_root_window_{side}", (wd["x0"], y0 - 1, wd["z0"]), (wd["x1"], y1 + 1, wd["z1"]))])
        bo0, bo1 = rr["boss"]
        items = [plate, web, R.inter(f"rib_root_boss_{side}", [R.cyl(f"rib_root_boss_raw_{side}", P(on(bo0)), P(on(bo1)), r_boss), cav])]
        cuts = [R.cyl(f"rib_root_bore_{side}", P(on(-st.sleeve_len_mm - 5)), P(on(8)), r_sl + st.sleeve_bond_gap_mm)]
        for i, m in enumerate(lay.magnets):
            items.append(R.inter(f"rib_root_mboss_{side}{i}", [R.cyl(f"rib_root_mboss_raw_{side}{i}", P(m - [0, 8.0, 0]),
                                                                       P(m + [0, 1.0, 0]), st.magnet_d_mm / 2 + 3), cav]))
            cuts.append(R.cyl(f"rib_root_mpocket_{side}{i}", P(m - [0, st.magnet_t_mm + 0.2, 0]), P(m + [0, 2.0, 0]),
                              st.magnet_d_mm / 2 + st.pocket_clear_mm))
        pp = lay.pin["p"]
        cuts.append(R.cyl(f"rib_root_pin_{side}", P(pp - lay.spar_dir * st.pin_depth_mm), P(pp + lay.spar_dir * 5),
                          st.pin_d_mm / 2 + st.pin_clear_mm))
        sh = lay.servo_hole
        cuts.append(R.cyl(f"rib_root_servo_hole_{side}", P(sh - [0, 12, 0]), P(sh + [0, 3, 0]), st.servo_lead_hole_mm / 2))
        R.part(f"rib_root_{side}", R.diff(f"rib_root_{side}", R.union(f"rib_root_raw_{side}", items), cuts), "LW-ASA",
               orient="mating face down", note="flox into the shell's open end, face flush with the trimmed glass; "
                                                 "sleeve epoxied through both ribs")
    # carbon strip caps (reference): bonded straight to the glass floor and roof
    sh_ = lay.strip["half"]
    sslab = R.box("strip_slab", (sx - st.strip_w_mm / 2, -sh_, -BIG), (sx + st.strip_w_mm / 2, sh_, BIG))
    for tag, band in (("floor", R.diff("strip_fband", cav, [shifted(-st.strip_t_mm)])),
                      ("roof", R.diff("strip_rband", cav, [shifted(st.strip_t_mm)]))):
        R.part(f"strip_{tag}", R.inter(f"strip_{tag}", [sslab, band]), "10x1 mm pultruded carbon strip", printed=False,
               note="bonded to the glass with flox before the ribs go in")
        R.parts[-1]["colour"] = "#222222"

    # ---- battery tray: two rails and two cross ties on the belly --------------------
    tr = lay.tray
    rails = []
    for s in (-1, 1):
        y = s * tr["rail_y"]
        rb = R.box(f"tray_rail_box_{'L' if s < 0 else 'R'}", (tr["x0"], y - st.rail_w_mm / 2, -BIG),
                   (tr["x1"], y + st.rail_w_mm / 2, tr["rail_top"]))
        rails.append(R.inter(f"tray_rail_{'L' if s < 0 else 'R'}", [rb, cav]))
    tie_band = R.diff("tray_tie_band", cav, [shifted(-3.0)])
    for i, (xa, xb) in enumerate(((tr["x0"], tr["x0"] + 6), (tr["x1"] - 6, tr["x1"]))):
        rails.append(R.inter(f"tray_tie_{i}", [R.box(f"tray_tie_box_{i}", (xa, -tr["rail_y"], -BIG), (xb, tr["rail_y"], BIG)), tie_band]))
    tcuts = [R.box(f"tray_slot_{i}", (x - st.slot_w_mm / 2, -tr["rail_y"] - st.rail_w_mm, tr["rail_top"] - st.slot_depth_mm),
                   (x + st.slot_w_mm / 2, tr["rail_y"] + st.rail_w_mm, tr["rail_top"] + 1)) for i, x in enumerate(tr["slots"])]
    for i, x in enumerate(tr["straps"]):
        fl = max(pod.z_in(xx, tr["rail_y"])[0] for xx in (x - st.strap_w_mm / 2, x + st.strap_w_mm / 2))
        tcuts.append(R.box(f"strap_tunnel_{i}", (x - st.strap_w_mm / 2, -tr["rail_y"] - st.rail_w_mm, fl + 0.6),
                           (x + st.strap_w_mm / 2, tr["rail_y"] + st.rail_w_mm, fl + 2.6)))
    R.part("battery_tray", R.diff("battery_tray", R.union("battery_tray_raw", rails), tcuts), "LW-ASA", orient="rails up",
           note="flox to the belly sandwich; stops key into the slots, straps run through the tunnels")

    # ---- hatches: cut from the cured shell; printed frames under the opening and under the lid ----
    for h in lay.hatches:
        n = h["name"]
        x0, x1, hw = h["x0"], h["x1"], h["half_w"]
        k2 = st.kerf_mm / 2

        def hb(tag, grow, z0=-BIG, z1=BIG):
            return R.box(f"hatch_{n}_{tag}", (x0 - grow, -hw - grow, z0), (x1 + grow, hw + grow, z1))

        deep = R.diff(f"hatch_{n}_band_all", cav, [shifted(st.lid_frame_mm + st.ledge_mm)])  # under the roof glass
        flange = R.diff(f"hatch_{n}_band_flange", cav, [shifted(st.frame_flange_mm)])
        lid_band = R.diff(f"hatch_{n}_band_lid", cav, [shifted(st.lid_frame_mm)])
        ledge_band = R.diff(f"hatch_{n}_band_ledge", shifted(st.lid_frame_mm), [shifted(st.lid_frame_mm + st.ledge_mm)])
        rim = R.union(f"hatch_{n}_rim", [
            R.inter(f"hatch_{n}_rim_fl", [R.diff(f"hatch_{n}_rim_ring", hb("rim_out", st.frame_rim_mm), [hb("open", 0)]), flange]),
            R.inter(f"hatch_{n}_rim_wall", [R.diff(f"hatch_{n}_wall_ring", hb("wall_out", st.frame_flange_mm), [hb("open2", 0)]), deep])])
        ledge = R.inter(f"hatch_{n}_ledge", [R.diff(f"hatch_{n}_ledge_ring", hb("ledge_out", 0.5), [hb("ledge_in", -st.ledge_w_mm)]),
                                             ledge_band])
        hk = h["hook"]
        slot = R.inter(f"hatch_{n}_slot", [R.box(f"hatch_{n}_slot_box", (x0 - st.hook_len_mm - 1, -hk["half_w"] - 1, -BIG),
                                                 (x0 + 1, hk["half_w"] + 1, BIG)), lid_band])
        frame_cuts = [slot]
        lid_cuts = []
        for j, (mx, my) in enumerate(h["magnets"]):
            zr = pod.z_in(mx, my)[1] - st.lid_frame_mm
            frame_cuts.append(R.cyl(f"hatch_{n}_fpocket_{j}", (mx, my, zr - st.hatch_magnet_t_mm - 0.2), (mx, my, zr + 1),
                                    st.hatch_magnet_d_mm / 2 + st.pocket_clear_mm))
            lid_cuts.append(R.cyl(f"hatch_{n}_lpocket_{j}", (mx, my, zr - 1), (mx, my, zr + st.hatch_magnet_t_mm + 0.2),
                                  st.hatch_magnet_d_mm / 2 + st.pocket_clear_mm))
        R.part(f"hatch_{n}_frame", R.diff(f"hatch_{n}_frame", R.union(f"hatch_{n}_frame_raw", [rim, ledge]), frame_cuts), "LW-ASA",
               orient="ledge down", note="flox under the roof round the cut line before cutting; the lid rests on the ledge, "
                                         "its tab slides into the front slot, 2 magnets at the back")
        # lid: the cut-out glass + a frame bonded under it (tab forward under the rim)
        lid_box = hb("lid", -k2)
        lid_ring = R.diff(f"hatch_{n}_lid_ring", lid_box, [hb("lid_in", -k2 - st.lid_frame_w_mm)])
        tab = R.box(f"hatch_{n}_tab_box", (x0 - st.hook_len_mm, -hk["half_w"], -BIG), (x0 + 2, hk["half_w"], BIG))
        lid_frame = R.inter(f"hatch_{n}_lid_frame_raw", [R.union(f"hatch_{n}_lid_plan", [lid_ring, tab]), lid_band])
        R.part(f"hatch_{n}_lid_frame", R.diff(f"hatch_{n}_lid_frame", lid_frame, lid_cuts), "LW-ASA", orient="glass side down",
               note="flox under the cut-out glass" + ("; GPS on its underside" if n == "front" else ""))
        R.part(f"hatch_{n}_lid_glass", R.inter(f"hatch_{n}_lid_glass", [shell, lid_box]), "glass (cut from the shell)",
               printed=False, note=f"cut with a {st.kerf_mm:g} mm disc along the frame's inner edge")
        R.parts[-1]["colour"] = "#cfe3d4"
        shell_cuts.append(hb("cut", k2))

    # ---- nose ring (printed) and TPU nose cap ------------------------------------------
    L = st.joint_lap_mm
    ring_slab_f = R.box("nose_ring_fwd", (st.nose_len_mm - L, -BIG, -BIG), (st.nose_len_mm, BIG, BIG))
    ring_slab_a = R.box("nose_ring_aft", (st.nose_len_mm, -BIG, -BIG), (st.nose_len_mm + L, BIG, BIG))
    ring = R.union("nose_ring_raw", [R.inter("nose_ring_spigot", [ring_slab_f, R.diff("nose_ring_sp_band", nose_clear, [ring_in])]),
                                     R.inter("nose_ring_bond", [ring_slab_a, R.diff("nose_ring_bd_band", cav, [ring_bond_in])])])
    R.part("nose_ring", ring, "LW-ASA", orient="spigot up",
           note="flox inside the trimmed front edge of the shell; the TPU cap pushes on over the spigot")
    nose_region = R.box("nose_region", (-BIG, -BIG, -BIG), (st.nose_len_mm, BIG, BIG))
    R.part("nose_cap", R.diff("nose_cap", R.inter("nose_cap_raw", [outer, nose_region]), [nose_in]), "TPU 95A",
           orient="open end down", note="push on over the nose ring; a strip of tape holds it")

    # ---- cuts through the shell: camera window, nacelle hole, tongue bolts ------------
    cam, nc = lay.camera, lay.nacelle
    wnd = cam["window"]
    shell_cuts.append(R.box("camera_window", (wnd["x0"], -wnd["y"], -BIG), (wnd["x1"], wnd["y"], cam["floor_in"] + 0.5)))
    shell_cuts.append(R.cyl("nacelle_hole", (nc["x_a"], 0, nc["z"]), (nc["x_fw"] + 1, 0, nc["z"]), nc["r_a"] + 0.3, nc["r_b"] + 0.3))
    for i, (bx, by) in enumerate(nc["bolts"]):
        shell_cuts.append(R.cyl(f"tongue_bolt_{i}", (bx, by, -60), (bx, by, 30), st.bolt_hole_d_mm / 2))
    R.part("pod_shell_glass", R.diff("pod_shell_glass", shell, shell_cuts), "glass: 4 oz +-45 + 2 oz 0/90", printed=False,
           note="laid up in the two molds, joined wet along the parting line, trimmed at the nose and root faces")
    R.parts[-1]["colour"] = "#cfe3d4"
    core = R.inter("pod_belly_core", [belly_box, R.diff("belly_core_band", up, [up_core]), gin])
    R.part("pod_belly_core", core, f"PVC H60 {st.belly_core_mm:g} mm + 4 oz inner face", printed=False,
           note="laid on the first ply in the bottom mold, edges chamfered 45 deg")
    R.parts[-1]["colour"] = "#e8c766"
    return outer, cav, shifted


# --------------------------------------------------------------------------
# Recipe: mold tiles
# --------------------------------------------------------------------------


def mold_tiles(R: Recipe, lay: Layout) -> None:
    st, pod, mo = lay.st, lay.pod, lay.molds
    a, b = mo["plane"]
    oml = R.loft("mold_oml", [pod.loop3d(y) for y in mold_ys(lay)])
    phi = -math.degrees(math.atan(b))
    hs = {}
    for half, (z0, z1) in (("top", (0.0, BIG)), ("bot", (-BIG, 0.0))):
        box = R.box(f"mold_hs_{half}_box", (-BIG, -BIG, z0), (BIG, BIG, z1))
        hs[half] = R.move(f"mold_hs_{half}", R.rotate(f"mold_hs_{half}_rot", box, (0, 1, 0), phi, (0, 0, 0)), (0, 0, a))
    r0, r1 = st.mold_key_r_mm
    h, c = st.mold_key_h_mm, st.mold_key_clear_mm
    slope = (r0 - r1) / h
    keys, sockets = [], []
    for i, (x, y) in enumerate(mo["keys"]):
        zp = plane_z(mo["plane"], x)
        keys.append((x, y, R.cyl(f"mold_key_{i}", (x, y, zp - 0.5), (x, y, zp + h), r0 + 0.5 * slope, r1)))
        sockets.append((x, y, R.cyl(f"mold_socket_{i}", (x, y, zp - 1.0), (x, y, zp + h + c), r0 + slope + c, r1 - slope * c + c)))
    holes, cbs = [], {"top": [], "bot": []}
    for i, (x, y) in enumerate(mo["bolts"]):
        zp = plane_z(mo["plane"], x)
        holes.append(R.cyl(f"mold_bolt_{i}", (x, y, mo["z_bot"] - 1), (x, y, mo["z_top"] + 1), st.mold_bolt_d_mm / 2))
        cbs["top"].append(R.cyl(f"mold_cb_top_{i}", (x, y, zp + st.mold_bolt_land_mm), (x, y, mo["z_top"] + 1),
                                st.mold_bolt_cb_d_mm / 2))
        cbs["bot"].append(R.cyl(f"mold_cb_bot_{i}", (x, y, mo["z_bot"] - 1), (x, y, zp - st.mold_bolt_land_mm),
                                st.mold_bolt_cb_d_mm / 2))
    dw = {"top": [], "bot": []}
    for i, d in enumerate(mo["dowels"]):
        p = np.asarray(d["p"], float)
        u = np.array([0, 1.0, 0]) if d["axis"] == "y" else np.array([1.0, 0, 0])
        dw[d["half"]].append(R.cyl(f"mold_dowel_{i}", p - u * st.mold_dowel_depth_mm, p + u * st.mold_dowel_depth_mm,
                                   st.mold_dowel_d_mm / 2))
    for t in mo["tiles"]:
        half = t["half"]
        box = R.box(f"{t['name']}_box", (t["x0"], t["y0"], t["z0"] - 2.0 if half == "top" else t["z0"]),
                    (t["x1"], t["y1"], t["z1"] if half == "top" else t["z1"] + 2.0))
        inside = (lambda x, y: t["x0"] < x < t["x1"] and t["y0"] < y < t["y1"])
        body = R.diff(f"{t['name']}_raw", R.inter(f"{t['name']}_block", [box, hs[half]]), [oml])
        if half == "bot":
            mine = [k for x, y, k in keys if inside(x, y)]
            if mine:
                body = R.union(f"{t['name']}_keyed", [body, *mine])
            cuts = [*holes, *cbs["bot"], *dw["bot"]]
        else:
            cuts = [s for x, y, s in sockets if inside(x, y)] + [*holes, *cbs["top"], *dw["top"]]
        R.part(t["name"], R.diff(t["name"], body, cuts), "PETG", orient="back on the bed, mold face up; 4 walls, 15 % gyroid",
               note="glue the four tiles of each half on 4 mm dowels, then fill, prime, sand to 1000 grit, wax + PVA")
        R.parts[-1]["colour"] = "#8fb3d9" if half == "top" else "#6f93b9"
        R.parts[-1]["group"] = "mold"


def petg_print_g(lay: Layout, stats: dict) -> float:
    """PETG for all the mold tiles as printed (walls + infill), from the meshes' volume and surface area."""
    st = lay.st
    g = 0.0
    for n, s in stats.items():
        if n.startswith("mold_"):
            shell = s["area_cm2"] * st.petg_wall_mm / 10.0
            g += PETG_DENSITY * (shell + st.petg_infill * max(s["volume_cm3"] - shell, 0.0)) * s["count"]
    return g


def report_lines(lay: Layout, stats: dict | None = None) -> list[str]:
    st, mo = lay.st, lay.molds
    L = []
    out = L.append
    a = shell_areas(lay)
    out("-- Molded pod (M2.7) --")
    out(f"Shell: {POD_TOPSIDE.name}, {st.glass_skin_mm:.2f} mm, {a['shell_m2']*1e4:.0f} cm^2 behind the nose cap; belly sandwich "
        f"x {lay.pod.belly[0]:.0f}-{lay.pod.belly[1]:.0f} mm, +-{lay.pod.belly[2]:.0f} mm ({a['core_m2']*1e4:.0f} cm^2, "
        f"{a['core_m2']/a['shell_m2']:.0%} of the shell; M2.6 assumed 30 %), floor {st.glass_skin_mm + st.belly_core_mm + st.belly_face_mm:.1f} mm")
    for name, m, x in shell_masses(lay):
        out(f"  {name:<52s} {m:5.1f} g at x = {x:.0f} mm")
    out(f"Parting plane z = {mo['plane'][0]:.2f} {mo['plane'][1]:+.5f} x mm ({mo['plane_deg']:.3f} deg): skins clear it by "
        f">= {mo['parting_gap']:.2f} mm away from the LE; under 2 deg of draft only "
        + (f"in the first {mo['draft_band']:.1f} mm behind the LE" if mo["draft_band"] >= 0.1 else "on the LE line itself"))
    out(f"Molds: 2 halves x 4 tiles, split at x = {mo['split_x']:.0f} mm and on the centreline; {mo['flange']:.0f} mm flange, "
        f"open ends {st.mold_trim_mm:.0f} mm past each root face; back faces at z = {mo['z_top']:.0f} / {mo['z_bot']:.0f} mm")
    out(f"  {len(mo['keys'])} cone keys, {len(mo['bolts'])} M5 clamp bolts, {len(mo['dowels'])} dowels; PETG about "
        f"{mo['petg_g']/1000:.2f} kg (grid estimate) at {st.petg_infill:.0%} infill with {st.petg_wall_mm:g} mm walls "
        f"({mo['petg_solid_cm3']:.0f} cm^3 solid)")
    for t in mo["tiles"]:
        out(f"  {t['name']:<18s} x {t['x0']:.0f}-{t['x1']:.0f}, y {t['y0']:.0f}-{t['y1']:.0f} mm, bounding box "
            f"{' x '.join(f'{v:.0f}' for v in t['bbox'])} mm")
    return L


__all__ = ["BIG", "Box3", "belly_checks", "glass_pod", "mold_layout", "mold_tiles", "parting_plane", "report_lines",
           "shell_areas", "shell_masses"]


# --------------------------------------------------------------------------
# Picture
# --------------------------------------------------------------------------


def render(recipe: Recipe, built: dict, path, exploded: float = 1.0) -> None:  # pragma: no cover - visual
    """Left: the glass shell (see-through) with the printed internals, lids lifted. Right: the eight mold tiles
    opened up round the shell."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    light = np.array([0.35, -0.45, 0.82])
    light /= np.linalg.norm(light)
    colour = {"pod_shell_glass": "#9fd3b0", "pod_belly_core": "#e8c766", "rib_": "#d9822b", "battery_tray": "#2a9d5c",
              "hatch_front_frame": "#c0392b", "hatch_rear_frame": "#c0392b", "hatch_front_lid": "#7f8c8d",
              "hatch_rear_lid": "#7f8c8d", "nose_ring": "#8e44ad", "nose_cap": "#333333", "nacelle": "#666666",
              "camera_mount": "#cc4444", "strip_": "#222222", "mold_top": "#8fb3d9", "mold_bot": "#5b7fa6"}

    def col(name):
        return next((c for k, c in colour.items() if name.startswith(k)), "#999999")

    def draw(ax, names, offs, alpha):
        allv = []
        for p in recipe.parts:
            if p["name"] not in names:
                continue
            mesh = built[p["solid"]].to_mesh()
            V = np.asarray(mesh.vert_properties)[:, :3] + np.asarray(offs.get(p["name"], (0, 0, 0))) * exploded
            T = np.asarray(mesh.tri_verts)
            tri = V[T]
            nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
            nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
            shade = 0.45 + 0.55 * np.clip(np.abs(nrm @ light), 0, 1)
            fc = np.clip(np.array(matplotlib.colors.to_rgb(col(p["name"])))[None, :] * shade[:, None], 0, 1)
            a = alpha.get(p["name"], 1.0)
            fc = np.column_stack([fc, np.full(len(fc), a)])
            ax.add_collection3d(Poly3DCollection(tri, facecolors=fc, edgecolors="none"))
            allv.append(V)
        allv = np.vstack(allv)
        lo, hi = allv.min(0), allv.max(0)
        mid, r = (lo + hi) / 2, (hi - lo).max() / 2 * 0.78
        ax.set_xlim(mid[0] - r, mid[0] + r)
        ax.set_ylim(mid[1] - r, mid[1] + r)
        ax.set_zlim(mid[2] - r, mid[2] + r)
        ax.set_box_aspect((1, 1, 1))
        ax.set_axis_off()

    inside = [p["name"] for p in recipe.parts if p["name"].startswith(
        ("pod_shell_glass", "pod_belly_core", "rib_", "battery_tray", "hatch_", "nose_", "nacelle", "camera_mount", "strip_"))]
    offs = {n: (0, 0, 55) for n in inside if n.startswith("hatch_") and "lid" in n}
    offs.update({"nose_cap": (-40, 0, 0), "nose_ring": (-20, 0, 0), "nacelle": (50, 0, 0)})
    fig = plt.figure(figsize=(15, 7))
    ax = fig.add_subplot(1, 2, 1, projection="3d")
    draw(ax, inside, offs, {"pod_shell_glass": 0.18})
    ax.view_init(elev=32, azim=-128)
    ax.set_title("glass shell (see-through), PVC belly (yellow) and the printed internals; lids lifted", fontsize=10)
    molds = [p["name"] for p in recipe.parts if p["name"].startswith("mold_")]
    mo = {}
    for n in molds:
        dz = 75 if "_top_" in n else -60
        dx = -18 if "_fwd_" in n else 18
        dy = -18 if n.endswith("_L") else 18
        mo[n] = (dx, dy, dz)
    bx = fig.add_subplot(1, 2, 2, projection="3d")
    draw(bx, molds + ["pod_shell_glass"], mo, {"pod_shell_glass": 0.6})
    bx.view_init(elev=22, azim=-118)
    bx.set_title("eight PETG mold tiles, opened: top half (light), bottom half (dark), shell between", fontsize=10)
    fig.suptitle("Manta Mapper M2.7: molded fiberglass pod", fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)
