"""M2.5: detailed electronics in the CAD.

Every bought part that goes in the aircraft gets a detailed model built from
its datasheet: the three 21700 cells of the pack, the motor's bell and cross
mount, the folding prop's blades, the servo's ears and output spline, the
connectors on the flight controller, Pi and camera, the GPS patch antenna.
They are made from the same nine recipe operations as the airframe, so the
Fusion 360 script and the manifold3d build both draw them, and they land
in the exploded view as one component each.

Where a manufacturer or community STEP model exists, the Fusion script uses
it instead: drop the file into ``cad/electronics_step/`` (or an
``electronics_step`` folder next to the standalone script) under the name in
:data:`PARTS`, and the script imports it and fits it into the same place as
the parametric model (it turns the model so its bounding box matches the
datasheet envelope, then centres it). STEP files are not committed: most
are under licences that don't allow redistribution. ``python -m
manta_mapper.electronics --steps`` lists where to get each one.

This module also routes the wiring (battery to XT60 to flight controller,
ESC to motor through the nacelle, servo leads through the root ribs, GPS
lead up to the lid, the camera ribbon to the Pi, the pitot lines) and
checks it: every route stays inside the pod and clear of the other parts,
the ribbon and leads are long enough, the GPS on the lid clears everything
below, each part goes in through a hatch, the servos fit the panel depth,
the prop clears the trailing edge. It finishes with the CG using the
datasheet masses at the positions the CAD gives them.

    python -m manta_mapper.electronics --report docs/electronics_report.txt --steps
"""

from __future__ import annotations

import argparse
import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .cad import Box3, Check, Layout, Recipe, _section_mid, _surf

# --------------------------------------------------------------------------
# Catalogue
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class StepSource:
    file: str  # expected file name in cad/electronics_step/
    where: str  # URL of the download or of the page to search
    how: str  # "direct" (a script can fetch it) or "manual" (sign-in / pick a model)
    licence: str
    redistribute: bool = False


@dataclass(frozen=True)
class Part:
    key: str
    label: str
    size_mm: tuple[float, float, float]  # local envelope L (x) x W (y) x H (z)
    mass_g: float
    colour: str
    weights_prefix: tuple[str, ...]  # weights.py items this replaces (name prefixes)
    source: str  # datasheet the dimensions come from
    step: StepSource | None = None


GRABCAD = "https://grabcad.com/library?query="
GRABCAD_LIC = "GrabCAD community model: personal use under the GrabCAD terms; do not redistribute"

PARTS: dict[str, Part] = {p.key: p for p in (
    Part("battery", "3S1P Molicel P45B 21700 pack (shrink-wrapped, 14 AWG leads)", (75, 66, 23), 226, "#2b6cb0",
         ("Battery",), "Molicel P45B datasheet: 21.55 +- 0.15 x 70.15 +- 0.25 mm, 70 g per cell",
         StepSource("molicel_p45b_21700.step", GRABCAD + "21700%20cell", "manual", GRABCAD_LIC)),
    Part("flight_controller", "SpeedyBee F405 WING (FC + PDB stack)", (52, 32, 19), 35, "#222222",
         ("Flight controller",), "ArduPilot board page: 52 x 32 x 19 mm, 35 g",
         StepSource("speedybee_f405_wing.step", GRABCAD + "speedybee%20f405%20wing", "manual", GRABCAD_LIC)),
    Part("pi_zero_2w", "Raspberry Pi Zero 2 W + heatsink + microSD", (68, 30, 12), 14, "#1f7a3a",
         ("Raspberry Pi", "32 GB"), "Raspberry Pi Zero 2 W mechanical drawing: 65 x 30 mm, holes 58 x 23 mm M2.5",
         StepSource("raspberry_pi_zero_2w.step", GRABCAD + "raspberry%20pi%20zero%202%20w", "manual", GRABCAD_LIC)),
    Part("camera_module_3", "Raspberry Pi Camera Module 3 (standard lens)", (25, 24, 11.5), 4, "#1f7a3a",
         ("Camera Module 3",), "Raspberry Pi Camera Module 3 product brief: 25 x 24 x 11.5 mm, 4 g",
         StepSource("camera_module_3.step",
                    "https://pip-assets.raspberrypi.com/categories/1207-design-files/documents/"
                    "RP-008154-DS-1-camera-module-3-step.zip", "direct",
                    "Raspberry Pi design file (no licence stated): download it yourself, don't commit it")),
    Part("gps", "Matek M10Q-5883 GPS + compass", (20, 20, 10.5), 9, "#333333", ("GPS",),
         "Matek M10Q-5883: 20 x 20 mm, 18 x 18 mm patch",
         StepSource("matek_m10q_5883.step", GRABCAD + "m10q-5883", "manual", GRABCAD_LIC)),
    Part("airspeed", "Matek ASPD-4525 airspeed sensor + pitot", (32, 22, 12), 12, "#1a4f8a", ("Airspeed",),
         "Matek ASPD-4525 (MS4525DO on a carrier)",
         StepSource("matek_aspd_4525.step", GRABCAD + "ms4525do", "manual", GRABCAD_LIC)),
    Part("esc", "40 A BLHeli_S ESC (shrink-wrapped)", (45, 25, 10), 35, "#3a3a8c", ("ESC",),
         "typical 40 A BLHeli_S: 45 x 25 x 10 mm in heat shrink"),
    Part("receiver", "RadioMaster RP2 ELRS receiver", (18, 11, 5), 2, "#444444", ("ELRS",),
         "RadioMaster RP2 in heat shrink (ceramic antenna)"),
    Part("remote_id", "Remote ID broadcast module", (35, 25, 12), 12, "#8a1a1a", ("Remote ID",),
         "envelope of the DoC-listed modules of this class (re-check once one is bought)"),
    Part("remote_id_db120", "BlueMark DroneBeacon db120 standalone Remote ID (own GPS + 600 mAh battery)", (48, 38, 28), 25,
         "#8a1a1a", ("Remote ID",), "DSLRPros db120 listing (checked 2026-12-02): 48 x 38 x 28 mm, 25 g with battery"),
    Part("bec", "5 V 3 A buck BEC", (25, 15, 8), 6, "#555555", ("5 V 3 A buck",), "typical 3 A buck in heat shrink"),
    Part("motor", "SunnySky X2216 1100KV + collet prop adapter", (34, 28, 28), 68, "#b0b0b0", ("Motor",),
         "SunnySky X2216: 27.8 mm can, 34 mm long, 16/19 mm M3 mount",
         StepSource("sunnysky_x2216.step", GRABCAD + "x2216%20motor", "manual", GRABCAD_LIC)),
    Part("prop", "Folding 10x6 prop, 40 mm yoke, 30 mm spinner", (30, 254, 30), 19, "#f2f2f2", ("Prop",),
         "10 in diameter, 40 mm yoke"),
    Part("servo", "Emax ES08MD II digital metal-gear servo", (23, 11.5, 24), 12, "#1b1b1b", ("Elevon servo",),
         "Emax ES08MD II: 23 x 11.5 x 24 mm, 32.5 mm across the ears, 12 g",
         StepSource("emax_es08md.step", GRABCAD + "emax%20es08md", "manual", GRABCAD_LIC)),
    Part("xt60", "XT60 pair, mated", (30, 15.8, 8.2), 8, "#e8c21a", ("Wiring",), "Amass XT60: 15.8 x 8.2 mm, 16 mm each"),
    # --- design v4 kit (M1.10 / M2.10, ``CadSettings.equipment="v4"``) -----------------------------------------
    Part("battery_3s2p", "3S2P Samsung 50S 21700 pack, six cells abreast (shrink-wrapped, 12 AWG leads)", (75, 132, 23), 455,
         "#2b6cb0", ("Battery",), "Samsung INR21700-50S: 21.25 +- 0.1 x 70.6 mm, 72 g per cell; weights.py pack mass",
         StepSource("samsung_50s_21700.step", GRABCAD + "21700%20cell", "manual", GRABCAD_LIC)),
    Part("payload_bay", "Payload bay: KV260-size envelope (119 x 140 x 36 mm) on a printed tray, holding a Raspberry Pi 5 "
         "+ Active Cooler", (140, 119, 36), 65, "#1f7a3a", ("Payload bay", "32 GB"),
         "AMD Kria KV260 kit envelope 119 x 140 x 36 mm (bay); Raspberry Pi 5 mechanical drawing: 85 x 56 mm, holes "
         "58 x 49 mm M2.5; Active Cooler about 22 mm above the board; weights.py mass (Pi 5 + cooler)"),
    Part("sik", "Holybro SiK Telemetry Radio V3 100 mW 915 MHz (air unit) + dipole", (53, 28, 10.7), 25, "#444444", ("SiK",),
         "Holybro SiK V3 docs: 28 x 53 x 10.7 mm without antenna, 23.5 g with antenna"),
    Part("bec5a", "5 V 5 A buck BEC for the Pi 5", (30, 20, 10), 10, "#555555", ("5 V 5 A buck", "5 V 3 A buck"),
         "typical 5 A buck in heat shrink (it replaces the Pi Zero's 3 A BEC)"),
    Part("esc60", "60 A BLHeli_32 ESC (shrink-wrapped)", (68, 28, 12), 50, "#3a3a8c", ("ESC",),
         "typical 60 A BLHeli_32 fixed-wing ESC: about 68 x 28 x 12 mm in heat shrink; catalogue mass 50 g"),
    Part("motor_x2814", "SunnySky X2814 1100KV + collet prop adapter", (42, 35, 35), 107, "#b0b0b0", ("Motor",),
         "SunnySky X2814: 35 mm can, 36 mm body, 4 mm shaft, 106 g; cross mount 19/25 mm M3 (check against the "
         "bracket that comes with the motor)",
         StepSource("sunnysky_x2814.step", GRABCAD + "x2814%20motor", "manual", GRABCAD_LIC)),
    Part("prop_11x6", "Folding 11x6 prop, 40 mm yoke, 30 mm spinner", (30, 279, 30), 22, "#f2f2f2", ("Prop",),
         "11 in diameter, 40 mm yoke"),
)}

#: The payload names cad.py packs, mapped to parts here.
PAYLOAD_KEYS = {"camera + mount": "camera_module_3", "Pi Zero 2 W": "pi_zero_2w", "flight controller": "flight_controller",
                "ESC": "esc", "Remote ID": "remote_id", "airspeed sensor": "airspeed", "BEC": "bec",
                "receiver": "receiver", "battery": "battery"}
