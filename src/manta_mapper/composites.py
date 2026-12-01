"""Composite skins: laminate analysis of the fiberglass panels and the molded pod (milestone M2.6, stage 2: composite design).

The airframe is fiberglass over foam: each outer panel is a hot-wired XPS core
with one ply of 2 oz woven E-glass at +-45 deg, vacuum bagged under Mylar; the
pod is laid up in printed molds, with a sandwich belly (4 oz glass faces on
3 mm PVC foam) and a [4 oz +-45, 2 oz 0/90] topside. The M2.2 carbon spar
stays: the tube carries the bending, the skin carries torsion and dings.

What this module does:

* **classical laminate theory (CLT)** for the woven plies (membrane A matrix,
  rotated plies, effective Ex, Ey, Gxy, thickness, areal mass);
* **panel torsion and elevon reversal**: the glass skin is a closed cell ahead
  of the hinge; its GJ goes into the M2.2 reversal model in place of film over EPP;
* **skin strain along the span** for every M2.2 load case at ultimate, with the
  skin and the tube bending together (plane sections). The tip strike is scaled
  to the fin breakaway force this build specifies (18 N, M2.2 sized the spar at 30 N,
  which stays as the spar's own margin on the release force);
* **face wrinkling**: a thin face on a soft core buckles into the core in
  compression long before the glass breaks. Hoff-Mautner with the usual 0.5
  knock-down: sigma_wr = 0.5 (E_f E_c G_c)^(1/3). This is the check that sets the
  core (EPS is too soft for the 30 N tip strike; XPS 250 with an 18 N breakaway passes);
* **pod belly**: a 27 g hard landing puts the battery on one floor bay; a solid
  two-ply floor is far over-stressed, a 3 mm PVC sandwich is not;
* **masses** for weights.py (areal masses of each laminate, including the resin
  the foam surface soaks up).

Material numbers are typical wet-layup, vacuum-bag values, knocked down for hobby
quality; the sandwich-beam coupon (four-point bend) and shell FEA check them.

Run: ``python -m manta_mapper.composites config/mission.toml --report docs/composites_report.txt --json docs/composites_result.json --plots docs/img``
"""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np

RESIN_DENSITY = 1150.0  # kg/m^3, laminating epoxy
G0 = 9.80665


# --------------------------------------------------------------------------
# Plies, cores, laminates
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Ply:
    """One woven ply, wet laid up and vacuum bagged."""

    name: str
    faw_g_m2: float  # fibre areal weight
    E1: float  # Pa, warp
    E2: float  # Pa, fill
    G12: float  # Pa
    nu12: float
    fibre_density: float  # kg/m^3
    vf: float  # fibre volume fraction

    @property
    def t(self) -> float:
        """Cured ply thickness, m."""
        return self.faw_g_m2 / 1000 / self.fibre_density / self.vf

    @property
    def areal_kg_m2(self) -> float:
        return self.faw_g_m2 / 1000 + self.t * (1 - self.vf) * RESIN_DENSITY

    def Q(self) -> np.ndarray:
        n21 = self.nu12 * self.E2 / self.E1
        d = 1 - self.nu12 * n21
        return np.array([[self.E1 / d, self.nu12 * self.E2 / d, 0.0],
                         [self.nu12 * self.E2 / d, self.E2 / d, 0.0],
                         [0.0, 0.0, self.G12]])


@dataclass(frozen=True)
class Core:
    name: str
    density: float  # kg/m^3
    Ec: float  # Pa, through-thickness compression modulus
    Gc: float  # Pa, shear modulus
    shear_allow: float  # Pa, ultimate core shear


#: plain-weave E-glass / epoxy. Light cloth wets out resin-rich, so Vf 0.35 for 2 oz, 0.40 for 4 oz.
GLASS_2OZ = Ply("2 oz E-glass plain weave (style 1610)", 68, 17e9, 17e9, 3.2e9, 0.13, 2540, 0.35)
GLASS_4OZ = Ply("4 oz E-glass plain weave (style 1522)", 136, 19e9, 19e9, 3.5e9, 0.13, 2540, 0.40)

