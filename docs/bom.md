# Shopping list (bill of materials)

Everything to buy to print, build and fly the Manta Mapper as designed through
M2.5, plus the tools to do it. The same list is in [bom.csv](bom.csv) for a
spreadsheet.

## Are we ahead of ourselves?

No. The next step is the M2.4 test prints, and they need the real parts on the
bench: the gauges and coupons are checked against the actual tubes, magnets,
pin, carbon strip and motor. So the order is:

1. **Phase 1, order now: test prints and the tools for them.** Filament, all the
   carbon, magnets, the motor, EPP and hot wire (for the kerf and magnet pull
   tests).
2. **Phase 2, order when you like.** Nothing in the electronics depends on the
   print results. Most of it now comes from AliExpress (2-4 weeks), so ordering
   it alongside phase 1 means it arrives about when the test prints finish.
3. **Phase 3, before the first flight:** film, glue, velcro, radio, charger,
   FAA registration and TRUST.

**Timing with AliExpress:** the carbon, magnets and motor now take 2-4 weeks.
The LW-ASA (1-2 weeks) arrives first, so start with what doesn't need them: the
three C0 skin-calibration prints and the G1/G2 gauges (measure their holes with
the calipers). The coupons that need the real tubes and magnets wait for the
AliExpress parcel. If you'd rather not wait, the carbon from US Amazon sellers
costs about $25 more and arrives in 2 days.

Nothing has to happen before you order phase 1. The test prints exist so the
full pod (about 15 h of LW-ASA) isn't printed until the fits are proven.

## Totals

Prices are rough estimates from late November 2026. AliExpress items are
listed at typical prices from the brand's official store (SpeedyBee, Matek,
SunnySky, Emax, RadioMaster, ToolkitRC), which avoids clones. **Import duty:**
the US now charges duty on small parcels from China, and AliExpress usually adds
it at checkout. Expect the ~$404 of AliExpress items to come to maybe 10-30 %
more than listed, which is still well under the US prices.

Already owned and taken off the list: calipers, luggage scale, soldering iron,
multimeter, covering iron, microSD card. Borrowed: TPU 95A for the nose cap
(about 20 g each; a bright colour is easiest to find after a landing). Not
needed: pocket scale (weigh the C0 coupons on a kitchen scale; at 1 g
resolution, weigh several of the same print together), filament dryer (keep the
spool sealed with desiccant; Las Cruces air is dry). Trimmed: one spare servo,
one pair of spare blades, one LW-ASA spool, one EPP sheet (both panels nest on
one), and a DC charger that runs off the bench supply.

| | Total |
|---|---|
| Phase 1: test prints + tools | ~$231 |
| Phase 2: electronics, propulsion, camera | ~$331 |
| Phase 3: finishing, flight gear, FAA | ~$159 |
| **Total** | **~$720** (plus import duty on the AliExpress part) |

### Against the design estimate

The ~$500 in the design docs (M1.5's ~$470, plus $27 for the spar and $6 for
cables) counts only the aircraft's parts, and only the share of each that ends up
on the plane. It leaves out the radio, charger and tools.

| | Design estimate | This list | Why |
|---|---|---|---|
| Structure (filament, carbon, EPP, film, glue, hardware) | $112 | ~$187 | whole spool, sheet, packs and glue bottles, not the grams used |
| Propulsion + pack | $84 | ~$95 | prebuilt pack (+$16) |
| Avionics | $219 | ~$198 | AliExpress prices; standalone Remote ID (+$15) |
| Camera + wiring | $87 | ~$55 | microSD already owned |
| **Aircraft** | **~$500** | **~$535** | |
| Tools, hot wire, radio, charger, FAA | not counted | ~$186 | radio $60, charger $38, bench supply $38, the rest small |

## Before you click buy

- **Carbon tubes from one seller.** The spar telescopes 12x10 > 10x8 > 8x6 mm
  and the 12x10 slides into the 14x12 sleeve. Nominal sizes give zero gap, and
  AliExpress tubes vary more than US ones, so measure every tube when they
  arrive. If an inner tube won't go in, sand its OD; don't force it. Epoxy fills
  up to about 0.4 mm, so loose is fine. The gauges then size the pod bores to
  the tubes you actually got.
- **Stay in official stores on AliExpress** for the FC, GPS, airspeed sensor,
  receiver, radio, charger, motor and servos. Clones of the Matek and SpeedyBee
  parts exist and fail in ways that are hard to diagnose.
