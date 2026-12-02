"""Payload-driven centre body (milestone M1.8).

Up to M1.7 the centre pod was whatever the optimizer produced: an MH 78
section (14.5 % thick) of the chosen chord and width, checked afterwards for a
Pi Zero sized payload. A bigger camera computer (Pi 4/5, or the AMD Kria KV260
kit the project's advisor is lending) has nowhere to go in that shape.

M1.8 turns the payload into a design INPUT:

1. **Camera kit** (``weights.CAMERA_KITS``): its boxes go into the pod fit
   checks, its mass into the weight build-up and CG, its power into the
   mission energy. The optimizer takes it as ``Settings.camera_kit``.
2. **Centre-body thickness** (``Settings.pod_thickness_scale``): the pod
   section is the MH 78 with its thickness scaled and its camber line kept, so
   the reflex (and the self-trimming pitching moment) is unchanged. A thicker
   centre section is normal BWB practice: the body carries volume, the outer
   panels carry efficiency.
3. **Board fit**: a new check that the largest board has a continuous stretch
   of chord with enough inside height (board + air gap for its cooler), not
   just enough floor area in total.

This module sweeps kit x thickness on the M1.6b outer wing (1.92 m) with the
FULL M1.6 analysis chain at each point, so every number (drag, stall, trim,
camera pitch, Dutch roll, battery position, mass) comes from the same code the
optimizer uses.

Run: ``python -m manta_mapper.payload config/mission.toml`` (about 6 min on 4 cores).
"""

from __future__ import annotations

import argparse
import json
import os
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .geometry import DEFAULT_PAYLOAD, BWBGeometry, PayloadItem, airfoil_max_thickness
from .requirements import MissionRequirements

KITS = ("pi_zero", "pi5", "kv260")
THICKNESS_SCALES = (1.0, 1.2, 1.4, 1.6)
#: air gap above a board for its cooler / fan inlet and the hatch lip
BOARD_CLEARANCE_M = 0.010
OPT_JSON = Path(__file__).resolve().parents[2] / "docs" / "optimizer_result.json"


def kit_payload(kit: str, telemetry_radio: bool = False) -> tuple[PayloadItem, ...]:
    """The pod payload boxes with the Pi Zero replaced by ``kit``'s computer and extras."""
    from .weights import CAMERA_KITS, SIK_RADIO

    k = CAMERA_KITS[kit]
    sik = (PayloadItem("SiK telemetry radio", *SIK_RADIO.size_m),) if telemetry_radio else ()
    if kit == "pi_zero":
        return DEFAULT_PAYLOAD + sik
    keep = tuple(i for i in DEFAULT_PAYLOAD if not i.name.startswith("Pi Zero"))
    parts = (k["computer"],) + tuple(k["extra"])
    return keep + tuple(PayloadItem(p.name.split(",")[0], *p.size_m) for p in parts) + sik


def computer_box(kit: str) -> tuple[float, float, float]:
    from .weights import CAMERA_KITS

    return CAMERA_KITS[kit]["computer"].size_m


def board_room(geom: BWBGeometry, kit: str, clearance_m: float = BOARD_CLEARANCE_M) -> dict:
    """Does the kit's largest board fit as one piece?

    The board lies flat, its longer side across the pod if the pod is wide
    enough (it usually is: ~190 mm inside). It needs a continuous stretch of
    centreline chord at least as long as the board where the inside height is
    at least board height + ``clearance_m``.
    """
    L, W, H = computer_box(kit)
    inside_w = 2 * geom.pod_half_width_m - 2 * geom.wall_m
    along, across = (min(L, W), max(L, W)) if max(L, W) <= inside_w else (max(L, W), min(L, W))
    x, zu, zl = geom.pod_depth_profile(801)
    inside = (zu - zl) - 2 * geom.wall_m
    need_h = H + clearance_m
    ok = inside >= need_h
    run, best, start, best_start = 0.0, 0.0, None, float("nan")
    dx = x[1] - x[0]
    for i, flag in enumerate(ok):
        if flag:
            start = x[i] if start is None else start
            run += dx
            if run > best:
                best, best_start = run, start
        else:
            run, start = 0.0, None
    return dict(
        board_mm=(along * 1000, across * 1000, H * 1000), need_height_mm=need_h * 1000,
        max_inside_height_mm=float(inside.max()) * 1000, run_mm=best * 1000,
        run_start_mm=best_start * 1000 if best else float("nan"),
        width_ok=across <= inside_w, fits=bool(best >= along and across <= inside_w),
        length_margin_mm=(best - along) * 1000,
    )


# --------------------------------------------------------------------------
# The sweep
# --------------------------------------------------------------------------


