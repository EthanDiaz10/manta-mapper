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
   tests), calipers. Print and measure while phase 2 ships.
2. **Phase 2, order when stages 1-4 of the test prints pass** (or now, if you
   want to bench-test the electronics in parallel). Nothing in the electronics
   depends on the print results, so ordering early only risks money, not rework.
   The one exception is the prop yoke: order it after you've measured the motor
   shaft.
3. **Phase 3, before the first flight:** film, glue, velcro, radio, charger,
   FAA registration and TRUST.

Nothing has to happen before you order phase 1. The test prints exist so the
full pod (about 15 h of LW-ASA) isn't printed until the fits are proven.

## Totals

Prices are rough US street prices from late November 2026, rounded. They drift,
so treat them as a budget, not a quote.

Already owned and taken off the list: calipers, luggage scale, soldering iron,
multimeter, covering iron, microSD card. Borrowed: TPU 95A for the nose cap (about 20 g each; a bright colour is easiest to find after a landing). Not needed: pocket scale (weigh the C0 coupons on a kitchen scale; at 1 g resolution, weigh them in batches of several prints so the reading means something), filament dryer (keep the
spools sealed with desiccant; Las Cruces air is dry). Trimmed: one spare servo,
one pair of spare blades, one LW-ASA spool, one EPP sheet (both panels nest on one), and a DC
charger that runs off the bench supply instead of the AC one.

| | Total |
|---|---|
| Phase 1: test prints + tools | ~$289 |
| Phase 2: electronics, propulsion, camera | ~$426 |
| Phase 3: finishing, flight gear, FAA | ~$195 |
| **Total** | **~$910** |

### Against the design estimate

The ~$500 in the design docs (M1.5's ~$470, plus $27 for the spar and $6 for
cables) counts only the aircraft's parts, and only the share of each that ends up
on the plane. It leaves out the radio, charger, tools and spares.

| | Design estimate | This list | Why |
|---|---|---|---|
| Structure (filament, carbon, EPP, film, glue, hardware) | $112 | ~$247 | whole spools, sheets, packs and glue bottles, not the grams used |
| Propulsion + pack | $84 | ~$118 | prebuilt pack (+$16), a better-known ESC, one pair of spare blades |
| Avionics | $219 | ~$261 | current prices; standalone Remote ID (+$15, see below) |
| Camera + wiring | $87 | ~$70 | microSD already owned |
| **Aircraft** | **~$500** | **~$696** | |
| Tools, hot wire, radio, charger, FAA | not counted | ~$214 | radio $70, charger $45, bench supply $45, the rest small |

Still optional, if you want it lower:
- **Skip the radio (-$70)** if you can borrow an ELRS transmitter.

## Before you click buy

- **Carbon tubes from one seller.** The spar telescopes 12x10 > 10x8 > 8x6 mm
  and the 12x10 slides into the 14x12 sleeve. Nominal sizes give zero gap, so
  measure every tube when they arrive. If an inner tube won't go in, sand its
  OD; don't force it. Epoxy fills up to about 0.4 mm, so loose is fine.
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
| Prop yoke and motor shaft | Shaft size varies between X2216 versions | buy the prop after measuring the motor (phase 1 brings the motor) |
| GPS, airspeed, RX to FC | M10Q-5883 (UART + I2C compass), ASPD-4525 (I2C), RP2 (CRSF) | all supported by ArduPilot and the F405 WING's ports ✓ |
| Radio to receiver | Pocket must be the ELRS 2.4 GHz version | RP2 is ELRS 2.4 GHz ✓ |
| Charger to pack | ToolkitRC M7 has a Li-ion (4.2 V/cell) mode; DC input up to 28 V | bench supply set to 20-24 V ✓ |
| Hot wire to supply | ~0.8 m of 0.3 mm nichrome needs about 1.5-2 A at 20-30 V | 30 V bench supply ✓ |
| Remote ID to FC | Holybro needs custom OpenDroneID firmware | switched to the standalone db120 |

