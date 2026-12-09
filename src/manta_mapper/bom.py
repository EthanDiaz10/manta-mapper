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

The aramid (Kevlar) belly ply is in the composite baseline (Ethan, 2026-12-02).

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
from dataclasses import dataclass, replace
from pathlib import Path

C1128 = "checked 2026-11-28"
C1201 = "checked 2026-12-01"
C1202 = "checked 2026-12-02"
C1208 = "checked 2026-12-08"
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
    owned: str = ""  # "", "owned", "borrowed", "bought" (already purchased by the professor, 2026-12-08)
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
    "spares": "6. Flight spares and crash replacements",
}

#: Sections bought for the test build and its flight campaign (spares carry over). The survey section was
#: dropped on 2026-12-08 (Ethan): see OPTIONAL_SURVEY, not in the totals.
TEST_SECTIONS = ("shared", "tools", "epp", "spares")
COMPOSITE_SECTIONS = ("composite", "comp_tools")

#: Las Cruces combined gross receipts (sales) tax, 2026 (Avalara, checked 2026-12-02). Online sellers
#: charge New Mexico GRT at the delivery address.
TAX_RATE = 0.0839
#: Contingency on everything still to buy (parts + shipping + tax). The professor's review (2026-12-02) asked
#: for 15 %; Ethan dropped it on 2026-12-04, added it back as a rule of thumb on 2026-12-07, and removed it again
#: "for now" on 2026-12-08 (rev 6, after the professor's purchases came off the list).
CONTINGENCY = 0.0
#: Shipping per order, by seller (estimates). Amazon assumes free shipping on orders over $35; in-store
#: and fee lines ship nothing. Resin, foam sheet and batteries carry hazmat or oversize charges.
SHIPPING_USD = {
    "Amazon": 0.0, "FAA": 0.0, "Hardware store": 0.0, "Home Depot": 0.0, "Home Depot / Lowe's": 0.0,
    "Craft / hardware store": 0.0, "Art store": 0.0, "Any US hobby or electronics shop": 0.0, "": 0.0,
    "US Composites": 25.0, "Fibre Glast / US Composites": 0.0, "Fibre Glast": 15.0, "FoamByMail": 25.0,
    "Defiance RC": 12.0, "18650BatteryStore": 12.0, "Local battery shop": 0.0,
}
DEFAULT_SHIPPING_USD = 9.0

AZ = "Amazon"


def _amz(asin: str) -> str:
    return f"https://www.amazon.com/dp/{asin}"


