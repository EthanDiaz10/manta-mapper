# Manta Mapper requirements

Every requirement has an ID, a value (minimum and, where it applies, stretch),
and a way to check it. "Shall" means pass/fail; "should" is a goal.
The numbers the code uses live in [`config/mission.toml`](../config/mission.toml)
and `src/manta_mapper/requirements.py`, tagged with the same IDs.

Verification methods: **A** analysis (pipeline), **T** test (bench or flight),
**I** inspection, **D** demonstration.

**Current values are for design v6** (`config/mission_v6.toml`, frozen
2026-12-15). Where a requirement changed, the old value is kept in the row as
history. Summary of the changes since the first version (2026-11-25):

| What | First version | v6 (current) | Decided |
|---|---|---|---|
| Area per flight | 25 ha (stretch 50) | 50 ha minimum, **100 ha** target | M1.10, kept by Ethan 2026-12-07 |
| Landing reserve | 30 % (+25 % cushion) | **20 %** + 15 % energy margin | Ethan 2026-12-08 |
| Use case | mapping only | mapping + **stand-off fire observation** (prescribed burns, weed burns; no flight into plumes) | Ethan + advisor 2026-12-14 |
| Cameras | Pi Zero 2 W + Camera Module 3 | **Pi 4 + Camera Module 3** (colour mapping) + **AMD KR260 + IMX547** (on-board ML) | Ethan 2026-12-14 |
| Launch | hand launch, stall ≤ 9 m/s, ≤ 6 kg/m² | **bungee hi-start every flight**, stall ≤ 10 m/s, ≤ 8 kg/m² | Ethan 2026-12-14 |
| Recovery | belly landing on a skid | **net recovery** (skid kept as backup) | Ethan 2026-12-09 |
| Mass | ≤ 2.0 kg | 2.65 kg design, built ≤ 85 % of design; structure and propulsion sized for **3.5 kg** future add-ons | Ethan 2026-12-14 |
| Design method | optimizer picks the design | **layout first**, pipeline checks with chosen margins | Ethan 2026-12-08 |
| Map accuracy | tape-measured ground markers | resolution shown by measuring known objects; marker test optional | Ethan 2026-12-08 |

## 1. Mission (MIS)

| ID | Requirement | Minimum | Stretch | Verify |
|---|---|---|---|---|
| MIS-1 | Area mapped in one flight | 50 ha (was 25) | 100 ha (was 50) | A, then D (flight) |
| MIS-2 | Ground sample distance (GSD) at image centre | ≤ 3.0 cm/px | — | A, T (VAL-9) |
| MIS-2a | GSD is never relaxed to save the camera. If CAM-1 falls short, in order: (1) forward overlap 75 → 70 % (MIS-3 minimum), (2) Camera Module 3 Wide. A coarser GSD is not a fallback: with the standard lens, 4 cm/px needs 135 m, above REG-2 | 3.0 cm/px kept | — | A |
| MIS-3 | Photo overlap, forward / side | plan 75 % / 65 %; never below 70 % / 60 % | 80 % / 70 % | A, T (WebODM report) |
| MIS-3a | Camera orientation. Since M1.10 (and in v6) the long side is **across** the track ("landscape"): twice the swath, so fewer lines for 100 ha, at about 1 Hz. First version was portrait (long side along track, about half the trigger rate) | landscape | — | I |
| MIS-4 | Battery left on landing after the full mission incl. 4 min of launch, climb, transit and landing | ≥ 20 % of usable energy (was 30 %; Ethan 2026-12-08) | — | A, T (battery log) |
| MIS-4a | Battery sized for the **stretch** area (100 ha) with the MIS-4 reserve, × 1.15 energy margin (was 50 ha × 1.25). v6 predicted: 100 ha lands with 45 % (L/D 12) / 38 % (L/D 10) | ≥ 1.15 × predicted | — | A, T |
| MIS-4b | Design atmosphere: field elevation 1220 m (NMSU area, ~4000 ft MSL), ISA + 25 °C (~32 °C) | — | — | A |
| MIS-5 | Survey still meets MIS-2/3 in steady wind | 5 m/s | 7 m/s | A, T |
| MIS-6 | Products | orthomosaic, DSM, 3D model from WebODM | — | D |
| MIS-7 | Fully autonomous survey from launch climb-out to approach (ArduPilot AUTO) | yes | autonomous landing | D |
| MIS-8 | Stand-off fire observation (v6): the KR260 + IMX547 kit runs on-board ML on prescribed or weed burns, watching the perimeter and spread from outside the fire. No flight into the plume; crown fire is out of scope | yes | thermal camera add-on | D |

## 2. Regulations and operations (REG)

