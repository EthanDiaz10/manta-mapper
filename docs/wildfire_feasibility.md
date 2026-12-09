# Wildfire mapping and sensing: feasibility and trade study (M4.0)

Status: **study only, 2026-12-09.** Nothing in the v5 design changes. This answers the questions from Ethan's
meeting with the research professor: can a small BWB fly in fire turbulence, which sensors could it carry, what
extra mass does to the wing and the launch, how to launch and recover it in a forest, who uses mapping (NMSU CR-708),
what a scale wind-tunnel model should measure, and what the optimizer actually does.

## Bottom line

**Make it a future variant, not a change to the current scope.** v5 is a hand-launched 1.8 kg mapper. A useful fire
sensor package weighs about 0.3-1 kg. With the hand-launch stall held, the aircraft grows fast (a 1.8 m wing turns into
a 2.2-2.9 m, 2.6-4.6 kg aircraft). Fire work also needs a catapult or VTOL, net or VTOL recovery, and a government
partner to fly inside a fire TFR at all. That is a second aircraft and a second program.

**Two pieces fit the current scope now, at almost no mass or cost:**

1. **The aircraft as a turbulence sensor.** It needs no new hardware: the IMU, GPS and pitot already fly. An
   estimator run on the flight logs gives vertical wind and gusts. A 2.2 kg fixed wing measured 6-10 m/s plume
   updrafts this way over a prescribed grass fire (Shawon et al., AIAA SciTech 2025). This links straight to the
   validation plan (VAL-10 yaw doublets, drag polar) and adds novelty to the current aircraft.
2. **A 10-30 g weather pod** (temperature, humidity, pressure, optional PM2.5 at ~26 g) in the clean nose air ahead of
   the pusher prop. v5 can take about **75 g** of extra built mass before the stall reaches the 8.8 m/s hand-launch
   limit (the 0.2 m/s robust margin would be used up). That fits this pod and nothing heavier.

The realistic next step for fire data is **prescribed burns** (NMSU, BLM or Forest Service partners). Those burns can
get a TFR the partner controls. Wildfires cannot, for a private aircraft.

## 1. What the optimizer does, and why it no longer limits the design

The professor asked for the optimizer's x and y. Here they are.

- **x, the design variables (11):** span (1.30-2.40 m), outer-panel root chord, taper, LE sweep, washout, dihedral,
  tip-fin length, fin droop, pod chord, pod half-width, pod thickness (x MH 78).
- **Fixed inputs (the mission):** survey area and GSD, overlaps, field elevation and the hot design day, landing
  reserve and energy margin, design mass, camera kit, propulsion catalogue, build method.
- **y, the objective:** minimise **parts cost + $100/kg x as-built mass** ("lowest cost, lightest").
- **Constraints (about 25):** stall at the forward CG <= the hand-launch limit; centre stalls before the tips;
  elevon left at the stall; cruise trim; camera pitch at cruise; Dutch roll damping >= 0.08; short-period damping;
  spiral doubling >= 12 s; weathercock stability; wing loading <= 6 kg/m^2; airspeed window for the camera trigger;
  propulsion (100 ha energy with reserve and margin, hot-day thrust, cell and motor current); payload fit; spar depth;
  fin and tip ground clearance; CG room for the pack; as-built <= 85 % of design mass.
- **Method:** AeroSandbox vortex lattice + NeuralFoil section polars, a coarse/fine multi-fidelity correction, a
  Latin-hypercube screen, then COBYLA polish. VSPAERO and CFD check the finalists.

**Does it limit what we can fly?** The geometry does not. The physics does. A BWB with a 1.8 m span and a 1.8 kg
design mass can only carry so much at a hand-launch stall, whoever picks the numbers. What did limit you was the
**old process**: the optimizer pushed every constraint to its edge on simplified checks (v4 stall 8.78/8.8, mass 18 g
under the cap). That is why v5 went layout-first, with the analysis as a checking and trade tool. Your instinct is right.

