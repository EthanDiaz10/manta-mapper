"""Imaging margin study (milestone M1.9): does the 1.92 m design take good pictures?

Answers the advisor review of 2026-12-02 with numbers, on the M1.6b design:

1. **Resolution margin.** 3 cm/px with the Camera Module 3 needs <= 101.6 m
   (333 ft) AGL. Altitude-hold error and terrain eat into that, so the plan
   altitude needs a buffer, and the buffer costs coverage.
2. **Focus and exposure.** Fixed focus at infinity is sharp from ~2.3 m out;
   exposure is not the limit in New Mexico light at 1/2000 s.
3. **Dutch roll vs image quality.** Lateral turbulence (MIL-F-8785C Dryden,
   low altitude) through the lateral-directional model, open loop and with an
   ArduPilot-like roll loop closed. Output: camera angular rate, motion blur,
   rolling-shutter smear, pointing error and the side overlap left. Swept
   over the bare-airframe Dutch roll damping to see what the drooped
   breakaway fins (0.06 to 0.095) cost against a well-damped wing.
4. **Coverage up to the VLOS limit** and **weight margin**: area per flight
   for each camera kit, camera orientation and pack (3S1P / 3S2P), and the
   mass sweep to 1.8 kg.

Run: ``python -m manta_mapper.imaging config/mission.toml`` (about 2 min).
"""

from __future__ import annotations

import argparse
import json
import math
import os
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

from .requirements import FT_TO_M, G0, MissionRequirements
from .survey import altitude_for_gsd, gsd_at_altitude, plan_survey

KT = 0.514444
OPT_JSON = Path(__file__).resolve().parents[2] / "docs" / "optimizer_result.json"

#: IMX708 full-resolution readout time, s. The sensor's 4608 x 2592 mode runs at ~14 fps, so a full
#: frame takes about 1/14 s to read out row by row. ASSUMED until measured (LED/strobe test, docs).
READOUT_S = 1 / 14.0
#: planned shutter time (fixed in the camera script)
SHUTTER_S = 1 / 2000
F_NUMBER = 1.8  # Camera Module 3 standard lens


# --------------------------------------------------------------------------
# 1-2. Resolution, focus and exposure
# --------------------------------------------------------------------------


def ifov_rad(req: MissionRequirements) -> float:
    """Angle one pixel subtends (rad): the conversion from camera rotation to image smear."""
    return req.camera.pixel_pitch_m / req.camera.focal_length_m


def hyperfocal_m(req: MissionRequirements, coc_px: float = 2.0) -> float:
    """Hyperfocal distance with a circle of confusion of ``coc_px`` pixels."""
    f = req.camera.focal_length_m
    return f * f / (F_NUMBER * coc_px * req.camera.pixel_pitch_m) + f


def exposure_s(ev100: float, iso: float = 100.0) -> float:
    """Shutter time at f/1.8 for a scene of ``ev100`` (EV at ISO 100)."""
    return F_NUMBER**2 / 2**ev100 * 100 / iso


@dataclass
class AltitudeCase:
    label: str
    altitude_m: float
    gsd_nominal_cm: float
    gsd_worst_cm: float
    path_km_per_ha: float
    photos_per_ha: float


def altitude_cases(req: MissionRequirements, hold_error_m: float = 5.0, terrain_m: float = 5.0) -> list[AltitudeCase]:
    """Plan altitudes and what they do to worst-case GSD and survey effort.

    Worst case adds the altitude-hold error (TECS + baro drift) and the terrain
    falling away under the plan (the field is flat; rangeland and arroyos are not).
    """
    h3 = altitude_for_gsd(req.camera, 0.03)
    buf = hold_error_m + terrain_m
    rows = []
    for label, h in (("3.0 cm nominal (today's plan)", h3),
                     (f"3.0 cm worst case ({buf:.0f} m buffer)", h3 - buf),
                     ("400 ft ceiling", req.survey.max_altitude_agl_m)):
        p = plan_survey(req, area_ha=50, gsd_m=gsd_at_altitude(req.camera, h))
        rows.append(AltitudeCase(label, h, 100 * gsd_at_altitude(req.camera, h),
                                 100 * gsd_at_altitude(req.camera, h + buf), p.total_path_m / 1000 / 50,
                                 p.n_photos / 50))
    return rows