| ID | Requirement | Value | Verify |
|---|---|---|---|
| REG-1 | Fly under FAA recreational rules (49 USC 44809): FAA registration, TRUST certificate, CBO safety guidelines | yes | I |
| REG-2 | Max height | ≤ 400 ft (121.9 m) AGL; geofence ceiling set below it | A, I (fence params), T (log) |
| REG-3 | Visual line of sight for the whole flight | survey block within ~500 m of the pilot | A (plan), D |
| REG-4 | Broadcast Remote ID (standard RID or RID module) | yes | I |
| REG-5 | Failsafes: RC loss → RTL, low battery → RTL, geofence breach → RTL | configured and bench-tested | T (SITL + bench) |

## 3. Aircraft (AC)

| ID | Requirement | Value | Verify |
|---|---|---|---|
| AC-1 | Stall speed at design mass and forward CG in the MIS-4b design atmosphere | ≤ 10 m/s (hi-start; was ≤ 9 m/s for hand launch). v6: 9.76 m/s | A, T (VAL-3) |
| AC-2 | Wing loading | ≤ 8 kg/m² (hi-start; was ≤ 6 for hand launch) | A, I (weigh) |
| AC-3 | Mass | design 2.65 kg, as built ≤ 85 % of design (v6 built 2.22 kg glass); spar and propulsion sized for 3.5 kg (was ≤ 2.0 kg) | A, I |
| AC-4 | Configuration: tailless blended-wing-body, swept outer panels, drooped tip fins, pusher prop, outer-panel elevons, fixed-wing only | yes | I |
| AC-5 | Climb rate at full power | ≥ 2.5 m/s | A, T |
| AC-6 | Climb gradient right after hand launch at 1.2 Vs | ≥ 0.15 (8.5°) | A, T |
| AC-7 | Static margin at cruise CG | 5–10 % MAC | A, T (VAL-6) |
| AC-8 | Self-trimming: trims at cruise with elevon deflection | ≤ ±3° | A, T (log) |
| AC-9 | Airspeed window from 1.3 Vs up to the camera limit (CAM-1a rate × photo spacing − wind), with cruise inside it | ≥ 3 m/s wide | A |
| AC-10 | Structure: spar + skin carry launch, gust and landing loads | 4 g limit, 1.5 safety factor | A (FEA), T (wingtip load test) |
| AC-11 | Removable outer panels; replaceable nose, tips and skid | yes | I |
| AC-12 | Payload bay fits camera, Pi, battery with top hatch access. v6: KR260 deck over the pack, IMX547 + Camera Module 3 in the nose, spare add-on slot with 12 V and 5 V rails; placed layout first with 5 mm clearance | yes | A (`layout.py`), I (CAD) |
| AC-12a | The camera kit is a design input: its boxes, mass and power are sized into the pod (payload.py board-fit and floor checks), not checked afterwards (M1.8) | yes | A |
| AC-13 | Durability (written for belly landings; v6 recovers in a net, so this now applies to the backup belly landing): belly landings on the flying field (dirt, desert scrub) at up to 1.3 Vs needing nothing more than a replacement skid or wingtip. No repairs to the spar, centre pod or outer panels | ≥ 20 landings | T (landing log) |
| AC-14 | Launch method | bungee hi-start every flight, release ≥ 1.2 × stall (≥ 11.7 m/s) (was hand launch); catapult is a stretch goal for 3.5 kg | D, T (VAL-7) |
| AC-16 | Recovery | net recovery (Ethan 2026-12-09); belly skid kept as backup | D |
| AC-15 | Build tolerance: airfoils are judged as built, with a 1 mm blunt trailing edge and early boundary-layer transition (foam/printed surface, tape seams). The chosen sections pass the pitch-trim gate in that state, and CL_max is taken from the as-built polar | yes | A (`airfoils.py`) |

## 4. Camera (CAM)

| ID | Requirement | Value | Verify |
|---|---|---|---|
| CAM-1 | Pi 4 + Camera Module 3 (was Pi Zero 2 W) sustains full-resolution stills | ≥ 1.5 Hz for 40 min without dropped frames (2 Hz widens the AC-9 window past 3 m/s) | T (bench test, before first flight) |
| CAM-1a | The flight plan uses at most 70 % of the CAM-1 rate on the downwind leg (baseline needs 0.55 Hz at 14 m/s in 5 m/s wind) | ≤ 0.7 × CAM-1 | A |
| CAM-1b | Trigger by distance (ArduPilot `CAM_TRIGG_DIST`), not by time, so photo spacing holds on upwind and downwind legs | yes | I (params), T (log) |
| CAM-2 | Forward-motion blur at the downwind ground speed | ≤ 0.5 px (shutter ≤ 1/1300 s at 3 cm, 19 m/s) | A, T (inspect images) |
| CAM-3 | Every photo is geotagged from ArduPilot CAM messages | ≥ 99 % of photos | T |
| CAM-4 | Camera points straight down in cruise | within 3° | I, T (log pitch) |
| CAM-5 | Focus locked at infinity (autofocus off, `LensPosition` 0); no focus shift in a full-throttle shake test, else glue the lens (M1.9) | yes | T |
| CAM-6 | Each photo's trigger-to-exposure latency is logged, and positions are taken at TRIG time + latency (M1.9) | residual < 10 ms | T (bench, log) |
| CAM-7 | Rolling-shutter readout time measured (assumed 71 ms in M1.9) and given to ODM | measured | T (LED strobe) |