ITEMS: list[Item] = [
    # ------------------------------------------------------------------ 1. shared
    Item("shared", "Avionics", "SpeedyBee F405 WING APP flight controller (full size, not Mini)",
         "ArduPilot FC, PDB, current sensor, BECs", 1, 47.99, "RaceDayQuads",
         "https://www.racedayquads.com/products/speedybee-f405-wing-app-fixed-wing-flight-controller", C1202,
         notes="2-6S input, so the v5 4S pack is fine. Set the servo-rail BEC to 5 or 6 V, not 7.2 V: the ES08MD II "
               "is rated 4.8-6 V"),
    Item("shared", "Avionics", "Matek M10Q-5883 GPS + compass", "navigation", 1, 47.99, "RaceDayQuads",
         "https://www.racedayquads.com/products/matek-m10q-5883-gnss-compass", C1202),
    Item("shared", "Avionics", "Matek ASPD-4525 digital airspeed sensor + pitot", "airspeed, flight-test correlation",
         1, 49.99, "GetFPV", "https://www.getfpv.com/matek-digital-airspeed-sensor-aspd-4525.html", C1202,
         notes="in stock; comes with pitot tube, 40 cm silicone tube and JST-GH lead"),
    Item("shared", "Avionics", "RadioMaster RP2 V2 ELRS 2.4 GHz receiver", "control link + telemetry", 1, 24.99,
         "GetFPV", "https://www.getfpv.com/radios/receivers/radiomaster-rp2-v2-expresslrs-2-4ghz-nano-receiver-w-fixed-smt-antenna.html",
         EST, notes="in stock at GetFPV 2026-12-02; their price did not load, $24.99 is the Amazon price"),
    Item("shared", "Avionics", "BlueMark DroneBeacon db120 standalone Remote ID", "FAA Remote ID", 1, 59.99,
         "DSLRPros", "https://www.dslrpros.com/dronebeacon-db120-remoteid-broadcast-module-with-battery.html", C1202,
         notes="sale price (regular $149); FAA approval RID000000058 on the page. 48 x 38 x 28 mm, 25 g with its own "
               "600 mAh battery, standalone (no lead to the FC). Fits beside the battery at x 172, y -66 mm in CAD v2.1 / v3.1 "
               "(PR 26)"),
    Item("shared", "Avionics", "Holybro SiK Telemetry Radio V3, 915 MHz 100 mW (pair: air + ground)",
         "MAVLink telemetry to Mission Planner (professor's review: ELRS telemetry alone is too thin)", 1, 58.99,
         "Holybro", "https://holybro.com/products/sik-telemetry-radio-v3", C1202,
         notes="air module 28 x 53 x 10.7 mm, 23.5 g with antenna; needs a free UART on the F405 WING (it has six). "
               "NOT in the CAD yet: needs a spot in the pod and an antenna exit (pod-volume study). 915 MHz is a US "
               "ISM band and does not clash with the 2.4 GHz ELRS link"),
    Item("shared", "Avionics", "Emax ES08MD II 12 g digital metal-gear servo", "elevons", 2, 10.85, "ReadyMadeRC",
         "https://www.readymaderc.com/products/details/emax-es08mdii-12g-digital-metal-gear-servo", C1202,
         notes="in stock; JR plug, servo arms and screws included"),
    Item("shared", "Avionics", "Pushrods 1.2 x 200 mm + adjustable connectors (10-pack)", "elevon linkages, both builds",
         1, 8.59, AZ, _amz("B0DL7GNJXF"), C1128,
         notes="the run is ~90 mm, so 1.2 mm wire is stiff enough (CAD draws 1.5 mm); Z-bend at the horn"),
    Item("shared", "Avionics", "Du-Bro 1/2A nylon control horns #107 (2-pack, with screws and nut plates)",
         "elevon horns (the CAD's bought nylon horn); one pack per airframe", 2, 1.77, "ReadyMadeRC",
         "https://www.readymaderc.com/products/details/dubro-1-2a-control-horns-number-107-2pcs", C1202,
         notes="was missing from the BOM; low stock (6 left), Motion RC also stocks #107"),
    Item("shared", "Avionics", "3M Blenderm hinge tape, 1 in x 15 ft", "elevon hinges: the CAD hinges each elevon on "
         "the top skin with tape (both builds), one roll per airframe plus a spare", 3, 2.15, "Aloft Hobbies",
         "https://alofthobbies.com/3m-blenderm-1-tape.html", C1202,
         notes="was missing (professor's review): tape top hinge along the hinge line, 45 deg bevel underneath"),
    Item("shared", "Avionics", "Servo extension leads 300 mm (10-pack)", "FC to panel-root plugs", 1, 7.59, AZ,
         _amz("B01LA9YDEI"), C1128),
    Item("shared", "Propulsion", "SunnySky X2814 V3 900 KV", "motor (v5 baseline, PR 35: 1.8 kg design mass, 4S)",
         1, 39.99, "ReadyMadeRC", "https://www.readymaderc.com/products/details/sunny-sky-x-series-v3-x2814-brushless-motor-900kv",
         C1208, notes="in stock; 108 g, 3-4S, 50 A for 30 s, shaft for a collet mount. The older non-V3 X2814 900 KV is "
                      "$29.99 but only 1 was left (4 mm shaft); the V3 is the robust pick. Replaces the X2814 1100 KV "
                      "(3S design). Measure the shaft before buying the collet"),
    Item("shared", "Propulsion", "Hobbywing Skywalker 40A V2 ESC (3-4S)", "ESC: the one the professor already "
         "bought, reused for v5; pull the red wire from its signal plug", 1, 22.50, AZ, "", EST, owned="bought",
         notes="v5 static full-throttle current is ~28 A on a hot day at the field and ~30 A on a cold day (model), "
               "right at the 75 % derating rule for a 40 A ESC (30 A). Log a static full-throttle run with the FC's "
               "current sensor on the bench; if it reads over 30 A, buy the 60 A 2-6S ESC (V-Good RC, $23.99, GetFPV)"),
    Item("shared", "Propulsion", "Aloft 30 mm folding-prop spinner (8 mm yoke, 3 mm pins)", "pusher prop hub (CAD: 30 mm spinner)",
         1, 10.25, "Aloft Hobbies", "https://alofthobbies.com/collections/spinners-for-folding-props", C1202),
    Item("shared", "Propulsion", "Aloft folding-spinner collet, bore = motor shaft (5 mm listed)", "clamps the spinner to the shaft",
         1, 5.25, "Aloft Hobbies", "https://alofthobbies.com/products/folding-prop-spinner-collet-5mm-fits-30mm", C1202,
         notes="order after measuring the X2814 V3 shaft with calipers (Aloft also sells 3 and 4 mm collets for the "
               "30 mm spinner, same price); low stock"),
    Item("shared", "Propulsion", "Aeronaut CAM Carbon Z 10x7 folding blades", "pusher prop (v5: folding 10x7); fit the "
         "blades for pusher rotation", 1, 12.20, "Aloft Hobbies",
         "https://alofthobbies.com/products/aeronaut-cam-10x7-25-5x18-cm", C1208,
         notes="in stock; carbon-reinforced, made for Z spinners. Root not stated on the page: confirm it fits the 8 mm "
               "spinner yoke"),
    Item("shared", "Propulsion", "Flywoo Explorer LR 4S1P Molicel P45B 21700 4500 mAh pack",
         "v5 flight pack (PR 35: 4S1P P45B, ~296 g)", 1, 49.99, "Defiance RC",
         "https://www.defiancerc.com/products/flywoo-explorer-molicell-p45b-21700-4s1p-4500mah-lionpack-battery", C1208,
         notes="294 g, XT60 discharge plug, 5-pin JST-XH balance lead (fits the M7). Stock not shown on the page: "
               "confirm in the cart. Fallback if it is sold out: 4 loose P45B cells (~$8.50 each, Battery Junction; "
               "18650BatteryStore was sold out 2026-12-08) welded into a 4S1P by a battery shop (~$25). Replaces the "
               "welded 3S2P Samsung 50S pack"),
    Item("shared", "Camera", "Raspberry Pi Camera Module 3, standard lens (not Wide)", "3 cm/px survey camera", 1, 32.95,
         "SparkFun", "https://sparkfun.com/products/21331", C1202),
    Item("shared", "Camera", "Camera cable Mini-to-Standard (22 to 15 pin), 200 mm", "Camera Module 3 to the Pi 5 (same 22-pin connector as the Zero)", 1,
         7.29, AZ, _amz("B0CNDBGTBZ"), C1128,
         notes="crossed out on the professor's list: if her CanaKit Pi Zero 2 W kit came with a Zero camera cable, "
               "that one fits the Pi 5 too and this line drops"),
    Item("shared", "Camera", "Raspberry Pi 5, 4 GB", "camera computer (Ethan, 2026-12-02: the only one; replaces the "
         "Pi Zero 2 W). 12 MP full-res stills at ~1 Hz with headroom for a better sensor later", 1,
         110.00, "SparkFun", "https://www.sparkfun.com/raspberry-pi-5-4gb.html", C1202,
         notes="out of stock at SparkFun and Adafruit ($130) 2026-12-02; prices are up after the 2025-26 memory "
               "rises. The AMD camera kit is bench-only (Ethan, 2026-12-07): it is compared "
               "against the Pi 5 on the bench and has no bay in the aircraft. 85 x 56 mm, placed in the v5 nose"),
    Item("shared", "Camera", "Raspberry Pi 5 Active Cooler", "Pi 5 throttles without one in a closed pod", 1, 5.00,
         "SparkFun", "https://www.raspberrypi.com/products/active-cooler/", EST),
    Item("shared", "Camera", "5 V 5 A UBEC", "Pi 5 + camera rail: the Pi 5 wants 5 A to run peripherals at full current "
         "(replaces the 3 A UBEC)", 1, 15.00, AZ, "https://www.amazon.com/s?k=5v+5a+ubec", EST,
         notes="pick one rated for 2-6S (or at least 16.8 V) input: the v5 pack is 4S"),
    Item("shared", "Camera", "microSD card, 32 GB", "Pi OS + photos", 1, 9.00, AZ,
         "https://www.amazon.com/s?k=sandisk+32gb+microsd", EST, owned="owned"),
    Item("shared", "Wiring", "XT60 male/female with 10 cm 14 AWG leads (2 pairs)", "pack to FC", 1, 6.99, AZ,
         _amz("B07BF8154S"), C1128),
    Item("shared", "Wiring", "3.5 mm bullet motor extension leads, 16 AWG (6-pack)", "100 mm motor-lead extension", 1,
         7.99, AZ, _amz("B08GG7QX8J"), C1128),
    Item("shared", "Wiring", "Heat-shrink tubing kit (580 pcs)", "", 1, 8.49, AZ, _amz("B01MFA3OFA"), C1128),
    Item("shared", "Wiring", "Silicone hookup wire, 22 + 26 AWG, a few colours", "BEC in/out, Pi 5 V, Pi-FC UART for "
         "camera trigger and geotags", 1, 10.00, "Any US hobby or electronics shop", "", EST,
         notes="was missing: nothing on the list connected the Pi to the FC"),
    Item("shared", "Wiring", "Lystaii M2 nylon standoff + screw kit", "camera and Pi 5 mounts", 1, 11.99, AZ,
         _amz("B0BYSHZ2TD"), C1128, notes="M2 screws also fit the Pi 5's 2.7 mm holes with a nut; no M2.5 kit needed"),
    Item("shared", "Radio and charging", "RadioMaster Pocket ELRS (Mode 2)", "transmitter; pick the ELRS version", 1, 79.99,
         AZ, _amz("B0CJ1YKGQX"), C1128),
    Item("shared", "Radio and charging", "Samsung 25R 18650 cells (4-pack)", "2 for the Pocket, 2 spares", 1, 28.89, AZ,
         _amz("B0BSLT62K6"), C1128),
    Item("shared", "Radio and charging", "ToolkitRC M7 200 W DC charger", "Li-ion mode, runs from the bench supply", 1,
         39.99, "GetFPV", "https://www.getfpv.com/toolkitrc-m7-200w-10a-2-6s-multifunctional-balance-charger.html", C1202,
         notes="in stock; DC input 7-28 V (set the 30 V supply to 24 V or less); no power cable in the box. Charges "
               "2-6S Li-ion, so the 4S1P packs are fine: Li-ion mode, 4.20 V/cell, 4.5 A (1C) or less"),
    Item("shared", "Radio and charging", "Banana plug to XT60 charger power lead", "bench supply to the M7's input", 1, 5.00,
         "RaceDayQuads", "https://www.racedayquads.com/products/banana-plug-to-xt60-or-xt30-for-lipo-battery-chargers", EST,
         notes="was missing; GetFPV's $4.49 version was out of stock"),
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
    Item("tools", "Glue and hardware", "N52 disc magnets 10x3 mm (60-pack)", "panel catches, both builds (8 used per airframe)",
         1, 23.99, AZ, _amz("B0GF7RLFXR"), C1128,
         notes="the CAD's 19 N catch assumes N52; the cheaper 100-pack didn't state a grade, so it could fail the pull test"),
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
    Item("epp", "Spar", "Carbon tube 8x6 x 500 mm (2-pack)", "tip spar, 2 x ~350 mm at 1.80 m", 1, 25.45, AZ,
         _amz("B0CGXLXH6F"), C1128),
    Item("epp", "Spar", "Carbon tube 14x12 x 400 mm (2-pack)", "pod sleeves 2 x 120 mm (one tube left over)", 1, 22.99,
         AZ, _amz("B0DSK31N4Y"), C1128),
    Item("epp", "Spar", "Carbon strip 10 x 1 x 1000 mm, pultruded", "carry-through caps, 2 x 309 mm", 1, 20.94, AZ,
         _amz("B09Q8FF7RR"), C1128),
    Item("epp", "Wing", "EPP foam 1.5 lb, 1.5 x 14 x 48 in", "one wing panel per sheet (turned along its sweep) + "
         "fins and skid rails from the strips", 2, 24.00, "FoamByMail",
         "https://www.foambymail.com/EPP15/expanded-polypropylene-foam-1-5lb.html", EST,
         notes="14 in wide is the size the site offers (Ethan, 2026-12-09: no 24 in sheet). A v5 panel laid along its "
               "swept spar needs a 263 x 927 mm strip (10.3 x 36.5 in), so one panel fits each 14 x 48 sheet with a "
               "~3.5 in side strip and an ~11 in end piece left for fins and skids. Two panels side by side need "
               "21 in, so it is two sheets. Price is an estimate: read it in their configurator"),
    Item("epp", "Wing", "Laminating film 1.5-1.7 mil, by the foot", "skin over the EPP panels and fins", 15, 1.25,
         "RaceDayQuads", "https://www.racedayquads.com/products/laminating-film-by-the-foot-choose-your-thickness",
         EST, notes="WREKD film"),
    # ------------------------------------------------------------------ 6. flight spares + crash replacements
    Item("spares", "Flight spares", "Emax ES08MD II 12 g servo (spares)", "a stripped or crushed elevon servo", 2, 10.85,
         "ReadyMadeRC", "https://www.readymaderc.com/products/details/emax-es08mdii-12g-digital-metal-gear-servo", C1202),
    Item("spares", "Flight spares", "Aeronaut CAM Carbon Z 10x7 folding blades (spare pairs)", "blades break on belly "
         "landings that catch the prop", 2, 12.20, "Aloft Hobbies",
         "https://alofthobbies.com/products/aeronaut-cam-10x7-25-5x18-cm", C1208),
    Item("spares", "Flight spares", "Second Flywoo Explorer LR 4S1P Molicel P45B pack", "back-to-back flights and a "
         "spare if a pack is damaged", 1, 49.99, "Defiance RC",
         "https://www.defiancerc.com/products/flywoo-explorer-molicell-p45b-21700-4s1p-4500mah-lionpack-battery", C1208,
         notes="same order as the first pack"),
    Item("spares", "Flight spares", "Du-Bro #107 control horns (spare 2-pack)", "", 1, 1.77, "ReadyMadeRC",
         "https://www.readymaderc.com/products/details/dubro-1-2a-control-horns-number-107-2pcs", C1202),
    Item("spares", "Crash spar set", "Carbon tube 12x10 x 1000 mm", "replacement root spar after a crash", 1, 19.99,
         AZ, _amz("B0CF1NCXBR"), C1128),
    Item("spares", "Crash spar set", "Carbon tube 10x8 x 500 mm (2-pack)", "replacement mid spar", 1, 20.98, AZ,
         _amz("B0FD9ZDGCY"), C1128),
    Item("spares", "Crash spar set", "Carbon tube 8x6 x 500 mm (2-pack)", "replacement tip spars (the most likely to "
         "break: they carry the tips into the ground)", 1, 25.45, AZ, _amz("B0CGXLXH6F"), C1128,
         notes="the composite build's second spar set is section 4; this set is only for crashes"),
    # ------------------------------------------------------------------ 4. composite airframe materials
    Item("composite", "Laminate", "US Composites 635 thin epoxy 2:1, 24 oz kit", "panel and pod layups", 2, 20.20,
         "US Composites", "https://uscomposites.com/prices.html", C1202, notes="16 oz resin + 8 oz hardener; list dated 2026-11-12"),
    Item("composite", "Laminate", "Fibre Glast 2 oz glass #241, 40 in, 3 yd pack", "panel skins +-45, pod 0/90 ply", 1,
         30.72, "Fibre Glast", "https://www.fibreglast.com/products/2-oz-fabric-241", C1202),
    Item("composite", "Laminate", "4 oz glass, style 1522, 50 in", "pod +-45 ply, belly faces", 2, 6.70, "US Composites",
         "https://uscomposites.com/cloth.html", C1202, notes="qty in yards; $6.70/yd under 10 yd"),
    Item("composite", "Laminate", "Kevlar 285 (5 oz, 4HS satin), 38 in, 1 yd",
         "aramid belly ply under the outer glass (baseline since 2026-12-02)", 1, 18.75, "US Composites",
         "https://uscomposites.com/kevlar.html", C1202,
         notes="belly zone 147 x 130 mm per side of the mold: 1 yd covers it many times over, spare for repairs"),
    Item("composite", "Cores", "XPS Foamular 250, 2 in sheet", "panel cores (hot wire)", 1, 35.00, "Home Depot / Lowe's",
         "", EST),
    Item("composite", "Cores", "3 mm PVC foam core (H60 class), small sheet", "pod belly sandwich", 1, 25.00,
         "Fibre Glast / US Composites", "", EST),
    Item("composite", "Cores", "3M glass bubbles (microballoons), 1 quart", "core dents, fillets", 1, 5.50, "US Composites",
         "https://uscomposites.com/prices.html", C1202),
    Item("composite", "Cores", "Cotton flock, 1 quart", "flox for bonding the printed internals into the shell", 1, 4.90,
         "US Composites", "https://uscomposites.com/prices.html", C1202, notes="was missing (M2.7 bonds internals with flox)"),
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
         C1202, notes="stock not shown online; check the store"),
    Item("comp_tools", "Vacuum (reused)", "Vacuum gauge, bleed valve, tee, hose (DIY bag port)",
         "run the panels at ~0.5 atm (full vacuum crushes XPS)", 1, 25.00, "Hardware store", "", EST),
    Item("comp_tools", "Bagging (use-once)", "Sealant tape, 25 ft", "bag seal", 2, 7.60, "US Composites",
         "https://uscomposites.com/vacuum.html", C1202),
    Item("comp_tools", "Bagging (use-once)", "Peel ply (polyester fabric), breather (quilt batting), 4-6 mil plastic bag",
         "craft-store substitutes", 1, 20.00, "Craft / hardware store", "", EST),
    Item("comp_tools", "Bagging (use-once)", "Mylar (Dura-Lar) sheets, 0.005 in", "gloss finish on the panels", 1, 15.00,
         "Art store", "", EST),
    Item("comp_tools", "Mold", "Partall #2 paste wax 12 oz + PVA #10 release 16 oz", "mold release", 1, 16.10,
         "US Composites", "https://uscomposites.com/prices.html", C1202, notes="$9.95 + $6.15"),
    Item("comp_tools", "Mold", "Filler primer (2 cans), wet sandpaper 400-1000", "mold surface", 1, 26.00,
         "Hardware store", "", EST),
    Item("comp_tools", "Mold", "PETG 1 kg spools (M2.7: 8 pod mold tiles need ~3.7 kg at 15 % infill; rest from the "
         "owned spool; buy one at a time as the tiles print)", "pod mold", 3, 20.00, AZ, "https://www.amazon.com/s?k=petg+1.75+1kg", EST),
    Item("comp_tools", "Consumables", "Mixing cups and sticks, nitrile gloves", "", 1, 32.00, AZ, "", EST),
    Item("comp_tools", "Consumables", "Kevlar shears (serrated)", "aramid belly ply: ordinary shears can't cut it", 1, 25.00,
         AZ, "https://www.amazon.com/s?k=kevlar+shears", EST),
    Item("comp_tools", "Safety and measuring", "0.1 g scale, P100 respirator, safety glasses, fabric shears",
         "resin ratio, sanding glass dust", 1, 59.00, AZ, "", EST),
]