**How to use it from here:** treat each mission as a set of inputs and ask the tools what aircraft it implies. Section 3
below is exactly that: payload mass and launch method in, wing size, mass and stall out. Keep one config set per
mission (mapper = `mission_v5.toml`, a fire variant = a new file) so both stay reproducible side by side.

## 2. Can a small BWB fly in fire turbulence?

**Short answer: low-intensity plumes yes, with care; crown-fire plumes no (no small UAS should).**

What the data say:

| Fire type | Updraft | Source |
|---|---|---|
| Prescribed tallgrass burn, 115 m AGL, 2.2 kg fixed-wing UAS (ArduPlane) | 6-10 m/s peak, a down-up-down swing of ~10 m/s in 5-15 s | Shawon et al., AIAA SciTech 2025 |
| Same flights: aircraft response | AoA change 10-11 deg, sideslip 16-22 deg, ~2 g, roll rate 60 deg/s, height +-10 m, **no loss of control** | same |
| Rotating pyroconvective plume (Langdon Mtn burn, Utah 2019) | 15-30 m/s typical, ~35 m/s peak, 13-15 m/s rotation, top ~7 km AGL | Clements et al., Int. J. Wildland Fire WF23045 |

What that means for v5 (Pratt gust formula, v5 wing, CL_alpha ~4.6/rad, 1220 m on the hot day):

| Gust | at 14 m/s cruise | at 18 m/s |
|---|---|---|
| 5 m/s | +2.0 g asked, stall caps at 2.7 g: rides it | +2.6 g, cap 4.4 g |
| 10 m/s (plume core) | +4.1 g asked, **wing stalls first at ~2.7 g** | +5.3 g asked, stalls at ~4.4 g |

- **Structure is fine.** The spar was sized for a 7.6 m/s gust at 20 m/s (+5.7 g at 1.5 kg) with a 1.5 factor and
  a robust 0.8 usage cap. A 10 m/s plume at cruise stalls the wing before it can overload it.
- **The risk is upset, not breakage.** A sharp 10 m/s updraft is a 35 deg AoA step at 14 m/s. The wing stalls briefly,
  then a downdraft follows. A tailless wing has low pitch damping and its elevons do both pitch and roll. If a gust
  needs full pitch and full roll at once, the mixer saturates. Mitigations: fly faster through plume areas (18 m/s
  roughly doubles the stall margin), keep 10 % static margin, give ArduPilot generous throw limits, and cross plumes
  with altitude margin, never along them.
- **A heavier, faster variant rides turbulence better.** At 3.2 kg on the same wing the gust response per m/s falls
  by about 30 %. So the catapult variant in section 3 is also the better turbulence aircraft.
- **Heat:** plume air is hotter and thinner, which raises the stall a few percent. XPS cores soften around 75 C and
  Li-ion cells stop at ~60 C. Stay out of the hot core and log the pack temperature.
- **Smoke and ash:** RGB mapping is useless in thick smoke. LWIR thermal sees through it. Ash can block the pitot (fit
  a drain and a heated or shielded tip) and gets into the motor (the pusher sits in the wake, which helps).
- **Speed and altitude:** at 92 m AGL the 400 ft ceiling leaves little room above a plume that lifts you 10 m in seconds.

**Testable claim for the portfolio:** "the aircraft measures the wind it flies through." It costs nothing on v5 and can
be shown on calm-day thermals at NMSU long before any fire.

## 3. Rules and how real fire UAS operate

- **Wildfires get TFRs (14 CFR 91.137).** Only aircraft working the fire may fly inside. In 2025 the Interior
  Department logged **53 drone incursions** on wildfires, 44 of them interfering with firefighting aircraft; fire bosses
  ground air tankers until a drone is clear. A private or university aircraft cannot just fly over a wildfire.
- **Who does fly:** the interagency fire UAS program (Forest Service + Interior) as public aircraft, inside the TFR,
  coordinated with the Air Tactical Group Supervisor. FAA Reauthorization 2024 Sec. 910 asks the FAA to speed up
  emergency airspace access.