@dataclass
class Point:
    kit: str
    scale: float
    thickness_pct: float
    feasible: bool
    worst: str
    metrics: dict
    violated: list
    room: dict
    error: str = ""


def _run_point(args) -> Point:
    from .optimize import ROBUST, Settings, evaluate, make_geometry

    kit, scale, x, req_path = args
    req = MissionRequirements.from_toml(req_path) if req_path else MissionRequirements()
    s = Settings(fidelity="full", camera_kit=kit, pod_thickness_scale=scale, telemetry_radio=True, **ROBUST)
    ev = evaluate(x, req, s)
    geom = make_geometry(x, s.template())
    room = board_room(geom, kit)
    viol = [(n, c[0], c[1]) for n, c in ev.constraints.items() if c[3] > 1e-9]
    w = ev.worst()
    return Point(kit, scale, 100 * airfoil_max_thickness(geom.pod_airfoil), ev.feasible and room["fits"],
                 w[0], ev.metrics, viol, room, ev.error)


def sweep(req_path: str | None, kits=KITS, scales=THICKNESS_SCALES, workers: int = 4) -> list[Point]:
    x = json.loads(OPT_JSON.read_text())["best"]["x"]
    jobs = [(k, s, x, req_path) for k in kits for s in scales]
    if workers <= 1:
        return [_run_point(j) for j in jobs]
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(workers) as ex:
        return list(ex.map(_run_point, jobs))


def kit_table() -> list[tuple]:
    from .weights import CAMERA_KITS

    rows = []
    for k in KITS + ("pi4",):
        c = CAMERA_KITS[k]
        parts = (c["computer"],) + tuple(c["extra"])
        rows.append((k, c["computer"].name, sum(p.mass_kg for p in parts) * 1000,
                     sum(p.power_w for p in parts), c["computer"].size_m))
    return rows


def report(points: list[Point]) -> str:
    out = []
    o = out.append
    o("M1.8 payload-driven centre body: kit x centre-body thickness on the M1.6b 1.92 m outer wing")
    o("(full-fidelity M1.6 chain at every point, robust margins, 1.5 kg design mass, SiK radio carried by all)")
    o("")
    o("Camera kits (computer + extras):")
    for k, name, g, w, box in kit_table():
        o(f"  {k:<8} {g:5.0f} g {w:5.1f} W  {box[0]*1000:.0f} x {box[1]*1000:.0f} x {box[2]*1000:.0f} mm  {name}")
    o("")
    hdr = (f"{'kit':<8}{'t/c':>6}{'board':>7}{'run mm':>8}{'built g':>9}{'cruise W':>10}{'L/D':>6}"
           f"{'stall':>7}{'DR z':>7}{'pitch':>7}{'bat fwd':>8}{'bat aft':>8}  feasible / first violation")
    o(hdr)
    o("-" * len(hdr))
    for p in points:
        if p.error:
            o(f"{p.kit:<8}{p.thickness_pct:5.1f}%  ERROR {p.error}")
            continue
        m = p.metrics
        first = "OK" if p.feasible else (p.violated[0][0] if p.violated else "board does not fit")
        o(f"{p.kit:<8}{p.thickness_pct:5.1f}%{'fits' if p.room['fits'] else 'NO':>7}{p.room['run_mm']:8.0f}"
          f"{m['mass_built_kg']*1000:9.0f}{m['cruise_power_w']:10.1f}{m['cruise_ld']:6.1f}"
          f"{m['stall_speed_m_s']:7.2f}{m['dutch_roll_damping']:7.3f}{m['pod_pitch_cruise_deg']:7.1f}"
          f"{m['battery_fwd_margin_m']*1000:8.0f}{m['battery_aft_margin_m']*1000:8.0f}  {first}")
    o("")
    o("board: the largest board fits in one piece (continuous chord with board height + 10 mm inside).")
    o("run mm: longest such stretch of chord. bat fwd/aft: room (mm) for the pack to reach the CG band ends.")
    o("Violations per point:")
    for p in points:
        if p.violated:
            o(f"  {p.kit} {p.thickness_pct:.1f}%: " + "; ".join(f"{n} = {v:.3g} (limit {lim:.3g})"
                                                          for n, v, lim in p.violated))
    return "\n".join(out)


def to_json(points: list[Point]) -> dict:
    return dict(milestone="M1.8", points=[dict(kit=p.kit, scale=p.scale, thickness_pct=p.thickness_pct,
                                              feasible=p.feasible, metrics=p.metrics,
                                              violated=[list(v) for v in p.violated], room=p.room, error=p.error)
                                         for p in points])