## Removed as unnecessary

- **Medium CA:** Foam-Tac does the EPP joints, epoxy does the structural ones.
- **HDPE skid wear strips:** the EPP skid rails are sacrificial anyway. Put a layer of strapping tape on their bottom face (tape is already on the list).
- **16 AWG wire and loose bullets:** swapped for a ready-made 100 mm bullet extension set.
- Earlier: pocket scale, filament dryer, TPU (borrowed), second LW-ASA spool, second EPP sheet, spare servo, extra spare blades.

## Further savings, not applied

| Idea | Saves | Catch |
|---|---|---|
| Buy the phase 2 electronics (FC, GPS, servos, ESC, motor-side bits) from AliExpress or Banggood | ~$60-80 | 2-4 weeks shipping. Phase 2 isn't urgent, so this costs little |
| Use an old 19-20 V laptop charger instead of the bench supply, plus an $8 PWM controller for the hot wire | ~$37 | no current limit for the first electronics power-up; use a fuse or a smoke stopper |
| Borrow an ELRS radio | ~$82 | you'd need it for every flight |
| Generic 40 A BLHeli ESC instead of the Hobbywing | ~$10 | lower quality |

## Long-lead items

| Item | Why it's slow | Order |
|---|---|---|
| colorFabb LW-ASA | Often out of stock in the US; 3DJake ships from Europe (1-2 weeks). Same applies to a second spool, so order it as soon as the coupons show you'll need one | First, today |
| EPP sheets | Oversize parcel, 1-2 weeks | Phase 1 |
| Carbon tubes | 2 days from US Amazon sellers, 2-4 weeks if the listing ships from overseas | Check the ship-from before buying |
| BlueMark db120 Remote ID | Stock comes and goes | Early in phase 2 |
| 3S Li-ion pack | Ground shipping only | Phase 2 |

## Phase 1: test prints and the tools for them (order now)