CORES = {
    "EPS 1.5 lb": Core("EPS bead foam 1.5 lb/ft3", 24, 6e6, 3e6, 0.15e6),
    "XPS 250": Core("XPS Foamular 250", 28, 10e6, 5e6, 0.20e6),
    "PVC H60": Core("PVC foam 60 kg/m3 (H60 class)", 60, 60e6, 20e6, 0.70e6),
}

FOAM_BOND_KG_M2 = 0.030  # resin soaked into the foam surface under the first ply


def qbar(Q: np.ndarray, deg: float) -> np.ndarray:
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    T = np.array([[c * c, s * s, 2 * c * s], [s * s, c * c, -2 * c * s], [-c * s, c * s, c * c - s * s]])
    R = np.diag([1.0, 1.0, 2.0])
    return np.linalg.inv(T) @ Q @ R @ T @ np.linalg.inv(R)


@dataclass(frozen=True)
class Laminate:
    """A stack of (ply, angle). x is spanwise (panels) or chordwise (pod)."""

    name: str
    plies: tuple[tuple[Ply, float], ...]

    @property
    def t(self) -> float:
        return sum(p.t for p, _ in self.plies)

    @property
    def areal_kg_m2(self) -> float:
        return sum(p.areal_kg_m2 for p, _ in self.plies)

    def A(self) -> np.ndarray:
        return sum(qbar(p.Q(), a) * p.t for p, a in self.plies)

    def moduli(self) -> dict:
        a = np.linalg.inv(self.A())
        t = self.t
        return dict(Ex=1 / (a[0, 0] * t), Ey=1 / (a[1, 1] * t), Gxy=1 / (a[2, 2] * t))

    def wrinkling_strain(self, core: Core, knockdown: float = 0.5) -> float:
        """Spanwise compressive strain at which the face wrinkles into the core."""
        Ef = self.moduli()["Ex"]
        return knockdown * (Ef * core.Ec * core.Gc) ** (1 / 3) / Ef


LAYUPS = {
    "L1": Laminate("1 x 2 oz at +-45", ((GLASS_2OZ, 45.0),)),
    "L2": Laminate("1 x 2 oz at 0/90", ((GLASS_2OZ, 0.0),)),
    "L3": Laminate("2 x 2 oz [+-45, 0/90]", ((GLASS_2OZ, 45.0), (GLASS_2OZ, 0.0))),
}
POD_TOPSIDE = Laminate("4 oz +-45 + 2 oz 0/90", ((GLASS_4OZ, 45.0), (GLASS_2OZ, 0.0)))
POD_BELLY_FACE = Laminate("4 oz 0/90 (each face)", ((GLASS_4OZ, 0.0),))


@dataclass(frozen=True)
class CompositeSettings:
    panel_layup: str = "L1"
    panel_core: str = "XPS 250"
    fin_release_n: float = 18.0  # fin breakaway force (tape pull test, M2.4); 20 N in M2.6, 18 N for the 1.92 m M1.6b span
    allow_strain: float = 0.005  # ultimate design strain, woven glass, wet layup, damage knock-down
    wrinkle_knockdown: float = 0.5  # Hoff-Mautner lower bound
    gj_knockdown: float = 0.8  # hinge-line cut, overlaps in the wrap
    max_utilisation: float = 0.8  # same robust margin on top of the 1.5 factor as M2.2
    # pod
    belly_core: str = "PVC H60"
    belly_core_t_m: float = 0.003
    floor_bay_m: float = 0.100  # floor span between frames under the battery tray
    floor_strip_m: float = 0.100  # width of floor carrying the tray load
    belly_fraction: float = 0.30  # share of the pod skin that is the flat belly (sandwich)
    pod_internal_kg: float = 0.040  # printed ribs, sleeve bosses, battery tray, hatch lips bonded in
    hard_landing_g: float = 27.0  # M2.2 once-off 2.5 m/s arrival, checked without the 1.5
    battery_kg: float = 0.237