#: Remote ID part for each ``CadSettings.remote_id`` (the component keeps the name ``elec_remote_id`` either way).
REMOTE_ID_KEYS = {"generic": "remote_id", "db120": "remote_id_db120"}


#: design v4 kit: payload names and the parts that take the place of the M2.5 ones
PAYLOAD_KEYS_V4 = {"payload bay": "payload_bay", "ESC": "esc60", "BEC": "bec5a", "SiK radio": "sik",
                   "battery": "battery_3s2p"}
#: the battery, motor and prop of each kit (the components keep the names elec_battery, elec_motor and elec_prop)
KIT_KEYS = {"m25": dict(battery="battery", motor="motor", prop="prop"),
            "v4": dict(battery="battery_3s2p", motor="motor_x2814", prop="prop_11x6")}


def payload_key(name: str, st) -> str:
    """Part key for a packed payload item under these CAD settings."""
    if name == "Remote ID":
        return REMOTE_ID_KEYS[st.remote_id]
    if getattr(st, "equipment", "m25") == "v4" and name in PAYLOAD_KEYS_V4:
        return PAYLOAD_KEYS_V4[name]
    return PAYLOAD_KEYS[name]


def kit_key(role: str, st) -> str:
    """Part key of the battery, motor or prop for these CAD settings."""
    return KIT_KEYS[getattr(st, "equipment", "m25")][role]


#: name of the camera computer's component (the Pi Zero, or the v4 payload bay with the Pi 5 in it)
def computer_name(st) -> str:
    return "elec_payload_bay" if getattr(st, "equipment", "m25") == "v4" else "elec_pi_zero_2w"

#: Wire, by gauge: radius of the modelled bundle (mm) and mass per metre of bundle (g).
WIRE = {
    "14AWG pair": (2.4, 44.0),  # 2 x silicone 14 AWG
    "16AWG x3": (2.6, 39.0),  # motor leads
    "servo lead": (1.0, 8.0),  # 3 x 26 AWG
    "signal": (0.9, 6.0),  # JST-GH 4-6 core
    "5V pair": (1.1, 9.0),  # 2 x 22 AWG
    "silicone 2 mm": (1.5, 4.0),  # pitot line, 2 x 4 mm OD
}

#: What the parts come with (mm), so the routes say what to buy.
SUPPLIED_LEN_MM = {"camera ribbon": 200.0, "motor leads": 210.0, "servo lead": 250.0, "servo extension": 300.0,
                   "battery lead": 100.0, "pitot line": 150.0}
#: Where each of those lengths comes from (M2.5 buys the longer ones; see BOM_CHANGES).
SUPPLIED_FROM = {"camera ribbon": "Raspberry Pi Standard-Mini camera cable, 200 mm (the 150 mm Zero ribbon is too short)",
                 "motor leads": "ESC 60 mm + motor 50 mm + a 100 mm 16 AWG extension set with 3.5 mm bullets",
                 "servo lead": "the servo's own lead, servo to the plug at the panel root",
                 "servo extension": "300 mm servo extension, root plug to the flight controller",
                 "battery lead": "build the pack with 100 mm leads", "pitot line": "Matek kit silicone line"}
#: Bought-part changes the wiring check makes (item, cost USD).
BOM_CHANGES = [("Raspberry Pi Standard-Mini camera cable 200 mm, replaces the 150 mm Zero ribbon", 2.0),
               ("16 AWG motor-lead extension set, 100 mm, 3.5 mm bullets", 4.0),
               ("Emax ES08MD II servos now lie on their side at 45 % chord (pocket moves; no cost)", 0.0)]


# --------------------------------------------------------------------------
# Recipe helpers
# --------------------------------------------------------------------------


class Kit:
    """Adds local solids with a name prefix and places their union (rotations, then a move)."""

    def __init__(self, R: Recipe, prefix: str):
        self.R, self.p, self.items, self.n = R, prefix, [], 0

    def _nm(self, tag):
        self.n += 1
        return f"{self.p}_{tag}_{self.n}"

    def box(self, tag, lo, hi):
        self.items.append(self.R.box(self._nm(tag), lo, hi))

    def cyl(self, tag, p0, p1, r0, r1=None):
        self.items.append(self.R.cyl(self._nm(tag), p0, p1, r0, r1))

    def cut(self, tag, tools: list):
        """Subtract solids from the last item."""
        last = self.items.pop()
        self.items.append(self.R.diff(self._nm(tag), last, tools))

    def tool_cyl(self, tag, p0, p1, r):
        return self.R.cyl(self._nm(tag), p0, p1, r)

    def place(self, rot: list[tuple[tuple[float, float, float], float]], t) -> str:
        s = self.R.union(f"{self.p}_local", self.items)
        for k, (axis, deg) in enumerate(rot):
            s = self.R.rotate(f"{self.p}_rot{k}", s, axis, deg)
        return self.R.move(self.p, s, t)


def rot_matrix(rot) -> np.ndarray:
    M = np.eye(3)
    for axis, deg in rot:
        a = np.asarray(axis, float)
        a /= np.linalg.norm(a)
        t = math.radians(deg)
        K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
        M = (np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K) @ M
    return M


# --- detailed local models (x along the part, y across, z up from 0) ---------------


def m_battery(k: Kit, p: Part):
    L, W, H = p.size_mm
    r, lc = 21.55 / 2, 70.15
    for y in (-21.7, 0.0, 21.7):
        k.cyl("cell", (-lc / 2, y, H / 2), (lc / 2, y, H / 2), r)
    k.box("wrap", (-lc / 2 - 0.3, -21.7, H / 2 - r + 0.2), (lc / 2 + 0.3, 21.7, H / 2 + r - 0.2))
    for s in (-1, 1):  # nickel strip + fish paper at each end
        k.box("end", (min(s * lc / 2, s * (lc / 2 + 1.6)), -31, 1.5), (max(s * lc / 2, s * (lc / 2 + 1.6)), 31, H - 1.5))
    k.box("balance", (lc / 2 + 1.5, 6, 6), (L / 2, 18, 15))  # balance lead strain relief
    k.box("power", (lc / 2 + 1.5, -18, 4), (L / 2, -4, 17))  # power lead exit


def m_flight_controller(k: Kit, p: Part):
    L, W, H = p.size_mm
    k.box("pdb", (-L / 2, -W / 2, 0), (L / 2, W / 2, 1.6))
    k.box("pads", (-L / 2 + 1, -W / 2 + 2, 1.6), (-L / 2 + 8, W / 2 - 2, 2.6))
    k.cyl("cap", (-L / 2 + 10, -W / 2 + 7, 5.5), (-L / 2 + 22, -W / 2 + 7, 5.5), 4)
    for x in (-L / 2 + 3.5, L / 2 - 3.5):
        for y in (-W / 2 + 3.5, W / 2 - 3.5):
            k.cyl("standoff", (x, y, 1.6), (x, y, 11), 2.0)
    k.box("fc", (-L / 2, -W / 2, 11), (L / 2, W / 2, 12.6))
    k.box("mcu", (-5, -9, 12.6), (5, 1, 13.8))
    k.box("baro", (8, -12, 12.6), (14, -6, 15))
    k.box("headers", (-20, W / 2 - 8.5, 12.6), (20, W / 2, H))  # 3-row servo/motor headers
    k.box("usb", (L / 2 - 6, -4.5, 12.6), (L / 2 + 1, 4.5, 15.8))
    k.box("jst", (-L / 2 + 2, -W / 2 + 1, 12.6), (-L / 2 + 14, -W / 2 + 6, 17))


def m_pi_zero_2w(k: Kit, p: Part):
    x0, x1, z0 = -31.0, 34.0, 2.0  # 65 x 30 board on 2 mm pads; the microSD sticks out 3 mm at -x
    k.box("pcb", (x0, -15, z0), (x1, 15, z0 + 1.0))
    holes = [k.tool_cyl("hole", (x, y, z0 - 1), (x, y, z0 + 2), 1.375) for x in (x0 + 3.5, x1 - 3.5) for y in (-11.5, 11.5)]
    k.cut("pcb_holes", holes)
    zt = z0 + 1.0
    k.box("sip", (x0 + 25.5, -7, zt), (x0 + 39.5, 7, zt + 1.2))
    k.box("heatsink", (x0 + 25.5, -7, zt + 1.2), (x0 + 39.5, 7, zt + 3.2))
    for i in range(5):
        y = -6.4 + i * 3.0
        k.box("fin", (x0 + 25.5, y, zt + 3.2), (x0 + 39.5, y + 1.2, zt + 8.5))
    k.box("hdmi", (x0 + 12.4 - 5.6, -15.5, zt), (x0 + 12.4 + 5.6, -8, zt + 3.3))
    for xc in (x0 + 41.4, x0 + 54.0):
        k.box("usb", (xc - 4, -15.5, zt), (xc + 4, -10, zt + 2.6))
    k.box("csi", (x1 - 3.5, -8.5, zt), (x1 + 0.5, 8.5, zt + 1.3))
    k.box("sd", (x0 - 3.0, -6, zt), (x0 + 12, 5.5, zt + 1.4))
    k.box("gpio", (x0 + 6, 10, zt), (x0 + 57, 15, zt + 0.2))


def m_camera_module_3(k: Kit, p: Part):
    """Local frame on the lens axis: PCB lens face at z = 0, lens pointing -z, ribbon connector at +y."""
    k.box("pcb", (-12.5, -9.46, 0), (12.5, 14.54, 1.0))
    holes = [k.tool_cyl("hole", (x, y, -1), (x, y, 2), 1.1) for x in (-10.5, 10.5) for y in (-7.46, 5.04)]
    k.cut("pcb_holes", holes)
    k.box("housing", (-4.25, -4.25, -5.5), (4.25, 4.25, 0))
    k.cyl("barrel", (0, 0, -5.5), (0, 0, -10.5), 3.6)
    k.box("connector", (-8.5, 9.5, 1.0), (8.5, 14.54, 3.5))


def m_gps(k: Kit, p: Part):
    k.box("shield", (-8, -8, 0), (8, 8, 3.5))
    k.box("pcb", (-10, -10, 3.5), (10, 10, 4.7))
    k.box("patch", (-9, -9, 4.7), (9, 9, 9.7))
    k.cyl("feed", (1.5, 1.5, 9.7), (1.5, 1.5, 10.5), 0.9)
    k.box("jst", (-10, 4, 0.5), (-5, 9, 3.5))


