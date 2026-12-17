"""Mark Two (Markforged) versions of the v6 hard points: motor mount, hi-start tow hook and spar-sleeve ribs.

NMSU gave the team access to a Markforged Mark Two (Onyx = nylon + chopped carbon, with continuous carbon fibre laid
into chosen layers). Ethan (2026-12-17) chose to print the parts that would otherwise be cut by hand or bought as
hardware on it. This script builds those parts from the same v6 geometry as ``tools/cad_v6.py`` (it imports it), checks
them against the rest of the v6 model, and writes STEP + STL files and a report. The v6 models in ``cad/v6_full`` and
``cad/v6_printed`` are not changed; the parts here replace, one for one:

    motor mount / firewall (G10 3 mm)  -> MF motor mount: flange + bonding collar, radial bolt slots
    hi-start tow hook (aluminium)      -> MF tow hook: hook profile in the print plane, carbon follows the load
    inner rib L/R (PETG)               -> MF inner ribs: same outline + a 15 mm boss round the sleeve

Units mm; x aft from the pod nose, y to the right wing, z up (same as cad_v6).

    python tools/markforged_v6.py                  # glass flight aircraft  -> cad/v6_markforged/glass/
    python tools/markforged_v6.py --build printed  # printed test build     -> cad/v6_markforged/printed/
"""
from __future__ import annotations

import dataclasses as dc
import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import cadquery as cq
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "src"))

import cad_v6 as V6  # noqa: E402
from export_v6_step import cylinder  # noqa: E402

OUT_ROOT = ROOT / "cad/v6_markforged"
ONYX_G_CM3 = 1.2  # Markforged Onyx datasheet
CF_G_CM3 = 1.4  # Markforged continuous carbon (only part of each part's volume; see report)
#: Mark Two build volume (Markforged spec sheet): 320 x 132 x 154 mm
BED = (320.0, 132.0, 154.0)


@dataclass(frozen=True)
class MarkTwo:
    # motor mount: flange on the nacelle's aft end face + a collar bonded into the nacelle bore
    flange_t: float = 4.0  # replaces the 3 mm G10 plate; the motor stays where it was (flange aft face = x 431)
    collar_len: float = 12.0  # bonding length inside the nacelle bore
    collar_wall: float = 2.0
    bore_clear: float = 0.2  # radial glue gap in the 34 mm bore
    slot_r: tuple[float, float] = (8.0, 12.5)  # radial bolt slots: fit 16/19 mm and 25 mm M3 patterns
    slot_w: float = 3.3  # M3 clearance
    centre_hole_d: float = 10.0  # shaft end + circlip clearance, motor leads through to the ESC
    # tow hook: profile drawn in the x-z plane, printed lying on its side so the carbon loops the hook
    hook_w: float = 10.0  # y thickness = print height
    hook_base: tuple[float, float] = (40.0, 3.5)  # base plate length (x) and thickness (z)
    hook_post: float = 5.0  # post length along x, forward end of the throat
    hook_throat: float = 7.0  # gap between base and finger for the hi-start ring (steel ring, ~3-4 mm wire)
    hook_finger: tuple[float, float] = (16.0, 6.0)  # finger length (x, pointing AFT) and depth (z)
    hook_bolt_dx: float = 15.0  # two M3 bolts through the base, +-15 mm from the hook station
    hook_load_n: float = 150.0  # design pull: ~5.8 g at the 2.65 kg design mass (hi-start peak + margin)
    # ribs: same 4 mm plate as cad_v6 + a boss round the sleeve on the outboard side
    boss_len: float = 15.0  # M2.2 printed rib boss length
    boss_wall: float = 3.0


MF = MarkTwo()


def motor_mount(m: V6.Model) -> cq.Shape:
    C = V6.C
    x0 = C.nacelle_x[2]  # nacelle aft end face (the G10 plate sat on it)
    bore = C.nacelle_d - 6  # nacelle bore modelled in cad_v6
    fl = V6.cyl_x(x0, x0 + MF.flange_t, 0, 0, C.nacelle_d)
    od = bore - 2 * MF.bore_clear
    col = V6.cyl_x(x0 - MF.collar_len, x0, 0, 0, od).cut(V6.cyl_x(x0 - MF.collar_len, x0, 0, 0, od - 2 * MF.collar_wall))
    part = fl.fuse(col).clean()
    part = part.cut(V6.cyl_x(x0 - MF.collar_len - 1, x0 + MF.flange_t + 1, 0, 0, MF.centre_hole_d))
    r0, r1 = MF.slot_r
    for k in range(4):
        a = math.radians(45 + 90 * k)  # on the diagonals, clear of the motor-lead path at the top/bottom
        cy, cz = math.cos(a), math.sin(a)
        slot = (cq.Workplane("YZ").workplane(offset=x0 - 1)
                .center(0.5 * (r0 + r1) * cy, 0.5 * (r0 + r1) * cz)
                .transformed(rotate=(0, 0, math.degrees(a))).slot2D(r1 - r0 + MF.slot_w, MF.slot_w)
                .extrude(MF.flange_t + 2).val())
        part = part.cut(slot)
    return part