- **Buy these in the US, not AliExpress:** Li-ion cells and packs (fakes are
  common and they're a fire risk), the Raspberry Pi and camera (official
  resellers are cheaper), the Remote ID module (it has to be the exact
  FAA-listed model), and the EPP and filament.
- **Magnets must be metric** (10.0 x 3 and 6.0 x 2 mm). Inch sizes don't fit
  the 10.2 mm pockets.
- **Remote ID module: standalone, not FC-connected.** The list originally had
  the Holybro module, which takes its position from the flight controller.
  ArduPilot only talks to it with a custom firmware build that has OpenDroneID
  enabled ([ArduPilot docs](https://ardupilot.org/plane/docs/common-remoteid.html)),
  and it's not clear that fits in the F405's 1 MB of flash. The BlueMark db120 has
  its own GPS and battery and is on ArduPilot's list of stand-alone devices, so it
  works no matter what firmware the FC runs. It costs $15 more. Before buying,
  check it's on the FAA Declaration of Compliance list and fits M2.5's
  35 x 25 x 12 mm envelope.
- **EPP density:** the design uses 1.9 lb/ft3. FoamByMail lists 1.5 lb (white)
  and 1.3 lb (black). Ask them for 1.9; 1.5 lb is a fine fallback. Don't use 1.3.
- **Camera Module 3 standard lens, not the Wide.** The 3 cm/px altitude assumes
  the standard lens.
- **Flight controller: the full-size SpeedyBee F405 WING APP**, not the Mini.
  The pod layout uses its 52 x 32 mm board.
- **Battery:** buy the 3S1P P45B pack prebuilt unless you own a spot welder.
  Li-ion ships by ground only, so allow a week.

## Compatibility checks done

| Pair | Check | Result |
|---|---|---|
| Camera Module 3 to Pi Zero 2 W | Camera has the standard 15-pin connector, the Zero has the 22-pin mini one | the Standard-Mini cable on the list ✓ |
| Camera and Pi screws | Camera holes are M2; the Pi Zero's are M2.5 | kit changed to M2 + M2.5 ✓ |
| ESC and FC power | Both have a BEC on the servo-signal lead | pull the ESC's red signal wire (noted on the ESC line) |
| Motor, extension, ESC | All 3.5 mm bullets | ready-made 3.5 mm extension leads ✓ |
| Prop yoke and motor shaft | Shaft size varies between X2216 versions | prop set with 3.17/4/5 mm collets fits any of them ✓ |
| GPS, airspeed, RX to FC | M10Q-5883 (UART + I2C compass), ASPD-4525 (I2C), RP2 (CRSF) | all supported by ArduPilot and the F405 WING's ports ✓ |
| Radio to receiver | Pocket must be the ELRS 2.4 GHz version | RP2 is ELRS 2.4 GHz ✓ |
| Charger to pack | ToolkitRC M7 has a Li-ion (4.2 V/cell) mode; DC input up to 28 V | bench supply set to 20-24 V ✓ |
| Hot wire to supply | ~0.8 m of 0.3 mm nichrome needs about 1.5-2 A at 20-30 V | 30 V bench supply ✓ |
| Remote ID to FC | Holybro needs custom OpenDroneID firmware | switched to the standalone db120 |
| Servos to the FC's servo rail | ES08MD II is rated 4.8-6 V | set the F405 WING's servo-rail (Vx) BEC to 5 or 6 V, never higher |
| I2C bus | Compass (QMC5883, 0x0D) and airspeed (ASPD-4525, 0x28) share the bus | different addresses, no clash ✓ |
| Pack to FC | Pack comes with a male XT60; the FC has solder pads | XT60 female pigtail (14 AWG) added; the 5-pack of loose XT60s dropped |
| Camera trigger | FC servo/relay output (3.3 V logic) to a Pi GPIO input, common ground | direct wire, no level shifter needed ✓ |
| Hot wire to templates | PETG softens at ~80 C; the wire runs far hotter | aluminium foil tape on the template edges (added, $6) |
| Spar tubes to sleeve and each other | nominal sizes give zero gap | measure on arrival, sand the inner tube if needed; the gauges size the pod bores ✓ |

## Removed as unnecessary

- **Medium CA:** Foam-Tac does the EPP joints, epoxy does the structural ones.
- **HDPE skid wear strips:** the EPP skid rails are sacrificial anyway. Put a layer of strapping tape on their bottom face (tape is already on the list).
- **16 AWG wire and loose bullets:** swapped for a ready-made 100 mm bullet extension set.
- Earlier: pocket scale, filament dryer, TPU (borrowed), second LW-ASA spool, second EPP sheet, spare servo, extra spare blades.

## Further savings, not applied

| Idea | Saves | Catch |
|---|---|---|
| Use an old 19-20 V laptop charger instead of the bench supply, plus a ~$5 PWM controller for the hot wire | ~$33 | no current limit for the first electronics power-up; use a fuse |
| Borrow an ELRS radio | ~$72 | you'd need it for every flight |
| Generic 40 A ESC instead of the Hobbywing | ~$8 | lower quality |

## Long-lead items

| Item | Why it's slow | Order |
|---|---|---|
| colorFabb LW-ASA | Often out of stock in the US; 3DJake ships from Europe (1-2 weeks). Same applies to a second spool, so order it as soon as the coupons show you'll need one | First, today |
| EPP sheets | Oversize parcel, 1-2 weeks | Phase 1 |
| AliExpress parts (carbon, magnets, motor, electronics) | 2-4 weeks | Phase 1 items today; phase 2 any time |
| BlueMark db120 Remote ID | Stock comes and goes | Early in phase 2 |
| 3S Li-ion pack | Ground shipping only, about a week | Phase 2 |

## Phase 1: test prints and the tools for them (order now)

| Item | Why | Qty | ~Each | ~Total | Where | Own it? | Lead |
|---|---|---|---|---|---|---|---|
| colorFabb LW-ASA, Natural, 1.75 mm, 650 g | pod, lids, camera mount, nacelle, coupons (M2.4): ~460 g of the 650 g; order a second spool only if reprints need it _Natural (off-white) matches white EPP + clear film. MatterHackers: https://www.matterhackers.com/store/l/colorfabb-lw-asa-filament-285mm-065kg/sk/MJFXVQ7G (pick 1.75 mm, Natural)_ | 1 | $45 | $45 | [MatterHackers / 3DJake](https://www.3djake.com/colorfabb/lw-asa-natural) |  | 1-2 wk; often low stock in US |
| Pultruded carbon tube 12x10 mm x 1000 mm | root spar tube, 403 mm per panel _Buy all tubes from ONE seller so the nesting fits match_ | 1 | $6 | $6 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-carbon-fiber-tube-12x10x1000mm.html) |  | 2-4 wk |
| Pultruded carbon tube 10x8 mm x 1000 mm | mid spar tube, 214 mm per panel | 1 | $5 | $5 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-carbon-fiber-tube-10x8x1000mm.html) |  | 2-4 wk |
| Pultruded carbon tube 8x6 mm x 1000 mm | tip spar tube, 353 mm per panel | 1 | $4 | $4 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-carbon-fiber-tube-8x6x1000mm.html) |  | 2-4 wk |
| Roll-wrapped carbon tube 14x12 mm x 500 mm | pod sleeves, 2 x 120 mm; the G1 gauge and C2/C3 coupons need it _Roll-wrapped (3K weave) not pultruded: it takes the crushing load at the sleeve mouth_ | 1 | $7 | $7 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-3k-roll-wrapped-carbon-tube-14x12x500mm.html) |  | 2-4 wk |
| Pultruded carbon strip 10 x 1 mm x 1000 mm | carry-through caps, 2 x 309 mm | 1 | $3 | $3 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-carbon-fiber-strip-10x1x1000mm.html) |  | 2-4 wk |
| Carbon rod 3 mm x 1000 mm | anti-rotation pins (2) + fin pegs (4) | 1 | $2 | $2 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-carbon-fiber-rod-3mm-1000mm.html) |  | 2-4 wk |
| Neodymium disc magnets 10 x 3 mm N52 (metric) | panel catch, 2 per side + pull-test block + spares _Must be metric 10.0 mm: the pockets are 10.2 mm, and a 3/8 in (9.5 mm) magnet rattles_ | 1 | $3 | $3 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-10x3mm-N52-magnet.html) |  | 2-4 wk |
| Neodymium disc magnets 6 x 2 mm N52 (metric) | hatch catches, 2 per hatch + spares | 1 | $2 | $2 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-6x2mm-N52-magnet.html) |  | 2-4 wk |
| M3 socket-head screw + nylock nut assortment (stainless) | nacelle tongue (3 x M3), motor to firewall (4 x M3) | 1 | $6 | $6 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-M3-stainless-socket-screw-nylock-nut-kit.html) | ? | 2-4 wk |
| SunnySky X2216 1100 KV (V3, short shaft) | needed now: the nacelle coupon checks its 16/19 mm M3 pattern and shaft _Also at GetFPV / BuddyRC. Measure the shaft when it arrives before ordering the prop yoke_ | 1 | $22 | $22 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-SunnySky-X2216-1100KV.html) |  | 2-4 wk |
| 30-minute epoxy, 2 x 25 ml or larger | sleeve/rib bonds, spar overlaps, pod joints, boss push-out test _Slow epoxy, not 5-minute: the joints need time to slide home and it is stronger_ | 1 | $12 | $12 | [Amazon / hardware store](https://www.amazon.com/s?k=30+minute+epoxy) | ? | 2 days |
| Filament / strapping tape (3M Scotch 8959 or 8934) | fin attachment tape; the M2.4 fin pull test calibrates how much | 1 | $8 | $8 | [Amazon / hardware store](https://www.amazon.com/s?k=3M+scotch+8959+filament+tape) | ? | 2 days |
| EPP foam, white, 1.9 lb/ft3 (1.5 lb ok), 1.5 in x 24 in x 48 in sheet | both panels nested tip-to-root along the trailing edge (603 mm of the 610 mm width), plus fins, skid rails, kerf + magnet tests from the remaining 18 in _A second sheet (~$40) later gives a spare panel; the nesting leaves only ~7 mm, so cut the shared trailing-edge line first. FoamByMail lists 1.5 lb white and 1.3 lb black; ask them for 1.9 lb. 1.5 lb is an acceptable fallback (about 20 g lighter, a little softer). Avoid 1.3 lb (M1.5: elevons and twist harder to hold). Boedeker XtremeEPP: https://www.boedeker.com/Product/XtremeEPP-1889_ | 1 | $40 | $40 | [FoamByMail / Boedeker](https://www.foambymail.com/polypropylene-foam.html) |  | 1-2 wk (oversize parcel) |
| Nichrome wire 0.3-0.4 mm (28-26 AWG), 30 ft | DIY 1 m bow for the PETG templates (panel cut is ~800 mm long) _Build guide: https://flitetest.com/articles/hotwire-bow-parts-list-and-build-instructions . Wood/PVC bow + a spring to keep the wire taut: ~$10 from a hardware store_ | 1 | $4 | $4 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-nichrome-wire-0.3mm.html) |  | 2-4 wk |
| Bow parts: 1x2 lumber or PVC, compression spring, 2 eye bolts, alligator leads |  | 1 | $10 | $10 | Hardware store | ? | same day |
| Aluminium foil tape (HVAC), 2 in | edge the PETG hot-wire templates: PETG softens at ~80 C and the wire would melt grooves into it | 1 | $6 | $6 | [Hardware store](https://www.amazon.com/s?k=aluminum+foil+tape+2+inch) | ? | same day |
| Adjustable DC bench power supply 30 V 5-10 A | hot wire power, and current-limited first power-up of the FC/ESC later _If you already have one, skip_ | 1 | $38 | $38 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-30V-10A-DC-bench-power-supply.html) | ? | 2-4 wk |
| Sandpaper assortment 120-400 + a 12-14 mm dowel | reaming bores, prepping ASA for epoxy | 1 | $8 | $8 | [Hardware store](https://www.amazon.com/s?k=sandpaper+assortment+120+400) | ? | same day |
| **Phase 1 total** | | | | **$231** | | | |

## Phase 2: electronics, propulsion, camera

| Item | Why | Qty | ~Each | ~Total | Where | Own it? | Lead |
|---|---|---|---|---|---|---|---|
| SpeedyBee F405 WING APP flight controller | ArduPilot FC with PDB, current sensor, BECs (M2.5 layout uses its 52x32 mm board) _Not the 'Mini' version: the CAD is laid out for the full-size WING APP_ | 1 | $45 | $45 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-SpeedyBee-F405-WING-APP.html) |  | 2-4 wk |
| Matek M10Q-5883 GPS + compass |  | 1 | $25 | $25 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-Matek-M10Q-5883.html) |  | 2-4 wk |
| Matek ASPD-4525 digital airspeed sensor + pitot | required for the drag/stall correlation (VAL-1, VAL-3) _Comes with pitot tube and silicone line_ | 1 | $32 | $32 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-Matek-ASPD-4525.html) |  | 2-4 wk |
| RadioMaster RP2 V2 ELRS 2.4 GHz receiver |  | 1 | $15 | $15 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-RadioMaster-RP2-V2.html) |  | 2-4 wk |
| BlueMark DroneBeacon db120 standalone Remote ID (own GPS + battery) | FAA Remote ID that works on its own, with no special flight-controller firmware _Chosen over the Holybro module: FC-connected Remote ID needs a custom ArduPilot build with OpenDroneID, which may not fit the F405's 1 MB flash (https://ardupilot.org/plane/docs/common-remoteid.html lists the db120 as stand-alone). Confirm it is on the FAA DoC list, and check its size against the M2.5 35x25x12 mm envelope. Charge it before each flying day, or wire it to the 5 V BEC_ | 1 | $55 | $55 | [DSLRPros](https://www.dslrpros.com/dronebeacon-db120-remoteid-broadcast-module-with-battery.html) |  | 1-2 wk (stock varies) |
| 5 V 3 A buck BEC (mini, 2-6S in) | Pi + camera on their own rail | 1 | $3 | $3 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-5V-3A-UBEC-mini.html) |  | 2-4 wk |
| Emax ES08MD II 12 g digital metal-gear servo | elevons, lying on their side in the panels (M2.5) | 2 | $8 | $16 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-Emax-ES08MD-II.html) |  | 2-4 wk |
| Pushrod + clevis + nylon control horn set (1.2-1.5 mm steel) | elevon linkages, 12 mm horn behind the hinge | 1 | $4 | $4 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-rc-pushrod-clevis-control-horn-set.html) |  | 2-4 wk |
| Servo extension leads, 300 mm (pack) | FC to the panel root plug, so panels still come off | 1 | $3 | $3 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-300mm-servo-extension-cable.html) |  | 2-4 wk |
| 40 A ESC (Hobbywing Skywalker 40A V2 or BLHeli_S 40A) | 40 A keeps it cool in the closed pod on a hot day. The FC powers the servos, so pull the red wire out of the ESC signal plug (don't parallel its BEC with the FC's) | 1 | $18 | $18 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-Hobbywing-Skywalker-40A-V2.html) |  | 2-4 wk |
| 10x6 folding prop, 40 mm yoke + spinner set with collet adapters (3.17/4/5 mm) | blades fold for belly landings; the collet set fits whatever shaft the X2216 has _Check the motor's shaft against the collets included_ | 1 | $7 | $7 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-10x6-folding-propeller-spinner-collet.html) |  | 2-4 wk |
| Spare 10x6 folding blades (pair) |  | 1 | $3 | $3 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-10x6-folding-propeller-blades.html) |  | 2-4 wk |
| 3S1P Molicel P45B 21700 Li-ion pack, XT60, ~100 mm leads | 49 Wh, the M1.5 design pack _Buy prebuilt unless you own a spot welder; loose cells are ~$7 each: https://www.18650batterystore.com/products/molicel-p45b . Never solder directly to cells_ | 1 | $45 | $45 | [GetFPV / RaceDayQuads / Progressive RC](https://www.amazon.com/s?k=3S1P+P45B+21700+pack+XT60) |  | 3-7 days (ground shipping only) |
| Raspberry Pi Zero 2 W | companion/camera computer _Without headers: solder short wires (lighter)_ | 1 | $15 | $15 | [PiShop.us / Adafruit / Micro Center](https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/) |  | 3-5 days |
| Raspberry Pi Camera Module 3 (standard lens, not Wide) | 3 cm/px at the planned altitude assumes the standard 66 deg lens | 1 | $25 | $25 | [SparkFun / PiShop.us](https://sparkfun.com/products/21331) |  | 3-5 days |
| Raspberry Pi camera cable Standard-Mini, 200 mm | M2.5: the 150 mm Zero ribbon is too short _Add it to the Pi order_ | 1 | $2 | $2 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-raspberry-pi-zero-camera-cable-200mm.html) |  | 2-4 wk |
| Pi Zero heatsink (stick-on) |  | 1 | $1 | $1 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-raspberry-pi-zero-heatsink.html) |  | 2-4 wk |
| XT60 female pigtail, 14 AWG, 10 cm (2-pack) | FC battery pads to the pack's XT60 (the pack comes with the male end) | 1 | $3 | $3 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-XT60-female-14AWG-10cm.html) |  | 2-4 wk |
| 3.5 mm bullet motor extension leads, ~100 mm, 16 AWG (set of 3) | 100 mm motor-lead extension (M2.5) _Ready-made; matches the X2216 and ESC 3.5 mm bullets_ | 1 | $3 | $3 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-3.5mm-bullet-motor-extension-cable-16AWG.html) |  | 2-4 wk |
| Heat-shrink assortment + 26 AWG silicone hookup wire | BEC to Pi, FC trigger to Pi GPIO | 1 | $6 | $6 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-heat-shrink-tube-kit-26AWG-silicone-wire.html) | ? | 2-4 wk |
| M2 + M2.5 nylon screw/standoff kit | Camera Module 3 holes are M2; the Pi Zero 2 W holes are M2.5 (2.75 mm), so the kit needs both | 1 | $5 | $5 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-M2-M2.5-nylon-standoff-kit.html) | ? | 2-4 wk |
| **Phase 2 total** | | | | **$331** | | | |