DEFAULT = CompositeSettings()


def panel_skin_kg_m2(cs: CompositeSettings = DEFAULT) -> float:
    """Wetted-area mass of the panel skin, incl. resin soaked into the foam (used by weights.py)."""
    return LAYUPS[cs.panel_layup].areal_kg_m2 + FOAM_BOND_KG_M2


def pod_shell_kg_m2(cs: CompositeSettings = DEFAULT) -> float:
    """Wetted-area mass of the molded pod shell, belly sandwich and topside blended (used by weights.py)."""
    core = CORES[cs.belly_core]
    belly = 2 * POD_BELLY_FACE.areal_kg_m2 + core.density * cs.belly_core_t_m
    return cs.belly_fraction * belly + (1 - cs.belly_fraction) * POD_TOPSIDE.areal_kg_m2


# --------------------------------------------------------------------------
# Panel analysis on the M2.2 model
# --------------------------------------------------------------------------


@dataclass
class Check:
    name: str
    value: float
    limit: float
    sense: str  # "<=" or ">="
    unit: str = ""
    note: str = ""

    @property
    def ok(self) -> bool:
        return self.value <= self.limit if self.sense == "<=" else self.value >= self.limit


@dataclass
class LayupResult:
    key: str
    name: str
    t_mm: float
    Ex_gpa: float
    Gxy_gpa: float
    areal_g_m2: float
    skin_both_g: float
    reversal_m_s: float
    gj_root: float
    spar_util: float
    strain_tip: np.ndarray  # peak skin strain per station, tip strike at the fin release force
    strain_flight: np.ndarray  # peak skin strain per station, every other case
    wrinkle: dict  # core -> wrinkling strain


@dataclass
class M31:
    settings: CompositeSettings
    s_grid: np.ndarray
    wetted_m2: float  # one panel
    reversal_film_m_s: float
    gj_root_film: float
    gj_root_tube: float
    spar_util_m22: float
    layups: dict
    checks: list
    pod: dict
    tip_scale: float
    m22_tip_n: float
    worst_flight_case: str = ""
    masses: dict = field(default_factory=dict)


def _section(geom, chord, xs):
    from .geometry import airfoil_local_thickness

    t = np.array([airfoil_local_thickness(geom.outer_airfoil, x) for x in xs]) * chord
    A = np.trapezoid(t, xs * chord)
    per = 2 * xs[-1] * chord * 1.02 + t[-1]
    return t, A, per