# --------------------------------------------------------------------------
# Already purchased (professor's marked list, rev 6 update 2026-12-09)
# --------------------------------------------------------------------------
#: Ethan's professor ordered from the PR 25 BOM (audited 2026-12-01) and marked what she bought (Amazon cart,
#: updated 2026-12-08). These lines are marked "bought" and leave the to-buy totals. Key = start of the item name.
PROF_BOUGHT: dict[str, str] = {
    "Emax ES08MD II 12 g digital": "",
    "Pushrods 1.2 x 200 mm": "",
    "Du-Bro 1/2A nylon control horns": "",
    "Servo extension leads": "",
    "Raspberry Pi Camera Module 3": "",
    "XT60 male/female": "",
    "3.5 mm bullet motor extension": "",
    "Heat-shrink tubing kit": "",
    "Lystaii M2 nylon standoff": "",
    "RadioMaster Pocket ELRS": "",
    "Zeee LiPo-safe bag": "",
    "Fluorescent orange vinyl tape": "",
    "Nichrome 80 wire": "",
    "Aluminium foil tape": "",
    "Bob Smith BSI-205": "",
    "Beacon Foam-Tac": "",
    "M3 stainless socket-head": "",
    "N52 disc magnets 10x3": "",
    "N52 disc magnets 6x2": "",
    "Carbon rod 3 mm": "",
    "BOMEI filament": "",
    "VELCRO Extreme": "",
    "colorFabb LW-ASA": "",
    "Carbon tube 12x10 x 1000 mm|epp": "",
    "Carbon tube 10x8 x 500 mm (2-pack)|epp": "",
    "Carbon tube 8x6 x 500 mm (2-pack)|epp": "",
    "Carbon tube 14x12 x 400 mm": "",
    "Carbon strip 10 x 1 x 1000 mm, pultruded": "",
    "Laminating film 1.5-1.7 mil": "bought as a School Smart 1.5 mil laminating roll, 25 in x 200 ft: confirm it is "
                                   "heat-activated film that bonds with the covering iron before cutting panels",
    "VEVOR 3.5 CFM": "bought; its set includes the vacuum gauge and hose",
    "Sealant tape": "bought as Protecto Wrap BT25XL butyl flashing tape: test that it holds a vacuum on a scrap bag first",
    "Mylar (Dura-Lar)": "",
    "Filler primer": "",
    "Kevlar shears": "",
    "Sandpaper 120-400": "crossed out on the purchase list (on hand)",
}

