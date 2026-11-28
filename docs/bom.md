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
   tests), calipers and scales. Print and measure while phase 2 ships.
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
so treat them as a budget, not a quote. "Own it?" marks things you may already
have; the right-hand column assumes you own every one of them.

| | All items | Without the "?" items |
|---|---|---|
| Phase 1: test prints + tools | ~$481 | ~$299 |
| Phase 2: electronics, propulsion, camera | ~$499 | ~$393 |
| Phase 3: finishing, flight gear, FAA | ~$258 | ~$50 |
| **Total** | **~$1,240** | **~$740** |

The aircraft parts alone come to about $860, against the ~$500 the weight
model counts. The difference is bulk buying: two filament spools and two EPP
sheets (enough for a spare panel and a season of skids and fins), packs of
magnets and connectors, spare servo and blades. What actually goes into one
aircraft is close to the design figure.

## Before you click buy

- **Carbon tubes from one seller.** The spar telescopes 12x10 > 10x8 > 8x6 mm
  and the 12x10 slides into the 14x12 sleeve. Nominal sizes give zero gap, so
  measure every tube when they arrive. If an inner tube won't go in, sand its
  OD; don't force it. Epoxy fills up to about 0.4 mm, so loose is fine.
- **Magnets must be metric** (10.0 x 3 and 6.0 x 2 mm). Inch sizes don't fit
  the 10.2 mm pockets.
- **Remote ID module:** check the Holybro module is on the FAA Declaration of
  Compliance list before buying, and check its board fits M2.5's 35 x 25 x 12 mm
  envelope. Any module on the list works; the Holybro is the cheap one that
  ArduPilot supports directly.
- **EPP density:** the design uses 1.9 lb/ft3. FoamByMail lists 1.5 lb (white)
  and 1.3 lb (black). Ask them for 1.9; 1.5 lb is a fine fallback. Don't use 1.3.
- **Camera Module 3 standard lens, not the Wide.** The 3 cm/px altitude assumes
  the standard lens.
- **Flight controller: the full-size SpeedyBee F405 WING APP**, not the Mini.
  The pod layout uses its 52 x 32 mm board.
- **Battery:** buy the 3S1P P45B pack prebuilt unless you own a spot welder.
  Li-ion ships by ground only, so allow a week.

## Long-lead items

| Item | Why it's slow | Order |
|---|---|---|
| colorFabb LW-ASA | Often out of stock in the US; 3DJake ships from Europe (1-2 weeks) | First, today |
| EPP sheets | Oversize parcel, 1-2 weeks | Phase 1 |
| Carbon tubes | 2 days from US Amazon sellers, 2-4 weeks if the listing ships from overseas | Check the ship-from before buying |
| Holybro Remote ID | Stock comes and goes | Early in phase 2 |
| 3S Li-ion pack | Ground shipping only | Phase 2 |

## Questions for you

Tell me which of these you already have and I'll drop them from the list:

1. A radio. Is it ELRS (or EdgeTX with a module bay)? If not, the RadioMaster Pocket is listed.
2. A charger with a Li-ion (4.2 V/cell) mode.
3. A bench power supply (it powers the hot wire, and current-limits the first power-up of the electronics).
4. A filament dryer.
5. Calipers, a 0.01-0.1 g scale and a luggage scale.
6. A soldering iron and a multimeter.
7. A covering iron or old travel iron.
8. Epoxy, CA, M3 screws, velcro, XT60s, heat-shrink (shop stock).
9. A spot welder (if yes, buy loose P45B cells instead of a prebuilt pack).
10. Your FAA registration and TRUST certificate, if you've done them for another aircraft.

## Phase 1: test prints and the tools for them (order now)