def tow_hook(pod) -> tuple[cq.Shape, dict]:
    C = V6.C
    x, (bl, bt) = C.hook_x, MF.hook_base
    zh = pod.z_out(x, 0)[0] - C.skid_t  # base top: under the skid, as in cad_v6 (bolted through skid + belly)
    p, th, (fl, fd) = MF.hook_post, MF.hook_throat, MF.hook_finger
    xf = x - fl / 2  # post sits at the FORWARD end; the finger points AFT so the ring slides off when the line goes aft
    pts = [(x - bl / 2, zh), (x + bl / 2, zh), (x + bl / 2, zh - bt),  # base plate
           (xf + p, zh - bt),  # throat roof, aft of the post
           (xf + p, zh - bt - th),  # throat back wall = post's aft face
           (xf + fl, zh - bt - th + 1.5),  # finger top, sloping up 1.5 mm to the tip (ring release)
           (xf + fl, zh - bt - th - fd + 2.0),  # tip, chamfered
           (xf + fl - 3.0, zh - bt - th - fd),
           (xf - 2.0, zh - bt - th - fd),  # finger underside
           (xf - 2.0, zh - bt - 2.0),  # post front face, blended into the base
           (x - bl / 2 + 4.0, zh - bt)]
    prof = cq.Workplane("XZ").polyline(pts).close().extrude(MF.hook_w / 2, both=True).val()
    for dxb in (-MF.hook_bolt_dx, MF.hook_bolt_dx):
        prof = prof.cut(V6.cyl_z(x + dxb, 0, zh - bt - 1, zh + 1, 3.3))
    prof = prof.clean()
    # hand check: finger as a cantilever from the post, ring load at mid-throat
    lever = (xf + fl) - (xf + p) - 0.5 * ((xf + fl) - (xf + p))
    zsec = MF.hook_w * fd ** 2 / 6
    sig = MF.hook_load_n * lever / zsec
    return prof, dict(load_n=MF.hook_load_n, lever_mm=round(lever, 1), stress_mpa=round(sig, 1),
                      onyx_flex_strength_mpa=71.0, base_top_z=round(zh, 1))


def ribs(pod_inner, spar_line) -> list[tuple[str, cq.Shape]]:
    C = V6.C
    p0, d = spar_line
    out = []
    for side, tag in ((1, "R"), (-1, "L")):
        s = np.array([1, side, 1])
        sc = p0 + (C.sleeve_from + C.rib_t / 2) * d
        rib = V6.cbox((sc[0], side * sc[1], 0), (50.0, C.rib_t, 200)).intersect(pod_inner)
        a = (p0 + C.sleeve_from * d) * s
        b = (p0 + (C.sleeve_from + MF.boss_len) * d) * s
        boss = cylinder(a, b, C.sleeve_od + 2 * MF.boss_wall, 0).intersect(pod_inner)
        rib = rib.fuse(boss).clean()
        rib = rib.cut(cylinder((p0 + (C.sleeve_from - 5) * d) * s, (p0 + (C.sleeve_from + MF.boss_len + 5) * d) * s,
                               C.sleeve_od + 0.2, 0))
        out.append((f"MF inner rib {tag}", rib))
    return out


def bed_fit(shape: cq.Shape, up: str) -> tuple[bool, list[float]]:
    """Footprint/height in the chosen print orientation (`up` = model axis that points up on the bed)."""
    bb = shape.BoundingBox()
    dims = {"x": bb.xlen, "y": bb.ylen, "z": bb.zlen}
    h = dims.pop(up)
    foot = sorted(dims.values(), reverse=True)
    ok = foot[0] <= BED[0] and foot[1] <= BED[1] and h <= BED[2]
    return ok, [round(foot[0], 1), round(foot[1], 1), round(h, 1)]