#: Lines the professor bought only part of: (bought part, still to buy). Key = start of the item name.
PROF_SPLITS: dict[str, tuple[tuple[str, float, str], tuple[str, float, str]]] = {
    "Vacuum gauge, bleed valve": (("Vacuum gauge + hose (came with the VEVOR pump set)", 15.00, ""),
                                  ("Bleed valve + tee (DIY bag port)", 10.00, "")),
    "Peel ply (polyester fabric)": (("Peel ply (polyester fabric) + breather (quilt batting)", 12.00, ""),
                                    ("4-6 mil plastic sheeting for the bags", 8.00, "")),
    "Partall #2 paste wax": (("Partall #2 paste wax 12 oz", 9.95, ""),
                             ("PVA #10 release 16 oz", 6.15, "still needed before the molds")),
    "Mixing cups and sticks": (("Mixing cups", 12.00, ""),
                               ("Mixing sticks, nitrile gloves", 20.00, "check the lab first")),
    "0.1 g scale, P100 respirator": (("P100 respirator, fabric shears", 34.00, ""),
                                     ("0.1 g scale, safety glasses", 25.00, "check the lab first")),
}


def _apply_purchases(items: list[Item]) -> list[Item]:
    out = []
    for i in items:
        split = next((v for k, v in PROF_SPLITS.items() if i.item.startswith(k)), None)
        if split:
            (n1, c1, note1), (n2, c2, note2) = split
            out.append(replace(i, item=n1, qty=1, unit_usd=c1, total_override=None, owned="bought",
                               notes=note1 or "bought by the professor (2026-12-08 list)"))
            out.append(replace(i, item=n2, qty=1, unit_usd=c2, total_override=None, notes=note2))
            continue
        hit = None
        for k, note in PROF_BOUGHT.items():
            name, _, sec = k.partition("|")
            if i.item.startswith(name) and (not sec or i.section == sec):
                hit = note
                break
        if hit is not None and not i.owned:
            i = replace(i, owned="bought", notes=(hit or "bought by the professor (2026-12-08 list)")
                        + (f". {i.notes}" if i.notes else ""))
        out.append(i)
    return out


ITEMS = _apply_purchases(ITEMS)

#: Black-crossed on the professor's list = already had (Ethan, 2026-12-09). Marked owned, out of the to-buy totals.
ALREADY_HAD = ("NICE-POWER 30 V", "Camera cable Mini-to-Standard")
ITEMS = [replace(i, owned="owned", notes="already had (crossed out on the professor's list, Ethan 2026-12-09)")
         if i.item.startswith(ALREADY_HAD) and not i.owned else i for i in ITEMS]

#: Bought from the earlier BOM but not used by the v5 design. NOT in the totals; how each can still be used.
BOUGHT_NOT_USED: list[tuple[str, float, str]] = [
    ("SunnySky X2216 V3 1100 KV, long shaft (BuddyRC)", 24.99,
     "Not enough thrust for v5 at 1.8 kg (the reason v4 moved to the 2814 class), and on 4S with a 10x7 it would run "
     "past its current rating. Uses: bench motor for checking the FC, ESC and prop direction before the X2814 arrives; "
     "a spare for a small foamie. If the order has not shipped, cancel it."),
    ("5 V 3 A UBEC (2-pack)", 11.99,
     "The flying Pi 5 gets the 5 V 5 A UBEC. Uses: bench power for the Pi 5 + camera while writing the camera "
     "software (fine at 3 A with no USB devices), and a spare 5 V rail for the SiK radio or Remote ID tests."),
    ("Raspberry Pi Zero 2 W (CanaKit Starter MAX kit, 64 GB card)", 16.35,
     "The Pi 5 replaced it as the flight computer. Uses: the kit's 64 GB card goes in the Pi 5; the Zero itself can "
     "run early camera and trigger tests on the bench, or log on the ground. If the kit includes a Zero camera "
     "cable, it fits the Pi 5 too (same 22-pin connector), so the camera cable line can be dropped."),
]