## 5. Design pipeline (PIPE)

| ID | Requirement | Verify |
|---|---|---|
| PIPE-1 | All code original (openvsp-scripts by prahaas123 is approach-only inspiration) | I |
| PIPE-2 | One mission file drives the whole pipeline; changing it re-sizes the aircraft | D |
| PIPE-3 | Fidelity ladder: NeuralFoil/XFOIL → AeroSandbox VLM → VSPAERO (top 2–3) → CFD (final) | D |
| PIPE-4 | Each rung agrees with the next within: CL_α 10 %, CD at cruise 20 %, neutral point 3 % MAC | A |
| PIPE-5 | Layout first: real parts placed by CG with a 3-D fit check before the wing is sized; the pipeline then checks the design with chosen margins (was: the design-to-cost optimizer picks the design; it is now a trade-study tool) | A |
| PIPE-6 | CAD is generated by script from the frozen design (CadQuery STEP since v6; Fusion 360 scripts for v1–v3.1), no hand-edited geometry in the source model | D |
| PIPE-7 | Tests pass in CI on every PR | I |

## 6. Validation targets (VAL): predicted vs measured

A target passes when the measured value falls inside the band around the
pipeline prediction for the as-built aircraft (as-built mass and CG).

| ID | Quantity | How it is measured | Pass if |
|---|---|---|---|
| VAL-1 | Drag polar (sink rate vs airspeed) | motor-off glides at 4+ speeds, airspeed sensor + baro | sink rate within 15 %; max L/D within 15 % |
| VAL-2 | Cruise power | battery current × voltage in steady level cruise | within 15 % |
| VAL-3 | Stall speed | slow-down at altitude, airspeed at break | within 1 m/s |
| VAL-4 | Mass and CG | scale, balance | mass within 10 % of weight build-up; CG within 5 mm |
| VAL-5 | Trim elevon deflection at cruise | log | within 2° |
| VAL-6 | Short-period mode (pitch doublets) | IMU pitch rate | frequency within 25 %, damping ratio within 0.1 |
| VAL-7 | Hi-start release speed and climb-out (was hand launch) | airspeed + GPS after release | speed ≥ 1.2 Vs; climb gradient within 25 % |
| VAL-8 | Coverage rate and endurance | log, flight plan | ha/min within 15 %; endurance within 15 % |
| VAL-9 | Achieved GSD | WebODM report | within 10 % of planned |
| VAL-10 | Dutch roll mode (yaw doublets, elevons only) | IMU yaw and roll rate | damping ratio ≥ 0.06 (VSPAERO pessimistic); compare with 0.095 (pipeline) |
| VAL-10 | Map accuracy (**optional, deferred**: Ethan 2026-12-08; marker gear not bought, absolute-accuracy claim dropped; VAL-9 shows resolution by measuring objects of known size in the map) | tape-measured distances between ≥ 5 ground markers vs map | every distance within 2 × GSD |
| VAL-11 | Trigger rate | photo count and timestamps | no gaps > 1.5 × planned interval |

## 7. Budget (BUD)

| ID | Requirement | Value |
|---|---|---|
| BUD-1 | Project cost | tracked in [bom.md](bom.md) (rev 7): parts + shipping + Las Cruces tax, no contingency (Ethan 2026-12-08); first target was $450–600 for aircraft hardware |
| BUD-2 | Software | not a cost item (university licences, incl. Ansys) |

## Open items

- CAM-1 bench test on the Pi 4: if below 1.5 Hz, apply MIS-2a.
- KR260 + IMX547: weigh, log 12 V power while running a model, hot-box test with the ducted hatch (the kit is rated 0–35 °C).
- Hi-start release speed on the printed test build (AC-14, VAL-7).
- Airframe materials: printed LW-ASA pod + EPP panels for the test build; vacuum-bagged glass over XPS 250 + molded glass pod for the flight build ([composites.md](composites.md)).
- Possible extra: export the pipeline model to ArduPilot SITL.