# --------------------------------------------------------------------------
# 3. Lateral-directional gust response
# --------------------------------------------------------------------------


@dataclass
class Lateral:
    A: np.ndarray  # states v, p, r, phi
    B_ail: np.ndarray
    B_vg: np.ndarray  # lateral gust velocity
    B_pg: np.ndarray  # rolling gust
    V: float
    span_m: float
    derivs: dict


def lateral_model(geom, req: MissionRequirements, mass_kg: float = 1.5) -> Lateral:
    """The M1.4 lateral matrix plus the elevon (aileron) and gust input columns."""
    from . import aero as A
    from . import stability as S
    from .weights import default_inertia

    fl = A.cruise_flight(req)
    model = A.longitudinal_model(geom, fl)
    x = model.cg_for_static_margin(S.DESIGN_SM)
    cruise = A.trimmed_point(geom, model, x, fl, mass_kg)[0]
    d = S.derivatives(geom, model, x, fl, mass_kg, cruise)
    inertia = default_inertia(geom, mass_kg, x)
    modes = S.flight_modes(d, inertia, geom, fl)
    Alat = modes.a_lat

    # aileron column, same inertia coupling as flight_modes
    a = math.radians(d.alpha_deg)
    J = np.diag([inertia.ixx, inertia.iyy, inertia.izz])
    R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    Js = R @ J @ R.T
    ixx, izz, ixz = Js[0, 0], Js[2, 2], -Js[0, 2]
    qSb = fl.q * geom.reference_area_m2 * geom.span_m
    L, N = d.cl_da * qSb, d.cn_da * qSb
    g_ = 1 - ixz**2 / (ixx * izz)
    B_ail = np.array([0.0, (L / ixx + ixz / ixx * N / izz) / g_, (N / izz + ixz / izz * L / ixx) / g_, 0.0])
    # gusts act through the aerodynamic terms only: relative sideslip v - v_g, relative roll rate p - p_g
    B_vg = -Alat[:, 0].copy()
    B_vg[3] = 0.0
    B_pg = -Alat[:, 1].copy()
    B_pg[3] = 0.0
    return Lateral(Alat, B_ail, B_vg, B_pg, fl.velocity, geom.span_m,
                   dict(cl_da=d.cl_da, cn_da=d.cn_da, cn_r=d.cn_r, cl_p=d.cl_p, cn_b=d.cn_b, cl_b=d.cl_b,
                        dutch_roll_damping=modes.dutch_roll.damping, dutch_roll_hz=modes.dutch_roll.frequency_hz))


def dutch_roll(A: np.ndarray) -> tuple[float, float]:
    """(damping ratio, frequency Hz) of the oscillatory lateral pair of ``A``."""
    ev = [e for e in np.linalg.eigvals(A) if e.imag > 1e-6 and abs(e) > 0.6]
    if not ev:
        return 1.0, 0.0
    e = min(ev, key=abs)
    return -e.real / abs(e), abs(e.imag) / (2 * math.pi)


def with_dutch_roll_damping(lat: Lateral, target: float) -> np.ndarray:
    """Bare-airframe A with the yaw damping term scaled so the Dutch roll damping hits ``target``.

    This stands in for 'a different fin': the frequency barely moves, the damping does.
    """
    A0 = lat.A
    lo, hi = -5.0, 30.0
    for _ in range(80):
        k = 0.5 * (lo + hi)
        A = A0.copy()
        A[2, 2] = A0[2, 2] * k
        z, _ = dutch_roll(A)
        if z < target:
            lo = k
        else:
            hi = k
    A = A0.copy()
    A[2, 2] = A0[2, 2] * 0.5 * (lo + hi)
    return A


def augment(A: np.ndarray) -> np.ndarray:
    """Add heading psi as a fifth state (psi' = r, level flight)."""
    A5 = np.zeros((5, 5))
    A5[:4, :4] = A
    A5[4, 2] = 1.0
    return A5