## Phase 3: finishing, flight gear and FAA

| Item | Why | Qty | ~Each | ~Total | Where | Own it? | Lead |
|---|---|---|---|---|---|---|---|
| Clear laminating film, 1.5-1.7 mil, ~15 ft x 25 in | skin over EPP panels and fins (clear over white EPP matches the natural pod) _Thinner = lighter; 1.5-1.7 mil is the usual EPP wing film_ | 15 | $1.25 | $18.75 | [WREKD (by the foot)](https://wrekd.com/products/laminating-film-by-the-foot-choose-your-thickness) |  | 3-5 days |
| Coloured vinyl/packing tape, black + fluorescent orange | orientation: dark underside, bright top (white wing is hard to read in the sky) | 1 | $3 | $3 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-fluorescent-orange-vinyl-tape.html) |  | 2-4 wk |
| Beacon Foam-Tac, 2 oz | EPP to EPP, EPP to ASA, horns, fin roots | 1 | $12 | $12 | [Motion RC](https://www.motionrc.com/products/beacon-foam-tac-glue-2oz-bc2foamtac) |  | 3-5 days |
| Industrial hook-and-loop (velcro) tape 1 in | twin skid rails, battery pad | 1 | $3 | $3 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-1-inch-velcro-tape-adhesive.html) | ? | 2-4 wk |
| Battery straps 200-250 mm (2-pack, rubberised) | holds the pack down onto the printed end stops | 1 | $2 | $2 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-rubberized-lipo-battery-strap-250mm.html) |  | 2-4 wk |
| RadioMaster Pocket ELRS transmitter | ELRS control link + telemetry _Skip if you already have an EdgeTX radio: an ELRS module (~$30-60) or its internal ELRS is enough. Needs 2 x 18650 cells_ | 1 | $60 | $60 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-RadioMaster-Pocket-ELRS.html) | ? | 2-4 wk |
| 2 x 18650 cells for the Pocket |  | 1 | $12 | $12 | [18650BatteryStore](https://www.amazon.com/s?k=18650+battery+3000mAh+flat+top) | ? | 3-7 days |
| ToolkitRC M7 DC charger (Li-ion profile), powered from the bench supply | charges the 3S Li-ion pack at 4.2 V/cell with balance _DC-only: runs off the phase 1 bench supply (set 20-24 V; the M7 takes up to 28 V) at home. For field charging, the AC version is ~$70_ | 1 | $38 | $38 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-ToolkitRC-M7.html) | ? | 2-4 wk |
| LiPo-safe charging bag |  | 1 | $5 | $5 | [AliExpress (brand's official store where there is one)](https://www.aliexpress.us/w/wholesale-lipo-safe-bag.html) | ? | 2-4 wk |
| FAA recreational registration (FAADroneZone, 3 years) | number on the outside of the aircraft; add the Remote ID module serial | 1 | $5 | $5 | [FAA](https://faadronezone-access.faa.gov/) |  | instant |
| TRUST certificate | required for recreational flying; free online test | 1 | $0 | $0 | [FAA-approved test admin](https://www.faa.gov/uas/recreational_flyers/knowledge_test_updates) | ? | ~30 min |
| **Phase 3 total** | | | | **$159** | | | |

## Not on the list

- **Printing extras** you almost certainly have: glue stick for the PEI bed and
  the PETG/PLA for templates and battery stops (already printed).
- **Laptop** for Mission Planner, SITL and WebODM (you have one).
- **AMA membership** (~$85/year): optional for recreational flying, but it
  includes liability insurance. Check the NMSU field's rules too: the university
  may want its own approval for flying on campus, and check the airspace with
  B4UFLY/LAANC before the first flight.
- **Catapult** parts: hand launch is the baseline, and the catapult is a stretch
  goal that gets its own list later.