- **What they fly:** FY24 Forest Service: 17,255 flights, ~4,500 h. Top missions: wildfire infrared imagery
  (1,092 h), prescribed-fire aerial ignition (550 h), ignition on wildfires (305 h). The fleet is **multirotors**
  (Alta X heavy-lift quad, Anafi USA, Switchblade tricopter); average flights ~16 min. Interior also bought up to 50
  **VTOL fixed-wing** aircraft (under 10 lb, ~5 ft span, 25 kt wind limit) for long missions, flying beyond visual line
  of sight inside TFRs and in smoke that grounded crewed aircraft.
- **What that means for us:** the market gap is **endurance + coverage** (a fixed wing does 45-60 min against a
  quad's ~16 min), and the entry point is **prescribed burns** with an agency partner. Persistent real-time fire
  monitoring is a strong pitch for a *future* version, flown by or with a public operator.

## 4. Sensor payload menu (rough, for planning)

| Sensor | What it gives | Mass | Power | Cost | Fits v5? |
|---|---|---|---|---|---|
| Aircraft-as-sensor (IMU + GPS + pitot + estimator) | vertical wind, gusts, turbulence intensity | 0 g (+~20 g for AoA/sideslip vanes) | 0 | $0-150 | **Yes** |
| Weather pod: T/RH/p (e.g. SHT45 + BME280, aspirated shield in the nose) | temperature, humidity, pressure profiles | 10-20 g | <0.1 W | $30-80 | **Yes** |
| PM2.5/PM10 (Sensirion SPS30) | smoke particulate mass | ~26 g | ~0.3 W | ~$50 | Yes (uses ~1/3 of the 75 g) |
| Optical particle counter (Alphasense OPC-N3, 0.35-40 um, 5.5 L/min) | size-resolved particles | ~105 g (est.) | ~1 W | ~$500 (est.) | No (over 75 g) |
| Gas pack: CO2 NDIR (SCD41) + CO, NO2 electrochemical + front end | combustion gases | 50-150 g | 0.3-1 W | $200-600 | Only the CO2 chip |
| Thermal low-res (radiometric 160x120 Lepton class) | hot spots, fire edge at low resolution | ~5-15 g with board | 0.2 W | $250-450 | Yes, as a demo |
| Thermal radiometric 640x512 (Boson+ class) + lens | fire perimeter maps through smoke | 30-60 g + interface | ~1 W | $3-7k | Mass yes, budget no |
| Event camera (Prophesee GenX320 for Pi 5) | fast flame-front motion, flicker, very low data rate | ~10 g (est.) | <0.05 W | quote only | Mass yes; research topic |
| Mapping LiDAR (Livox Mid-360) | canopy height, fuel structure | 265 g | 6.5 W | ~$750 | No |
| 3-D wind probe (5-hole) | in-situ 3-D wind vector | 50-100 g | ~0.2 W | $300 DIY to $5k | Borderline |
| Laser optical depth / aerosol lidar | smoke column optical depth | multi-kg (lidar) or a sky-facing photometer ~30 g | 1-30 W | $10k+ for lidar | No (a lidar is a different aircraft class) |
| AMD KR260 + IMX547 (global shutter, 5.1 MP, up to 120 fps) | edge AI, rolling-shutter-free mapping | ~300-450 g with cooling (est., weigh it) | 10-15 W at 12 V | ordered | Bench only for v5 |

Notes: "est." means a planning guess; weigh each part before it enters the weights model. The pusher BWB is a good
sensing platform because the nose sees clean air ahead of the prop. On "laser optical depth": aerosol optical depth is
normally measured from the ground (sun photometers) or by lidar. On this aircraft class, the practical forms are an
in-situ particle counter or nephelometer, or a laser path between the aircraft and a ground station.

**About the professor's AMD parts:** SK-KR260-G is the Kria KR260 Robotics Starter Kit. HW-IMX547M-SK looks like the
**monochrome** IMX547 camera kit (AMD lists a colour version as HW-IMX547C-SK; please confirm on the box). A global
shutter removes v5's biggest image risk (rolling-shutter smear). Monochrome still works for photogrammetry, but it gives
no colour orthomosaic. AMD's 10GigE Vision example app supports only the monochrome sensor. It stays a bench comparison
for v5 (CAM-1 trigger-rate and blur tests against the Pi 5).

## 5. What added payload does to the aircraft (repo tools)

`tools/wildfire_payload_sweep.py`, calibrated on v5 with `weights.build_up` (structure mass ~ k^2.3 under a uniform
scale k, solid XPS cores) and spot-checked with `aero.stall`: the same wing at 3.22 kg gives 11.34 m/s in the full
stall model against 11.48 in the sweep, and k 1.2 at 2.59 kg gives 8.56 against 8.58. Design mass = as-built / 0.80 (v5 ratio).

| Sensor payload | v5 wing as is, 100 ha kept: design mass / **stall** | Hand launch (stall held at 8.58 m/s), battery not grown: span / design mass | Catapult (stall 11.5 m/s), 100 ha kept: span / design mass |
|---|---|---|---|
| 0 | 1.80 kg / **8.58 m/s** | 1.80 m / 1.80 kg | (could shrink) |
| 0.15 kg | 2.09 kg / **9.2** | 1.99 m / 2.19 kg | 1.14 m / 1.29 kg |
| 0.30 kg | 2.37 kg / **9.9** | 2.16 m / 2.59 kg | 1.32 m / 1.75 kg |
| 0.50 kg | 2.75 kg / **10.6** | 2.38 m / 3.14 kg | 1.55 m / 2.39 kg |
| 0.75 kg | 3.23 kg / **11.5** | 2.64 m / 3.86 kg | **1.80 m / 3.22 kg (the v5 wing)** |
| 1.00 kg | 3.70 kg / **12.3** | 2.88 m / 4.61 kg | 2.02 m / 4.07 kg |
| 1.50 kg | 4.65 kg / **13.8** | 3.34 m / 6.18 kg | 2.42 m / 5.84 kg |

What this shows:

- **Hand launch and heavy sensors do not mix.** v5 has ~75 g of payload room before the 8.8 m/s limit. Holding the
  hand-launch stall *and* 100 ha does not close at all past ~0.15 kg with this build method: each kilo of wing needs
  more structure and battery, which need more wing (the "Hand launch, battery not grown" column gives up survey area
  instead, roughly 1.8/design mass x 100 ha). Hand launching a 2.4 m, 3 kg wing is also not a robust plan.
- **A catapult changes everything.** With the stall allowed up to 11.5 m/s (release ~15 m/s), **the v5-size 1.80 m
  wing carries ~0.75 kg of sensors and still does 100 ha.** That is the natural fire variant: same planform and tooling,
  thicker spar, catapult, net or skid recovery.
- **Knock-on checks for that variant:** wing loading becomes 7.2 kg/m^2 (the 6 kg/m^2 AC-2 cap was a hand-launch
  rule and would be dropped). Cruise rises to ~18-19 m/s, above the **15.4 m/s** camera trigger limit of the Pi 5 plan.
  A faster global-shutter camera (the IMX547) or portrait/altitude changes fix that. The spar, sleeves and launch
  hook need resizing for ~3.2 kg (~+50-100 g, not in the table). Dutch roll and spiral need a fresh check.
- **Caveats:** this is a first-order sweep (uniform scaling, structure exponent fitted over k = 1.0-1.2, propulsion
  mass proportional). It is good for direction and for sizing the question, not for a design. A real variant goes
  through the layout tool and the full checks like v5 did.

## 6. Launch and recovery in a forest

**Launch**

| Method | Fits | Notes |
|---|---|---|
| Hand launch | v5 only (<= ~1.9 kg design) | Needs a clear run-up; poor in forest |
| Bungee hi-start | v5 backup (~$40) | Needs a field |
| **Rail catapult (bungee or pneumatic)** | Fire variant, 2.5-4 kg | Release 1.3 x stall ~ 15 m/s. ~300 J at 2.6 kg. A 2.3 m stroke averages ~5 g. Truck- or road-mounted, so it works from a fire road. Was already the original project plan |
| Tower or altitude drop (e.g. 30 m / 100 ft) | Possible, not recommended | Free fall to 1.3 x stall needs ~6-12 m ideal, **~15-35 m with the pull-out**. 30 m works on paper but leaves no margin, needs a tower you are allowed to use, puts trees and wind shear right where the aircraft is slowest, and dropping from a structure is hard to get approved. A catapult on a road is simpler |
| VTOL hybrid (quadplane) | What Interior chose | Best for forest, but +25-35 % mass and a different aircraft. Out of BWB-mapper scope |

**Recovery**

- **Net capture works well for this layout.** No nose prop, no tail, no landing gear to snag; the folding pusher must be
  stopped (motor kill on final; v5's folding 10x7 already folds back). Approach at ~1.3 x stall: 11 m/s for v5, ~15 m/s
  for the variant. Stopping in ~2.5 m of net stretch is ~2.5 g (v5) to ~4.6 g (variant), gentler than a belly
  landing on rocks. Size the net to the autoland accuracy: ~6 x 6 m with plain GPS (+-2-3 m), ~3 x 3 m with RTK.
  ArduPlane can fly a fixed approach line to a net; the real test is repeatability.
- **Design asks if a net is chosen:** smooth leading edges (hatch lips, Remote ID and GPS flush), fins that break away
  (already 20 N), a nose cap that tolerates a cable strike, and the pitot placed where the net cannot snap it.
- **Belly landing stays** for open rangeland, which is where the mapper mission lives.

## 7. NMSU circular CR-708: who uses mapping, and why

CR-708 is "Drone Use for Rangeland Monitoring and Assessment" by Casey Spackman (NMSU Extension Range Management
Specialist, Sept 2024). It is about **rangeland, not crops**:

- **Why:** ground surveys are labour-heavy over large areas; drones give faster, repeatable monitoring that
  *complements* ground checks.
- **What they map:** change over time, bare ground (erosion or grazing pressure), areas of low or high vegetation that
  need management; orthomosaics, vegetation indices (NDVI, EVI, SAVI) and prescription maps.
- **Payloads it ranks:** RGB (cheap, easy) -> multispectral -> hyperspectral (expensive) -> LiDAR for 3-D vegetation.
- **Rules:** VLOS under Part 107, B4UFLY planning.

This backs the users already in `docs/users_novelty.md` (NMSU Extension rangeland as primary user, USDA-ARS Jornada).
It also points at the cheapest upgrade with a clear user: **a multispectral (NDVI) option** on the mapper. That is a
better near-term payload bet than fire sensors. A good follow-up is a short call with the CR-708 author on acreage per
ranch, revisit interval and which indices they use.

## 8. Scale wind-tunnel model: what to measure

Make the model from the same recipe (scaled CadQuery/STL). Measure what the analysis is least sure of:

1. **Lift curve and stall** with elevons at 0, +-5, +-10 deg: CL_max, stall angle and **where the stall starts**
   (tufts or oil flow; the design wants it inboard first).
2. **Pitching moment vs alpha:** neutral point (VLM, VSPAERO and CFD differ by ~12 mm), self-trim, elevon pitch power.
3. **Lateral-directional:** Cn_beta and Cl_beta in sideslip +-10 deg with and without the drooped fins (the open
   Dutch-roll item, DR ~0.08).
4. **Drag polar** for the L/D 10-17 spread that sets the battery margin.
5. **Gust/plume response (if the tunnel can):** pitching or plunging the model, or a gust vane, to measure the
   lift response to a sudden AoA step. That ties directly to the fire question.
6. **Reynolds number:** full-scale chord Re is ~2-3 x 10^5. A half-scale model at the same speed halves Re; run as
   fast as the tunnel allows and note the Re for each result, because low-Re stall differs.

## 9. The professor's material order vs the current BOM

The professor ordered from the first BOM. Since then the BOM changed: Pi 5 only (not Pi Zero/Pi 4), v4 then v5
propulsion (X2814 900KV, folding 10x7, 4S1P Molicel P45B instead of X2216 / 3S packs), two EPP sheets for the bigger
wing, survey markers dropped, SiK telemetry and spares added. **Next step: share the order list** and it can be marked
line by line as still needed, superseded or missing against BOM rev 6.

## Recommendation

1. **Keep v5 as is** and finish it: VSPAERO done, freeze, CAD, EPP test build.
2. **Add the two cheap pieces to v5's validation plan now:** aircraft-as-turbulence-sensor logging/estimator and a
   <= 30 g nose weather pod (stays inside the ~75 g allowance).
3. **Write the fire variant as a future-work section** for the portfolio and the professor: same 1.80 m planform at
   ~3.2 kg, catapult, net recovery, ~0.75 kg sensor bay, global-shutter or thermal camera, flown on prescribed burns
   with an agency partner. The sweep above is its first sizing.
4. **Use the wind-tunnel model** to close v5's open items (NP, Dutch roll, stall pattern) first, and add the gust test
   if possible.

## Sources

- Shawon, Chao, Rhudy et al., "Vertical wind velocity estimation during UAS fire plume encounter", AIAA SciTech 2025:
  https://pure.psu.edu/en/publications/vertical-wind-velocity-estimation-during-uas-fire-plume-encounter/ ,
  full text https://par.nsf.gov/servlets/purl/10638504
- Observations of a rotating pyroconvective plume (Langdon Mountain, 2019), Int. J. Wildland Fire WF23045:
  https://publish.csiro.au/wf/fulltext/WF23045
- FAA, UAS in Wildfire Response: https://www.faa.gov/uas/public_safety_gov/uas-wildfire-response
- Interior, No drone zone near wildfires: https://www.doi.gov/wildlandfireservice/no-drone-zone-near-wildfires
- USDA Forest Service FY24 UAS report: https://www.fs.usda.gov/sites/default/files/FY24-FS-UAS-Report.pdf
- Interior VTOL fixed-wing sUAS: https://www.doi.gov/pressreleases/interior-expands-capabilities-vertical-take-and-landing-fixed-wing-small-unmanned
- NMSU CR-708: https://pubs.nmsu.edu/_circulars/CR708/index.html
- AMD IMX547 camera kit: https://www.amd.com/en/products/system-on-modules/kria/k26/kr260-robotics-starter-kit/imx547-camera-kit-color.html
- Livox Mid-360 specs: https://www.livoxtech.com/mid-360/specs ; Alphasense OPC-N3: https://www.alphasense.com/products/view-by-target-gas/opc-n3 ;
  Prophesee GenX320 for Pi 5: https://www.cnx-software.com/2025/08/27/prophesee-starter-kit-genx320-camera-for-raspberry-pi-5-enables-low-latency-event-detection/ ;
  Teledyne FLIR Boson+ pricing: https://www.oemcameras.com/?p=23994

## 10. Dual use: one airframe, two setups (M4.1)

Ethan's decision (2026-12-08): make the wildfire case work. Use **one airframe with two setups**, and leave the span
open rather than holding v5's 1.80 m. Every limit is a number in a config file that the designer sets. The tools report
what each choice costs.

- **Mapper setup:** `config/mission_v5.toml`. Hand launch, 1.8 kg design (the 85 % as-built rule applies), Pi 5 nose,
  4S1P pack, belly landing.
- **Fire setup:** `config/mission_fire.toml`. Catapult launch (stall limit 11.5 m/s, sized at 11.0 m/s), cruise 18 m/s,
  a 2 Hz global-shutter camera, a sensor nose, 4S2P pack, net recovery, and a 10 m/s plume gust at 20 m/s.
- **What carries over:** the pod (same parts) and the outer-panel shape. The span trade below scales the panels
  (span, root chord and fin length grow with span / 1.80 m).

Run: `python tools/dual_use_span_trade.py <span>`, one process per span. It uses the full analysis chain
(`optimize.evaluate`, full VLM), plus `structures.run` at the fire mass. Raw output is in `docs/dual_use/`.

| Span | Mapper stall at 1.8 kg (model) | Mapper Dutch roll | Fire design mass (stall ~10.9 m/s) | **Sensor room** | Fire propulsion | Fire Dutch roll | Spar at fire mass |
|---|---|---|---|---|---|---|---|
| 1.80 m (v5) | 8.72 m/s | 0.082 | 2.87 kg | **0.60 kg** | X2820 920KV, 11x6, 4S2P 50S: passes | 0.065 | v5 tubes pass (0.64 of allowable) |
| **2.00 m** | **7.85 m/s** | 0.088 | 3.53 kg | **1.06 kg** | X2820 920KV, 11x7, 4S2P P45B: passes | 0.066 | 14x12 > 12x10 > 10x8, 117 g: passes |
| 2.20 m | 7.53 m/s | 0.094 | 3.84 kg | 1.18 kg | X2820 920KV, 12x6, 4S2P: passes | 0.069 | no stock tube set passes |
| 2.40 m | 7.26 m/s | 0.101 | 4.14 kg | 1.33 kg | fails one check | 0.071 | no stock tube set passes; tip-strike bank fails |

Sensor room = 85 % of the fire design mass minus the fire build's as-built mass without sensors. The mapper's as-built
mass grows with span (1.47 / 1.56 / 1.66 / 1.82 kg). Under the 85 % rule its design mass becomes ~1.84 kg at 2.0 m,
which still stalls at ~7.9 m/s.

**Pick: 2.0 m.** It gives the fire setup ~1.0 kg of sensor room, enough for the turbulence, weather, particulate, gas and
thermal set in section 4. It also gives the mapper ~0.9 m/s more hand-launch margin than v5, which fits the
robust-margin rule. Its spar is still a stock pultruded set. Going to 2.2 m adds only ~0.16 kg of room but needs a
custom spar. 2.0 m costs ~90 g on the mapper and is bigger to carry: that trades against the earlier "smaller plane"
wish.

**Still open in the fire setup (fixable, not stoppers):**

1. **Dutch roll 0.065-0.07** against 0.08, from the higher speed and weight. The tip fins are already swap parts, so the
   fire setup gets larger fins, an ArduPilot yaw damper, or both. Re-check in VSPAERO.
2. **Cruise elevon at the aft CG (SM 5 %) is 3.5-3.8 deg** against 3 deg. The mapper shows the same 3.6 deg in the raw
   full model at 1.80 m, so it is a shared trim item. Fix it with reflex or washout, or narrow the aft CG limit.
3. **Camera wedge per nose:** the fire setup cruises at a different pitch, so its nose carries its own camera wedge.
4. **X2820 920KV data** (138 g, 52 A, 28 mOhm) are from the seller's page (ReadyMadeRC, $34.99, checked 2026-12-09). The 2.2/2.4 m rows were run with earlier typical values; re-run them if those spans come back.
5. **Mass growth of the sensors themselves** is inside the 1.0 kg room. Weigh the real parts as they are chosen.

**Changes this needed in the tools (M4.1):**
- `propulsion.py`: catalogue `m41` (2820-class motors, 12-13 in folding props, 4S2P packs, 80 A ESC). The energy check
  no longer crashes when a heavy set cannot climb (it reports the mission as impossible). The best-climb search now
  reaches 1.6 x stall for catapult-class stalls.
- `config/mission_fire.toml`: the fire mission as inputs, kept side by side with `mission_v5.toml`.
- Next step for the tools: a two-setup check that evaluates both missions on one geometry and reports the worse of
  each check, the same way "printed and glass both pass" works today.