def roll_loop(lat: Lateral, A: np.ndarray, omega: float = 2.5, zeta: float = 0.8, roll_tau_s: float = 0.4,
              heading_tau_s: float = 4.0) -> np.ndarray:
    """Close an ArduPilot-like autopilot on the elevons (no rudder): roll attitude + rate, and the
    navigation loop commanding bank to hold the line heading.

    Inner loop: bank held with a ``roll_tau_s`` time constant (ArduPilot's RLL2SRV_TCONST is 0.5 s
    by default); the rate gain is never negative, so the loop only adds roll damping. Outer loop: bank command = -k_psi * heading error with a ``heading_tau_s``
    time constant (an L1 period of ~15-20 s). Servo lag is left out. Returns the 5-state matrix
    (v, p, r, phi, psi).
    """
    Lda, Lp = lat.B_ail[1], A[1, 1]
    # The wing's own roll damping is high (Lp ~ -21 /s), so the roll response is close to first order:
    # tau = |Lp| / (Lda k_phi). Take the stiffer of that (tau = roll_tau_s) and the omega/zeta placement.
    k_phi = max(omega**2 / Lda, abs(Lp) / (Lda * roll_tau_s))
    k_p = max(0.0, (2 * zeta * omega + Lp) / Lda)
    k_psi = lat.V / (G0 * heading_tau_s)
    K = np.array([0.0, k_p, 0.0, k_phi, k_phi * k_psi])
    return augment(A) - np.outer(np.append(lat.B_ail, 0.0), K)


def dryden(h_m: float, w20_m_s: float) -> tuple[float, float, float]:
    """MIL-F-8785C low-altitude (h < 1000 ft) lateral turbulence: (sigma_v, L_v, sigma_w), SI."""
    h_ft = h_m / FT_TO_M
    sigma_w = 0.1 * w20_m_s
    sigma_v = sigma_w / (0.177 + 0.000823 * h_ft) ** 0.4
    L_v = h_ft / (0.177 + 0.000823 * h_ft) ** 1.2 * FT_TO_M
    return sigma_v, L_v, sigma_w


@dataclass
class GustResponse:
    label: str
    damping: float
    freq_hz: float
    phi_deg: float  # RMS bank
    p_deg_s: float  # RMS roll rate
    r_deg_s: float  # RMS yaw rate
    psi_deg: float  # RMS heading wobble above the navigation bandwidth
    beta_deg: float


def gust_rms(lat: Lateral, A: np.ndarray, h_m: float, w20_m_s: float, label: str = "") -> GustResponse:
    """RMS response to Dryden lateral + rolling turbulence (one-sided spectra, frequency domain)."""
    V, b = lat.V, lat.span_m
    if np.max(np.linalg.eigvals(A).real) >= -1e-3:  # neutral or unstable: no steady-state RMS exists
        z, f = dutch_roll(A)
        nan = float("nan")
        return GustResponse(label + " (UNSTABLE)", z, f, nan, nan, nan, nan, nan)
    sv, Lv, sw = dryden(h_m, w20_m_s)
    Lw = h_m  # vertical scale length at low altitude
    w = np.logspace(-2.5, 2.5, 4000)
    phi_v = sv**2 * Lv / (math.pi * V) * (1 + 3 * (Lv * w / V) ** 2) / (1 + (Lv * w / V) ** 2) ** 2
    phi_p = sw**2 / (V * Lw) * 0.8 * (math.pi * Lw / (4 * b)) ** (1 / 3) / (1 + (4 * b * w / (math.pi * V)) ** 2)
    n = A.shape[0]
    I = np.eye(n)
    bv, bp = np.zeros(n), np.zeros(n)
    bv[:4], bp[:4] = lat.B_vg, lat.B_pg
    Hv = np.array([np.linalg.solve(1j * wi * I - A, bv) for wi in w])
    Hp = np.array([np.linalg.solve(1j * wi * I - A, bp) for wi in w])

    def rms(idx, extra=None):
        mag = np.abs(Hv[:, idx]) ** 2 * phi_v + np.abs(Hp[:, idx]) ** 2 * phi_p
        if extra is not None:
            mag = mag * extra
        return math.sqrt(float(np.trapezoid(mag, w)))

    z, f = dutch_roll(A)
    if n == 5:  # closed loop: bank and heading are held, so their RMS is meaningful
        # heading: only the wag above 0.3 rad/s (the yaw oscillation). Slower heading changes are the
        # aircraft crabbing into slow gusts, like a steady crab, logged with each photo by ArduPilot.
        phi, psi = math.degrees(rms(3)), math.degrees(rms(4, (w > 0.3).astype(float)))
    else:  # open loop: the spiral mode lets bank and heading wander without limit; not reported
        phi = psi = float("nan")
    return GustResponse(label, z, f, phi, math.degrees(rms(1)), math.degrees(rms(2)), psi,
                        math.degrees(rms(0) / V))