def m_airspeed(k: Kit, p: Part):
    L, W, H = p.size_mm
    k.box("pcb", (-L / 2 + 2, -9, 0), (L / 2, 9, 1.6))
    k.box("ms4525", (-L / 2 + 6, -7, 1.6), (L / 2 - 4, 7, 9))
    for y in (-3.0, 3.0):
        k.cyl("port", (-L / 2 + 6, y, 5.5), (-L / 2, y, 5.5), 1.3)
    k.box("jst", (L / 2 - 6, -5, 1.6), (L / 2, 5, 5.5))


def m_esc(k: Kit, p: Part):
    L, W, H = p.size_mm
    k.box("body", (-L / 2 + 3, -W / 2, 0), (L / 2 - 3, W / 2, H))
    k.box("end_f", (-L / 2, -W / 2 + 2, 1.5), (-L / 2 + 3, W / 2 - 2, H - 1.5))
    k.box("end_a", (L / 2 - 3, -W / 2 + 2, 1.5), (L / 2, W / 2 - 2, H - 1.5))
    k.box("label", (-L / 2 + 8, -W / 2 + 3, H), (L / 2 - 8, W / 2 - 3, H + 0.2))


def m_small_box(k: Kit, p: Part, antenna: float = 0.0):
    L, W, H = p.size_mm
    k.box("body", (-L / 2 + 1, -W / 2, 0), (L / 2 - 1, W / 2, H))
    k.box("pcb_edge", (-L / 2, -W / 2 + 1, 1), (L / 2, W / 2 - 1, 2.2))
    if antenna:
        k.cyl("antenna", (L / 2 - 2, 0, H / 2), (L / 2 + antenna, 0, H / 2), 0.6)


def m_db120(k: Kit, p: Part):
    """Sealed case with the GPS patch on top and the USB-C charge port on one short end (internal antennas)."""
    L, W, H = p.size_mm
    k.box("case", (-L / 2, -W / 2, 0), (L / 2, W / 2, H))
    k.box("patch", (-9, -9, H), (9, 9, H + 0.4))
    k.box("usb_c", (-L / 2 - 0.4, -4.5, H / 2 - 1.6), (-L / 2, 4.5, H / 2 + 1.6))


def m_motor(k: Kit, p: Part):
    """Axis along +x from the firewall face (x = 0)."""
    k.box("mount_a", (0, -17.5, -3), (3, 17.5, 3))
    k.box("mount_b", (0, -3, -17.5), (3, 3, 17.5))
    k.cyl("base", (3, 0, 0), (6, 0, 0), 13.5)
    k.cyl("bell", (6, 0, 0), (30, 0, 0), 13.9)
    k.cyl("cap", (30, 0, 0), (32, 0, 0), 13.9, 11.0)
    k.cyl("adapter", (32, 0, 0), (44, 0, 0), 6.0, 5.0)


def m_prop(k: Kit, p: Part):
    """Spinner at x = 0..30, blades unfolded along y, pitched about their own axis."""
    k.cyl("backplate", (0, 0, 0), (4, 0, 0), 15)
    k.cyl("spinner", (4, 0, 0), (30, 0, 0), 15, 3)
    k.box("yoke", (2, -20, -4), (10, 20, 4))
    for s in (-1, 1):
        for (r0, r1, c, pitch) in ((20, 70, 20, 22), (70, 127, 14, 12)):
            name = f"blade{'R' if s > 0 else 'L'}"
            b = k.R.box(k._nm(name), (-1.2, min(s * r0, s * r1), -c / 2), (1.2, max(s * r0, s * r1), c / 2))
            k.items.append(k.R.move(k._nm(name + "_m"), k.R.rotate(k._nm(name + "_r"), b, (0, 1, 0), s * pitch), (6, 0, 0)))


def m_servo(k: Kit, p: Part):
    """Upright servo, output shaft up at +x end."""
    L, W, H = p.size_mm
    k.box("body", (-L / 2, -W / 2, 0), (L / 2, W / 2, H))
    k.box("ears", (-16.25, -W / 2, 15.5), (16.25, W / 2, 18.0))
    k.cyl("boss", (L / 2 - 5.75, 0, H), (L / 2 - 5.75, 0, H + 2.5), 5.5)
    k.cyl("spline", (L / 2 - 5.75, 0, H + 2.5), (L / 2 - 5.75, 0, H + 5.5), 2.4)
    k.box("horn", (L / 2 - 5.75 - 2, -15, H + 4), (L / 2 - 5.75 + 2, 3, H + 5.5))  # points down once installed
    k.box("lead", (-L / 2 - 2, -2, 2), (-L / 2, 2, 5))


def m_xt60(k: Kit, p: Part):
    L, W, H = p.size_mm
    for s in (-1, 1):
        k.box("half", (min(0, s * 15.5), -W / 2, 0), (max(0, s * 15.5), W / 2, H))
        k.box("grip", (min(s * 15.5, s * 11.5), -W / 2 - 0.4, 1), (max(s * 15.5, s * 11.5), W / 2 + 0.4, H - 1))


def m_battery_flat(k: Kit, p: Part):
    """Cells side by side across the pack (y), axes along x."""
    L, W, H = p.size_mm
    r, lc = 21.25 / 2, 70.6
    n = int(round((W - 2) / (2 * r)))
    ys = (np.arange(n) - (n - 1) / 2) * 2 * r
    for y in ys:
        k.cyl("cell", (-lc / 2, y, H / 2), (lc / 2, y, H / 2), r)
    k.box("wrap", (-lc / 2 - 0.3, ys[0], H / 2 - r + 0.2), (lc / 2 + 0.3, ys[-1], H / 2 + r - 0.2))
    for s_ in (-1, 1):  # nickel strip + fish paper at each end
        k.box("end", (min(s_ * lc / 2, s_ * (lc / 2 + 1.6)), -W / 2 + 1, 1.5), (max(s_ * lc / 2, s_ * (lc / 2 + 1.6)), W / 2 - 1, H - 1.5))
    k.box("balance", (lc / 2 + 1.5, 10, 6), (L / 2, 24, 15))
    k.box("power", (lc / 2 + 1.5, -22, 4), (L / 2, -6, 17))


def m_payload_bay(k: Kit, p: Part):
    """The bay envelope as a printed tray with corner posts (so the KV260-size room shows), and the Pi 5 on standoffs
    at its aft end with the CSI/DSI connectors facing forward. x along the bay's 140 mm side."""
    L, W, H = p.size_mm
    k.box("tray", (-L / 2, -W / 2, 0), (L / 2, W / 2, 2.0))
    for x in (-L / 2, L / 2 - 4):
        for y in (-W / 2, W / 2 - 4):
            k.box("post", (x, y, 2.0), (x + 4, y + 4, H))
    k.box("rail_l", (-L / 2, -W / 2, H - 2), (L / 2, -W / 2 + 4, H))
    k.box("rail_r", (-L / 2, W / 2 - 4, H - 2), (L / 2, W / 2, H))
    # Pi 5 (85 x 56 board, holes 58 x 49) turned so its long side runs across the bay
    cx, z0 = L / 2 - 6 - 28, 2.0 + 5.0
    for dx in (-24.5, 24.5):
        for dy in (-29.0, 29.0):
            k.cyl("standoff", (cx + dx, dy, 2.0), (cx + dx, dy, z0), 2.5)
    k.box("pi5_pcb", (cx - 28, -42.5, z0), (cx + 28, 42.5, z0 + 1.6))
    zt = z0 + 1.6
    k.box("cooler", (cx - 22, -20, zt), (cx + 18, 20, zt + 8))
    k.cyl("fan", (cx - 2, 0, zt + 8), (cx - 2, 0, zt + 18), 15)
    k.box("usb_eth", (cx + 28 - 21, 25, zt), (cx + 28 + 2, 42.5 + 2, zt + 16))
    k.box("usb_eth2", (cx + 28 - 21, -42.5 - 2, zt), (cx + 28 + 2, -12, zt + 16))
    k.box("csi", (cx - 28 - 0.5, -10, zt), (cx - 24, -2, zt + 5))
    k.box("csi2", (cx - 28 - 0.5, 2, zt), (cx - 24, 10, zt + 5))
    k.box("gpio", (cx - 28 + 3, -32, zt), (cx - 28 + 8, 32, zt + 8.5))


def m_sik(k: Kit, p: Part):
    m_small_box(k, p)
    L, W, H = p.size_mm
    k.cyl("sma", (L / 2 - 1, 0, H / 2), (L / 2 + 8, 0, H / 2), 3.2)
    k.cyl("dipole", (L / 2 + 8, 0, H / 2), (L / 2 + 8, 0, H / 2 + 0.01), 0.5)  # placeholder: the antenna goes outside


def m_motor_x2814(k: Kit, p: Part):
    """Axis along +x from the firewall face (x = 0): cross bracket, 35 mm can, prop adapter."""
    k.box("mount_a", (0, -21.0, -3), (3, 21.0, 3))
    k.box("mount_b", (0, -3, -21.0), (3, 3, 21.0))
    k.cyl("base", (3, 0, 0), (7, 0, 0), 16.5)
    k.cyl("bell", (7, 0, 0), (36, 0, 0), 17.5)
    k.cyl("cap", (36, 0, 0), (38, 0, 0), 17.5, 13.0)
    k.cyl("adapter", (38, 0, 0), (52, 0, 0), 6.0, 5.0)


def m_prop_d(k: Kit, p: Part):
    """Folding prop of the part's diameter (see :func:`m_prop`)."""
    R_ = p.size_mm[1] / 2
    k.cyl("backplate", (0, 0, 0), (4, 0, 0), 15)
    k.cyl("spinner", (4, 0, 0), (30, 0, 0), 15, 3)
    k.box("yoke", (2, -20, -4), (10, 20, 4))
    for s_ in (-1, 1):
        for (r0, r1, c, pitch) in ((20, 0.55 * R_, 21, 22), (0.55 * R_, R_, 15, 12)):
            name = f"blade{'R' if s_ > 0 else 'L'}"
            b = k.R.box(k._nm(name), (-1.2, min(s_ * r0, s_ * r1), -c / 2), (1.2, max(s_ * r0, s_ * r1), c / 2))
            k.items.append(k.R.move(k._nm(name + "_m"), k.R.rotate(k._nm(name + "_r"), b, (0, 1, 0), s_ * pitch), (6, 0, 0)))