def main(argv=None):
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--build", choices=tuple(V6.BUILDS), default="glass")
    a = ap.parse_args(argv)
    V6.BUILD = a.build
    V6.SPEC, _ = V6.BUILDS[a.build]
    V6.C = dc.replace(V6.C, build=a.build)
    out = OUT_ROOT / a.build
    for sub in ("", "parts", "stl"):
        (out / sub).mkdir(parents=True, exist_ok=True)

    req = V6.M.from_toml(V6.MISSION)
    spec = V6.L.load_spec(V6.SPEC)
    geom = V6.L.make_geom(spec.design)
    lay = V6.L.run(spec, req)
    pod = V6.PodShape(geom, V6.CadSettings(n_airfoil=V6.N_AF))
    p0 = V6._section_mid(geom, 0.0, geom.spar_chord_fraction)
    p1 = V6._section_mid(geom, 1.0, geom.spar_chord_fraction)
    spar_line = (p0, (p1 - p0) / np.linalg.norm(p1 - p0))

    m = V6.Model()
    V6.build_pod(m, geom, lay, pod, spar_line)
    V6.build_propulsion(m)
    V6.build_components(m, lay)
    old = {p.name: p for p in m.parts}

    mf = V6.Model()
    mm = motor_mount(mf)
    hook, hook_calc = tow_hook(pod)
    mf.add("MF motor mount", mm, "Onyx + CF", "propulsion", printed=True,
           note="replaces the 3 mm G10 firewall; flange on the nacelle end face, collar bonded in the bore")
    mf.add("MF tow hook", hook, "Onyx + CF", "structure", printed=True,
           note="replaces the aluminium hook; finger points aft, 2x M3 through the skid and belly")
    for n, r in ribs(m.info["pod_inner"], spar_line):
        mf.add(n, r, "Onyx + CF", "structure", printed=True, note="replaces the PETG rib; boss holds the 16x14 sleeve")

    # --- checks -------------------------------------------------------------------------------------------------
    shell = m.info["shell"]
    # the moulded nacelle ends in a 1 mm cap (the G10 plate sat on it); it is trimmed open to the 34 mm bore for the
    # Mark Two collar (it had to be opened for the motor leads anyway)
    xn = V6.C.nacelle_x[2]
    cap = V6.cyl_x(xn - V6.C.shell_mm - 0.5, xn + 0.5, 0, 0, V6.C.nacelle_d - 6)
    shell_trim = shell.cut(cap)
    comps = [p for p in m.parts if p.group in ("payload", "avionics")]
    motor = old["motor SunnySky X2820 920KV"].shape
    for p in mf.parts:
        hits = []
        others = comps + ([] if "motor" in p.name else [old["motor SunnySky X2820 920KV"]])
        for q in others:
            v = p.shape.intersect(q.shape).Volume()
            if v > 1.0:
                hits.append(f"{q.name} ({v:.0f} mm^3)")
        if "tow hook" not in p.name:  # the hook bolts outside, through the skid
            v = p.shape.intersect(shell_trim).Volume()
            if v > 1.0:
                hits.append(f"pod shell ({v:.0f} mm^3)")
        mf.check(f"{p.name}: clear of shell, motor and components", not hits, "; ".join(hits) or "none")
    # the motor bolts to the mount's aft face; the 4 mm flange (G10 was 3 mm) moves it aft, never forward
    shift = mm.BoundingBox().xmax - motor.BoundingBox().xmin
    mf.check("motor seats on the mount, prop moves aft only", 0 <= shift <= 1.5,
             f"motor and prop move {shift:.1f} mm aft vs cad_v6 (prop disc clearance to the pod grows)")
    mf.check("tow hook finger stress (Onyx alone, no fibre credited)", hook_calc["stress_mpa"] < 0.5 * 71.0,
             f"{hook_calc['stress_mpa']} MPa at {MF.hook_load_n:.0f} N vs Onyx flexural strength 71 MPa (FoS "
             f"{71.0 / hook_calc['stress_mpa']:.1f}); continuous carbon rings add on top")
    orient = {"MF motor mount": ("x", "flange face down, collar up"),
              "MF tow hook": ("y", "on its side (x-z profile flat on the bed) so fibre loops the hook"),
              "MF inner rib R": ("y", "plate flat, boss up"), "MF inner rib L": ("y", "plate flat, boss up")}
    rows = []
    for p in mf.parts:
        up, how = orient[p.name]
        ok, fit = bed_fit(p.shape, up)
        mf.check(f"{p.name}: fits the Mark Two bed {how}", ok, f"footprint {fit[0]} x {fit[1]} mm, height {fit[2]} mm")
        vol = p.shape.Volume() / 1000
        mass = vol * ONYX_G_CM3  # fibre is ~1.4 g/cm^3 vs Onyx 1.2; counted as Onyx (difference < 1 g here)
        safe = p.name.replace(" ", "_")
        cq.exporters.export(p.shape, str(out / "parts" / f"{safe}.step"))
        cq.exporters.export(p.shape, str(out / "stl" / f"{safe}.stl"), tolerance=0.02, angularTolerance=0.1)
        bb = p.shape.BoundingBox()
        rows.append(dict(name=p.name, replaces=p.note.split(";")[0], material=p.material, volume_cm3=round(vol, 2),
                         mass_g=round(mass, 1), size_mm=[round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)],
                         print_up_axis=up, print_orientation=how, valid=bool(p.shape.isValid())))
    old_mass = {"MF motor mount": ("motor mount / firewall (G10 3 mm)", "G10"),
                "MF tow hook": ("hi-start tow hook", "aluminium"),
                "MF inner rib R": ("inner rib R", "PETG"), "MF inner rib L": ("inner rib L", "PETG")}
    for r in rows:
        n, mat = old_mass[r["name"]]
        r["old_mass_g"] = round(old[n].shape.Volume() / 1000 * V6.MATERIALS[mat][0], 1)
    dm = sum(r["mass_g"] - r["old_mass_g"] for r in rows)
    mf.check("mass change vs cad_v6 small (< 20 g)", abs(dm) < 20, f"{dm:+.1f} g for the four parts")

    asm = cq.Assembly(name=f"v6_markforged_{a.build}")
    for p in mf.parts:
        asm.add(p.shape, name=p.name.replace(" ", "_"), color=cq.Color(0.10, 0.10, 0.11))
    asm.add(m.info["shell"], name="pod_shell_reference", color=cq.Color(0.85, 0.85, 0.88, 0.3))
    asm.add(motor, name="motor_reference", color=cq.Color(0.3, 0.3, 0.32))
    asm.save(str(out / f"v6_markforged_{a.build}.step"), exportType="STEP")

    report = dict(build=a.build, bed_mm=BED, parts=rows, mass_change_g=round(dm, 1), hook_check=hook_calc,
                  settings=dc.asdict(MF), checks=[dict(name=n, ok=o, detail=d) for n, o, d in mf.checks])
    (out / "markforged_parts.json").write_text(json.dumps(report, indent=1, default=float))
    lines = [f"Manta Mapper v6 ({a.build}) Mark Two parts", ""]
    lines += [f"[{'PASS' if o else 'FAIL'}] {n}: {d}" for n, o, d in mf.checks]
    lines += ["", f"{'part':18s} {'mass g':>7s} {'was g':>7s}  size mm             print"]
    lines += [f"{r['name']:18s} {r['mass_g']:7.1f} {r['old_mass_g']:7.1f}  {str(r['size_mm']):20s} {r['print_orientation']}"
              for r in rows]
    (out / "report.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    render(mf, m, out / f"v6_markforged_{a.build}.png")


def render(mf, m, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    def tri(s, tol=0.15):
        vs, tr = s.tessellate(tol, 0.2)
        return np.array([v.toTuple() for v in vs])[np.array(tr)]

    fig = plt.figure(figsize=(16, 5))
    names = ["MF motor mount", "MF tow hook", "MF inner rib R"]
    views = [(20, -40), (0, -90), (15, -60)]
    for i, (n, (el, az)) in enumerate(zip(names, views)):
        p = next(q for q in mf.parts if q.name == n)
        ax = fig.add_subplot(1, 3, i + 1, projection="3d")
        t = tri(p.shape)
        ax.add_collection3d(Poly3DCollection(t, facecolors=[(0.18, 0.18, 0.2)], edgecolors=[(0.4, 0.4, 0.45)],
                                             linewidths=0.1, shade=True))
        lo, hi = t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0)
        c, r = (lo + hi) / 2, (hi - lo).max() / 2 + 2
        ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
        ax.set_box_aspect((1, 1, 1)); ax.view_init(el, az); ax.set_axis_off(); ax.set_proj_type("ortho")
        bb = p.shape.BoundingBox()
        ax.set_title(f"{n[3:]}  ({bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f} mm)")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


if __name__ == "__main__":
    main()