@dataclass
class ImageEffects:
    blur_px: float  # 3-sigma, from roll rate during the shutter
    rs_smear_px: float  # 3-sigma, roll rate during the rolling-shutter readout
    rs_yaw_px: float  # 3-sigma, yaw rate during readout, at the frame edge
    footprint_shift_m: float  # 3-sigma, from bank
    side_overlap_left: float  # planned side overlap minus the 3-sigma bank shift (frame centre row)
    forward_blur_px: float  # ground speed during the shutter (downwind)


def image_effects(g: GustResponse, req: MissionRequirements, h_m: float, k: float = 3.0) -> ImageEffects:
    ifov = ifov_rad(req)
    cam = req.camera
    p = math.radians(k * g.p_deg_s)
    r = math.radians(k * g.r_deg_s)
    gsd = gsd_at_altitude(cam, h_m)
    plan = plan_survey(req, gsd_m=gsd)
    shift = h_m * math.tan(math.radians(k * g.phi_deg))
    half_px = max(cam.width_px, cam.height_px) / 2
    # Side overlap at the frame centre row: only the bank shift moves the swath edge there. Yaw wag
    # rotates the frame about its centre and costs overlap only near the frame ends, where the 75 %
    # forward overlap gives three more frames of cover, so it is reported as smear, not as overlap.
    left = req.survey.side_overlap - shift / plan.footprint_across_m
    return ImageEffects(p * SHUTTER_S / ifov, p * READOUT_S / ifov, r * READOUT_S * half_px, shift, left,
                        plan.max_groundspeed_m_s * SHUTTER_S / gsd)


# --------------------------------------------------------------------------
# 4. Coverage, VLOS and weight margin
# --------------------------------------------------------------------------


def vlos_area_ha(radius_m: float) -> float:
    """Largest square block with every point within ``radius_m`` of a pilot standing at its centre."""
    return 2 * radius_m**2 / 1e4


def _polar_and_geom(req: MissionRequirements, mass_kg: float = 1.5):
    from . import aero as A
    from . import propulsion as P
    from . import stability as S
    from .optimize import make_geometry

    geom = make_geometry(json.loads(OPT_JSON.read_text())["best"]["x"])
    fl = A.cruise_flight(req)
    model = A.longitudinal_model(geom, fl)
    x = model.cg_for_static_margin(S.DESIGN_SM)
    pts = A.trimmed_polar(geom, model, x, fl, mass_kg, np.arange(10.0, 22.01, 1.0))
    polar = P.QuadraticPolar.fit([p.cl for p in pts], [p.cd for p in pts])
    return geom, polar


def req_for(req: MissionRequirements, landscape: bool, proven_rate_hz: float) -> MissionRequirements:
    cam = replace(req.camera, long_side_across_track=landscape, max_trigger_rate_hz=proven_rate_hz)
    return replace(req, camera=cam)


def max_area_ha(ps, cond, req, polar, cushion: float = 1.0) -> float:
    """Largest block flown with the 30 % reserve left (energy x ``cushion`` must fit)."""
    from . import propulsion as P

    r = req.limits.battery_reserve
    lo, hi = 1.0, 600.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        e = P.mission_energy(ps, cond, req, polar, mid)
        if cushion * e.energy_wh <= (1 - r) * e.usable_wh:
            lo = mid
        else:
            hi = mid
    return lo