BUILDERS = {"battery": m_battery, "flight_controller": m_flight_controller, "pi_zero_2w": m_pi_zero_2w,
            "camera_module_3": m_camera_module_3, "gps": m_gps, "airspeed": m_airspeed, "esc": m_esc,
            "receiver": lambda k, p: m_small_box(k, p), "remote_id": lambda k, p: m_small_box(k, p, antenna=22),
            "remote_id_db120": lambda k, p: m_db120(k, p),
            "bec": lambda k, p: m_small_box(k, p), "motor": m_motor, "prop": m_prop, "servo": m_servo, "xt60": m_xt60,
            "battery_3s2p": m_battery_flat, "payload_bay": m_payload_bay, "sik": m_sik, "bec5a": lambda k, p: m_small_box(k, p),
            "esc60": m_esc, "motor_x2814": m_motor_x2814, "prop_11x6": m_prop_d}

#: Local envelope of each model (lo, hi), for fitting STEP files in Fusion.
def local_envelope(key: str) -> tuple[list[float], list[float]]:
    L, W, H = PARTS[key].size_mm
    if key == "camera_module_3":
        return [-12.5, -9.46, -10.5], [12.5, 14.54, 1.0]
    if key == "motor":
        return [0, -17.5, -17.5], [44, 17.5, 17.5]
    if key == "motor_x2814":
        return [0, -21.0, -21.0], [52, 21.0, 21.0]
    if key == "prop":
        return [0, -127, -15], [30, 127, 15]
    if key == "prop_11x6":
        return [0, -W / 2, -15], [30, W / 2, 15]
    if key == "sik":
        return [-L / 2, -W / 2, 0], [L / 2 + 8, W / 2, H]
    if key == "pi_zero_2w":
        return [-34, -15.5, 0], [34.5, 15, 11.5]
    if key == "servo":  # ears, lead exit and the output boss (the horn is outside the panel)
        return [-16.25, -W / 2, 0], [16.25, W / 2, H + 6.0]
    return [-L / 2, -W / 2, 0], [L / 2, W / 2, H]


# --------------------------------------------------------------------------
# Placement
# --------------------------------------------------------------------------


@dataclass
class Placed:
    key: str
    name: str  # part (component) name
    rot: list  # [(axis, deg), ...] local -> world, applied in order
    t: np.ndarray  # then this move
    box: Box3  # world bounding box of the local envelope

    def world(self, p) -> np.ndarray:
        return rot_matrix(self.rot) @ np.asarray(p, float) + self.t


@dataclass
class Route:
    name: str
    kind: str  # key into WIRE, or "ribbon"
    pts: list[np.ndarray]
    exempt: tuple[str, ...] = ()  # obstacle names the ends sit on / pass through by design
    inside_pod: tuple[int, int] | None = None  # segments [a, b) checked against the pod and parts; None = all; (0, 0) = none
    supplied: str | None = None  # SUPPLIED_LEN_MM key
    note: str = ""

    @property
    def length(self) -> float:
        return float(sum(np.linalg.norm(b - a) for a, b in zip(self.pts, self.pts[1:])))


@dataclass
class Electronics:
    placed: list[Placed]
    routes: list[Route]
    checks: list[Check] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    cg: dict = field(default_factory=dict)


def _envelope_box(name: str, key: str, rot, t) -> Box3:
    lo, hi = local_envelope(key)
    c = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], float)
    w = (rot_matrix(rot) @ c.T).T + t
    return Box3(name, w.min(0), w.max(0))


def place_all(lay: Layout) -> list[Placed]:
    st, pod = lay.st, lay.pod
    out: list[Placed] = []

    def add(key, name, rot, t):
        t = np.asarray(t, float)
        out.append(Placed(key, name, rot, t, _envelope_box(name, key, rot, t)))

    # packed payload: the box from cad.py, the model centred in it on the floor
    for b in lay.payload:
        key = payload_key(b.name, st)
        if key == "camera_module_3":
            continue
        L, W, _ = PARTS[key].size_mm
        turned = abs((b.hi[0] - b.lo[0]) - L) > 1e-6 and abs((b.hi[0] - b.lo[0]) - W) < 1e-6
        c = 0.5 * (b.lo + b.hi)
        rot = [((0, 0, 1), 90.0)] if turned else []
        if key == "pi_zero_2w":
            # SD card aft, camera connector forward (towards the camera); turned by the packer (M2.7 molded
            # build, camera beside it): connector inboard, towards the camera
            rot = [((0, 0, 1), 90.0 if turned else 180.0)]
        if key == "airspeed":
            rot = []  # ports forward, to the pitot
        if key == "payload_bay":  # the envelope's 140 mm side is its local x: unturned means 140 across
            rot = [] if (b.hi[0] - b.lo[0]) > (b.hi[1] - b.lo[1]) else [((0, 0, 1), 90.0)]
        name = ("elec_remote_id" if b.name == "Remote ID" else "elec_battery" if key == "battery_3s2p"
                else "elec_esc" if key == "esc60" else "elec_bec" if key == "bec5a" else f"elec_{key}")
        add(key, name, rot, (c[0], c[1], b.lo[2]))

    # camera: on the tilted mount face, lens down through the window, ribbon connector to the right (Pi side)
    cam = lay.camera
    add("camera_module_3", "elec_camera_module_3", [((0, 1, 0), st.camera_tilt_deg)], cam["board"])

    # GPS: patch up, glued under the front hatch lid at its weights.py station
    fh = next(h for h in lay.hatches if h["name"] == "front")
    # molded build: the pack sits 50 mm further forward, so the GPS goes to the front of the lid (compass)
    xg = float(np.clip(st.gps_x_mm if st.build == "printed" else fh["x0"] + 15, fh["x0"] + 15, fh["x1"] - 15))
    roof = pod.z_in(xg, 0)[1]
    add("gps", "elec_gps", [], (xg, 0.0, roof - PARTS["gps"].size_mm[2] - 0.5))

    # XT60: mated pair lying across the pod just behind the battery tray, on the nacelle tongue
    tr, nc = lay.tray, lay.nacelle
    x_xt = tr["x1"] + 4 + PARTS["xt60"].size_mm[1] / 2
    z_xt = pod.z_in(x_xt, 0)[0] + nc["tongue"]["t"] + 6.5
    add("xt60", "elec_xt60", [((0, 0, 1), 90.0)], (x_xt, 0.0, z_xt))

    # motor on the firewall, prop on the adapter
    mk = kit_key("motor", st)
    add(mk, "elec_motor", [], (nc["x_fw"], 0.0, nc["z"]))
    add(kit_key("prop", st), "elec_prop", [], (nc["x_fw"] + local_envelope(mk)[1][0], 0.0, nc["z"]))

    # servos: on their side in the panel pockets (the panel is only 12-21 mm deep, an upright 24 mm servo
    # can't fit), flush with the lower skin, shaft spanwise towards the root, horn down through the skin
    W_s, H_s = PARTS["servo"].size_mm[1], PARTS["servo"].size_mm[2]
    for side, s in (("right", 1), ("left", -1)):
        c, z_lo = servo_pocket(lay, s, lower=True)
        rot = [((1, 0, 0), 90.0)] + ([((0, 0, 1), 180.0)] if s < 0 else [])
        add("servo", f"elec_servo_{side}", rot, (c[0], c[1] + s * H_s / 2, z_lo + W_s / 2 + 0.5))
    return out


SERVO_ETA, SERVO_FRAC = 0.22, 0.45  # pocket: 22 % of the panel span, 45 % chord (deep enough on its side, clear of the spar, short lead)


def servo_pocket(lay: Layout, s: int = 1, lower: bool = False):
    """Centre of the servo pocket, halfway between the skins (and the lower-skin z if ``lower``)."""
    g = lay.geom
    p = _section_mid(g, SERVO_ETA, SERVO_FRAC)
    c = np.array([p[0], s * p[1], p[2]])
    if not lower:
        return c
    return c, c[2] - panel_depth_at(lay, SERVO_ETA, SERVO_FRAC) / 2


def elevon_horn_point(lay: Layout, y_mm: float) -> np.ndarray:
    """Pushrod hole on the elevon horn: 12 mm behind the hinge, 10 mm below the lower skin (right panel)."""
    from .cad import _rotate_xz

    g = lay.geom
    eta = (y_mm / 1000 - g.root_y_m) / g.outer_semispan_m
    le, c, tw = g._outer_station(eta)
    f = 1 - g.elevon_chord_fraction + 12 / (c * 1000)
    _, zl = _surf(g.outer_airfoil, np.array([f]))
    q = _rotate_xz(np.array([[f * c, zl[0] * c]]), tw)[0]
    return np.array([le[0] + q[0], y_mm / 1000, le[2] + q[1] - 0.010]) * 1000


def panel_depth_at(lay: Layout, eta: float, frac: float) -> float:
    g = lay.geom
    _, c, _ = g._outer_station(eta)
    zu, zl = _surf(g.outer_airfoil, np.array([frac]))
    return float((zu[0] - zl[0]) * c * 1000)


# --------------------------------------------------------------------------
# Wiring
# --------------------------------------------------------------------------


def _P(*a):
    return np.array(a, float)


def side_corridor(lay: Layout) -> float:
    """|y| of the lane along each side of the battery bay: halfway between the tray rails and the spar sleeves."""
    rail = lay.tray["rail_y"] + lay.st.rail_w_mm / 2
    sleeve = min(abs(b.lo[1]) for b in lay.structure_boxes if b.name.startswith("sleeve") and b.lo[1] > 0)
    return 0.5 * (rail + sleeve)