def run(req=None, geom=None, cs: CompositeSettings = DEFAULT, use_vlm: bool = True, m22=None, progress=print) -> M31:
    from . import structures as S
    from .requirements import MissionRequirements

    req = req or MissionRequirements()
    if m22 is None:
        progress("M2.2 loads and spar ...")
        m22 = S.run(req, geom, use_vlm=use_vlm, progress=lambda *a: None)
    geom, pm, lay, ls = m22.geom, m22.panel, m22.chosen.layout, m22.settings
    line = pm.line
    xh = 1 - geom.elevon_chord_fraction
    xs = np.linspace(0.0, xh, 80)
    core = CORES[cs.panel_core]
    tip_scale = cs.fin_release_n / ls.tip_release_n

    wet = float(np.sum(2.04 * pm.strips_c * pm.strips_w))
    rev_film = S.reversal_speed(lay, pm, req)
    c_root = float(pm.strips_c[0])

    # station data
    i0 = int(np.searchsorted(m22.s_grid, 0.0))
    stations = []
    for i, s in enumerate(m22.s_grid):
        if s < 0:
            continue
        _, chord, _ = geom._outer_station(min(s / line.length, 1.0))
        t, _, _ = _section(geom, chord, xs)
        m_tip = max(abs(m22.internals[c.name].bending[i]) * c.factor * tip_scale for c in m22.cases if c.kind == "tip")
        m_fl = max(abs(m22.internals[c.name].bending[i]) * c.factor for c in m22.cases if c.kind != "tip")
        stations.append((i, s, t, m_tip, m_fl))
    worst_fl = max((c for c in m22.cases if c.kind != "tip"),
                   key=lambda c: abs(m22.internals[c.name].bending[i0]) * c.factor).name

    def spar_util_of(ei_skin_fn):
        u = 0.0
        for i, s, t, m_tip, m_fl in stations:
            tube = lay.tube_at(s)
            ei_t = lay.section(s)[0]
            ei = ei_t + ei_skin_fn(s, t)
            # the spar keeps its own 30 N tip-strike margin: check it at the M2.2 force
            m = max(m_tip / tip_scale, m_fl)
            u = max(u, m * (tube.od / 2) / ei * tube.material.E / tube.material.sigma_allow)
        return u

    layups = {}
    for key, lam in LAYUPS.items():
        mod = lam.moduli()

        def gj_skin(g, chord, lam=lam, mod=mod):
            t, A, per = _section(g, chord, xs)
            j_foam = np.trapezoid(t**3, xs * chord) / 3
            return cs.gj_knockdown * (4 * A**2 * mod["Gxy"] * lam.t / per + core.Gc * j_foam)

        def ei_skin(s, t, lam=lam, mod=mod):
            _, chord, _ = geom._outer_station(min(s / line.length, 1.0))
            return mod["Ex"] * lam.t * 2 * np.trapezoid((t / 2) ** 2, xs * chord)

        v_rev = S.reversal_speed(lay, pm, req, skin_gj_fn=gj_skin)
        e_tip, e_fl = [], []
        for i, s, t, m_tip, m_fl in stations:
            ei = lay.section(s)[0] + ei_skin(s, t)
            h = float(t.max())
            e_tip.append(m_tip * h / 2 / ei)
            e_fl.append(m_fl * h / 2 / ei)
        layups[key] = LayupResult(key, lam.name, lam.t * 1000, mod["Ex"] / 1e9, mod["Gxy"] / 1e9,
                                  (lam.areal_kg_m2 + FOAM_BOND_KG_M2) * 1000, 2 * wet * panel_skin_kg_m2(
                                      CompositeSettings(panel_layup=key)) * 1000,
                                  v_rev, gj_skin(geom, c_root), spar_util_of(ei_skin), np.array(e_tip), np.array(e_fl),
                                  {k: lam.wrinkling_strain(c, cs.wrinkle_knockdown) for k, c in CORES.items()})

    chosen = layups[cs.panel_layup]
    e_wr = chosen.wrinkle[cs.panel_core]
    need_rev = ls.reversal_margin * ls.v_dive_m_s
    checks = [
        Check("skin wrinkling, tip strike at the fin release force (ultimate)",
              float(chosen.strain_tip.max() / e_wr), cs.max_utilisation, "<=", "of wrinkling strain",
              f"{cs.fin_release_n:.0f} N release, {cs.panel_core} core"),
        Check("skin wrinkling, flight / launch / landing cases (ultimate)",
              float(chosen.strain_flight.max() / e_wr), cs.max_utilisation, "<=", "of wrinkling strain", worst_fl),
        Check("skin strain vs design allowable (ultimate)",
              float(max(chosen.strain_tip.max(), chosen.strain_flight.max()) / cs.allow_strain), cs.max_utilisation,
              "<=", "of allowable", f"{cs.allow_strain*100:.1f} % woven glass, knocked down"),
        Check("elevon reversal speed", chosen.reversal_m_s, need_rev, ">=", "m/s",
              f"need 1.2 x V_D = {need_rev:.0f} m/s"),
        Check("spar utilisation with the skin sharing bending (ultimate)", chosen.spar_util, ls.max_utilisation, "<=",
              "", "tip strike kept at the M2.2 30 N for the spar"),
    ]

    # pod belly
    p_bat = cs.battery_kg * G0 * cs.hard_landing_g
    m_line = p_bat * cs.floor_bay_m / 4 / cs.floor_strip_m  # N m per m, centre load, simply supported strip
    solid = Laminate("2 x 4 oz", ((GLASS_4OZ, 0.0), (GLASS_4OZ, 45.0)))
    sig_solid = 6 * m_line / solid.t**2
    bcore = CORES[cs.belly_core]
    d = cs.belly_core_t_m + POD_BELLY_FACE.t
    sig_face = m_line / (POD_BELLY_FACE.t * d)
    tau_core = (p_bat / 2) / (cs.floor_strip_m * d)
    face_allow = 250e6  # woven glass, ultimate, knocked down
    checks += [
        Check("pod belly face stress, 27 g hard landing", sig_face / face_allow, cs.max_utilisation, "<=",
              "of allowable", f"{sig_face/1e6:.0f} MPa vs {face_allow/1e6:.0f} MPa"),
        Check("pod belly core shear, 27 g hard landing", tau_core / bcore.shear_allow, cs.max_utilisation, "<=",
              "of allowable", f"{tau_core/1e6:.2f} MPa vs {bcore.shear_allow/1e6:.2f} MPa ({bcore.name})"),
    ]
    pod = dict(battery_n=p_bat, m_line=m_line, sigma_solid_mpa=sig_solid / 1e6, sigma_face_mpa=sig_face / 1e6,
               tau_core_mpa=tau_core / 1e6, topside_g_m2=POD_TOPSIDE.areal_kg_m2 * 1000,
               belly_g_m2=(2 * POD_BELLY_FACE.areal_kg_m2 + bcore.density * cs.belly_core_t_m) * 1000,
               blended_g_m2=pod_shell_kg_m2(cs) * 1000, internal_g=cs.pod_internal_kg * 1000)

    r = M31(cs, m22.s_grid[i0:], wet, rev_film, S.skin_gj(geom, c_root), lay.section(0.0)[1],
            _m22_util(m22), layups, checks, pod,
            tip_scale, ls.tip_release_n, worst_fl)
    r.masses = _masses(geom, cs)
    return r