@dataclass
class CoverageRow:
    kit: str
    orientation: str
    pack: str
    mass_kg: float
    avionics_w: float
    trigger_hz: float
    area_planning_ha: float  # L/D 12, 30 % reserve
    area_cushion_ha: float  # same, with the MIS-4a 1.25 energy cushion
    stall_m_s: float


KIT_RATE_HZ = {"pi_zero": 1.0, "pi5": 2.0, "kv260": 2.0}  # sustained still rate to prove on the bench (CAM-1)


def coverage_table(req: MissionRequirements, geom, polar, stall_1p5: float) -> list[CoverageRow]:
    from . import propulsion as P
    from . import weights as W

    rows = []
    base = W.default_propulsion()
    packs = {"3S1P": base.pack, "3S2P": next(p for p in P.PACKS if p.cell.name == base.pack.cell.name and p.parallel == 2)}
    planning = polar.scaled_to(P.LD_PLANNING)
    for kit in ("pi_zero", "pi5", "kv260"):
        for pk_name, pk in packs.items():
            ps = P.PropulsionSet(base.motor, base.prop, pk, base.esc)
            bu = W.build_up(geom, ps, W.BuildChoices(camera_kit=kit, telemetry_radio=True))
            mass = bu.mass_kg(True)
            for landscape in (False, True):
                if kit == "pi_zero" and landscape:
                    continue  # 1.1 Hz is beyond the Pi Zero plan rate (0.7 Hz)
                r2 = req_for(req, landscape, KIT_RATE_HZ[kit])
                vs = stall_1p5 * math.sqrt(mass / 1.5)
                cond = P.conditions(r2, mass, geom.reference_area_m2, vs, bu.avionics_power_w)
                plan = plan_survey(r2)
                rows.append(CoverageRow(kit, "landscape" if landscape else "portrait", pk_name, mass,
                                        bu.avionics_power_w, plan.trigger_rate_max_hz,
                                        max_area_ha(ps, cond, r2, planning),
                                        max_area_ha(ps, cond, r2, planning, req.limits.energy_design_margin), vs))
    return rows


def mass_sweep(req: MissionRequirements, geom, polar, stall_1p5: float, masses=(1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8)):
    from . import propulsion as P
    from . import weights as W

    ps = W.default_propulsion()
    planning = polar.scaled_to(P.LD_PLANNING)
    avionics_w = W.build_up(geom, ps, W.BuildChoices(telemetry_radio=True)).avionics_power_w
    out = []
    for m in masses:
        vs = stall_1p5 * math.sqrt(m / 1.5)
        cond = P.conditions(req, m, geom.reference_area_m2, vs, avionics_w)
        perf = P.evaluate(ps, cond, req, polar)
        out.append(dict(mass_kg=m, stall_m_s=vs, wing_loading=m / geom.reference_area_m2,
                        cruise_w=perf.cruise.electrical_power_w, climb_m_s=perf.climb_rate_m_s,
                        launch_gradient=perf.launch_gradient,
                        area_ha=max_area_ha(ps, cond, req, planning)))
    return out


# --------------------------------------------------------------------------
# Run, report
# --------------------------------------------------------------------------


@dataclass
class Result:
    req: MissionRequirements
    altitudes: list
    lateral: Lateral
    gusts: list  # (turbulence label, GustResponse, ImageEffects)
    coverage: list
    masses: list
    stall_1p5: float


DAMPINGS = (0.06, 0.095, 0.15, 0.30)
#: autopilot bank-hold time constants: ArduPilot's default RLL2SRV_TCONST (0.5 s) and a softer survey tune
ROLL_TAUS = (0.5, 1.0)
TURBULENCE = (("light (W20 15 kt)", 15 * KT), ("moderate (W20 30 kt)", 30 * KT))