#: Map-accuracy survey gear, dropped from the BOM on 2026-12-08 (Ethan). Ground resolution (VAL-9) is shown
#: without markers by measuring objects of known size in the map; the absolute-accuracy claim is dropped. The
#: marker test (VAL-10 map accuracy) is an optional later test, and this is what it would need. NOT in the totals.
OPTIONAL_SURVEY: list[Item] = [
    Item("survey", "Ground markers", "Ground control targets, 24 x 24 in, black and white checkerboard (10)",
         "markers the map is checked against", 10, 4.00, "Hardware store", "", EST,
         notes="DIY: 2 ft squares of corrugated plastic sign board, flat black and white spray paint, numbered 0-9. "
               "Commercial 10-packs cost ~$100 (ArduSimple, ships from Spain) to ~$950 (Hoodman); DIY keeps US "
               "sellers and is as good for 3 cm/px"),
    Item("survey", "Ground markers", "Landscape staples / survey stakes and marking flags", "pin the targets down "
         "in wind", 1, 12.00, "Hardware store", "", EST),
    Item("survey", "Measuring", "Open-reel fibreglass tape measure, 100 m / 330 ft", "tape-measured distances "
         "between markers vs the same distances on the map (relative accuracy)", 1, 35.00, AZ,
         "https://www.amazon.com/s?k=100m+open+reel+fiberglass+tape+measure", EST),
    Item("survey", "Measuring", "Phone GNSS + free logging app", "rough absolute marker positions (~2-5 m)", 1, 0.00,
         "", "", EST, owned="owned",
         notes="for absolute accuracy at the cm level, borrow an RTK GNSS rover from NMSU (Surveying Engineering) or "
               "see the RTK option below the totals"),
]

#: Aramid option: replace the 4 oz glass outer belly face with 5 oz Kevlar (more abrasion and puncture
#: resistance for belly landings). Shown as a delta, NOT in the totals.
#: Audit of 2026-12-02 (Ethan: "ensure the items on our BOM will actually be used and fit the design").
#: Each line: what was wrong or unverified, and what changed. Rendered into docs/bom.md.
AUDIT_FINDINGS: list[tuple[str, str]] = [
    ("Motor could not take the folding prop",
     "The short-shaft X2216 V3 listing says its shaft is not for a collet mount, and a folding-prop spinner clamps "
     "with a collet. Now the long-shaft X2216 V3 1100 KV (same 34 A / 480 W motor) with an Aloft 30 mm folding spinner "
     "(the CAD's 30 mm spinner), a collet and Aeronaut CAM 10x6 blades, all from US hobby shops. +$22."),
    ("Remote ID module is bigger than the CAD placeholder",
     "The BlueMark db120 is 48 x 38 x 28 mm and 25 g; the CAD reserves 35 x 25 x 12 mm and 12 g. Dropped into the CAD "
     "at its real size, the right servo extension runs through it in both pods (-14 mm printed, -12 mm molded). "
     "Even the smaller Dronetag Beacon (37 x 26 x 16 mm, ~$190-220) misses by a few mm. It has its own battery, "
     "so CAD v2.1 / v3.1 (PR 26) pins it beside the battery at x 172, y -66 mm in both pods, with no printed-part or "
     "mold changes. Kept: the $60 db120 (Ethan, 2026-12-02)."),
    ("Elevon control horns were missing",
     "The CAD glues a bought nylon horn into each elevon, but nothing on the BOM supplied one. Added Du-Bro #107 "
     "horns, one 2-pack per airframe."),
    ("Nothing connected the Pi to the flight controller",
     "Camera triggering and geotags need a UART (or trigger) link, and the Pi Zero 2 W ships with no GPIO header. "
     "Added silicone hookup wire; solder straight to the Pi's pads."),
    ("Charger had no power lead",
     "The ToolkitRC M7 ships with no DC input cable. Added a banana-to-XT60 lead for the bench supply, which must be "
     "set to 24 V or less (M7 input is 7-28 V)."),
    ("Panel-catch magnets had no stated grade",
     "The CAD's 19 N panel catch assumes N52. Switched to the N52-labelled 10x3 mm 60-pack. +$12."),
    ("Flox was missing from the composite build",
     "M2.7 bonds the printed internals into the glass shell with flox. Added cotton flock; microballoons now at the "
     "real $5.50/quart instead of a $12 guess."),
    ("Aramid belly ply moved into the baseline",
     "One 5 oz Kevlar 285 ply under the outer glass ply on the belly zone (x 59-206 mm, +-65 mm), plus serrated "
     "shears. About +6 g (cloth ~3 g + resin)."),
    ("Servo voltage",
     "ES08MD II servos are rated 4.8-6 V. Set the F405 WING's servo-rail BEC to 5 or 6 V, never 7.2 V."),
    ("Prices re-read today",
     "FC, GPS, airspeed, servos, Remote ID, camera, charger and all US Composites / Fibre Glast lines match their "
     "pages (4 oz glass is $6.70/yd under 10 yd, release agents $16.10). The Flywoo P45B pack is still sold out "
     "and so are the other ready-made 3S 21700 packs at GetFPV; loose P45B cells are in stock as the fallback."),
    ("Amazon lines not re-read",
     "Amazon refuses automated page reads, so the Amazon lines keep their 2026-11-28 in-browser check. Re-check "
     "price and stock in the cart when ordering."),
]


#: The professor's review of the BOM and one-pager (2026-12-02), and what each comment changed here.
REVIEW_CHANGES: list[tuple[str, str]] = [
    ("Weight: state the margin, analyse at ~1.5 kg+", "The v5 baseline (PR 35) is sized at 1.8 kg, built 1.44 kg (glass) / "
     "1.48 kg (printed), 82 % of design. Propulsion: X2814 V3 900 KV, folding 10x7, 60 A ESC and a 4S1P Molicel "
     "P45B pack; the spare pack is 4S1P too. Hand launch stays; a bungee hi-start is an optional backup (below the "
     "totals)."),
    ("Shipping and tax are real", "Added per-seller shipping estimates and Las Cruces GRT (8.39 %) on everything "
     "still to buy, per phase."),
    ("Contingency at 15 %", "Added on 2026-12-02, dropped by Ethan on 2026-12-04, added back on 2026-12-07 and "
     "removed for now on 2026-12-08 (rev 6): the budget is parts + shipping + tax. The spares and crash spar set (section 6) "
     "cover the likely failures on top of that."),
    ("Flight spares: servos, blades, a spare battery", "Section 6: two servos, two pairs of folding blades, a second "
     "4S1P pack and spare horns."),
    ("Reused test-airframe tubes: what if we crash?", "Section 6: a full crash spar set (12x10, 10x8, 8x6), separate "
     "from the composite build's second set."),
    ("Hinges for the elevons", "The CAD hinges each elevon on the top skin with tape; added 3M Blenderm hinge tape."),
    ("Ground markers and GPS for map accuracy", "Rev 6: dropped by Ethan (2026-12-08); resolution is shown by measuring "
     "known objects in the map, and the marker test is optional later. Was section 7: ten DIY 24 in checkerboard "
     "targets, stakes, a 100 m tape "
     "and phone GNSS; RTK noted as an option (borrow from NMSU first)."),
    ("I want telemetry", "Added a Holybro SiK V3 915 MHz pair for full MAVLink telemetry. Not yet placed in the pod."),
    ("Pi Zero is uneasy at full res and 1 Hz: buy a Pi 4 and a Pi 5 and test", "Ethan settled on the Pi 5 (4 GB) "
     "as the only camera computer, since the AMD kit arrives for the comparison anyway. Why: the Zero 2 W has 512 MB "
     "of RAM and a slow CPU, so capturing, encoding and saving 12 MP (4608 x 2592) frames at ~1 Hz while logging "
     "geotags leaves it no margin, and none for a better sensor later. The Pi 5 is several times faster with 4 GB. "
     "The Pi 4 costs about the same ($120 vs $110) and is slower, so there is no reason to buy both. The price: "
     "~45 g and ~5 W more than the Zero, and an 85 x 56 mm board, so the pod is being resized and the pack sized "
     "for it (v5 places it in the nose; the AMD kit stays on the bench). The Pi Zero 2 W, its heatsink and the 3 A UBEC are out; the Pi 5, its Active Cooler and a 5 A UBEC "
     "are in."),
    ("Expensive tools only on the final design", "Software is not a cost item (university partnership); only "
     "physical tools are counted."),
]