def plot_sections(path: str | None = None):  # pragma: no cover - visual
    """Pod centreline section at each thickness, with the three kits' boards drawn at the deepest stretch."""
    import matplotlib.pyplot as plt

    from .optimize import Settings, make_geometry

    x = json.loads(OPT_JSON.read_text())["best"]["x"]
    fig, axes = plt.subplots(len(KITS), 1, figsize=(8.5, 7.5), sharex=True)
    cols = ("#94a3b8", "#60a5fa", "#2563eb", "#1e3a8a")
    for ax, kit in zip(axes, KITS):
        for c, sc in zip(cols, THICKNESS_SCALES):
            g = make_geometry(x, Settings(camera_kit=kit, pod_thickness_scale=sc, telemetry_radio=True).template())
            xs, zu, zl = g.pod_depth_profile()
            ax.plot(xs * 1000, zu * 1000, color=c, lw=1.4, label=f"{100*airfoil_max_thickness(g.pod_airfoil):.1f} %")
            ax.plot(xs * 1000, zl * 1000, color=c, lw=1.4)
            r = board_room(g, kit)
            if r["fits"]:
                along, _, h = r["board_mm"]
                x0 = r["run_start_mm"] + (r["run_mm"] - along) / 2
                lo = float(np.interp((x0 + along / 2) / 1000, xs, zl)) * 1000 + g.wall_m * 1000
                ax.add_patch(plt.Rectangle((x0, lo), along, h, fc=c, alpha=0.25, ec=c))
        bx = " x ".join(f"{1000 * v:.0f}" for v in computer_box(kit))
        ax.set_title(f"{kit}: board {bx} mm", fontsize=9, loc="left")
        ax.set_aspect("equal")
        ax.set_ylabel("z, mm")
        ax.grid(alpha=0.3)
    axes[0].legend(fontsize=8, ncol=4, loc="upper right", title="pod t/c", title_fontsize=8)
    axes[-1].set_xlabel("x from pod nose, mm")
    fig.suptitle("Centre-body section vs camera board (shaded where the board fits)", fontsize=11)
    fig.tight_layout()
    if path:
        fig.savefig(path, dpi=150)
    return fig


def plot_sweep(points: list[Point], path: str | None = None):  # pragma: no cover - visual
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 3, figsize=(11, 3.6))
    colors = {"pi_zero": "#64748b", "pi5": "#2563eb", "kv260": "#dc2626"}
    for kit in KITS:
        ps = [p for p in points if p.kit == kit and not p.error]
        t = [p.thickness_pct for p in ps]
        axes[0].plot(t, [p.metrics["cruise_ld"] for p in ps], "o-", color=colors[kit], label=kit)
        axes[1].plot(t, [p.metrics["mass_built_kg"] * 1000 for p in ps], "o-", color=colors[kit])
        axes[2].plot(t, [p.room["run_mm"] for p in ps], "o-", color=colors[kit])
        axes[2].axhline(min(computer_box(kit)[:2]) * 1000, color=colors[kit], ls=":", lw=1)
    axes[0].set_ylabel("trimmed cruise L/D (1.5 kg)")
    axes[1].set_ylabel("as-built mass, g")
    axes[1].axhline(0.85 * 1500, color="k", ls="--", lw=1)
    axes[1].text(axes[1].get_xlim()[0], 0.85 * 1500 + 8, " 85 % of 1.5 kg cap", fontsize=7)
    axes[2].set_ylabel("chord with room for the board, mm")
    for ax in axes:
        ax.set_xlabel("centre-body thickness, % chord")
        ax.grid(alpha=0.3)
    axes[0].legend(fontsize=8)
    fig.tight_layout()
    if path:
        fig.savefig(path, dpi=150)
    return fig


def main(argv: list[str] | None = None) -> None:  # pragma: no cover - CLI
    p = argparse.ArgumentParser(prog="manta_mapper.payload", description=__doc__.split("\n")[0])
    p.add_argument("mission", nargs="?")
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--report")
    p.add_argument("--json")
    p.add_argument("--plots")
    a = p.parse_args(argv)
    pts = sweep(a.mission, workers=a.workers)
    txt = report(pts)
    print(txt)
    if a.report:
        Path(a.report).write_text(txt + "\n")
    if a.json:
        Path(a.json).write_text(json.dumps(to_json(pts), indent=1, default=float))
    if a.plots:
        os.makedirs(a.plots, exist_ok=True)
        plot_sections(os.path.join(a.plots, "payload_sections.png"))
        plot_sweep(pts, os.path.join(a.plots, "payload_sweep.png"))


if __name__ == "__main__":  # pragma: no cover
    main()