def run(req: MissionRequirements, progress=print) -> Result:
    progress("Lateral model of the 1.92 m design ...")
    geom, polar = _polar_and_geom(req)
    lat = lateral_model(geom, req)
    h = altitude_for_gsd(req.camera, 0.03)
    gusts = []
    for tlabel, w20 in TURBULENCE:
        for z in DAMPINGS:
            A = with_dutch_roll_damping(lat, z)
            for loop, AA in ((f"AP tau {t:.1f}s", roll_loop(lat, A, roll_tau_s=t)) for t in ROLL_TAUS):
                g = gust_rms(lat, AA, h, w20, f"bare-airframe DR {z:.3f}, {loop}")
                gusts.append((tlabel, z, loop, g, image_effects(g, req, h)))
    progress("Coverage and mass sweep ...")
    stall = json.loads(OPT_JSON.read_text())["best"]["metrics"]["stall_speed_m_s"]
    cov = coverage_table(req, geom, polar, stall)
    ms = mass_sweep(req, geom, polar, stall)
    return Result(req, altitude_cases(req), lat, gusts, cov, ms, stall)


def report(r: Result) -> str:
    req = r.req
    out = []
    o = out.append
    o("M1.9 imaging margin study, M1.6b 1.92 m design, Camera Module 3 (standard lens)")
    o("")
    o("== 1. Resolution margin ==")
    o(f"IFOV {ifov_rad(req)*1e6:.0f} urad/px; 3.0 cm/px needs <= {altitude_for_gsd(req.camera, 0.03):.1f} m "
      f"({altitude_for_gsd(req.camera, 0.03)/FT_TO_M:.0f} ft) AGL; at the 400 ft ceiling GSD is "
      f"{100*gsd_at_altitude(req.camera, req.survey.max_altitude_agl_m):.2f} cm")
    o(f"{'plan':<34}{'alt m':>7}{'GSD cm':>8}{'worst cm':>9}{'km/ha':>7}{'photos/ha':>10}")
    for a in r.altitudes:
        o(f"{a.label:<34}{a.altitude_m:7.1f}{a.gsd_nominal_cm:8.2f}{a.gsd_worst_cm:9.2f}{a.path_km_per_ha:7.3f}"
          f"{a.photos_per_ha:10.1f}")
    o("(worst = plan altitude + 5 m altitude-hold error + 5 m of terrain falling away; portrait camera)")
    o("")
    o("== 2. Focus and exposure ==")
    o(f"Hyperfocal distance (CoC 2 px) {hyperfocal_m(req):.1f} m: focus locked at infinity is sharp from "
      f"{hyperfocal_m(req):.1f} m to infinity, so the survey (100 m) is far inside it.")
    for ev, sky in ((15, "sunny"), (13, "light overcast"), (11, "heavy overcast")):
        t = exposure_s(ev)
        o(f"  {sky:<15} EV{ev}: f/1.8 ISO 100 -> 1/{1/t:.0f} s; at 1/{1/SHUTTER_S:.0f} s needs ISO "
          f"{max(100, 100 * t / SHUTTER_S):.0f}")
    o(f"Forward-motion blur at 1/{1/SHUTTER_S:.0f} s on the 19 m/s downwind leg: "
      f"{19 * SHUTTER_S / 0.03:.2f} px (CAM-2 limit 0.5 px)")
    o("")
    o("== 3. Dutch roll and turbulence (3-sigma image effects at 101.6 m AGL) ==")
    d = r.lateral.derivs
    o(f"Pipeline model: Dutch roll damping {d['dutch_roll_damping']:.3f} at {d['dutch_roll_hz']:.2f} Hz; "
      f"Cl_da {d['cl_da']:.3f}/rad, Cn_da {d['cn_da']:.4f}/rad (adverse yaw sign: {'adverse' if d['cn_da'] < 0 else 'proverse'})")
    o(f"Shutter 1/{1/SHUTTER_S:.0f} s; rolling-shutter readout {READOUT_S*1000:.0f} ms (ASSUMED, measure it)")
    hdr = (f"{'turbulence':<22}{'bare DR':>8}{'loop':>13}{'DR z':>7}{'Hz':>6}{'phi':>6}{'p':>6}{'r':>6}{'psi':>6}"
           f"{'blur':>6}{'RS':>6}{'RSyaw':>7}{'shift':>7}{'side ov':>8}")
    o(hdr)
    o("-" * len(hdr))
    for tl, z, loop, g, e in r.gusts:
        o(f"{tl:<22}{z:8.3f}{loop:>13}{g.damping:7.2f}{g.freq_hz:6.2f}{g.phi_deg:6.1f}{g.p_deg_s:6.1f}"
          f"{g.r_deg_s:6.1f}{g.psi_deg:6.1f}{e.blur_px:6.2f}{e.rs_smear_px:6.1f}{e.rs_yaw_px:7.1f}"
          f"{e.footprint_shift_m:7.1f}{e.side_overlap_left:8.0%}")
    o("phi: RMS deg; psi: RMS heading wag above 0.3 rad/s, deg; p, r: RMS deg/s; beta not shown; blur, RS, RSyaw (frame edge): 3-sigma px; shift: 3-sigma m;")
    o(f"side ov: planned {req.survey.side_overlap:.0%} minus the 3-sigma bank shift, at the frame centre row.")
    o("Open loop is not shown: the bare airframe's spiral mode diverges slowly, so bank and heading have no")
    o("steady RMS without the autopilot. UNSTABLE rows: the closed loop itself has a neutral/unstable yaw wag.")
    o("")
    o("== 4. Coverage per flight (L/D 12 planning drag, 30 % reserve, 3 cm/px, 5 m/s wind, SiK radio) ==")
    o(f"{'kit':<8}{'camera':<11}{'pack':<6}{'mass kg':>8}{'avionics W':>11}{'trig Hz':>8}{'area ha':>9}"
      f"{'w/ 1.25 cushion':>16}{'stall':>7}")
    for c in r.coverage:
        o(f"{c.kit:<8}{c.orientation:<11}{c.pack:<6}{c.mass_kg:8.3f}{c.avionics_w:11.1f}{c.trigger_hz:8.2f}"
          f"{c.area_planning_ha:9.0f}{c.area_cushion_ha:16.0f}{c.stall_m_s:7.2f}")
    o("(mass = pipeline build-up as built for that kit and pack; stall at the forward CG scaled from the "
      f"M1.6b {r.stall_1p5:.2f} m/s at 1.5 kg; hand-launch limit 9.0 m/s)")
    o("VLOS block, pilot at the centre: " + ", ".join(f"{R} m radius -> {vlos_area_ha(R):.0f} ha"
                                                       for R in (500, 700, 800, 1000)))
    o("")
    o("== 5. Mass sweep (Pi Zero kit + SiK, 3S1P, 1.92 m wing; same airframe, mass added) ==")
    o(f"{'mass kg':>8}{'stall m/s':>10}{'kg/m^2':>8}{'cruise W':>9}{'climb m/s':>10}{'launch grad':>12}{'area ha':>8}")
    for m in r.masses:
        o(f"{m['mass_kg']:8.2f}{m['stall_m_s']:10.2f}{m['wing_loading']:8.2f}{m['cruise_w']:9.1f}"
          f"{m['climb_m_s']:10.2f}{m['launch_gradient']:12.2f}{m['area_ha']:8.0f}")
    vmax = req.limits.max_stall_speed_m_s
    o(f"Hand-launch stall limit {vmax:.1f} m/s is reached at {1.5 * (vmax / r.stall_1p5) ** 2:.2f} kg "
      f"(8.8 m/s robust limit at {1.5 * (8.8 / r.stall_1p5) ** 2:.2f} kg).")
    return "\n".join(out)