| Item | Why | Qty | ~Each | ~Total | Where | Own it? | Lead |
|---|---|---|---|---|---|---|---|
| colorFabb LW-ASA, Natural, 1.75 mm, 650 g | pod, lids, camera mount, nacelle, coupons (M2.4): ~460 g of the 650 g; order a second spool only if reprints need it _Natural (off-white) matches white EPP + clear film. MatterHackers: https://www.matterhackers.com/store/l/colorfabb-lw-asa-filament-285mm-065kg/sk/MJFXVQ7G (pick 1.75 mm, Natural)_ | 1 | $45 | $45 | [MatterHackers / 3DJake](https://www.3djake.com/colorfabb/lw-asa-natural) |  | 1-2 wk; often low stock in US |
| Pultruded carbon tube 12x10 mm x 1000 mm | root spar tube, 403 mm per panel _Buy all tubes from ONE seller so the nesting fits match_ | 1 | $11 | $11 | [Amazon / eBay](https://www.amazon.com/s?k=carbon+fiber+tube+12mm+x+10mm+1000mm+pultruded) |  | 2 days (US stock) / 2-4 wk (overseas) |
| Pultruded carbon tube 10x8 mm x 1000 mm | mid spar tube, 214 mm per panel | 1 | $9 | $9 | [Amazon / eBay](https://www.amazon.com/s?k=carbon+fiber+tube+10mm+x+8mm+1000mm+pultruded) |  | 2 days |
| Pultruded carbon tube 8x6 mm x 1000 mm | tip spar tube, 353 mm per panel | 1 | $8 | $8 | [Amazon / eBay](https://www.amazon.com/s?k=carbon+fiber+tube+8mm+x+6mm+1000mm+pultruded) |  | 2 days |
| Roll-wrapped carbon tube 14x12 mm x 500 mm | pod sleeves, 2 x 120 mm; the G1 gauge and C2/C3 coupons need it _Roll-wrapped (3K weave) not pultruded: it takes the crushing load at the sleeve mouth_ | 1 | $12 | $12 | [Amazon / eBay](https://www.amazon.com/s?k=carbon+fiber+tube+14mm+x+12mm+roll+wrapped) |  | 2 days |
| Pultruded carbon strip 10 x 1 mm x 1000 mm | carry-through caps, 2 x 309 mm | 1 | $7 | $7 | [Amazon / eBay](https://www.amazon.com/s?k=carbon+fiber+strip+10mm+x+1mm+1000mm) |  | 2 days |
| Carbon rod 3 mm x 1000 mm | anti-rotation pins (2) + fin pegs (4) | 1 | $5 | $5 | [Amazon / eBay](https://www.amazon.com/s?k=carbon+fiber+rod+3mm+1000mm) |  | 2 days |
| Neodymium disc magnets 10 x 3 mm N52 (metric) | panel catch, 2 per side + pull-test block + spares _Must be metric 10.0 mm: the pockets are 10.2 mm, and a 3/8 in (9.5 mm) magnet rattles_ | 1 | $9 | $9 | [Amazon](https://www.amazon.com/s?k=10x3mm+N52+neodymium+disc+magnets) |  | 2 days |
| Neodymium disc magnets 6 x 2 mm N52 (metric) | hatch catches, 2 per hatch + spares | 1 | $7 | $7 | [Amazon](https://www.amazon.com/s?k=6x2mm+N52+neodymium+disc+magnets) |  | 2 days |
| M3 socket-head screw + nylock nut assortment (stainless) | nacelle tongue (3 x M3), motor to firewall (4 x M3) | 1 | $12 | $12 | [Amazon](https://www.amazon.com/s?k=M3+socket+head+screw+nut+assortment+stainless) | ? | 2 days |
| SunnySky X2216 1100 KV (V3, short shaft) | needed now: the nacelle coupon checks its 16/19 mm M3 pattern and shaft _Also at GetFPV / BuddyRC. Measure the shaft when it arrives before ordering the prop yoke_ | 1 | $32 | $32 | [ReadyMadeRC](https://www.readymaderc.com/products/details/sunnysky-x-series-v3-x2216-brushless-motor-short-shaft-1100kv) |  | 3-5 days |
| 30-minute epoxy, 2 x 25 ml or larger | sleeve/rib bonds, spar overlaps, pod joints, boss push-out test _Slow epoxy, not 5-minute: the joints need time to slide home and it is stronger_ | 1 | $12 | $12 | [Amazon / hardware store](https://www.amazon.com/s?k=30+minute+epoxy) | ? | 2 days |
| Filament / strapping tape (3M Scotch 8959 or 8934) | fin attachment tape; the M2.4 fin pull test calibrates how much | 1 | $8 | $8 | [Amazon / hardware store](https://www.amazon.com/s?k=3M+scotch+8959+filament+tape) | ? | 2 days |
| EPP foam, white, 1.9 lb/ft3 (1.5 lb ok), 1.5 in x 24 in x 48 in sheet | both panels nested tip-to-root along the trailing edge (603 mm of the 610 mm width), plus fins, skid rails, kerf + magnet tests from the remaining 18 in _A second sheet (~$40) later gives a spare panel; the nesting leaves only ~7 mm, so cut the shared trailing-edge line first. FoamByMail lists 1.5 lb white and 1.3 lb black; ask them for 1.9 lb. 1.5 lb is an acceptable fallback (about 20 g lighter, a little softer). Avoid 1.3 lb (M1.5: elevons and twist harder to hold). Boedeker XtremeEPP: https://www.boedeker.com/Product/XtremeEPP-1889_ | 1 | $40 | $40 | [FoamByMail / Boedeker](https://www.foambymail.com/polypropylene-foam.html) |  | 1-2 wk (oversize parcel) |
| Nichrome wire 0.3-0.4 mm (28-26 AWG), 30 ft | DIY 1 m bow for the PETG templates (panel cut is ~800 mm long) _Build guide: https://flitetest.com/articles/hotwire-bow-parts-list-and-build-instructions . Wood/PVC bow + a spring to keep the wire taut: ~$10 from a hardware store_ | 1 | $9 | $9 | [Amazon](https://www.amazon.com/s?k=nichrome+wire+28+awg) |  | 2 days |
| Bow parts: 1x2 lumber or PVC, compression spring, 2 eye bolts, alligator leads |  | 1 | $10 | $10 | Hardware store | ? | same day |
| Adjustable DC bench power supply 30 V 5-10 A | hot wire power, and current-limited first power-up of the FC/ESC later _If you already have one, skip_ | 1 | $45 | $45 | [Amazon](https://www.amazon.com/s?k=adjustable+DC+bench+power+supply+30V+10A) | ? | 2 days |
| Sandpaper assortment 120-400 + a 12-14 mm dowel | reaming bores, prepping ASA for epoxy | 1 | $8 | $8 | [Hardware store](https://www.amazon.com/s?k=sandpaper+assortment+120+400) | ? | same day |
| **Phase 1 total** | | | | **$289** | | | |

## Phase 2: electronics, propulsion, camera

| Item | Why | Qty | ~Each | ~Total | Where | Own it? | Lead |
|---|---|---|---|---|---|---|---|
| SpeedyBee F405 WING APP flight controller | ArduPilot FC with PDB, current sensor, BECs (M2.5 layout uses its 52x32 mm board) _Not the 'Mini' version: the CAD is laid out for the full-size WING APP_ | 1 | $60 | $60 | [Progressive RC / RaceDayQuads](https://progressiverc.com/products/speedybee-f405-wing-app-flight-controller) |  | 3-5 days |
| Matek M10Q-5883 GPS + compass |  | 1 | $35 | $35 | [RaceDayQuads](https://www.racedayquads.com/products/matek-m10q-5883-gnss-compass) |  | 3-5 days |
| Matek ASPD-4525 digital airspeed sensor + pitot | required for the drag/stall correlation (VAL-1, VAL-3) _Comes with pitot tube and silicone line_ | 1 | $45 | $45 | [GetFPV](https://www.getfpv.com/matek-digital-airspeed-sensor-aspd-4525.html) |  | 3-5 days |
| RadioMaster RP2 V2 ELRS 2.4 GHz receiver |  | 1 | $20 | $20 | [GetFPV](https://www.getfpv.com/radios/receivers/radiomaster-rp2-v2-expresslrs-2-4ghz-nano-receiver-w-fixed-smt-antenna.html) |  | 3-5 days |
| BlueMark DroneBeacon db120 standalone Remote ID (own GPS + battery) | FAA Remote ID that works on its own, with no special flight-controller firmware _Chosen over the Holybro module: FC-connected Remote ID needs a custom ArduPilot build with OpenDroneID, which may not fit the F405's 1 MB flash (https://ardupilot.org/plane/docs/common-remoteid.html lists the db120 as stand-alone). Confirm it is on the FAA DoC list, and check its size against the M2.5 35x25x12 mm envelope. Charge it before each flying day, or wire it to the 5 V BEC_ | 1 | $55 | $55 | [DSLRPros](https://www.dslrpros.com/dronebeacon-db120-remoteid-broadcast-module-with-battery.html) |  | 1-2 wk (stock varies) |
| 5 V 3 A buck BEC (mini, 2-6S in) | Pi + camera on their own rail | 1 | $8 | $8 | [Amazon](https://www.amazon.com/s?k=5V+3A+UBEC+2-6S+mini) |  | 2 days |
| Emax ES08MD II 12 g digital metal-gear servo | elevons, lying on their side in the panels (M2.5) | 2 | $12 | $24 | [ReadyMadeRC](https://www.readymaderc.com/products/details/emax-es08mdii-12g-digital-metal-gear-servo) |  | 3-5 days |
| Pushrod + clevis + nylon control horn set (1.2-1.5 mm steel) | elevon linkages, 12 mm horn behind the hinge | 1 | $8 | $8 | [Amazon / ReadyMadeRC](https://www.amazon.com/s?k=rc+pushrod+clevis+control+horn+kit) |  | 2 days |
| Servo extension leads, 300 mm (pack) | FC to the panel root plug, so panels still come off | 1 | $6 | $6 | [Amazon](https://www.amazon.com/s?k=300mm+servo+extension+lead) |  | 2 days |
| 40 A ESC (Hobbywing Skywalker 40A V2 or BLHeli_S 40A) | 40 A keeps it cool in the closed pod on a hot day. The FC powers the servos, so pull the red wire out of the ESC signal plug (don't parallel its BEC with the FC's) | 1 | $25 | $25 | [Amazon / ReadyMadeRC](https://www.amazon.com/s?k=hobbywing+skywalker+40A+V2+ESC) |  | 2 days |
| 10x6 folding prop, 40 mm yoke + spinner (bore to match motor shaft) | blades fold for belly landings _Order after the motor arrives and you've measured the shaft_ | 1 | $12 | $12 | [Amazon / ReadyMadeRC](https://www.amazon.com/s?k=10x6+folding+prop+40mm+spinner) |  | 2 days |
| Spare 10x6 folding blades (pair) |  | 1 | $4 | $4 | [Amazon](https://www.amazon.com/s?k=10x6+folding+propeller+blades) |  | 2 days |
| 3S1P Molicel P45B 21700 Li-ion pack, XT60, ~100 mm leads | 49 Wh, the M1.5 design pack _Buy prebuilt unless you own a spot welder; loose cells are ~$7 each: https://www.18650batterystore.com/products/molicel-p45b . Never solder directly to cells_ | 1 | $45 | $45 | [GetFPV / RaceDayQuads / Progressive RC](https://www.amazon.com/s?k=3S1P+P45B+21700+pack+XT60) |  | 3-7 days (ground shipping only) |
| Raspberry Pi Zero 2 W | companion/camera computer _Without headers: solder short wires (lighter)_ | 1 | $15 | $15 | [PiShop.us / Adafruit / Micro Center](https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/) |  | 3-5 days |
| Raspberry Pi Camera Module 3 (standard lens, not Wide) | 3 cm/px at the planned altitude assumes the standard 66 deg lens | 1 | $25 | $25 | [SparkFun / PiShop.us](https://sparkfun.com/products/21331) |  | 3-5 days |
| Raspberry Pi camera cable Standard-Mini, 200 mm | M2.5: the 150 mm Zero ribbon is too short _Add it to the Pi order_ | 1 | $2 | $2 | [PiShop.us / Adafruit](https://www.amazon.com/s?k=raspberry+pi+camera+cable+standard+mini+200mm) |  | 3-5 days |
| Pi Zero heatsink (stick-on) |  | 1 | $3 | $3 | [Amazon / PiShop.us](https://www.amazon.com/s?k=raspberry+pi+zero+heatsink) |  | 2 days |
| XT60 connector pairs (5-pack) | pack lead + PDB | 1 | $7 | $7 | [Amazon](https://www.amazon.com/s?k=XT60+connector+pairs) | ? | 2 days |
| 3.5 mm bullet motor extension leads, ~100 mm, 16 AWG (set of 3) | 100 mm motor-lead extension (M2.5) _Ready-made; matches the X2216 and ESC 3.5 mm bullets_ | 1 | $6 | $6 | [Amazon](https://www.amazon.com/s?k=3.5mm+bullet+motor+extension+wire+16AWG+100mm) |  | 2 days |
| Heat-shrink assortment + 26 AWG silicone hookup wire | BEC to Pi, FC trigger to Pi GPIO | 1 | $12 | $12 | [Amazon](https://www.amazon.com/s?k=heat+shrink+assortment+26awg+silicone+wire) | ? | 2 days |
| M2 + M2.5 nylon screw/standoff kit | Camera Module 3 holes are M2; the Pi Zero 2 W holes are M2.5 (2.75 mm), so the kit needs both | 1 | $9 | $9 | [Amazon](https://www.amazon.com/s?k=M2+M2.5+nylon+standoff+screw+kit) | ? | 2 days |
| **Phase 2 total** | | | | **$426** | | | |

## Phase 3: finishing, flight gear and FAA

| Item | Why | Qty | ~Each | ~Total | Where | Own it? | Lead |
|---|---|---|---|---|---|---|---|
| Clear laminating film, 1.5-1.7 mil, ~15 ft x 25 in | skin over EPP panels and fins (clear over white EPP matches the natural pod) _Thinner = lighter; 1.5-1.7 mil is the usual EPP wing film_ | 15 | $1.25 | $18.75 | [WREKD (by the foot)](https://wrekd.com/products/laminating-film-by-the-foot-choose-your-thickness) |  | 3-5 days |
| Coloured vinyl/packing tape, black + fluorescent orange | orientation: dark underside, bright top (white wing is hard to read in the sky) | 1 | $8 | $8 | [Amazon](https://www.amazon.com/s?k=fluorescent+orange+vinyl+tape) |  | 2 days |
| Beacon Foam-Tac, 2 oz | EPP to EPP, EPP to ASA, horns, fin roots | 1 | $12 | $12 | [Motion RC](https://www.motionrc.com/products/beacon-foam-tac-glue-2oz-bc2foamtac) |  | 3-5 days |
| Industrial hook-and-loop (velcro) tape 1 in | twin skid rails, battery pad | 1 | $8 | $8 | [Amazon](https://www.amazon.com/s?k=industrial+velcro+tape+1+inch) | ? | 2 days |
| Battery straps 200-250 mm (2-pack, rubberised) | holds the pack down onto the printed end stops | 1 | $6 | $6 | [Amazon](https://www.amazon.com/s?k=lipo+battery+strap+250mm+rubberized) |  | 2 days |
| RadioMaster Pocket ELRS transmitter | ELRS control link + telemetry _Skip if you already have an EdgeTX radio: an ELRS module (~$30-60) or its internal ELRS is enough. Needs 2 x 18650 cells_ | 1 | $70 | $70 | [Motion RC](https://motionrc.com/collections/radiomaster-rc-electronics/products/radiomaster-pocket-16-channel-elrs-transmitter-charcoal-hp0157-0054-m2) | ? | 3-5 days |
| 2 x 18650 cells for the Pocket |  | 1 | $12 | $12 | [18650BatteryStore](https://www.amazon.com/s?k=18650+battery+3000mAh+flat+top) | ? | 3-7 days |
| ToolkitRC M7 DC charger (Li-ion profile), powered from the bench supply | charges the 3S Li-ion pack at 4.2 V/cell with balance _DC-only: runs off the phase 1 bench supply (set 20-24 V; the M7 takes up to 28 V) at home. For field charging, the AC version is ~$70_ | 1 | $45 | $45 | [GetFPV](https://www.getfpv.com/toolkitrc-m7-200w-10a-2-6s-multifunctional-balance-charger.html) | ? | 3-5 days |
| LiPo-safe charging bag |  | 1 | $10 | $10 | [Amazon](https://www.amazon.com/s?k=lipo+safe+bag) | ? | 2 days |
| FAA recreational registration (FAADroneZone, 3 years) | number on the outside of the aircraft; add the Remote ID module serial | 1 | $5 | $5 | [FAA](https://faadronezone-access.faa.gov/) |  | instant |
| TRUST certificate | required for recreational flying; free online test | 1 | $0 | $0 | [FAA-approved test admin](https://www.faa.gov/uas/recreational_flyers/knowledge_test_updates) | ? | ~30 min |
| **Phase 3 total** | | | | **$195** | | | |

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