def route_all(lay: Layout, placed: list[Placed]) -> list[Route]:
    pl = {p.name: p for p in placed}
    B = {p.name: p.box for p in placed}
    nc, cam = lay.nacelle, lay.camera
    fc, esc, xt = B["elec_flight_controller"], B["elec_esc"], B["elec_xt60"]
    PI = computer_name(lay.st)
    bat, pi, rx, rid, bec, asp = (B["elec_battery"], B[PI], B["elec_receiver"], B["elec_remote_id"],
                                  B["elec_bec"], B["elec_airspeed"])
    gps = B["elec_gps"]
    fc_in = fc.lo[1] if fc.lo[1] > 0 else fc.hi[1]  # FC edge nearest the centreline
    sgn_fc = 1.0 if fc.lo[1] > 0 else -1.0
    zf = fc.lo[2] + 3  # PDB pad height
    zt = fc.hi[2] - 2  # top-board header height
    x_cor = 0.5 * (fc.hi[0] + esc.lo[0])  # corridor between the FC and the ESC
    lane = side_corridor(lay)  # lanes along both sides of the battery bay
    cb = next(b for b in lay.payload if b.name == "camera + mount")
    lane_cam = lay.st.build == "molded" and cb.lo[0] < x_cor and cb.hi[0] > xt.hi[0]
    R = []
    # battery lead: from the pack's aft face to the XT60 (slack for +-20 mm of tray travel)
    R.append(Route("battery lead", "14AWG pair", [_P(bat.hi[0], 11, bat.lo[2] + 10), _P(bat.hi[0] + 12, 11, xt.lo[2] + 4),
                                                   _P(xt.lo[0], 11, xt.lo[2] + 4)],
                   exempt=("elec_battery", "battery travel", "elec_xt60", "battery tray rails", "nacelle tongue"),
                   supplied="battery lead",
                   note="pack lead; 20 mm of slack so the pack can slide 20 mm aft"))
    # XT60 -> FC power pads
    if lane_cam:  # M2.7 molded build: the camera sits right behind the XT60, so the pair runs out to the FC's front edge
        pts = [_P(xt.lo[0] + 4, sgn_fc * 15, xt.lo[2] + 4), _P(xt.lo[0] + 4, fc_in + sgn_fc * 6, xt.lo[2] + 4),
               _P(fc.lo[0] + 4, fc_in + sgn_fc * 6, zf), _P(fc.hi[0] - 4, fc_in + sgn_fc * 6, zf)]
    else:
        pts = [_P(xt.lo[0] + 4, sgn_fc * 15, xt.lo[2] + 4), _P(x_cor, sgn_fc * 22, xt.lo[2] + 4),
               _P(x_cor, fc_in + sgn_fc * 6, zf), _P(fc.hi[0] - 4, fc_in + sgn_fc * 6, zf)]
    R.append(Route("XT60 to FC power pads", "14AWG pair", pts, exempt=("elec_xt60", "elec_flight_controller", "nacelle tongue")))
    # FC PDB -> ESC power
    R.append(Route("FC PDB to ESC", "14AWG pair", [_P(fc.hi[0] - 4, fc_in + sgn_fc * 10, zf), _P(x_cor, fc_in + sgn_fc * 10, zf),
                                                  _P(esc.lo[0] + 2, fc_in + sgn_fc * 10, esc.lo[2] + 4)],
                   exempt=("elec_flight_controller", "elec_esc")))
    # ESC -> motor: out of the aft end, round the outside of the nacelle, in through its open front, down the bore
    yb = -nc["r_b"] - 3.5 if esc.hi[1] < 0 else nc["r_b"] + 3.5
    za = nc["z"] - 3
    R.append(Route("ESC to motor", "16AWG x3", [_P(esc.hi[0] - 2, 0.5 * (esc.lo[1] + esc.hi[1]), esc.lo[2] + 5),
                                               _P(esc.hi[0] + 6, yb * 1.6, za), _P(esc.hi[0] + 6, yb, za),
                                               _P(nc["x_a"] - 6, yb, za), _P(nc["x_a"] - 6, 0, nc["z"]),
                                               _P(nc["x_te"] - 2, 0, nc["z"]), _P(nc["x_fw"] + 4, 0, nc["z"])],
                   exempt=("elec_esc", "nacelle", "elec_motor", "nacelle tongue"), inside_pod=(0, 4), supplied="motor leads",
                   note="through the nacelle bore and the 10 mm firewall hole to the motor's leads"))
    # servo leads: FC headers -> root rib servo hole -> lead channel -> servo
    for side, s in (("left", -1), ("right", 1)):
        sh = lay.servo_hole * np.array([1, s, 1])
        sv = pl[f"elec_servo_{side}"]
        a = _P(fc.hi[0] - 4, fc.lo[1] + 8 if s * sgn_fc > 0 else fc_in, zt)
        pts = [a]
        if s * sgn_fc < 0:  # cross the centreline over the XT60 and behind the battery travel
            # M2.7 molded build: the XT60 sits on the floor, not on the nacelle tongue: cross over the Remote ID too
            xc = min(x_cor, fc.hi[0] + 3)  # hug the FC's aft edge, clear of whatever sits aft of the corridor
            # M2.7b: only when the Remote ID actually sits under the crossing (the db120 is up beside the battery)
            under = lay.st.build == "molded" and rid.hi[0] > xc - 5
            zc = max(xt.hi[2], rid.hi[2] if under else -99.0) + 3
            pts += [_P(xc, a[1], zc), _P(xc + 6, 0, zc), _P(xc + 12, s * 22, zc)]
            # stay at crossing height over the parts on the far side, then drop to the root hole
            pts += [_P(0.5 * (xc + 12 + sh[0] - 10), s * 0.5 * (22 + lay.pod.root_y - 30), zc)]
        pts += [_P(sh[0] - 10, s * (lay.pod.root_y - 30), sh[2]), _P(sh[0], s * (lay.pod.root_y - 4), sh[2]),
                _P(sh[0], s * lay.pod.root_y, sh[2])]
        R.append(Route(f"servo extension {side}", "servo lead", pts, exempt=("elec_flight_controller", "root rib R", "root rib L"),
                       inside_pod=(0, len(pts) - 2), supplied="servo extension",
                       note="plugs into the servo lead at the root plate, so the panel comes off"))
        tip = sv.world((-PARTS["servo"].size_mm[0] / 2 - 2, 0, 3.5))
        away = sv.world((-PARTS["servo"].size_mm[0] / 2 - 8, 0, 3.5))
        R.append(Route(f"servo lead {side}", "servo lead", [_P(sh[0], s * lay.pod.root_y, sh[2]),
                                                            _P(sh[0], s * (lay.pod.root_y + 12), sh[2]), away, tip],
                       exempt=(f"elec_servo_{side}",), inside_pod=(0, 0), supplied="servo lead",
                       note="in a channel cut in the EPP"))
    # GPS: lid underside -> FC, with a service loop so the lid lifts off
    # M2.7b: the db120 stands in the lane beside the battery on the FC side: the GPS and airspeed leads lie over its top
    zg = 4.0
    if lay.st.remote_id != "generic" and rid.lo[1] < sgn_fc * lane < rid.hi[1]:
        zg = max(zg, rid.hi[2] + 2.5)
    R.append(Route("GPS lead", "signal", [_P(gps.lo[0] + 2, sgn_fc * 6, gps.lo[2] + 2), _P(gps.lo[0] + 10, sgn_fc * lane, zg),
                                          _P(fc.lo[0] - 8, sgn_fc * lane, zg), _P(fc.lo[0] + 3, sgn_fc * (fc_in * sgn_fc + 6), zt)],
                   exempt=("elec_gps", "elec_flight_controller"), inside_pod=(0, 3),
                   note="+100 mm service loop so the lid can be set beside the aircraft"))
    # airspeed (I2C) -> FC, along the floor outside the battery rails
    za = 1.0 if zg == 4.0 else zg + 2.5  # M2.7b: over the db120 too, on top of the GPS lead
    R.append(Route("airspeed lead", "signal", [_P(asp.hi[0] - 2, 0, asp.lo[2] + 4), _P(asp.hi[0] + 8, sgn_fc * lane, za),
                                               _P(fc.lo[0] - 6, sgn_fc * lane, za), _P(fc.lo[0] + 2, sgn_fc * (fc_in * sgn_fc + 6), zf)],
                   exempt=("elec_airspeed", "elec_flight_controller"), inside_pod=(0, 3)))
    # receiver and Remote ID -> FC
    R.append(Route("receiver lead", "signal", [_P(rx.lo[0] + 1, 0.5 * (rx.lo[1] + rx.hi[1]), rx.lo[2] + 2),
                                               _P(x_cor, 0.5 * (rx.lo[1] + rx.hi[1]), rx.lo[2] + 2),
                                               _P(fc.hi[0] - 3, 0.5 * (rx.lo[1] + rx.hi[1]), zt)],
                   exempt=("elec_receiver", "elec_flight_controller"), inside_pod=(0, 2)))
    zc = xt.hi[2] + 3
    if lay.st.remote_id == "generic":  # the db120 is standalone (own battery and GPS): no lead to the FC
        R.append(Route("Remote ID lead", "signal", [_P(rid.lo[0] + 2, 0.5 * (rid.lo[1] + rid.hi[1]), rid.hi[2] - 2),
                                                    _P(x_cor + 6, 10, zc), _P(x_cor, sgn_fc * 20, zc), _P(fc.hi[0] - 6, fc_in - sgn_fc * 4, zt)],
                       exempt=("elec_remote_id", "elec_flight_controller"), inside_pod=(0, 3)))
    # BEC: in from the XT60's aircraft side, out to the Pi's 5 V pins
    R.append(Route("BEC in", "5V pair", [_P(xt.hi[0] - 4, -sgn_fc * 12, xt.hi[2] - 1), _P(xt.hi[0] - 4, -sgn_fc * 30, pi.hi[2] + 3),
                                         _P(bec.lo[0] + 4, 0.5 * (bec.lo[1] + bec.hi[1]), pi.hi[2] + 3),
                                         _P(bec.lo[0] + 4, 0.5 * (bec.lo[1] + bec.hi[1]), bec.hi[2] - 1)],
                   exempt=("elec_xt60", "elec_bec"), inside_pod=(0, 3)))
    R.append(Route("BEC to Pi 5 V", "5V pair", [_P(bec.lo[0] + 2, bec.lo[1] + 3, bec.lo[2] + 3), _P(bec.lo[0] - 6, bec.lo[1] - 2, pi.hi[2] + 2),
                                                _P(pi.hi[0] - 8, pi.hi[1] - 3, pi.hi[2] + 2), _P(pi.hi[0] - 8, pi.hi[1] - 3, pi.hi[2] - 6)],
                   exempt=("elec_bec", PI), inside_pod=(0, 3)))
    # camera ribbon: camera connector (+y) -> along the side wall outside the battery rails -> Pi's CSI connector
    cpl = pl["elec_camera_module_3"]
    c0 = cpl.world((0, 14.54, 3.2))
    if pl[PI].rot and pl[PI].rot[0][1] == 90.0 and PI == "elec_pi_zero_2w":  # Pi turned, connector inboard, beside the camera (M2.7 molded build)
        sp = 1.0 if pi.lo[1] > 0 else -1.0
        csi = _P(0.5 * (pi.lo[0] + pi.hi[0]), pi.lo[1] if sp > 0 else pi.hi[1], pi.lo[2] + 3.5)
        R.append(Route("camera ribbon", "ribbon", [c0, _P(c0[0], c0[1] + 3, c0[2]), _P(c0[0], c0[1] + 3, csi[2]),
                                                   _P(csi[0], csi[1] - sp * 3, csi[2]), csi],
                       exempt=("elec_camera_module_3", PI, "camera + mount"), inside_pod=(1, 4),
                       supplied="camera ribbon", note="short ribbon straight across to the Pi beside the camera"))
    else:
        csi = _P(pi.lo[0], 0.5 * (pi.lo[1] + pi.hi[1]), pi.lo[2] + 3.5)
        yw = lane
        R.append(Route("camera ribbon", "ribbon", [c0, _P(c0[0], yw, c0[2]), _P(c0[0], yw, -2), _P(csi[0] - 6, yw, -2),
                                                   _P(csi[0] - 6, csi[1], csi[2]), csi],
                       exempt=("elec_camera_module_3", PI, "camera + mount"), inside_pod=(1, 5),
                       supplied="camera ribbon", note="flat ribbon on edge along the side wall; the pack slides past it"))
    # pitot: tube out through the nose on the centreline, two silicone lines back to the sensor ports
    z_n = 0.5 * sum(lay.pod.z_in(6.0, 0))
    R.append(Route("pitot tube", "silicone 2 mm", [_P(-45, 0, z_n), _P(18, 0, z_n)], exempt=("elec_airspeed",), inside_pod=(0, 0),
                   note="4 mm brass pitot-static through the TPU nose, 45 mm ahead of it"))
    for s in (-1, 1):
        R.append(Route(f"pitot line {'total' if s > 0 else 'static'}", "silicone 2 mm",
                       [_P(18, s * 2, z_n), _P(24, s * 3, asp.lo[2] + 5.5), _P(asp.lo[0] - 4, s * 3, asp.lo[2] + 5.5)],
                       exempt=("elec_airspeed",), inside_pod=(0, 2), supplied="pitot line"))
    return R