def to_json(r: Result) -> dict:
    return dict(
        milestone="M1.9",
        altitudes=[a.__dict__ for a in r.altitudes],
        lateral=r.lateral.derivs,
        gusts=[dict(turbulence=tl, bare_damping=z, loop=loop, response=g.__dict__, image=e.__dict__)
               for tl, z, loop, g, e in r.gusts],
        coverage=[c.__dict__ for c in r.coverage],
        masses=r.masses,
    )


def plot_dutch_roll(r: Result, path: str | None = None):  # pragma: no cover - visual
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 3, figsize=(11, 3.6))
    for tl, ls in zip([t for t, _ in TURBULENCE], ("-", "--")):
        for loop, col in (("AP tau 0.5s", "#dc2626"), ("AP tau 1.0s", "#2563eb")):
            rows = [(z, g, e) for t, z, lp, g, e in r.gusts if t == tl and lp == loop]
            zs = [z for z, _, _ in rows]
            axes[0].plot(zs, [g.damping for _, g, _ in rows], ls, color=col, marker="o", ms=3,
                         label=f"{loop}, {tl.split(' ')[0]}")
            axes[1].plot(zs, [3 * g.r_deg_s for _, g, _ in rows], ls, color=col, marker="o", ms=3)
            axes[2].plot(zs, [100 * e.side_overlap_left for _, _, e in rows], ls, color=col, marker="o", ms=3)
    for ax in axes:
        ax.axvspan(0.06, 0.095, color="#f59e0b", alpha=0.15)
        ax.set_xlabel("bare-airframe Dutch roll damping")
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("closed-loop yaw-oscillation damping")
    axes[0].axhline(0, color="k", lw=0.8)
    axes[1].set_ylabel("3-sigma yaw rate, deg/s")
    axes[2].set_ylabel("side overlap left, %")
    axes[2].axhline(50, color="k", lw=0.8, ls=":")
    axes[0].legend(fontsize=7)
    axes[0].text(0.062, axes[0].get_ylim()[1] * 0.9, "this design", fontsize=7, color="#b45309")
    fig.suptitle("Turbulence at 101.6 m AGL: what the Dutch roll damping does to the pictures", fontsize=10)
    fig.tight_layout()
    if path:
        fig.savefig(path, dpi=150)
    return fig