def _m22_util(m22) -> float:
    return float(next(c.value for c in m22.chosen.checks if c.name.startswith("spar strength")))


def _masses(geom, cs: CompositeSettings) -> dict:
    """Panel and pod lines from weights.py for the composite build against the film/EPP + printed build."""
    from . import weights as W

    ps = W.default_propulsion()
    out = {}
    for label, ch in (("composite", W.BuildChoices()),
                      ("foam + printed (M1.5-M2.5)", W.BuildChoices(**W.FOAM_PRINTED))):
        bu = W.build_up(geom, ps, ch)
        pick = {it.name: it.mass_as_built_kg * 1000 for it in bu.items
                if it.name.startswith(("Outer panels", "Centre pod"))}
        out[label] = dict(lines=pick, aircraft_g=bu.mass_kg(True) * 1000, cost_usd=bu.cost_usd)
    return out


# --------------------------------------------------------------------------
# Report
# --------------------------------------------------------------------------


def report(r: M31) -> str:
    L = []
    out = L.append
    cs = r.settings
    out("== Manta Mapper: composite skins (M2.6) ==")
    out(f"Build: outer panels {LAYUPS[cs.panel_layup].name} glass over {CORES[cs.panel_core].name}, vacuum bagged; "
        f"molded pod [{POD_TOPSIDE.name}] topside, belly {POD_BELLY_FACE.name} on {cs.belly_core_t_m*1000:.0f} mm "
        f"{CORES[cs.belly_core].name}; M2.2 spar unchanged")
    out(f"Loads: M2.2 cases at ultimate; tip strike scaled to the {cs.fin_release_n:.0f} N fin breakaway "
        f"(M2.2 sized the spar at {r.m22_tip_n:.0f} N, kept for the spar)")
    out(f"One panel: {r.wetted_m2:.3f} m^2 wetted")
    out("")
    out("-- Laminates (CLT, membrane; x = spanwise) --")
    for k, lr in r.layups.items():
        out(f"  {k} {lr.name:24s} t {lr.t_mm:.3f} mm  Ex {lr.Ex_gpa:5.1f} GPa  Gxy {lr.Gxy_gpa:4.1f} GPa  "
            f"{lr.areal_g_m2:.0f} g/m^2 incl. foam bond -> {lr.skin_both_g:.0f} g both panels")
    out("")
    out("-- What the skin does to the panel --")
    out(f"  film over EPP (M2.2): reversal {r.reversal_film_m_s:.0f} m/s; root GJ {r.gj_root_film:.1f} N m^2 skin "
        f"+ {r.gj_root_tube:.1f} tube")
    for k, lr in r.layups.items():
        out(f"  {k}: reversal {lr.reversal_m_s:4.0f} m/s | root skin GJ {lr.gj_root:5.0f} N m^2 | spar util "
            f"{lr.spar_util:.2f} | peak skin strain tip strike {lr.strain_tip.max()*100:.2f} %, other cases "
            f"{lr.strain_flight.max()*100:.2f} %")
    out("")
    out("-- Face wrinkling strain (Hoff-Mautner x 0.5) --")
    cores = list(CORES)
    out("  layup  " + "  ".join(f"{c:>11s}" for c in cores))
    for k, lr in r.layups.items():
        out(f"  {k:5s}  " + "  ".join(f"{lr.wrinkle[c]*100:10.2f}%" for c in cores))
    lr = r.layups[cs.panel_layup]
    out(f"  On EPS the {r.m22_tip_n:.0f} N tip strike would wrinkle {cs.panel_layup} "
        f"({lr.strain_tip.max()/r.tip_scale*100:.2f} % vs {lr.wrinkle['EPS 1.5 lb']*100:.2f} %). Adding plies does not "
        "help (a stiffer face wrinkles at a lower strain); a stiffer core and a lighter fin breakaway do.")
    out("")
    out("-- Pod belly (27 g hard landing, battery on one floor bay) --")
    p = r.pod
    out(f"  battery {p['battery_n']:.0f} N on a {cs.floor_bay_m*1000:.0f} mm bay: solid 2 x 4 oz floor "
        f"{p['sigma_solid_mpa']:.0f} MPa (no); sandwich faces {p['sigma_face_mpa']:.0f} MPa, core shear "
        f"{p['tau_core_mpa']:.2f} MPa")
    out(f"  areal mass: topside {p['topside_g_m2']:.0f} g/m^2, belly {p['belly_g_m2']:.0f} g/m^2 "
        f"(blended {p['blended_g_m2']:.0f}); + {p['internal_g']:.0f} g printed internals")
    out("")
    out("-- Checks --")
    for c in r.checks:
        tag = "OK " if c.ok else "NO "
        out(f"  [{tag}] {c.name}: {c.value:.2f} {c.unit} (limit {c.sense} {c.limit:g}) {c.note}")
    out("")
    out("-- Masses from weights.py (as built) --")
    for label, mm in r.masses.items():
        out(f"  {label}: aircraft {mm['aircraft_g']:.0f} g, parts ${mm['cost_usd']:.0f}")
        for n, g in mm["lines"].items():
            out(f"      {g:5.0f} g  {n}")
    return "\n".join(L)