| Item | Why | Qty | ~Each | ~Total | Where | Own it? | Lead |
|---|---|---|---|---|---|---|---|
| colorFabb LW-ASA, Natural, 1.75 mm, 650 g | pod, lids, camera mount, nacelle, coupons (M2.4) _Natural (off-white) matches white EPP + clear film. MatterHackers: https://www.matterhackers.com/store/l/colorfabb-lw-asa-filament-285mm-065kg/sk/MJFXVQ7G (pick 1.75 mm, Natural)_ | 2 | $45 | $90 | [MatterHackers / 3DJake](https://www.3djake.com/colorfabb/lw-asa-natural) |  | 1-2 wk; often low stock in US |
| TPU 95A, 1.75 mm, bright orange or yellow, 0.5-1 kg | TPU nose cap + spares (bright = easy to find after a landing) | 1 | $20 | $20 | [Amazon (Overture, Sunlu, eSun)](https://www.amazon.com/s?k=TPU+95A+1.75mm+orange) |  | 2 days |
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
| EPP foam, white, 1.9 lb/ft3 (1.5 lb ok), 1.5 in x 24 in x 48 in sheet | 2 panels (each ~30 x 13 in planform, 27 mm deep), fins, skid rails, spare panel, kerf + magnet tests _FoamByMail lists 1.5 lb white and 1.3 lb black; ask them for 1.9 lb. 1.5 lb is an acceptable fallback (about 20 g lighter, a little softer). Avoid 1.3 lb (M1.5: elevons and twist harder to hold). Boedeker XtremeEPP: https://www.boedeker.com/Product/XtremeEPP-1889_ | 2 | $40 | $80 | [FoamByMail / Boedeker](https://www.foambymail.com/polypropylene-foam.html) |  | 1-2 wk (oversize parcel) |
| Nichrome wire 0.3-0.4 mm (28-26 AWG), 30 ft | DIY 1 m bow for the PETG templates (panel cut is ~800 mm long) _Build guide: https://flitetest.com/articles/hotwire-bow-parts-list-and-build-instructions . Wood/PVC bow + a spring to keep the wire taut: ~$10 from a hardware store_ | 1 | $9 | $9 | [Amazon](https://www.amazon.com/s?k=nichrome+wire+28+awg) |  | 2 days |
| Bow parts: 1x2 lumber or PVC, compression spring, 2 eye bolts, alligator leads |  | 1 | $10 | $10 | Hardware store | ? | same day |
| Adjustable DC bench power supply 30 V 5-10 A | hot wire power, and current-limited first power-up of the FC/ESC later _If you already have one, skip_ | 1 | $45 | $45 | [Amazon](https://www.amazon.com/s?k=adjustable+DC+bench+power+supply+30V+10A) | ? | 2 days |
| Digital calipers, 150 mm, 0.01 mm | every fit check in M2.4 (tube ODs, bores, walls) _Stainless body, not plastic_ | 1 | $20 | $20 | [Amazon](https://www.amazon.com/s?k=digital+caliper+150mm+stainless) | ? | 2 days |
| Pocket scale 0.01 g / 200 g | C0 skin-cal coupons and weigh-in.csv | 1 | $12 | $12 | [Amazon](https://www.amazon.com/s?k=0.01g+digital+pocket+scale) | ? | 2 days |
| Digital luggage scale (to 40-50 kg) | fin tape pull (30 N) and panel magnet pull (19-50 N) | 1 | $10 | $10 | [Amazon](https://www.amazon.com/s?k=digital+luggage+scale) | ? | 2 days |
| Filament dryer (e.g. Creality Space Pi or Sunlu S4) | LW-ASA 4-6 h at 65 C and TPU 6 h at 50-55 C before printing _Skip if you have one or a food dehydrator that reaches 65 C_ | 1 | $45 | $45 | [Amazon](https://www.amazon.com/s?k=filament+dryer+70C) | ? | 2 days |
| Sandpaper assortment 120-400 + a 12-14 mm dowel | reaming bores, prepping ASA for epoxy | 1 | $8 | $8 | [Hardware store](https://www.amazon.com/s?k=sandpaper+assortment+120+400) | ? | same day |
| **Phase 1 total** | | | | **$481** ($299 if you own every '?' item) | | | |

## Phase 2: electronics, propulsion, camera

| Item | Why | Qty | ~Each | ~Total | Where | Own it? | Lead |
|---|---|---|---|---|---|---|---|
| SpeedyBee F405 WING APP flight controller | ArduPilot FC with PDB, current sensor, BECs (M2.5 layout uses its 52x32 mm board) _Not the 'Mini' version: the CAD is laid out for the full-size WING APP_ | 1 | $60 | $60 | [Progressive RC / RaceDayQuads](https://progressiverc.com/products/speedybee-f405-wing-app-flight-controller) |  | 3-5 days |
| Matek M10Q-5883 GPS + compass |  | 1 | $35 | $35 | [RaceDayQuads](https://www.racedayquads.com/products/matek-m10q-5883-gnss-compass) |  | 3-5 days |
| Matek ASPD-4525 digital airspeed sensor + pitot | required for the drag/stall correlation (VAL-1, VAL-3) _Comes with pitot tube and silicone line_ | 1 | $45 | $45 | [GetFPV](https://www.getfpv.com/matek-digital-airspeed-sensor-aspd-4525.html) |  | 3-5 days |
| RadioMaster RP2 V2 ELRS 2.4 GHz receiver |  | 1 | $20 | $20 | [GetFPV](https://www.getfpv.com/radios/receivers/radiomaster-rp2-v2-expresslrs-2-4ghz-nano-receiver-w-fixed-smt-antenna.html) |  | 3-5 days |
| Holybro Remote ID broadcast module (no case) | FAA Remote ID; powered and fed GPS by the FC (ArduPilot DroneCAN/serial) _Before buying: confirm it is on the FAA Declaration of Compliance list (FAADroneZone). It replaces M2.5's generic 35x25x12 mm envelope; check the size fits_ | 1 | $40 | $40 | [GetFPV](https://www.getfpv.com/planes/holybro-remote-id-module.html) |  | 1-3 wk (stock varies) |
| 5 V 3 A buck BEC (mini, 2-6S in) | Pi + camera on their own rail | 1 | $8 | $8 | [Amazon](https://www.amazon.com/s?k=5V+3A+UBEC+2-6S+mini) |  | 2 days |
| Emax ES08MD II 12 g digital metal-gear servo | elevons, lying on their side in the panels (M2.5); 1 spare | 3 | $12 | $36 | [ReadyMadeRC](https://www.readymaderc.com/products/details/emax-es08mdii-12g-digital-metal-gear-servo) |  | 3-5 days |
| Pushrod + clevis + nylon control horn set (1.2-1.5 mm steel) | elevon linkages, 12 mm horn behind the hinge | 1 | $8 | $8 | [Amazon / ReadyMadeRC](https://www.amazon.com/s?k=rc+pushrod+clevis+control+horn+kit) |  | 2 days |
| Servo extension leads, 300 mm (pack) | FC to the panel root plug, so panels still come off | 1 | $6 | $6 | [Amazon](https://www.amazon.com/s?k=300mm+servo+extension+lead) |  | 2 days |
| 40 A ESC (Hobbywing Skywalker 40A V2 or BLHeli_S 40A) | 40 A keeps it cool in the closed pod on a hot day | 1 | $25 | $25 | [Amazon / ReadyMadeRC](https://www.amazon.com/s?k=hobbywing+skywalker+40A+V2+ESC) |  | 2 days |
| 10x6 folding prop, 40 mm yoke + spinner (bore to match motor shaft) | blades fold for belly landings _Order after the motor arrives and you've measured the shaft_ | 1 | $12 | $12 | [Amazon / ReadyMadeRC](https://www.amazon.com/s?k=10x6+folding+prop+40mm+spinner) |  | 2 days |
| Spare 10x6 folding blades (pair) |  | 2 | $4 | $8 | [Amazon](https://www.amazon.com/s?k=10x6+folding+propeller+blades) |  | 2 days |
| 3S1P Molicel P45B 21700 Li-ion pack, XT60, ~100 mm leads | 49 Wh, the M1.5 design pack _Buy prebuilt unless you own a spot welder; loose cells are ~$7 each: https://www.18650batterystore.com/products/molicel-p45b . Never solder directly to cells_ | 1 | $45 | $45 | [GetFPV / RaceDayQuads / Progressive RC](https://www.amazon.com/s?k=3S1P+P45B+21700+pack+XT60) |  | 3-7 days (ground shipping only) |
| Raspberry Pi Zero 2 W | companion/camera computer _Without headers: solder short wires (lighter)_ | 1 | $15 | $15 | [PiShop.us / Adafruit / Micro Center](https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/) |  | 3-5 days |
| Raspberry Pi Camera Module 3 (standard lens, not Wide) | 3 cm/px at the planned altitude assumes the standard 66 deg lens | 1 | $25 | $25 | [SparkFun / PiShop.us](https://sparkfun.com/products/21331) |  | 3-5 days |
| Raspberry Pi camera cable Standard-Mini, 200 mm | M2.5: the 150 mm Zero ribbon is too short _Add it to the Pi order_ | 1 | $2 | $2 | [PiShop.us / Adafruit](https://www.amazon.com/s?k=raspberry+pi+camera+cable+standard+mini+200mm) |  | 3-5 days |
| microSD 32 GB high-endurance |  | 1 | $9 | $9 | [Amazon](https://www.amazon.com/s?k=32GB+high+endurance+microSD) | ? | 2 days |
| Pi Zero heatsink (stick-on) |  | 1 | $3 | $3 | [Amazon / PiShop.us](https://www.amazon.com/s?k=raspberry+pi+zero+heatsink) |  | 2 days |
| XT60 connector pairs (5-pack) | pack lead + PDB | 1 | $7 | $7 | [Amazon](https://www.amazon.com/s?k=XT60+connector+pairs) | ? | 2 days |
| 3.5 mm gold bullets + 16 AWG silicone wire (red/black, 2 m each) | 100 mm motor-lead extension (M2.5), plus general wiring | 1 | $14 | $14 | [Amazon](https://www.amazon.com/s?k=3.5mm+bullet+connectors+16AWG+silicone+wire) | ? | 2 days |
| Heat-shrink assortment + 26 AWG silicone hookup wire | BEC to Pi, FC trigger to Pi GPIO | 1 | $12 | $12 | [Amazon](https://www.amazon.com/s?k=heat+shrink+assortment+26awg+silicone+wire) | ? | 2 days |
| M2 nylon screw/standoff kit | Camera Module 3 (21 x 12.5 mm, M2) and Pi mounting | 1 | $9 | $9 | [Amazon](https://www.amazon.com/s?k=M2+nylon+standoff+screw+kit) | ? | 2 days |
| Soldering iron (e.g. Pinecil) + 60/40 or SAC solder + flux |  | 1 | $35 | $35 | [Amazon / Pine64](https://www.amazon.com/s?k=pinecil+soldering+iron) | ? | 2 days |
| Multimeter | checking BEC voltage, continuity, current draw | 1 | $20 | $20 | [Amazon](https://www.amazon.com/s?k=digital+multimeter) | ? | 2 days |
| **Phase 2 total** | | | | **$499** ($393 if you own every '?' item) | | | |

## Phase 3: finishing, flight gear and FAA

| Item | Why | Qty | ~Each | ~Total | Where | Own it? | Lead |
|---|---|---|---|---|---|---|---|
| Clear laminating film, 1.5-1.7 mil, ~15 ft x 25 in | skin over EPP panels and fins (clear over white EPP matches the natural pod) _Thinner = lighter; 1.5-1.7 mil is the usual EPP wing film_ | 15 | $1.25 | $18.75 | [WREKD (by the foot)](https://wrekd.com/products/laminating-film-by-the-foot-choose-your-thickness) |  | 3-5 days |
| Covering iron or old travel iron | applying the laminating film | 1 | $20 | $20 | [Amazon](https://www.amazon.com/s?k=rc+covering+iron) | ? | 2 days |
| Coloured vinyl/packing tape, black + fluorescent orange | orientation: dark underside, bright top (white wing is hard to read in the sky) | 1 | $8 | $8 | [Amazon](https://www.amazon.com/s?k=fluorescent+orange+vinyl+tape) |  | 2 days |
| Beacon Foam-Tac, 2 oz | EPP to EPP, EPP to ASA, horns, fin roots | 1 | $12 | $12 | [Motion RC](https://www.motionrc.com/products/beacon-foam-tac-glue-2oz-bc2foamtac) |  | 3-5 days |
| Medium CA + kicker | servos into pockets, general | 1 | $10 | $10 | [Amazon / hobby shop](https://www.amazon.com/s?k=medium+CA+glue+kicker) | ? | 2 days |
| Industrial hook-and-loop (velcro) tape 1 in | twin skid rails, battery pad | 1 | $8 | $8 | [Amazon](https://www.amazon.com/s?k=industrial+velcro+tape+1+inch) | ? | 2 days |
| Battery straps 200-250 mm (2-pack, rubberised) | holds the pack down onto the printed end stops | 1 | $6 | $6 | [Amazon](https://www.amazon.com/s?k=lipo+battery+strap+250mm+rubberized) |  | 2 days |
| HDPE sheet 1/32 in (0.8 mm) or a thin flexible cutting board | skid wear strips | 1 | $8 | $8 | [Amazon](https://www.amazon.com/s?k=HDPE+sheet+1%2F32) | ? | 2 days |
| RadioMaster Pocket ELRS transmitter | ELRS control link + telemetry _Skip if you already have an EdgeTX radio: an ELRS module (~$30-60) or its internal ELRS is enough. Needs 2 x 18650 cells_ | 1 | $70 | $70 | [Motion RC](https://motionrc.com/collections/radiomaster-rc-electronics/products/radiomaster-pocket-16-channel-elrs-transmitter-charcoal-hp0157-0054-m2) | ? | 3-5 days |
| 2 x 18650 cells for the Pocket |  | 1 | $12 | $12 | [18650BatteryStore](https://www.amazon.com/s?k=18650+battery+3000mAh+flat+top) | ? | 3-7 days |
| ToolkitRC M7AC charger (AC + DC in, Li-ion profile) | charges the 3S Li-ion pack at 4.2 V/cell with balance _Any balance charger with a Li-ion (LiIon 4.2 V) mode works; the AC version needs no separate supply_ | 1 | $70 | $70 | [AMain Hobbies](https://www.amainhobbies.com/toolkitrc-m7-ac-dc-battery-charger-6s-20a-300w-tlk-m7ac/p1445726) | ? | 3-5 days |
| LiPo-safe charging bag |  | 1 | $10 | $10 | [Amazon](https://www.amazon.com/s?k=lipo+safe+bag) | ? | 2 days |
| FAA recreational registration (FAADroneZone, 3 years) | number on the outside of the aircraft; add the Remote ID module serial | 1 | $5 | $5 | [FAA](https://faadronezone-access.faa.gov/) |  | instant |
| TRUST certificate | required for recreational flying; free online test | 1 | $0 | $0 | [FAA-approved test admin](https://www.faa.gov/uas/recreational_flyers/knowledge_test_updates) | ? | ~30 min |
| **Phase 3 total** | | | | **$258** ($50 if you own every '?' item) | | | |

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