# --------------------------------------------------------------------------
# Checks
# --------------------------------------------------------------------------


def _obstacles(lay: Layout, placed: list[Placed]) -> list[Box3]:
    st = lay.st
    obs = [b for b in lay.structure_boxes if b.name not in ("floor strip land", "battery tray (pack travel + stops)")]
    bat = lay.battery
    obs.append(Box3("battery travel", np.array([bat["x_min"] - bat["L"] / 2, -bat["W"] / 2, bat["z0"]]),
                    np.array([bat["x_max"] + bat["L"] / 2, bat["W"] / 2, bat["z0"] + bat["H"]])))
    for p in placed:
        if p.key in ("motor", "prop", "servo", "motor_x2814", "prop_11x6"):
            continue
        obs.append(p.box)
    cb = next(b for b in lay.payload if b.name == "camera + mount")
    obs.append(Box3("camera + mount", cb.lo.copy(), np.array([cb.hi[0], cb.hi[1], lay.camera["board"][2] + 4])))
    del st
    return obs


def _seg_samples(a, b, step=1.5):
    n = max(2, int(math.ceil(np.linalg.norm(b - a) / step)) + 1)
    return a[None, :] + np.linspace(0, 1, n)[:, None] * (b - a)[None, :]


def route_clearance(lay: Layout, r: Route, obs: list[Box3]) -> tuple[float, str]:
    """Smallest clearance (mm) from the bundle surface to an obstacle or the pod skin along the checked
    part of the route, and what it is. Negative = interference."""
    rad = WIRE[r.kind][0] if r.kind in WIRE else 0.3
    worst, what = 99.0, "nothing"
    a0, a1 = r.inside_pod if r.inside_pod else (0, len(r.pts) - 1)
    for i in range(a0, a1):
        P = _seg_samples(r.pts[i], r.pts[i + 1])
        trim = 3 if i == a0 else 0  # leave the end that plugs in
        trim_e = 3 if i == a1 - 1 else 0
        P = P[trim: len(P) - trim_e] if len(P) > trim + trim_e + 1 else P
        for q in P:
            z = lay.pod.z_in(q[0], q[1])
            if z is None:
                worst, what = min(worst, -1.0), "outside the pod" if worst > -1.0 else what
                continue
            c = min(q[2] - z[0], z[1] - q[2]) - rad
            if c < worst:
                worst, what = c, "pod skin"
            for o in obs:
                if o.name in r.exempt:
                    continue
                d = np.maximum(o.lo - q, 0) + np.maximum(q - o.hi, 0)
                inside = np.all((q > o.lo) & (q < o.hi))
                c = -float(np.min(np.minimum(q - o.lo, o.hi - q))) - rad if inside else float(np.linalg.norm(d)) - rad
                if c < worst:
                    worst, what = c, o.name
    return worst, what


def run_checks(lay: Layout, placed: list[Placed], routes: list[Route]) -> tuple[list[Check], list[str]]:
    ch, notes = [], []
    pod, st = lay.pod, lay.st
    pl = {p.name: p for p in placed}
    obs = _obstacles(lay, placed)

    # 1. every route inside the pod and clear of the parts and structure
    worst = (99.0, "", "")
    for r in routes:
        c, what = route_clearance(lay, r, obs)
        if c < worst[0]:
            worst = (c, r.name, what)
    ch.append(Check("wiring clear of parts, structure and the skin (tightest route)", worst[0], 0.5, ">=",
                    note=f"{worst[1]} by the {worst[2]}"))

    # 2. supplied leads long enough
    for r in routes:
        if r.supplied:
            need = r.length + 15  # plug + bend allowance
            have = SUPPLIED_LEN_MM[r.supplied]
            if r.supplied == "battery lead":
                need += 20  # tray travel
            ch.append(Check(f"{r.name}: lead long enough", have - need, 0.0, ">=",
                            note=f"route {r.length:.0f} mm + allowances; {have:.0f} mm = {SUPPLIED_FROM[r.supplied]}"))

    # 3. GPS under the closed lid clears everything below it
    g = pl["elec_gps"].box
    below = [o for o in obs if o.name not in ("elec_gps",)]
    under = [g.lo[2] - o.hi[2] for o in below if (o.lo[0] < g.hi[0] and o.hi[0] > g.lo[0] and o.lo[1] < g.hi[1]
                                                  and o.hi[1] > g.lo[1] and o.hi[2] <= g.hi[2])]
    gap = min(under, default=g.lo[2] - lay.camera["floor_in"])
    ch.append(Check("GPS under the front lid clears the parts below it", gap, 3.0, ">="))
    # compass well away from the high-current wiring
    dmin = min(np.linalg.norm(0.5 * (g.lo + g.hi) - q) for r in routes if r.kind in ("14AWG pair", "16AWG x3")
               for a, b in zip(r.pts, r.pts[1:]) for q in _seg_samples(a, b, 3))
    ch.append(Check("compass to the nearest battery/motor current wire", dmin, 100.0, ">=",
                    note="keeps the compass error from motor current small; calibrate with the motor running (compassmot)"))

    # 4. every part goes in through a hatch: its smallest plan footprint fits the opening
    for p in placed:
        if p.key in ("motor", "prop", "servo", "gps", "camera_module_3", "motor_x2814", "prop_11x6"):
            continue
        L, W = sorted(np.round(p.box.hi[:2] - p.box.lo[:2], 1))[::-1]
        best = None
        for h in lay.hatches:
            if p.key in ("battery", "battery_3s2p") and h["name"] != "front":
                continue  # M2.3: the pack goes in at the front hatch, over the camera, and slides aft under the strip
            hl, hw = h["x1"] - h["x0"], 2 * h["half_w"]
            room = min(hl - L, hw - W)
            dx = max(h["x0"] - p.box.lo[0], p.box.hi[0] - h["x1"], 0)
            dy = max(abs(p.box.lo[1]), abs(p.box.hi[1])) - h["half_w"]
            reach = max(dx, dy, 0)
            if best is None or (room >= 0 and reach < best[1]):
                best = (room, reach, h["name"])
        ch.append(Check(f"{p.name[5:]} goes in through the {best[2]} hatch", best[0], 2.0, ">=",
                        note=(f"then slides {best[1]:.0f} mm under the skin" if best[1] > 0 else "sits right under it")))

    # 5. servos fit the panel depth at the pocket
    g_ = lay.geom
    _, cc, _ = g_._outer_station(SERVO_ETA)
    half = 16.25 / (cc * 1000)  # ears
    depth = min(panel_depth_at(lay, e_, f) for f in np.linspace(SERVO_FRAC - half, SERVO_FRAC + half, 7)
                for e_ in (SERVO_ETA - 0.02, SERVO_ETA + 0.04))
    sW = PARTS["servo"].size_mm[1]
    up = depth - sW - 0.5
    ch.append(Check("servo (on its side) inside the panel: EPP left over it", up, 2.0, ">=",
                    note=f"panel {depth:.1f} mm deep over the pocket, servo {sW:.1f} mm thick; upright (24 mm) it would stick out"))
    spar_x = _section_mid(g_, SERVO_ETA, g_.spar_chord_fraction)[0]
    gap = (servo_pocket(lay)[0] - 16.25) - (spar_x + lay.spar_layout[0]["od_mm"] / 2)
    ch.append(Check("servo pocket clear of the spar", gap, 8.0, ">="))
    # 6. prop disc clears the pod trailing edge
    prop = pl["elec_prop"]
    x_disc = prop.t[0] + 6 - 1.2 - 10 * math.sin(math.radians(22))  # blade LE at the root
    R_ = PARTS[prop.key].size_mm[1] / 2
    te = max((pod.station(y).le_x + pod.station(y).chord) for y in np.linspace(-R_, R_, 41))
    ch.append(Check("prop blades clear the pod trailing edge", x_disc - te, 15.0, ">=",
                    note="axial gap; also keeps the blades out of the thickest TE wake"))
    # 7. camera lens: board on the mount, lens in its hole, tip above the skin
    lens_tip = lay.camera["lens_tip"]
    ch.append(Check("camera lens tip recessed above the outer skin (datasheet lens length)",
                    lens_tip[2] - pod.z_out(lens_tip[0], 0)[0], 3.0, ">="))
    ch.append(Check("camera lens housing inside the mount's lens hole", st.camera_lens_hole_r_mm - math.hypot(4.25, 4.25), 0.5, ">="))
    # 8. the motor sits on the firewall and its leads fit the bore
    bore_r = lay.nacelle["r_a"] - st.nacelle_wall_mm
    ch.append(Check("motor-lead bundle through the nacelle bore", bore_r - WIRE["16AWG x3"][0], 3.0, ">=",
                    note="room left round the bundle at the narrow front of the bore"))
    for r in routes:
        if r.note:
            notes.append(f"{r.name}: {r.note}")
    return ch, notes


# --------------------------------------------------------------------------
# CG with the datasheet masses at the CAD positions
# --------------------------------------------------------------------------


