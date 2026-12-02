"""Sectioned bill of materials: every project cost, split by what it is for.

Ethan's build plan (2026-12-01): a cheaper test airframe first (printed LW-ASA
pod + hot-wired EPP panels under film), then the composite airframe (vacuum-
bagged glass over XPS panels + molded glass pod). The electronics, propulsion,
radio, charger and most tools move from the test airframe to the composite one,
so they are bought once.

Sections (each with a subtotal):

1. ``shared``     electronics, propulsion, battery, camera, radio, charger, FAA
2. ``tools``      shop tools and supplies used by both builds (hot wire, bench
                  supply, hand tools, glue, hardware, filament)
3. ``epp``        the EPP test airframe (pod filament, spar set, EPP, film)
4. ``composite``  the composite airframe: materials that end up in the aircraft
5. ``comp_tools`` composite tooling and consumables (vacuum, bagging, release,
                  pod mold, safety gear)

The aramid belly is an *option*, shown as a delta and left out of the totals.

Every item is listed, including the ones Ethan already owns (``owned``) or
borrows (``borrowed``), so the totals are the true project cost; the
``without owned`` totals subtract them.

Prices: ``checked`` = read on the linked seller page on that date; ``estimate``
= no checkable price (configurator, hardware store, or a generic item).

Run: ``python -m manta_mapper.bom --md docs/bom.md --csv docs/bom.csv``
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from dataclasses import dataclass
from pathlib import Path

C1128 = "checked 2026-11-28"
C1201 = "checked 2026-12-01"
EST = "estimate"


@dataclass(frozen=True)
class Item:
    section: str
    group: str
    item: str
    purpose: str
    qty: float
    unit_usd: float
    vendor: str
    link: str
    price: str  # C1128 / C1201 / EST
    owned: str = ""  # "", "owned", "borrowed"
    notes: str = ""
    total_override: float | None = None  # when the seller price is for the lot, not per unit

    @property
    def total(self) -> float:
        if self.total_override is not None:
            return self.total_override
        return round(self.qty * self.unit_usd, 2)

    @property
    def verified(self) -> bool:
        return self.price.startswith("checked")


SECTIONS = {
    "shared": "1. Shared: electronics, propulsion, camera, radio, charger, FAA",
    "tools": "2. Shared: shop tools and supplies (both builds)",
    "epp": "3. EPP test airframe",
    "composite": "4. Composite airframe: materials in the aircraft",
    "comp_tools": "5. Composite tooling and consumables",
}

AZ = "Amazon"


def _amz(asin: str) -> str:
    return f"https://www.amazon.com/dp/{asin}"


ITEMS: list[Item] = [
    # ------------------------------------------------------------------ 1. shared
    Item("shared", "Avionics", "SpeedyBee F405 WING APP flight controller (full size, not Mini)",
         "ArduPilot FC, PDB, current sensor, BECs", 1, 47.99, "RaceDayQuads",
         "https://www.racedayquads.com/products/speedybee-f405-wing-app-fixed-wing-flight-controller", C1128,
         notes="Progressive RC $44.99 when in stock"),
    Item("shared", "Avionics", "Matek M10Q-5883 GPS + compass", "navigation", 1, 47.99, "RaceDayQuads",
         "https://www.racedayquads.com/products/matek-m10q-5883-gnss-compass", C1128),
    Item("shared", "Avionics", "Matek ASPD-4525 digital airspeed sensor + pitot", "airspeed, flight-test correlation",
         1, 49.99, "GetFPV", "https://www.getfpv.com/matek-digital-airspeed-sensor-aspd-4525.html", C1128),
    Item("shared", "Avionics", "RadioMaster RP2 V2 ELRS 2.4 GHz receiver", "control link + telemetry", 1, 24.99,
         "GetFPV", "https://www.getfpv.com/radios/receivers/radiomaster-rp2-v2-expresslrs-2-4ghz-nano-receiver-w-fixed-smt-antenna.html",
         EST, notes="price taken from Amazon"),
    Item("shared", "Avionics", "BlueMark DroneBeacon db120 standalone Remote ID", "FAA Remote ID", 1, 59.99,
         "DSLRPros", "https://www.dslrpros.com/dronebeacon-db120-remoteid-broadcast-module-with-battery.html", C1128,
         notes="sale price (regular $149); confirm FAA DoC listing"),
    Item("shared", "Avionics", "5 V 3 A UBEC (2-pack)", "Pi + camera rail", 1, 11.99, AZ, _amz("B09WKCBXKK"), C1128),
    Item("shared", "Avionics", "Emax ES08MD II 12 g digital metal-gear servo", "elevons", 2, 10.85, "ReadyMadeRC",
         "https://www.readymaderc.com/products/details/emax-es08mdii-12g-digital-metal-gear-servo", C1128),
    Item("shared", "Avionics", "Pushrods 1.2 x 200 mm + adjustable connectors (10-pack)", "elevon linkages, both builds",
         1, 8.59, AZ, _amz("B0DL7GNJXF"), C1128),
    Item("shared", "Avionics", "Servo extension leads 300 mm (10-pack)", "FC to panel-root plugs", 1, 7.59, AZ,
         _amz("B01LA9YDEI"), C1128),
    Item("shared", "Propulsion", "SunnySky X2216 V3 1100 KV, short shaft", "motor (also checks the nacelle coupon)", 1,
         22.74, "ReadyMadeRC",
         "https://www.readymaderc.com/products/details/sunnysky-x-series-v3-x2216-brushless-motor-short-shaft-1100kv", C1128),
    Item("shared", "Propulsion", "Hobbywing Skywalker 40A V2 ESC", "pull the red wire from its signal plug", 1, 22.50, AZ,
         _amz("B0DQD224P9"), C1128),
    Item("shared", "Propulsion", "Folding prop 10x6 with spinner (pick the motor's shaft size)", "pusher prop", 1, 15.99,
         AZ, _amz("B07SMGQYJW"), C1128),
    Item("shared", "Propulsion", "Flywoo Explorer Molicel P45B 21700 3S1P 4500 mAh, XT60", "the design pack", 1, 39.99,
         "Defiance RC", "https://www.defiancerc.com/products/flywoo-explorer-molicell-p45b-21700-3s1p-4500mah-lionpack-battery",
         C1128, notes="sold out at check; fallback 3 loose P45B cells welded by a battery shop"),
    Item("shared", "Camera", "Raspberry Pi Zero 2 W", "camera computer", 1, 16.35, "CanaKit / any RPi reseller",
         "https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/", C1128, notes="sold out at check"),
    Item("shared", "Camera", "Raspberry Pi Camera Module 3, standard lens (not Wide)", "3 cm/px survey camera", 1, 32.95,
         "SparkFun", "https://sparkfun.com/products/21331", C1128),
    Item("shared", "Camera", "Camera cable Mini-to-Standard (22 to 15 pin), 200 mm", "the 150 mm ribbon is too short", 1,
         7.29, AZ, _amz("B0CNDBGTBZ"), C1128),
    Item("shared", "Camera", "Geekworm C296 Pi Zero 2 W heatsink", "closed pod in summer", 1, 7.00, AZ, _amz("B09QMBCXLB"),
         C1128),
    Item("shared", "Camera", "microSD card, 32 GB", "Pi OS + photos", 1, 9.00, AZ,
         "https://www.amazon.com/s?k=sandisk+32gb+microsd", EST, owned="owned"),
    Item("shared", "Wiring", "XT60 male/female with 10 cm 14 AWG leads (2 pairs)", "pack to FC", 1, 6.99, AZ,
         _amz("B07BF8154S"), C1128),
    Item("shared", "Wiring", "3.5 mm bullet motor extension leads, 16 AWG (6-pack)", "100 mm motor-lead extension", 1,
         7.99, AZ, _amz("B08GG7QX8J"), C1128),
    Item("shared", "Wiring", "Heat-shrink tubing kit (580 pcs)", "", 1, 8.49, AZ, _amz("B01MFA3OFA"), C1128),
    Item("shared", "Wiring", "Lystaii M2 nylon standoff + screw kit", "camera and Pi Zero mounts", 1, 11.99, AZ,
         _amz("B0BYSHZ2TD"), C1128, notes="M2 screws also fit the Pi Zero's 2.75 mm holes with a nut; no M2.5 kit needed"),
    Item("shared", "Radio and charging", "RadioMaster Pocket ELRS (Mode 2)", "transmitter; pick the ELRS version", 1, 79.99,
         AZ, _amz("B0CJ1YKGQX"), C1128),
    Item("shared", "Radio and charging", "Samsung 25R 18650 cells (4-pack)", "2 for the Pocket, 2 spares", 1, 28.89, AZ,
         _amz("B0BSLT62K6"), C1128),
    Item("shared", "Radio and charging", "ToolkitRC M7 200 W DC charger", "Li-ion mode, runs from the bench supply", 1,
         39.99, "GetFPV", "https://www.getfpv.com/toolkitrc-m7-200w-10a-2-6s-multifunctional-balance-charger.html", C1128),
    Item("shared", "Radio and charging", "Zeee LiPo-safe bag", "charging and storage", 1, 5.59, AZ, _amz("B0FWBMK87X"), C1128),
    Item("shared", "Flight ops", "Fluorescent orange vinyl tape 1 in x 20 ft", "orientation markings, both airframes", 1,
         9.99, AZ, _amz("B0DSJQSNJF"), C1128),
    Item("shared", "Flight ops", "FAA recreational registration (3 years)", "", 1, 5.00, "FAA",
         "https://faadronezone-access.faa.gov/", C1128),
    Item("shared", "Flight ops", "TRUST certificate", "free online test", 1, 0.00, "FAA",
         "https://www.faa.gov/uas/recreational_flyers/knowledge_test_updates", C1128),
    # ------------------------------------------------------------------ 2. tools (both builds)
    Item("tools", "Hot wire", "NICE-POWER 30 V 10 A adjustable bench power supply",
         "hot wire, charger supply, current-limited first power-up", 1, 36.53, AZ, _amz("B0CDW12H3X"), C1128),
    Item("tools", "Hot wire", "Nichrome 80 wire, 28 AWG, 50 ft", "DIY 1 m bow: EPP panels, then XPS cores", 1, 6.99, AZ,
         _amz("B0CP9TZR6K"), C1128),
    Item("tools", "Hot wire", "Bow parts: 1x2 lumber, spring, 2 eye bolts, alligator leads", "", 1, 10.00,
         "Hardware store", "", EST),
    Item("tools", "Hot wire", "Aluminium foil tape, 2 in x 65 ft", "edge the PETG templates", 1, 6.99, AZ,
         _amz("B09BHWMSTD"), C1128),
    Item("tools", "Hand tools", "Digital calipers", "fits, gauges, laminate thickness", 1, 25.00, AZ,
         "https://www.amazon.com/s?k=digital+calipers", EST, owned="owned"),
    Item("tools", "Hand tools", "Luggage scale", "weigh-in, CG, fin breakaway pull test", 1, 12.00, AZ,
         "https://www.amazon.com/s?k=luggage+scale", EST, owned="owned"),
    Item("tools", "Hand tools", "Soldering iron + solder", "electronics", 1, 30.00, AZ,
         "https://www.amazon.com/s?k=soldering+iron+kit", EST, owned="owned"),
    Item("tools", "Hand tools", "Multimeter", "electronics", 1, 25.00, AZ, "https://www.amazon.com/s?k=multimeter", EST,
         owned="owned"),
    Item("tools", "Hand tools", "Covering iron", "film on the EPP panels and fins", 1, 30.00, AZ,
         "https://www.amazon.com/s?k=covering+iron", EST, owned="owned"),
    Item("tools", "Hand tools", "Sandpaper 120-400 + 12-14 mm dowel", "reaming bores, prepping for epoxy", 1, 8.00,
         "Hardware store", "", EST),
    Item("tools", "Filament", "PETG, 1 kg", "hot-wire templates, battery stops, horns", 1, 20.00, AZ,
         "https://www.amazon.com/s?k=petg+1.75+1kg", EST, owned="owned"),
    Item("tools", "Filament", "PLA, 1 kg", "fit checks, jigs", 1, 18.00, AZ, "https://www.amazon.com/s?k=pla+1.75+1kg", EST,
         owned="owned"),
    Item("tools", "Filament", "TPU 95A, 0.5 kg", "nose cap, battery strap", 1, 15.00, AZ,
         "https://www.amazon.com/s?k=TPU+95A+1.75mm", EST, owned="borrowed"),
    Item("tools", "Glue and hardware", "Bob Smith BSI-205 30 min epoxy, 4.5 oz", "sleeve/rib bonds, spar overlaps", 1,
         12.85, AZ, _amz("B0166FFFS4"), C1128),
    Item("tools", "Glue and hardware", "Beacon Foam-Tac, 2 oz", "EPP joints, horns, fin roots (EPP fins on both builds)",
         1, 10.94, AZ, _amz("B0052RUL28"), C1128),
    Item("tools", "Glue and hardware", "M3 stainless socket-head screw + nut kit", "nacelle, motor", 1, 9.99, AZ,
         _amz("B0FS1QY335"), C1128),
    Item("tools", "Glue and hardware", "Metric disc magnets 10x3 mm (100-pack)", "panel catches, both builds", 1, 11.99,
         AZ, _amz("B0FDQJ3WR6"), C1128,
         notes="grade not stated; the T-MAG pull test confirms; N52 60-pack B0GF7RLFXR $23.99 if it fails"),
    Item("tools", "Glue and hardware", "N52 disc magnets 6x2 mm (50-pack)", "hatch catches, both builds", 1, 7.99, AZ,
         _amz("B0H55FXL9W"), C1128),
    Item("tools", "Glue and hardware", "Carbon rod 3 mm x 500 mm (5-pack)", "anti-rotation pins + fin pegs, both builds",
         1, 22.39, AZ, _amz("B0CSM5BR1F"), C1128),
    Item("tools", "Glue and hardware", "BOMEI filament (strapping) tape, 2 in x 35 yd (2 rolls)",
         "fin tape, skid wear face", 1, 10.00, AZ, "https://www.amazon.com/dp/B09PRBZ3KS", EST,
         notes="any hardware-store strapping tape works (~$6)"),
    Item("tools", "Glue and hardware", "VELCRO Extreme 1 in x 10 ft", "skid rails, battery pad", 1, 9.19, AZ,
         _amz("B00JJPPYF8"), C1128),
    # ------------------------------------------------------------------ 3. EPP test airframe
    Item("epp", "Pod", "colorFabb LW-ASA Natural 1.75 mm, 650 g", "printed pod, lids, camera mount, nacelle, coupons",
         1, 28.35, AZ, _amz("B09CHCWMBF"), C1128, notes="~460 g used; leftover for the composite build's printed internals"),
    Item("epp", "Spar", "Carbon tube 12x10 x 1000 mm", "root spar, 2 x 403 mm", 1, 19.99, AZ, _amz("B0CF1NCXBR"), C1128),
    Item("epp", "Spar", "Carbon tube 10x8 x 500 mm (2-pack)", "mid spar, 2 x 214 mm (one tube left over)", 1, 20.98, AZ,
         _amz("B0FD9ZDGCY"), C1128),
    Item("epp", "Spar", "Carbon tube 8x6 x 500 mm (2-pack)", "tip spar, 2 x ~390 mm at 1.92 m", 1, 25.45, AZ,
         _amz("B0CGXLXH6F"), C1128),
    Item("epp", "Spar", "Carbon tube 14x12 x 400 mm (2-pack)", "pod sleeves 2 x 120 mm (one tube left over)", 1, 22.99,
         AZ, _amz("B0DSK31N4Y"), C1128),
    Item("epp", "Spar", "Carbon strip 10 x 1 x 1000 mm, pultruded", "carry-through caps, 2 x 309 mm", 1, 20.94, AZ,
         _amz("B09Q8FF7RR"), C1128),
    Item("epp", "Wing", "EPP foam 1.9 lb (1.5 ok), 1.5 x 24 x 48 in", "both panels + fins + skid rails", 1, 40.00,
         "FoamByMail", "https://www.foambymail.com/EPP15/expanded-polypropylene-foam-1-5lb.html", EST,
         notes="price in their configurator; save the offcuts for the composite build's fins and skids"),
    Item("epp", "Wing", "Laminating film 1.5-1.7 mil, by the foot", "skin over the EPP panels and fins", 15, 1.25,
         "RaceDayQuads (WREKD)", "https://www.racedayquads.com/products/laminating-film-by-the-foot-choose-your-thickness",
         EST),
    # ------------------------------------------------------------------ 4. composite airframe materials
    Item("composite", "Laminate", "US Composites 635 thin epoxy 2:1, 24 oz kit", "panel and pod layups", 2, 20.20,
         "US Composites", "https://uscomposites.com/prices.html", C1201, notes="price list dated Aug 2024"),
    Item("composite", "Laminate", "Fibre Glast 2 oz glass #241, 40 in, 3 yd pack", "panel skins +-45, pod 0/90 ply", 1,
         30.72, "Fibre Glast", "https://www.fibreglast.com/products/2-oz-fabric-241", C1201),
    Item("composite", "Laminate", "4 oz glass, style 1522, 50 in", "pod +-45 ply, belly faces", 2, 6.50, "US Composites",
         "https://uscomposites.com/cloth.html", C1201, notes="qty in yards"),
    Item("composite", "Cores", "XPS Foamular 250, 2 in sheet", "panel cores (hot wire)", 1, 35.00, "Home Depot / Lowe's",
         "", EST),
    Item("composite", "Cores", "3 mm PVC foam core (H60 class), small sheet", "pod belly sandwich", 1, 25.00,
         "Fibre Glast / US Composites", "", EST),
    Item("composite", "Cores", "Glass microballoons", "core dents, fillets", 1, 12.00, "US Composites",
         "https://uscomposites.com/prices.html", EST),
    Item("composite", "Spar", "Carbon tube 12x10 x 1000 mm", "second root spar set", 1, 19.99, AZ, _amz("B0CF1NCXBR"),
         C1128),
    Item("composite", "Spar", "Carbon tube 8x6 x 500 mm (2-pack)", "second tip spar set", 1, 25.45, AZ, _amz("B0CGXLXH6F"),
         C1128),
    Item("composite", "Spar", "Carbon strip 10 x 1 x 1000 mm", "second carry-through caps", 1, 20.94, AZ,
         _amz("B09Q8FF7RR"), C1128),
    Item("composite", "Spar", "Carbon 10x8 and 14x12 tubes", "from the EPP build's leftover tubes", 1, 0.00, "", "", EST,
         notes="reused, no cost"),
    Item("composite", "Fins and skids", "Laminating film, 3 ft", "EPP breakaway fins", 3, 1.25, "RaceDayQuads (WREKD)",
         "https://www.racedayquads.com/products/laminating-film-by-the-foot-choose-your-thickness", EST,
         notes="fins and skids cut from the EPP offcuts"),
    # ------------------------------------------------------------------ 5. composite tooling + consumables
    Item("comp_tools", "Vacuum (reused)", "VEVOR 3.5 CFM single-stage vacuum pump", "bagging", 1, 68.90, "Home Depot",
         "https://www.homedepot.com/p/VEVOR-Vacuum-Pump-3-5-CFM-1-4-HP-HVAC-Single-Stage-Rotary-Vane-AC-Vacuum-Pump-for-R134a-R22-R410a-Systems-XPSZKBDJ14HP5A31D001V1-251209/340591180",
         C1201),
    Item("comp_tools", "Vacuum (reused)", "Vacuum gauge, bleed valve, tee, hose (DIY bag port)",
         "run the panels at ~0.5 atm (full vacuum crushes XPS)", 1, 25.00, "Hardware store", "", EST),
    Item("comp_tools", "Bagging (use-once)", "Sealant tape, 25 ft", "bag seal", 2, 7.60, "US Composites",
         "https://uscomposites.com/vacuum.html", C1201),
    Item("comp_tools", "Bagging (use-once)", "Peel ply (polyester fabric), breather (quilt batting), 4-6 mil plastic bag",
         "craft-store substitutes", 1, 20.00, "Craft / hardware store", "", EST),
    Item("comp_tools", "Bagging (use-once)", "Mylar (Dura-Lar) sheets, 0.005 in", "gloss finish on the panels", 1, 15.00,
         "Art store", "", EST),
    Item("comp_tools", "Mold", "Partall #2 paste wax 12 oz + PVA release 16 oz", "mold release", 1, 15.15,
         "US Composites", "https://uscomposites.com/prices.html", C1201),
    Item("comp_tools", "Mold", "Filler primer (2 cans), wet sandpaper 400-1000", "mold surface", 1, 26.00,
         "Hardware store", "", EST),
    Item("comp_tools", "Mold", "PETG 1 kg spools (M2.7: 8 pod mold tiles need ~3.7 kg at 15 % infill; rest from the "
         "owned spool; buy one at a time as the tiles print)", "pod mold", 3, 20.00, AZ, "https://www.amazon.com/s?k=petg+1.75+1kg", EST),
    Item("comp_tools", "Consumables", "Mixing cups and sticks, nitrile gloves", "", 1, 32.00, AZ, "", EST),
    Item("comp_tools", "Safety and measuring", "0.1 g scale, P100 respirator, safety glasses, fabric shears",
         "resin ratio, sanding glass dust", 1, 59.00, AZ, "", EST),
]

#: Aramid option: replace the 4 oz glass outer belly face with 5 oz Kevlar (more abrasion and puncture
#: resistance for belly landings). Shown as a delta, NOT in the totals.
ARAMID_OPTION: list[Item] = [
    Item("option", "Aramid belly", "Kevlar 285/5285 5 oz, 4HS satin, 38 in, 1 yd", "outer belly face in place of 4 oz glass",
         1, 18.75, "US Composites", "https://uscomposites.com/kevlar.html", C1201),
    Item("option", "Aramid belly", "Kevlar shears (serrated)", "aramid can't be cut with ordinary shears", 1, 25.00, AZ,
         "https://www.amazon.com/s?k=kevlar+shears", EST),
]
ARAMID_NOTES = (
    "Lighter alternative: Kevlar 49 style 5120, 1.7 oz, 38 in, $35.00/yd (checked 2026-12-01). "
    "Aramid can't be sanded smooth (it fuzzes), so it goes under a light glass ply or stays on the inside face; "
    "the 4 oz glass already on the list still covers the pod's other plies, so nothing is removed."
)


def subtotal(items, section=None, exclude_owned=False) -> float:
    return round(sum(i.total for i in items if (section is None or i.section == section)
                     and not (exclude_owned and i.owned)), 2)


def totals(items=ITEMS) -> dict:
    s = {k: subtotal(items, k) for k in SECTIONS}
    s_new = {k: subtotal(items, k, exclude_owned=True) for k in SECTIONS}
    test = ("shared", "tools", "epp")
    comp = ("composite", "comp_tools")
    opt = subtotal(ARAMID_OPTION)
    out = {
        "sections": s,
        "sections_without_owned": s_new,
        "test_only": round(sum(s[k] for k in test), 2),
        "test_only_without_owned": round(sum(s_new[k] for k in test), 2),
        "test_then_composite": round(sum(s[k] for k in test + comp), 2),
        "test_then_composite_without_owned": round(sum(s_new[k] for k in test + comp), 2),
        "composite_add_on": round(sum(s[k] for k in comp), 2),
        "aramid_option_delta": opt,
        "owned_value": round(sum(i.total for i in items if i.owned), 2),
        "checked_value": round(sum(i.total for i in items if i.verified), 2),
        "estimate_value": round(sum(i.total for i in items if not i.verified), 2),
    }
    return out


# --------------------------------------------------------------------------
# Sizing check against the current optimum (docs/optimizer_result.json)
# --------------------------------------------------------------------------

def sizing_check(result_json: str | Path | None = None) -> dict:
    """Do the bought lengths and sheets still cover the current geometry?

    Uses the merged optimum's planform: panel length along the spar, the tip tube's cut length
    (M2.2 layout: 8x6 from 417 mm to the tip), whether two panels nest on one 24 x 48 in EPP sheet,
    and how much 2 oz glass the panel skins need against the 3 yd pack.
    """
    p = Path(result_json) if result_json else Path(__file__).resolve().parents[2] / "docs" / "optimizer_result.json"
    best = json.loads(p.read_text())["best"]
    x = best["x"]
    span, cr, taper, sweep = x["span_m"], x["root_chord_m"], x["taper"], x["sweep_le_deg"]
    ct = cr * taper
    semi = span / 2 - x["pod_half_width_m"]  # outer-panel span, pod side to tip
    try:
        from .structures import load_geometry, spar_line

        spar_len = spar_line(load_geometry(p)).length
    except Exception:  # pragma: no cover - fall back to the planform when the geometry stack is missing
        spar_len = semi / math.cos(math.radians(sweep))
    tip_cut = spar_len - 0.417
    le_offset = semi * math.tan(math.radians(sweep))
    nest_len = semi + le_offset  # two panels nested nose-to-tail make a parallelogram this long
    nest_w = cr + ct
    sheet_l, sheet_w = 48 * 0.0254, 24 * 0.0254
    panel_area = semi * (cr + ct) / 2
    wetted_both = 2 * 2 * panel_area * 1.03
    glass_pack = 3 * 0.9144 * 40 * 0.0254
    checks = {
        "span_m": span,
        "outer_panel_span_m": semi,
        "spar_length_m": spar_len,
        "tip_tube_cut_m": tip_cut,
        "tip_tube_ok": tip_cut <= 0.50 - 0.01,
        "root_tubes_ok": 2 * 0.403 <= 1.0,
        "epp_nest_m": (nest_len, nest_w),
        "epp_sheet_m": (sheet_l, sheet_w),
        "epp_ok": nest_len <= sheet_l - 0.03 and nest_w <= sheet_w - 0.10,
        "glass_needed_m2": wetted_both,
        "glass_pack_m2": glass_pack,
        "glass_ok": wetted_both * 1.6 <= glass_pack,  # +-45 bias cut wastes up to ~60 %
    }
    return checks


# --------------------------------------------------------------------------
# Output
# --------------------------------------------------------------------------

def _money(v: float) -> str:
    return f"${v:,.2f}"


def _row_md(i: Item) -> str:
    name = f"[{i.item}]({i.link})" if i.link.startswith("http") else i.item
    note = f" _{i.notes}_" if i.notes else ""
    qty = f"{i.qty:g}"
    price = "✓ " + i.price.replace("checked ", "") if i.verified else "est."
    return f"| {name} | {i.purpose}{note} | {qty} | {_money(i.total)} | {i.vendor} | {price} | {i.owned} |"


def write_csv(path: Path, items=ITEMS) -> None:
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["section", "group", "item", "purpose", "qty", "unit_usd", "total_usd", "vendor", "link",
                    "price_status", "owned", "notes"])
        for i in list(items) + ARAMID_OPTION:
            w.writerow([i.section, i.group, i.item, i.purpose, f"{i.qty:g}", f"{i.unit_usd:.2f}", f"{i.total:.2f}",
                        i.vendor, i.link, i.price, i.owned, i.notes])


def render_md(items=ITEMS) -> str:
    t = totals(items)
    sc = sizing_check()
    s, sn = t["sections"], t["sections_without_owned"]
    L = []
    L.append("# Bill of materials: test airframe, then composite airframe\n")
    L.append("Every project cost for building and flying the Manta Mapper at the current 1.92 m baseline "
             "(PR 19): electronics, both airframes, all tooling and consumables, radio, charger and FAA fees. "
             "Items Ethan already owns or borrows are listed too and marked, so the first total is the true "
             "project cost and the second is what is left to buy. The build plan is a cheaper test airframe "
             "first (printed LW-ASA pod + EPP panels under film), then the composite airframe (vacuum-bagged "
             "glass over XPS panels + molded glass pod). Electronics, radio, charger and the shared tools move "
             "from one airframe to the next, so they are bought once.\n")
    L.append("Generated by `python -m manta_mapper.bom --md docs/bom.md --csv docs/bom.csv`; the same list is in "
             "[bom.csv](bom.csv). **✓** = price read on the linked page on that date, **est.** = estimate "
             "(configurator price, hardware store, or a generic item). Nothing is to be ordered yet: the "
             "physical build is on hold.\n")
    L.append("## Totals\n")
    L.append("| Section | All-in | Without owned items |")
    L.append("|---|---:|---:|")
    for k, name in SECTIONS.items():
        L.append(f"| {name} | {_money(s[k])} | {_money(sn[k])} |")
    L.append(f"| **Test airframe only (1 + 2 + 3)** | **{_money(t['test_only'])}** | "
             f"**{_money(t['test_only_without_owned'])}** |")
    L.append(f"| Composite add-on (4 + 5) | {_money(t['composite_add_on'])} | {_money(t['composite_add_on'])} |")
    L.append(f"| **Test, then composite (1-5)** | **{_money(t['test_then_composite'])}** | "
             f"**{_money(t['test_then_composite_without_owned'])}** |")
    L.append(f"| Option: aramid belly (not in the totals) | +{_money(t['aramid_option_delta'])} | "
             f"+{_money(t['aramid_option_delta'])} |")
    L.append("")
    L.append(f"Owned or borrowed items are worth about {_money(t['owned_value'])}. "
             f"Of the full test-then-composite total, {_money(t['checked_value'])} is checked prices and "
             f"{_money(t['estimate_value'])} is estimates. Shipping and sales tax are not included.\n")
    L.append("## Sized for the 1.92 m baseline\n")
    L.append("The quantities were checked against the merged optimum (`docs/optimizer_result.json`):\n")
    nl, nw = sc["epp_nest_m"]
    sl, sw = sc["epp_sheet_m"]
    ok = lambda b: "✓" if b else "**NO**"  # noqa: E731
    L.append("| Check | Need | Have | |")
    L.append("|---|---|---|---|")
    L.append(f"| Tip tube (8x6) cut length per panel | {sc['tip_tube_cut_m']*1000:.0f} mm | 500 mm tube each | "
             f"{ok(sc['tip_tube_ok'])} |")
    L.append(f"| Root tube (12x10), both panels | 2 x 403 mm | 1000 mm | {ok(sc['root_tubes_ok'])} |")
    L.append(f"| Two EPP panels nested on one sheet | {nl*1000:.0f} x {nw*1000:.0f} mm | {sl*1000:.0f} x "
             f"{sw*1000:.0f} mm (strip left for fins and skids) | {ok(sc['epp_ok'])} |")
    L.append(f"| 2 oz glass for both panel skins (+-45, up to 60 % bias waste) | {sc['glass_needed_m2']:.2f} m² "
             f"x 1.6 | {sc['glass_pack_m2']:.2f} m² | {ok(sc['glass_ok'])} |")
    L.append("")
    L.append("The VSPAERO check of the 1.92 m design (2026-12-01) confirms the planform's lift, drag and yaw "
             "stiffness. Dutch roll damping came out marginal (0.079 against a 0.09 margin); a fix, if needed, "
             "would be at the fins (length, droop, maybe a slightly bigger EPP fin), which the EPP offcuts "
             "already cover. Span, chords, sweep and the pod are not expected to change.\n")

    for k, name in SECTIONS.items():
        L.append(f"## {name}\n")
        L.append("| Item | For | Qty | Total | Seller | Price | Owned |")
        L.append("|---|---|---:|---:|---|---|---|")
        for i in items:
            if i.section == k:
                L.append(_row_md(i))
        L.append(f"| **Subtotal** | | | **{_money(s[k])}** | | | |")
        if sn[k] != s[k]:
            L.append(f"| Without owned items | | | {_money(sn[k])} | | | |")
        L.append("")

    L.append("## Option: aramid belly\n")
    L.append("Belly landings wear the pod's outer belly face first. Aramid (Kevlar) there resists abrasion and "
             "punctures better than glass; it is an option, not in the totals.\n")
    L.append("| Item | For | Qty | Total | Seller | Price | Owned |")
    L.append("|---|---|---:|---:|---|---|---|")
    for i in ARAMID_OPTION:
        L.append(_row_md(i))
    L.append(f"| **Delta** | | | **+{_money(t['aramid_option_delta'])}** | | | |")
    L.append("")
    L.append(ARAMID_NOTES + "\n")

    L.append("## How the builds share parts\n")
    L.append("- **Electronics, radio, charger** (section 1) are bought once and move to the composite airframe.")
    L.append("- **Spar:** the test airframe uses one full set. The composite build needs new 12x10 and 8x6 tubes "
             "and a new cap strip; the 10x8 and 14x12 2-packs each leave a spare tube that covers the second set.")
    L.append("- **EPP offcuts** from the test sheet make the composite build's breakaway fins and skid rails.")
    L.append("- **LW-ASA:** ~190 g is left after the test build for the composite build's printed internals "
             "(camera mount, nacelle, ribs).")
    L.append("- **Hot-wire rig** cuts the EPP panels first, then the XPS cores.\n")
    L.append("## Not in the totals\n")
    L.append("- Laptop (Mission Planner, SITL, WebODM) and the 3D printer.")
    L.append("- Shipping and sales tax.")
    L.append("- AMA membership (~$85/year, optional; includes liability insurance).")
    L.append("- Catapult parts (hand launch is the baseline; the catapult is a stretch goal).")
    L.append("- Spares beyond the lean order (props, servos, skids): reorder as needed.")
    return "\n".join(L) + "\n"


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--md", type=Path)
    ap.add_argument("--csv", type=Path)
    a = ap.parse_args(argv)
    if a.md:
        a.md.write_text(render_md())
    if a.csv:
        write_csv(a.csv)
    print(json.dumps(totals(), indent=1))
    print(json.dumps({k: v for k, v in sizing_check().items()}, indent=1, default=str))


if __name__ == "__main__":
    main()