#: Rev 6 (2026-12-08): what changed for the v5 baseline (PR 35) and Ethan's 2026-12-07 budget decision.
REV6_CHANGES: list[tuple[str, str]] = [
    ("15 % contingency: back, then out again", "Ethan added it back as a rule of thumb (2026-12-07), then removed it "
     "for now (2026-12-08) once the professor's purchases came off the list. Budget = parts + shipping + tax."),
    ("Motor: X2814 1100 KV -> X2814 V3 900 KV ($39.99)", "v5 runs on 4S. The non-V3 900 KV is $10 cheaper but only one "
     "was left, so the in-stock V3 is listed."),
    ("Prop: 11x6 -> Aeronaut CAM 10x7 folding blades ($12.20)", "v5 pick; the spare pairs change with it. Same 30 mm "
     "spinner and collet."),
    ("Pack: welded 3S2P Samsung 50S -> ready-made Flywoo 4S1P Molicel P45B ($49.99)", "About 160 g lighter, the v5 "
     "energy check passes with the 20 % landing reserve, and no battery-shop build. The spare is a second 4S1P "
     "instead of a second 3S2P. Fallback: loose P45B cells and a shop build."),
    ("ESC, FC, UBEC, charger checked for 4S", "60 A ESC and F405 WING are 2-6S; the M7 charges 2-6S Li-ion and takes "
     "the 5-pin balance lead; the 5 V UBEC must be rated for 4S input (noted on its line). Nothing else changes."),
    ("No AMD bay", "The AMD kit is bench-only (Ethan, 2026-12-07). The BOM never bought a bay, so no line changes; "
     "the Pi 5 notes now say so."),
    ("Survey gear dropped (-$87 parts)", "Ethan, 2026-12-08: ground markers, stakes and the 100 m tape are out of "
     "the totals. Resolution is shown by measuring known objects in the map; the marker test is optional later "
     "(listed under Not in the totals)."),
    ("Professor's purchases taken out of the to-buy totals (2026-12-09)", "She ordered from the PR 25 list. Lines "
     "she bought are marked bought, part-bought lines are split, and the three bought parts v5 doesn't use (X2216 "
     "motor, 3 A UBECs, Pi Zero 2 W kit) are listed with reuse ideas. Her Skywalker 40A ESC is reused instead of "
     "buying the 60 A one."),
    ("EPP: two 14 x 48 in sheets", "FoamByMail only offers 14 in wide EPP (Ethan, 2026-12-09). A v5 panel turned "
     "along its sweep fits a 10.3 x 36.5 in strip, so one panel per sheet, two sheets (~$48 est.). Spar tubes, glass and film already covered 1.87 m, so they cover 1.80 m "
     "(sizing table below)."),
]


def subtotal(items, section=None, exclude_owned=False) -> float:
    return round(sum(i.total for i in items if (section is None or i.section == section)
                     and not (exclude_owned and i.owned)), 2)


def shipping(items, sections) -> float:
    """Shipping estimate: one order per seller per phase, for the lines still to buy."""
    vendors = {i.vendor for i in items if i.section in sections and not i.owned and i.total > 0}
    return round(sum(SHIPPING_USD.get(v, DEFAULT_SHIPPING_USD) for v in vendors), 2)


def tax(items, sections) -> float:
    """New Mexico GRT on the goods still to buy (FAA fees are not taxed)."""
    base = sum(i.total for i in items if i.section in sections and not i.owned and i.vendor != "FAA")
    return round(base * TAX_RATE, 2)


def phase_budget(items, sections) -> dict:
    """Parts to buy, shipping, tax, 15 % contingency and the budget to plan on for one phase."""
    parts = round(sum(subtotal(items, k, exclude_owned=True) for k in sections), 2)
    ship = shipping(items, sections)
    tx = tax(items, sections)
    cont = round((parts + ship + tx) * CONTINGENCY, 2)
    return {"parts_to_buy": parts, "shipping": ship, "tax": tx, "contingency": cont,
            "budget": round(parts + ship + tx + cont, 2)}


def totals(items=ITEMS) -> dict:
    s = {k: subtotal(items, k) for k in SECTIONS}
    s_new = {k: subtotal(items, k, exclude_owned=True) for k in SECTIONS}
    test = TEST_SECTIONS
    comp = COMPOSITE_SECTIONS
    bt, bc = phase_budget(items, test), phase_budget(items, comp)
    out = {
        "budget_test": bt,
        "budget_composite": bc,
        "budget_whole_project": round(bt["budget"] + bc["budget"], 2),
        "sections": s,
        "sections_without_owned": s_new,
        "test_only": round(sum(s[k] for k in test), 2),
        "test_only_without_owned": round(sum(s_new[k] for k in test), 2),
        "test_then_composite": round(sum(s[k] for k in test + comp), 2),
        "test_then_composite_without_owned": round(sum(s_new[k] for k in test + comp), 2),
        "composite_add_on": round(sum(s[k] for k in comp), 2),
        "owned_value": round(sum(i.total for i in items if i.owned), 2),
        "bought_value": round(sum(i.total for i in items if i.owned == "bought"), 2),
        "checked_value": round(sum(i.total for i in items if i.verified), 2),
        "estimate_value": round(sum(i.total for i in items if not i.verified), 2),
    }
    return out


# --------------------------------------------------------------------------
# Sizing check against the current optimum (docs/optimizer_result.json)
# --------------------------------------------------------------------------

#: The v5 baseline planform (PR 35, config/layout_v5.toml [design]): the design the BOM is sized for since rev 6.
#: v5 comes from the layout-first process, so there is no optimizer result file for it.
V5_X = {
    "span_m": 1.80, "root_chord_m": 0.28978, "taper": 0.46, "sweep_le_deg": 25.0, "washout_deg": 6.0,
    "dihedral_deg": 0.8, "fin_length_m": 0.115, "fin_droop_deg": 16.0, "pod_chord_m": 0.387,
    "pod_half_width_m": 0.111, "pod_thickness_scale": 1.6,
}
CURRENT_DESIGN = "v5 baseline (PR 35, docs/design_v5_baseline.md, config/layout_v5.toml)"