def plot_coverage(r: Result, path: str | None = None):  # pragma: no cover - visual
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8, 3.8))
    labels = [f"{c.kit}\n{c.orientation[:4]}\n{c.pack}" for c in r.coverage]
    x = np.arange(len(labels))
    ax.bar(x - 0.2, [c.area_planning_ha for c in r.coverage], 0.4, color="#2563eb", label="30 % reserve")
    ax.bar(x + 0.2, [c.area_cushion_ha for c in r.coverage], 0.4, color="#93c5fd", label="+ 1.25 energy cushion")
    for R in (700, 1000):
        ax.axhline(vlos_area_ha(R), color="#475569", ls=":", lw=1)
        ax.text(len(labels) - 0.5, vlos_area_ha(R) + 3, f"VLOS {R} m", fontsize=7, ha="right")
    ax.set_xticks(x, labels, fontsize=7)
    ax.set_ylabel("area per flight at 3 cm/px, ha")
    ax.legend(fontsize=8)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    if path:
        fig.savefig(path, dpi=150)
    return fig


def main(argv: list[str] | None = None) -> None:  # pragma: no cover - CLI
    p = argparse.ArgumentParser(prog="manta_mapper.imaging", description=__doc__.split("\n")[0])
    p.add_argument("mission", nargs="?")
    p.add_argument("--report")
    p.add_argument("--json")
    p.add_argument("--plots")
    a = p.parse_args(argv)
    req = MissionRequirements.from_toml(a.mission) if a.mission else MissionRequirements()
    r = run(req, progress=lambda s: print(s, flush=True))
    txt = report(r)
    print(txt)
    if a.report:
        Path(a.report).write_text(txt + "\n")
    if a.json:
        Path(a.json).write_text(json.dumps(to_json(r), indent=1, default=float))
    if a.plots:
        os.makedirs(a.plots, exist_ok=True)
        plot_dutch_roll(r, os.path.join(a.plots, "imaging_dutch_roll.png"))
        plot_coverage(r, os.path.join(a.plots, "imaging_coverage.png"))


if __name__ == "__main__":  # pragma: no cover
    main()