def to_json(r: M31) -> dict:
    return dict(
        milestone="M2.6",
        settings=asdict(r.settings),
        wetted_one_panel_m2=r.wetted_m2,
        reversal_film_m_s=r.reversal_film_m_s,
        layups={k: dict(name=v.name, t_mm=v.t_mm, Ex_gpa=v.Ex_gpa, Gxy_gpa=v.Gxy_gpa, areal_g_m2=v.areal_g_m2,
                        skin_both_g=v.skin_both_g, reversal_m_s=v.reversal_m_s, gj_root=v.gj_root,
                        spar_util=v.spar_util, peak_strain_tip=float(v.strain_tip.max()),
                        peak_strain_other=float(v.strain_flight.max()), wrinkle=v.wrinkle)
                for k, v in r.layups.items()},
        checks=[dict(name=c.name, value=c.value, limit=c.limit, sense=c.sense, ok=c.ok, note=c.note) for c in r.checks],
        pod=r.pod,
        masses=r.masses,
    )


def all_ok(r: M31) -> bool:
    return all(c.ok for c in r.checks)


def plot_strain(r: M31, path: str):  # pragma: no cover - visual
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    cs = r.settings
    lr = r.layups[cs.panel_layup]
    s = r.s_grid * 1000
    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.plot(s, lr.strain_tip / r.tip_scale * 100, color="#b0b0b0", lw=1.5, ls="--",
            label=f"tip strike at {r.m22_tip_n:.0f} N (M2.2 assumption)")
    ax.plot(s, lr.strain_tip * 100, color="#8e44ad", lw=2, label=f"tip strike at the {cs.fin_release_n:.0f} N breakaway")
    ax.plot(s, lr.strain_flight * 100, color="#2a6fdb", lw=2, label="worst flight / launch / landing case")
    for key, col in (("EPS 1.5 lb", "#d1802e"), ("XPS 250", "#2a9d55")):
        ax.axhline(lr.wrinkle[key] * 100, color=col, lw=1.5)
        ax.text(s[-1] * 0.99, lr.wrinkle[key] * 100 + 0.006, f"face wrinkles on {key}", color=col, ha="right",
                va="bottom", fontsize=9)
    ax.set_xlabel("distance along the spar from the panel root, mm")
    ax.set_ylabel("peak skin strain at ultimate, %")
    ax.set_title(f"Panel skin {lr.name.replace('+-', '±')} glass: strain along the span vs face wrinkling\n"
                 "(peaks where each smaller spar tube takes over)", fontsize=11)
    ax.set_xlim(s[0], s[-1])
    ax.set_ylim(0, max(lr.strain_tip.max() / r.tip_scale, lr.wrinkle["XPS 250"]) * 100 * 1.15)
    ax.grid(alpha=0.3)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=3, fontsize=9, frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main(argv: list[str] | None = None) -> None:  # pragma: no cover - CLI
    from .requirements import MissionRequirements
    from .structures import load_geometry

    p = argparse.ArgumentParser(prog="manta_mapper.composites", description="M2.6 composite skin sizing.")
    p.add_argument("mission", nargs="?", help="mission TOML (defaults built in)")
    p.add_argument("--design", help="optimizer result JSON (default docs/optimizer_result.json)")
    p.add_argument("--schrenk", action="store_true", help="Schrenk lift shape instead of the VLM (no AeroSandbox)")
    p.add_argument("--report")
    p.add_argument("--json")
    p.add_argument("--plots")
    a = p.parse_args(argv)
    req = MissionRequirements.from_toml(a.mission) if a.mission else MissionRequirements()
    r = run(req, load_geometry(a.design), use_vlm=not a.schrenk)
    txt = report(r)
    print(txt)
    if a.report:
        Path(a.report).write_text(txt + "\n")
    if a.json:
        Path(a.json).write_text(json.dumps(to_json(r), indent=1, default=float))
    if a.plots:
        Path(a.plots).mkdir(parents=True, exist_ok=True)
        plot_strain(r, str(Path(a.plots) / "composites_strain.png"))


if __name__ == "__main__":  # pragma: no cover
    main()