def current_design_json() -> Path:
    """The v4 optimizer result (PR 30), kept for comparison runs: ``sizing_check(current_design_json())``."""
    docs = Path(__file__).resolve().parents[2] / "docs"
    v4 = docs / "optimizer_v4_result.json"
    return v4 if v4.exists() else docs / "optimizer_result.json"


#: EPP sheet bought (length x width, inches): FoamByMail offers 1.5 x 14 x 48 (Ethan, 2026-12-09).
EPP_SHEET_IN = (48, 14)


def epp_sheets(items=ITEMS) -> int:
    return int(sum(i.qty for i in items if i.section == "epp" and i.item.startswith("EPP foam")))


def sizing_check(result_json: str | Path | None = None, x: dict | None = None) -> dict:
    """Do the bought lengths and sheets still cover the current geometry?

    Uses the v5 baseline planform (``V5_X``) unless an optimizer result file or a planform dict is given: panel length along the spar, the tip tube's cut length
    (M2.2 layout: 8x6 from 417 mm to the tip), whether two panels nest on one EPP sheet (else one panel per sheet, turned along its sweep),
    and how much 2 oz glass the panel skins need against the 3 yd pack.
    """
    if x is None:
        x = json.loads(Path(result_json).read_text())["best"]["x"] if result_json else V5_X
    span, cr, taper, sweep = x["span_m"], x["root_chord_m"], x["taper"], x["sweep_le_deg"]
    ct = cr * taper
    semi = span / 2 - x["pod_half_width_m"]  # outer-panel span, pod side to tip
    try:
        from .optimize import make_geometry
        from .structures import spar_line

        spar_len = spar_line(make_geometry(x)).length
    except Exception:  # pragma: no cover - fall back to the planform when the geometry stack is missing
        spar_len = semi / math.cos(math.radians(sweep))
    tip_cut = spar_len - 0.417
    le_offset = semi * math.tan(math.radians(sweep))
    nest_len = semi + le_offset  # two panels nested nose-to-tail make a parallelogram this long
    nest_w = cr + ct
    sheet_l, sheet_w = EPP_SHEET_IN[0] * 0.0254, EPP_SHEET_IN[1] * 0.0254
    # a single panel, turned on the sheet to its narrowest strip (along the sweep): min-width bounding box
    pts = [(0.0, 0.0), (cr, 0.0), (le_offset + ct, semi), (le_offset, semi)]
    one_w, one_len = min(
        ((max(w) - min(w)), (max(ln) - min(ln)))
        for a in (math.radians(d / 4) for d in range(720))
        for w, ln in [([px * math.cos(a) + py * math.sin(a) for px, py in pts],
                       [-px * math.sin(a) + py * math.cos(a) for px, py in pts])]
    )
    sheets = epp_sheets()
    nest_fits = nest_len <= sheet_l - 0.03 and nest_w <= sheet_w - 0.10
    one_fits = one_len <= sheet_l - 0.03 and one_w <= sheet_w - 0.03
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
        "epp_one_panel_m": (one_len, one_w),
        "epp_sheets": sheets,
        "epp_nest_fits": nest_fits,
        "epp_ok": nest_fits or (sheets >= 2 and one_fits),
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
        for i in items:
            w.writerow([i.section, i.group, i.item, i.purpose, f"{i.qty:g}", f"{i.unit_usd:.2f}", f"{i.total:.2f}",
                        i.vendor, i.link, i.price, i.owned, i.notes])