def printed_masses(R: Recipe, lay: Layout) -> list[tuple[float, float]] | None:
    """(mass g, centroid x mm) of the printed airframe parts, from the recipe (None without manifold3d)."""
    try:
        from . import cad_mesh
    except ImportError:  # pragma: no cover
        return None
    roots = [p["solid"] for p in R.parts if p["printed"]]
    try:
        built = cad_mesh.build(R, only=roots)
    except ImportError:  # pragma: no cover
        return None
    stats = cad_mesh.part_stats(R, built, lay.st)
    from . import weights as W
    from .cad import counts_as_printed

    from .cad import cad_build_choices

    ch = cad_build_choices(lay.st)
    out = []
    for name, st_ in stats.items():
        if not st_["airframe"] or not counts_as_printed(name, ch):
            continue
        x = st_["centroid"][0]
        if name == "battery_stop":  # modelled at the origin; they sit at the ends of the pack
            x = lay.battery["x"]
        out.append((st_["mass_g"] * st_["count"], x))
    if lay.pod.molded:  # M2.7: the glass shell, belly core and lid glass replace the weights.py pod line too
        from .cad_molds import shell_masses

        out += [(m, x) for _, m, x in shell_masses(lay)]
    return out


def cg_check(lay: Layout, placed: list[Placed], routes: list[Route], printed=None) -> dict:
    """Aircraft CG with the datasheet masses at the CAD positions and, given ``printed``, the printed parts'
    CAD masses in place of the weights.py lines they replace (everything else as built from weights.py)."""
    from . import weights as W
    from .cad import replaced_weight_lines

    from .cad import cad_build_choices

    from .cad import cad_propulsion

    bu = W.build_up(lay.geom, cad_propulsion(lay.st), cad_build_choices(lay.st))
    REPLACED_WEIGHT_LINES = replaced_weight_lines(bu.choices)
    rows = []  # (mass g, x mm, label, replaced?)
    used = set()
    for p in placed:
        part = PARTS[p.key]
        if p.key == "xt60":
            continue
        c = 0.5 * (p.box.lo + p.box.hi)
        rows.append((part.mass_g, c[0], p.name, True))
    elec_prefixes = {pre for k, part in PARTS.items() if k != "xt60" for pre in part.weights_prefix}
    old_e = []
    for it in bu.items:
        if any(it.name.startswith(pre) for pre in elec_prefixes) and not it.name.startswith("Wiring"):
            used.add(it.name)
            old_e.append((it.mass_kg * 1000, it.cg[0] * 1000))
            continue
        if it.name.startswith("Servo horn"):
            rows.append((it.mass_kg * 1000, servo_pocket(lay)[0] + 40, it.name, False))
            continue
        if printed is not None and it.name.startswith(REPLACED_WEIGHT_LINES):
            continue
        rows.append((it.mass_as_built_kg * 1000, it.cg[0] * 1000, it.name, False))
    for mg, xp in printed or []:  # with the 20 % structure allowance, as cad.py's mass feedback does
        rows.append((mg * (1 + W.GROWTH["structure"]), xp, "printed part", False))
    m = sum(r[0] for r in rows)
    x = sum(r[0] * r[1] for r in rows) / m
    harness = sum(r.length / 1000 * (WIRE[r.kind][1] if r.kind in WIRE else 2.0) for r in routes)
    m_bat = PARTS[kit_key("battery", lay.st)].mass_g
    target = bu.choices.cg_target_x_m * 1000
    shift = (target - x) * m / m_bat
    e_new = sum(r[0] for r in rows if r[3])
    b = lay.battery
    # room left at the tighter end once the pack sits on target (= travel - |shift| when the tray is centred on the pack)
    room = (lay.st.tray_travel_mm - abs(shift) if "x_tray" not in b
            else min(b["x_max"] - (b["x"] + shift), (b["x"] + shift) - b["x_min"]))
    return dict(mass_g=m, cg_x=x, target=target, battery_shift=shift, battery_x=lay.battery["x"],
                travel=lay.st.tray_travel_mm, travel_room=room, elec_new_g=e_new, elec_old_g=sum(o[0] for o in old_e),
                harness_g=harness, harness_allow_g=next(it.mass_kg for it in bu.items if it.name.startswith("Wiring")) * 1000,
                printed_g=sum(mg for mg, _ in printed) if printed else None)


# --------------------------------------------------------------------------
# Recipe parts + the whole thing
# --------------------------------------------------------------------------


def add_to_recipe(R: Recipe, lay: Layout, placed: list[Placed], routes: list[Route]) -> None:
    for p in placed:
        part = PARTS[p.key]
        k = Kit(R, p.name)
        BUILDERS[p.key](k, part)
        solid = k.place(p.rot, p.t)
        R.part(p.name, solid, part.label, printed=False, note=part.source)
        lo, hi = local_envelope(p.key)
        R.parts[-1].update(group="electronics", colour=part.colour,
                           place=dict(rot=[[list(a), d] for a, d in p.rot], t=[float(v) for v in p.t],
                                      local_lo=lo, local_hi=hi),
                           step=(dict(file=part.step.file, where=part.step.where) if part.step else None))
    # servo pocket (and the horn's slot through the lower skin) in the right panel; Fusion mirrors it to the left
    sv = next(p for p in placed if p.name == "elec_servo_right")
    lo, hi = sv.box.lo - 0.5, sv.box.hi + 0.5
    pocket = R.box("servo_pocket_R", lo, np.array([hi[0], hi[1], hi[2]]))
    horn_tip = sv.world((PARTS["servo"].size_mm[0] / 2 - 5.75, -15, PARTS["servo"].size_mm[2] + 4.75))
    slot = R.box("servo_horn_slot_R", (horn_tip[0] - 4, horn_tip[1] - 3, horn_tip[2] - 2), (horn_tip[0] + 4, horn_tip[1] + 3, lo[2] + 1))
    lead = next(r for r in routes if r.name == "servo lead right")
    chan = [R.cyl(f"servo_lead_channel_R_{i}", a, b, 2.0) for i, (a, b) in enumerate(zip(lead.pts, lead.pts[1:]))]
    panel = next(p for p in R.parts if p["name"] == "panel_R")
    panel["solid"] = R.diff("panel_R_pocketed", panel["solid"], [pocket, slot, *chan])
    panel["note"] += "; servo pocket cut from below with the servo on its side, 4 mm lead channel to the root"
    # pitot hole through the TPU nose cap
    pit = next(r for r in routes if r.name == "pitot tube")
    nose = next(p for p in R.parts if p["name"] == "nose_cap")
    nose["solid"] = R.diff("nose_cap_pitot", nose["solid"], [R.cyl("pitot_hole", pit.pts[0], pit.pts[-1], 2.2)])
    # elevon horn and pushrod, both sides
    for side, s in (("right", 1), ("left", -1)):
        spl = next(p for p in placed if p.name == f"elec_servo_{side}")
        tip = spl.world((PARTS["servo"].size_mm[0] / 2 - 5.75, -13, PARTS["servo"].size_mm[2] + 4.75))
        eh = elevon_horn_point(lay, abs(tip[1]))
        eh = np.array([eh[0], s * eh[1], eh[2]])
        k = Kit(R, f"elevon_horn_{side}")
        k.box("plate", (-8, -0.8, 0), (10, 0.8, 14))
        k.box("base", (-8, -5, 12.5), (10, 5, 14))
        solid = k.place([], (eh[0] - 2, eh[1], eh[2] - 12))
        R.part(f"elevon_horn_{side}", solid, "nylon control horn", printed=False, note="glued through the elevon's lower skin")
        R.parts[-1].update(group="electronics", colour="#dddddd")
        R.part(f"pushrod_{side}", R.cyl(f"pushrod_{side}", tip, eh, 0.75), "1.5 mm steel pushrod, Z-bend + clevis",
               printed=False, note=f"{np.linalg.norm(eh - tip):.0f} mm")
        R.parts[-1].update(group="electronics", colour="#9aa0a6")

    colours = {"14AWG pair": "#c0392b", "16AWG x3": "#2c3e50", "servo lead": "#e67e22", "signal": "#7f8c8d",
               "5V pair": "#d35400", "silicone 2 mm": "#ecf0f1", "ribbon": "#f5d76e"}
    for r in routes:
        nm = "wire_" + r.name.replace(" ", "_").replace("/", "_")
        items = []
        if r.kind == "ribbon":  # flat 16 mm cable, on edge along x, flat along y
            for i, (a, b) in enumerate(zip(r.pts, r.pts[1:])):
                d = b - a
                ax = int(np.argmax(np.abs(d)))
                lo, hi = np.minimum(a, b), np.maximum(a, b)
                half = np.array([8.0, 8.0, 8.0])
                half[ax] = 0.0
                half[2 if ax == 1 else 1] = 0.15  # flat across the bay, on edge along the side wall
                if np.linalg.norm(d) < 1e-6:
                    continue
                items.append(R.box(f"{nm}_{i}", lo - half, hi + half + (np.eye(3)[ax] * 1e-3)))
        else:
            rad = WIRE[r.kind][0]
            if lay.st.build == "molded":
                items = _wire_cylinders(R, nm, _merge_kinks(r.pts), rad)
            else:  # the printed build (v2) stays exactly as it was
                for i, (a, b) in enumerate(zip(r.pts, r.pts[1:])):
                    if np.linalg.norm(b - a) < 1e-6:
                        continue
                    items.append(R.cyl(f"{nm}_{i}", a, b, rad))
                    if i:
                        items.append(R.cyl(f"{nm}_j{i}", a - 0.01 * (b - a) / np.linalg.norm(b - a) * rad,
                                           a + (b - a) / np.linalg.norm(b - a) * rad, rad))
        R.part(nm, R.union(nm, items), f"wire: {r.kind}", printed=False, note=r.note or f"{r.length:.0f} mm")
        R.parts[-1].update(group="wiring", colour=colours.get(r.kind, "#888888"))


def _merge_kinks(pts: list[np.ndarray], tol_mm: float = 0.3) -> list[np.ndarray]:
    """Drop route corners that bend the wire by almost nothing (within ``tol_mm`` of the straight line).

    Two wire cylinders meeting at a fraction of a degree overlap along a sliver Fusion's kernel can't
    union (ASM_INCONS_GRAPH_VERTEX). The wire moves by less than ``tol_mm``, well inside the clearance
    checks' 0.5 mm margin."""
    out = [pts[0]]
    for p, q in zip(pts[1:-1], pts[2:]):
        a = out[-1]
        ab = q - a
        L = np.linalg.norm(ab)
        if L > 1e-9 and np.linalg.norm(np.cross(p - a, ab)) / L < tol_mm and 0 < np.dot(p - a, ab) < L * L:
            continue
        out.append(p)
    out.append(pts[-1])
    return out