def render_md(items=ITEMS) -> str:
    t = totals(items)
    sc = sizing_check()
    s, sn = t["sections"], t["sections_without_owned"]
    L = []
    L.append("# Bill of materials: test airframe, then composite airframe\n")
    L.append("Every project cost for building and flying the Manta Mapper at the current 1.80 m v5 baseline "
             "(PR 35; rev 6, 2026-12-08): electronics, both airframes, all tooling and consumables, radio, charger and FAA fees. "
             "Items Ethan already owns or borrows, and the parts the professor already bought (her marked "
             "purchase list, 2026-12-08), are listed too and marked, so the first total is the true project cost "
             "and the second is what is left to buy. The build plan is a cheaper test airframe "
             "first (printed LW-ASA pod + EPP panels under film), then the composite airframe (vacuum-bagged "
             "glass over XPS panels + molded glass pod). Electronics, radio, charger and the shared tools move "
             "from one airframe to the next, so they are bought once.\n")
    L.append("Generated by `python -m manta_mapper.bom --md docs/bom.md --csv docs/bom.csv`; the same list is in "
             "[bom.csv](bom.csv). **✓** = price read on the linked page on that date, **est.** = estimate "
             "(configurator price, hardware store, or a generic item). Owned column: **bought** = already "
             "purchased by the professor, **owned** / **borrowed** = Ethan has it.\n")
    L.append("## Totals\n")
    L.append("| Section | All-in | Left to buy (without owned or bought) |")
    L.append("|---|---:|---:|")
    for k, name in SECTIONS.items():
        L.append(f"| {name} | {_money(s[k])} | {_money(sn[k])} |")
    L.append(f"| **Test airframe and flight tests (1 + 2 + 3 + 6)** | **{_money(t['test_only'])}** | "
             f"**{_money(t['test_only_without_owned'])}** |")
    L.append(f"| Composite add-on (4 + 5) | {_money(t['composite_add_on'])} | "
             f"{_money(t['sections_without_owned']['composite'] + t['sections_without_owned']['comp_tools'])} |")
    L.append(f"| **Test, then composite (1-6)** | **{_money(t['test_then_composite'])}** | "
             f"**{_money(t['test_then_composite_without_owned'])}** |")
    L.append("")
    L.append(f"Already bought by the professor: {_money(t['bought_value'])}; owned or borrowed by Ethan: "
             f"{_money(t['owned_value'] - t['bought_value'])}. "
             f"Of the full test-then-composite total, {_money(t['checked_value'])} is checked prices and "
             f"{_money(t['estimate_value'])} is estimates.\n")
    L.append("## Budget to plan on: parts, shipping and tax\n")
    L.append("Parts still to buy, plus shipping (one order per seller per phase: Amazon free over $35, hobby "
             "and electronics shops ~$9, hazmat resin and oversize foam more), New Mexico gross receipts tax at "
             f"the Las Cruces rate ({TAX_RATE*100:.2f} %)"
             + (f", and a {CONTINGENCY*100:.0f} % contingency on all of it as a rule of thumb (Ethan, 2026-12-07)"
                if CONTINGENCY else ". No contingency for now (Ethan, 2026-12-08)") + ".\n")
    bt, bc = t["budget_test"], t["budget_composite"]
    L.append("| | Test build + flight tests | Composite add-on | Whole project |")
    L.append("|---|---:|---:|---:|")
    for key, name in (("parts_to_buy", "Parts to buy"), ("shipping", "Shipping (estimate)"),
                      ("tax", f"Tax ({TAX_RATE*100:.2f} %)"),
                      *((("contingency", f"Contingency ({CONTINGENCY*100:.0f} %)"),) if CONTINGENCY else ())):
        L.append(f"| {name} | {_money(bt[key])} | {_money(bc[key])} | {_money(bt[key] + bc[key])} |")
    L.append(f"| **Budget** | **{_money(bt['budget'])}** | **{_money(bc['budget'])}** | "
             f"**{_money(t['budget_whole_project'])}** |")
    L.append("")
    L.append("**RTK option (not in the totals).** Only for the optional marker test (see below the section "
             "lists): tape-measured distances check the map's relative accuracy. Absolute (georeferenced) accuracy at the centimetre level "
             "needs the markers surveyed with RTK GNSS: first ask NMSU's surveying engineering program to lend a "
             "rover for an afternoon (free). Buying a hobby base + rover pair (two RTK boards, antennas and a "
             "radio link) runs roughly $500-700, and a survey-grade rover $2,000 or more.\n")
    L.append("## Changes in rev 6, 2026-12-08 (v5 baseline)\n")
    L.append("| Change | Why |")
    L.append("|---|---|")
    for f, c in REV6_CHANGES:
        L.append(f"| {f} | {c} |")
    L.append("")
    L.append("## Changes from the professor's review, 2026-12-02\n")
    L.append("| Comment | What changed |")
    L.append("|---|---|")
    for f, c in REVIEW_CHANGES:
        L.append(f"| {f} | {c} |")
    L.append("")
    L.append(f"## Sized for the current design ({sc['span_m']:.2f} m span)\n")
    L.append(f"The quantities were checked against the {CURRENT_DESIGN}:\n")
    nl, nw = sc["epp_nest_m"]
    sl, sw = sc["epp_sheet_m"]
    ok = lambda b: "✓" if b else "**NO**"  # noqa: E731
    L.append("| Check | Need | Have | |")
    L.append("|---|---|---|---|")
    L.append(f"| Tip tube (8x6) cut length per panel | {sc['tip_tube_cut_m']*1000:.0f} mm | 500 mm tube each | "
             f"{ok(sc['tip_tube_ok'])} |")
    L.append(f"| Root tube (12x10), both panels | 2 x 403 mm | 1000 mm | {ok(sc['root_tubes_ok'])} |")
    ol, ow = sc["epp_one_panel_m"]
    if sc["epp_nest_fits"]:
        L.append(f"| Two EPP panels nested on one sheet | {nl*1000:.0f} x {nw*1000:.0f} mm | {sl*1000:.0f} x "
                 f"{sw*1000:.0f} mm (strip left for fins and skids) | {ok(sc['epp_ok'])} |")
    else:
        L.append(f"| EPP: two panels nested ({nl*1000:.0f} x {nw*1000:.0f} mm) overrun one sheet, so one panel per "
                 f"sheet | {ol*1000:.0f} x {ow*1000:.0f} mm each | {sc['epp_sheets']} sheets of {sl*1000:.0f} x "
                 f"{sw*1000:.0f} mm (offcuts for fins and skids) | {ok(sc['epp_ok'])} |")
    L.append(f"| 2 oz glass for both panel skins (+-45, up to 60 % bias waste) | {sc['glass_needed_m2']:.2f} m² "
             f"x 1.6 | {sc['glass_pack_m2']:.2f} m² | {ok(sc['glass_ok'])} |")
    L.append("")
    L.append("The planform is the v5 baseline (PR 35, `docs/design_v5_baseline.md`): 1.80 m tip to tip, 1.8 kg "
             "design mass, root chord 290 mm, taper 0.46, 25 deg sweep, 115 mm drooped fins. Its open items are "
             "Dutch roll damping (0.087 against a 0.09 robust target) and spiral (right at 12 s), to be checked in "
             "VSPAERO. A fix, if needed, would most likely be at the fins (length, droop, a slightly bigger EPP fin), "
             "which the EPP strips cover. The EPP is two 14 x 48 in sheets, one panel each, turned along the sweep.\n")

    for k, name in SECTIONS.items():
        L.append(f"## {name}\n")
        L.append("| Item | For | Qty | Total | Seller | Price | Owned |")
        L.append("|---|---|---:|---:|---|---|---|")
        for i in items:
            if i.section == k:
                L.append(_row_md(i))
        L.append(f"| **Subtotal** | | | **{_money(s[k])}** | | | |")
        if sn[k] != s[k]:
            L.append(f"| Left to buy | | | {_money(sn[k])} | | | |")
        L.append("")

    L.append("## Audit, 2026-12-02: is every line used, and does it fit?\n")
    L.append("Every line was checked against the design it serves (1.92 m baseline, printed and molded pods, M2.2 "
             "spar, M2.5 electronics) for use, fit, connectors, voltages and quantity, and its seller page re-read "
             "where the site allows it. What changed:\n")
    L.append("| Finding | What changed |")
    L.append("|---|---|")
    for f, c in AUDIT_FINDINGS:
        L.append(f"| **{f}** | {c} |")
    L.append("")
    L.append("Checked and fine as listed: spar tube lengths and pack counts (table above), 2 servos with 300 mm "
             "extensions, 200 mm camera cable and 100 mm motor-lead extension (M2.5 route lengths), XT60 pack-to-FC "
             "pigtail, 5 V 5 A UBEC for the Pi (the FC's 5 V rail is left for the FC), ELRS receiver matching the "
             "ELRS Pocket radio, airspeed sensor kit includes its pitot and tubing, 8 + 8 magnets per airframe, 3 mm "
             "carbon rod for the pins and fin pegs, EPP sheets (see the sizing table), glass and "
             "Kevlar yardage. Spar tubes telescope on nominal sizes (12 OD into 12 ID etc.): dry-fit them on "
             "arrival; sand the inner tube for the bonded overlaps, and keep the 12x10 spar to 14x12 sleeve a "
             "sliding fit.\n")

    L.append("## How the builds share parts\n")
    L.append("- **Electronics, radio, charger** (section 1) are bought once and move to the composite airframe.")
    L.append("- **Spar:** the test airframe uses one full set. The composite build needs new 12x10 and 8x6 tubes "
             "and a new cap strip; the 10x8 and 14x12 2-packs each leave a spare tube that covers the second set.")
    L.append("- **EPP offcuts** from the test sheets make the composite build's breakaway fins and skid rails.")
    L.append("- **LW-ASA:** ~190 g is left after the test build for the composite build's printed internals "
             "(camera mount, nacelle, ribs).")
    L.append("- **Hot-wire rig** cuts the EPP panels first, then the XPS cores.\n")
    L.append("## Bought by the professor but not used by v5 (not in the totals)\n")
    L.append("| Item | Paid | How it can still be used |")
    L.append("|---|---:|---|")
    for n, c, use in BOUGHT_NOT_USED:
        L.append(f"| {n} | {_money(c)} | {use} |")
    L.append("")
    L.append("## Not in the totals\n")
    L.append("- Laptop (Mission Planner, SITL, WebODM) and the 3D printer.")
    L.append("- AMA membership (~$85/year, optional; includes liability insurance).")
    L.append("- **Optional launch backup, ~$40:** a bungee hi-start (ground stake, 10-15 m latex tubing, 30-45 m "
             "braided line, small parachute or streamer, steel ring) plus a small steel tow hook in a flush, "
             "replaceable belly hard point. Hand launch is the baseline; buy it for calm, hot days or if the "
             "as-built mass grows (docs/design_v4.md, still true for v5).")
    L.append("- Software (Ansys, SolidWorks and the like): it comes through the university partnership.")
    L.append("- The RTK survey option above, and the AMD camera kit (lent by the professor; bench-only, not flown).")
    opt = sum(i.total for i in OPTIONAL_SURVEY if not i.owned)
    L.append(f"- **Map-accuracy survey gear, about {_money(opt)} (dropped 2026-12-08):** "
             + "; ".join(f"{i.item} ({_money(i.total)})" for i in OPTIONAL_SURVEY if i.total)
             + ". Ground resolution is shown instead by measuring objects of known size in the map, and the "
               "absolute-accuracy claim is dropped. Buy these only if the optional marker test is run later.")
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