def _wire_cylinders(R: Recipe, nm: str, pts: list[np.ndarray], rad: float) -> list[str]:
    """One cylinder per segment, for a CAD kernel to union.

    Two equal cylinders whose axes meet at a corner intersect in a pair of ellipses that cross at a
    singular point, and Fusion's kernel can fail on that (ASM_INCONS_GRAPH_VERTEX), worst at shallow
    bends. So every other segment is drawn 10 % thinner, which makes each corner a generic intersection,
    and each segment runs one radius past an inside corner so the bend has no notch."""
    out = []
    n = len(pts) - 1
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        L = np.linalg.norm(b - a)
        if L < 1e-6:
            continue
        u = (b - a) / L
        a2 = a - u * rad if i > 0 else a
        b2 = b + u * rad if i < n - 1 else b
        out.append(R.cyl(f"{nm}_{i}", a2, b2, rad if i % 2 == 0 else 0.9 * rad))
    return out


def build(lay: Layout, R: Recipe | None = None) -> Electronics:
    """Place, route and check. Pass the airframe recipe to use the printed parts' CAD masses in the CG."""
    placed = place_all(lay)
    routes = route_all(lay, placed)
    checks, notes = run_checks(lay, placed, routes)
    e = Electronics(placed, routes, checks, notes)
    e.cg = cg_check(lay, placed, routes, printed_masses(R, lay) if R is not None else None)
    c = e.cg
    from .cad import cg_band

    lo_band, hi_band = cg_band(lay.st)
    v4 = lay.st.cg_band_mm is not None
    e.checks.append(Check(f"CG inside the {lo_band:.0f}-{hi_band:.0f} mm band with the pack at its nominal slot",
                          min(c["cg_x"] - lo_band, hi_band - c["cg_x"]), 0.0, ">=",
                          note=("v4 band: static margin 10 % at the forward end, 5 % at the aft end (coarse-model NP)" if v4
                                else "M1.4/M2.1 band: static margin about 9 % at the forward end, 5 % at the aft end")))
    e.checks.append(Check(f"pack shift that puts the CG on the {lo_band:.0f} mm target, inside the tray travel",
                          c["travel_room"], 0.0, ">=",
                          note=f"CG {c['cg_x']:.1f} mm with datasheet masses at the CAD positions"
                               + (" and the printed parts' CAD masses" if c["printed_g"] else "") + "; the pack moves "
                               f"{c['battery_shift']:+.1f} mm of its +-{c['travel']:.0f} mm to sit on {c['target']:.0f} mm"
                               + (f" (tray held at {lay.battery['x_tray']:.0f} mm)" if "x_tray" in lay.battery else "")))
    return e


def all_ok(e: Electronics) -> bool:
    return all(c.ok for c in e.checks)


def report(lay: Layout, e: Electronics) -> str:
    L = []
    out = L.append
    out("== M2.5: detailed electronics, wiring, fit and CG ==")
    out("Every part is a detailed model built from its datasheet (recipe ops, so Fusion and manifold3d both draw it).")
    out("STEP models dropped into cad/electronics_step/ replace them in Fusion (see the STEP list below).")
    out("")
    out("-- Parts and where they sit (world bounding box, mm) --")
    for p in e.placed:
        part = PARTS[p.key]
        b = p.box
        c = 0.5 * (b.lo + b.hi)
        out(f"  {p.name[5:]:<18s} {part.mass_g:5.0f} g  centre ({c[0]:5.0f}, {c[1]:+5.0f}, {c[2]:+5.0f})  "
            f"x {b.lo[0]:.0f}-{b.hi[0]:.0f}  {part.label}")
    out("")
    out("-- Wiring routes --")
    for r in e.routes:
        sup = f", supplied {SUPPLIED_LEN_MM[r.supplied]:.0f} mm" if r.supplied else ""
        out(f"  {r.name:<26s} {r.kind:<14s} {r.length:5.0f} mm{sup}")
    c = e.cg
    out(f"  modelled harness about {c['harness_g']:.0f} g (weights.py allows {c['harness_allow_g']:.0f} g for wiring)")
    out("")
    out("-- Checks --")
    for k in e.checks:
        out(f"  [{'OK ' if k.ok else 'BAD'}] {k.name}: {k.value:.1f} {k.unit} (limit {k.sense} {k.limit:g} {k.unit})"
            + (f"  {k.note}" if k.note else ""))
    out("")
    out("-- Bought-part changes --")
    for item, cost in BOM_CHANGES:
        out(f"  {item}: ${cost:.0f}")
    out("")
    out("-- CG --")
    out(f"  electronics at datasheet masses: {c['elec_new_g']:.0f} g (weights.py had {c['elec_old_g']:.0f} g for the same parts)")
    out(f"  aircraft {c['mass_g']:.0f} g, CG x = {c['cg_x']:.1f} mm (target {c['target']:.0f}, band {c['target']:.0f}-{c['target'] + 14:.0f})")
    out(f"  pack centre now {c['battery_x']:.0f} mm; {c['battery_shift']:+.1f} mm puts the CG back on {c['target']:.0f} mm "
        f"(tray travel +-{c['travel']:.0f} mm)")
    out("")
    out("-- Notes --")
    for n in e.notes:
        out("  " + n)
    return "\n".join(L)


def steps_table() -> str:
    L = ["| Part | File name to save as | Where to get it | How | Licence |", "|---|---|---|---|---|"]
    for p in PARTS.values():
        if p.step:
            s = p.step
            L.append(f"| {p.label} | `{s.file}` | [{'download' if s.how == 'direct' else 'search'}]({s.where}) | {s.how} | {s.licence} |")
        else:
            L.append(f"| {p.label} | (none needed) | | | the parametric model is the model |")
    return "\n".join(L)


def main(argv: list[str] | None = None) -> None:  # pragma: no cover - CLI
    from . import cad
    from .structures import load_geometry

    ap = argparse.ArgumentParser(prog="manta_mapper.electronics", description="M2.5 detailed electronics, wiring and fit.")
    ap.add_argument("--report", help="save the text report here")
    ap.add_argument("--steps", action="store_true", help="print the STEP download list (Markdown)")
    ap.add_argument("--render", help="PNG of the electronics, installed and exploded (needs manifold3d)")
    ap.add_argument("--build", choices=cad.BUILDS, default="molded", help="molded (M2.7, default) or printed (test build)")
    a = ap.parse_args(argv)
    lay = cad.closed_layout(load_geometry(), cad.CadSettings(build=a.build))
    rec = cad.build_recipe(lay)
    e = lay.electronics
    if a.render:
        from . import cad_mesh

        render(rec, cad_mesh.build(rec), a.render)
    txt = report(lay, e)
    print(txt)
    if a.report:
        Path(a.report).write_text(txt + "\n")
    if a.steps:
        print()
        print(steps_table())



# --------------------------------------------------------------------------
# Pictures
# --------------------------------------------------------------------------


def render(recipe: Recipe, built: dict, path: str | Path) -> None:  # pragma: no cover - visual
    """Two views: installed in the lower pod (lids and upper skin off), and exploded upwards."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    light = np.array([0.35, -0.45, 0.82])
    light /= np.linalg.norm(light)
    parts = [p for p in recipe.parts if p.get("group") in ("electronics", "wiring")]
    lift = {"elec_gps": 70, "elec_battery": 55, "elec_camera_module_3": 30, "elec_flight_controller": 40,
            "elec_pi_zero_2w": 40, "elec_esc": 40, "elec_remote_id": 40, "elec_bec": 40, "elec_receiver": 40,
            "elec_xt60": 45, "elec_airspeed": 35, "elec_motor": 0, "elec_prop": 0}
    shift = {"elec_motor": (35, 0, 0), "elec_prop": (75, 0, 0)}

    def tris(m, off=(0, 0, 0), zcut=None):
        mesh = m.to_mesh()
        V = np.asarray(mesh.vert_properties)[:, :3] + np.asarray(off, float)
        T = np.asarray(mesh.tri_verts)
        tri = V[T]
        if zcut is not None:
            tri = tri[tri[:, :, 2].mean(1) < zcut]
        return tri

    def draw(ax, tri, colour, alpha=1.0):
        if len(tri) == 0:
            return
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        shade = 0.45 + 0.55 * np.clip(np.abs(n @ light), 0, 1)
        fc = np.clip(np.array(matplotlib.colors.to_rgb(colour))[None, :] * shade[:, None], 0, 1)
        ax.add_collection3d(Poly3DCollection(tri, facecolors=np.column_stack([fc, np.full(len(fc), alpha)]),
                                             edgecolors="none"))

    fig = plt.figure(figsize=(12, 10))
    shell = [p for p in recipe.parts if p["name"].startswith(("pod_", "nacelle", "camera_mount"))]
    for k, (title, exploded) in enumerate((("installed: upper skin and lids removed", False),
                                           ("exploded upwards (motor and prop aft)", True))):
        ax = fig.add_subplot(2, 1, k + 1, projection="3d")
        for p in shell:
            draw(ax, tris(built[p["solid"]], zcut=-2 if p["name"].startswith("pod_") else None),
                 "#9db8d9" if p["name"].startswith("pod_") else "#777777", 0.35 if p["name"].startswith("pod_") else 1.0)
        for p in parts:
            off = np.zeros(3)
            if exploded:
                off[2] = lift.get(p["name"], 0 if p["group"] == "electronics" else 20)
                off[:] += np.asarray(shift.get(p["name"], (0, 0, 0)), float)
            if "servo" in p["name"] or "pushrod" in p["name"] or "elevon_horn" in p["name"] or "servo_lead" in p["name"]:
                continue  # out in the panels
            draw(ax, tris(built[p["solid"]], off), p.get("colour", "#888888"))
        ax.set_xlim(-50, 560)
        ax.set_ylim(-200, 200)
        ax.set_zlim(-60, 120)
        ax.set_box_aspect((610, 400, 180), zoom=1.25)
        ax.view_init(elev=38, azim=-120)
        ax.set_axis_off()
        ax.set_title(title, fontsize=10)
    fig.suptitle("Manta Mapper M2.5: electronics and wiring from datasheet models\n(pack blue, FC black, Pi and camera green, "
                 "ESC indigo, GPS on the front lid, XT60 yellow; power wiring red, signal grey, camera ribbon pale yellow)",
                 fontsize=10)
    fig.subplots_adjust(left=0, right=1, top=0.92, bottom=0, hspace=0.02)
    fig.savefig(path, dpi=150)
    plt.close(fig)


if __name__ == "__main__":  # pragma: no cover
    main()
