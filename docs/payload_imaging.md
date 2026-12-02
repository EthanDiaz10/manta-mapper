# M1.8 / M1.9: room for bigger cameras, and the imaging margin

The advisor review of the one-pager and BOM (2026-12-02) raised two groups of
questions that are really one: *is the camera good enough, and is there room
for a better one?* This milestone answers both with the pipeline itself.

* **M1.8, payload-driven centre body** ([payload.py](../src/manta_mapper/payload.py)).
  The camera computer is now a design input. Its size, mass and power feed
  the fit checks, the weight and CG build-up and the mission energy. The
  centre-body thickness is a new design setting. A sweep runs the full M1.6
  chain at each kit × thickness point.
* **M1.9, imaging margin** ([imaging.py](../src/manta_mapper/imaging.py)).
  It covers the resolution margin, focus and exposure, Dutch roll in
  turbulence with the autopilot loop closed, coverage up to the
  visual-line-of-sight limit, and the weight margin at 1.5 kg.
* **Camera service and bench test** ([tools/pi/camera_trigger.py](../tools/pi/camera_trigger.py)).
  It handles fixed focus, a fixed shutter, ArduPilot distance triggering,
  per-photo latency logging and the feedback pin. It has not been tested on
  hardware yet: the CAM-1 bench test is how it gets proven.

Reports: [payload_report.txt](payload_report.txt), [imaging_report.txt](imaging_report.txt).
Earlier designs are untouched. With the default settings (Pi Zero kit, MH 78
centre body, no radio) every M1.6b number comes out identical. A test pins
this.

## Answers to the review, in one table

| Review point | Short answer | Section |
|---|---|---|
| Resolution budget is tight; flying above 330 ft kills it | True. 3.0 cm/px needs ≤ 101.6 m (333 ft) AGL. Plan at **92 m** so that 5 m of altitude-hold error plus 5 m of terrain still gives ≤ 3.0 cm. That costs **+11 % flight path**. At the 400 ft ceiling the GSD is 3.6 cm | [1](#1-resolution-margin) |
| Kill autofocus, glue the lens at infinity | Yes. Lock focus at infinity in software (hyperfocal is 4.5 m, so 100 m is sharp). Shake-test it, and glue it if the focus moves | [2](#2-focus-and-exposure) |
| Timing control: does ArduPilot do this? | Yes. It triggers by distance (`CAM1_TRIGG_DIST`), logs a TRIG message per trigger and a CAM message per feedback pulse. Our script also logs each photo's exposure time against its trigger, so every photo gets the position at its real exposure time | [3](#3-trigger-timing-and-geotags) |
| Pi Zero at full resolution feels risky; buy a Pi 4/5 and test both | Agreed. The Zero needs 0.55 Hz and is unproven at 4608 × 2592. A Pi 5 also makes landscape (~1 Hz) possible, which **nearly doubles coverage**. Buy both and run the same bench script on each | [4](#4-compute-pi-zero-2-w-vs-pi-5) |
| Did we trade image quality for breakaway tips? | **Not measurably.** Bare-airframe Dutch roll damping of 0.06 against 0.095 changes the 3-sigma yaw rate by about 15 %, and leaves the roll rate (the biggest source of image smear) unchanged. Two things matter more: the **autopilot roll tune** (a stiff bank loop can leave this wing's yaw wag undamped) and the **rolling shutter** | [5](#5-dutch-roll-turbulence-and-the-pictures) |
| Raise coverage to the VLOS limit | Pi 5 + landscape: **~94 ha on today's pack**. 100 ha or more with every energy margin kept needs a 3S2P pack (196 ha planning), which puts the aircraft at the 1.5 kg hand-launch ceiling | [6](#6-coverage-up-to-the-vlos-limit) |
| Weight margin; analyse at 1.5 kg | Every aero, stall and propulsion check has always run at 1.5 kg. Margin: **192 g against the CAD mass (13 %)**, 311 g against the weights model. This wing's hand-launch ceiling is **1.52 to 1.59 kg** | [7](#7-weight-margin) |
| The AMD kit will need more room | It does, and it changes the aircraft. The pipeline now takes the payload as an input, and a **thicker centre body (20–23 %)** costs only ~2 % of L/D. At +320 g and +10 W (assumed until weighed), though, the AMD kit makes this a 1.8 kg aircraft: a bigger wing or the catapult. A Pi 5 needs the thicker body plus a ~1.7 kg design | [8](#8-room-for-bigger-payloads-m18) |

## 1. Resolution margin

GSD = altitude × pixel pitch / focal length. The Camera Module 3 standard lens
gives 295 µrad per pixel:

| Plan | Altitude | GSD nominal | GSD worst case | Flight path | Photos |
|---|---|---|---|---|---|
| 3.0 cm nominal (plan until now) | 101.6 m (333 ft) | 3.00 cm | 3.30 cm | 0.460 km/ha | 11.9 /ha |
| **3.0 cm worst case (recommended)** | **91.6 m (300 ft)** | 2.70 cm | **3.00 cm** | 0.513 km/ha (+11 %) | 14.4 /ha |
| 400 ft ceiling | 121.9 m | 3.60 cm | 3.90 cm | 0.389 km/ha | 8.7 /ha |

The worst case adds 5 m of altitude-hold error (TECS and barometer drift over a
40-minute flight) and 5 m of terrain falling away under the plan. On the NMSU
fields that is generous. On rangeland and arroyos it is not, so use
ArduPilot terrain following (`TERRAIN_ENABLE`, `TERRAIN_FOLLOW`) there.
Everything below (coverage, energy) still uses the 101.6 m plan. Planning at
92 m costs about a tenth of the coverage figures in section 6.

The 3 cm figure is the pixel footprint, the same way the eBee and the DJI
quote theirs. The detail actually resolved is coarser (Bayer demosaicing, lens
softness at the corners, JPEG). The quality the mapping team sees is set by
blur and smear (sections 2 and 5), not by this number.

## 2. Focus and exposure

* **Focus.** The hyperfocal distance (f/1.8, 2-pixel blur circle) is 4.5 m. Focus
  locked at infinity is sharp from 4.5 m to infinity, so the survey height is
  far inside it. The script sets `AfMode = Manual`, `LensPosition = 0.0`
  (dioptres, i.e. infinity). On the Camera Module 3 that is where the
  voice-coil motor rests unpowered against its end stop, the most stable place
  for the lens. **Test:** shake the camera on the airframe at full throttle and
  compare chart shots. If the focus moves, glue the lens barrel at infinity. A
  spare module costs $25, so the glue can be tested too.
* **Exposure.** At f/1.8 and ISO 100, a sunny New Mexico scene (EV 15) needs
  1/10 000 s, so light is not the limit. The script fixes the shutter at
  **1/2000 s** and lets auto-exposure work on gain alone. Even heavy overcast
  (EV 11) needs only ISO 316 at that shutter. Forward-motion blur on the
  19 m/s downwind leg is 0.32 px, inside the 0.5 px CAM-2 limit.

## 3. Trigger timing and geotags

ArduPilot does this. The parameter names below are from the current Plane wiki;
check them against the firmware version flashed:

| Parameter | Setting | Why |
|---|---|---|
| `CAM1_TYPE` | 1 (servo) or 2 (relay) on a spare output wired to a Pi GPIO | FC fires the trigger |
| `CAM1_TRIGG_DIST` | photo spacing in metres (survey plan: 34.6 m portrait at 3 cm, 75 % forward overlap) | triggers by **distance**, so the spacing holds upwind and downwind (CAM-1b) |
| `CAM1_DURATION` | 0.1 s | pulse length |
| `CAM1_FEEDBAK_PIN`, `CAM1_FEEDBAK_POL` | a GPIO-capable AUX pin, polarity 1 | the FC logs a **CAM** message for every photo actually taken |

The log then holds **TRIG** (the FC commanded a photo) and **CAM** (the camera
said it took one). A TRIG without a CAM is a missed photo. The script logs each
photo's trigger time and the sensor's own exposure timestamp on the same
clock, so each photo's latency is known. Its position is taken from the
ArduPilot log at the TRIG time plus that latency, not at the CAM time.

| Timing error source | Along-track position error at 19 m/s |
|---|---|
| Uncorrected trigger-to-exposure jitter of 50 ms (a guess for a loaded Pi Zero) | 0.95 m |
| After the per-photo latency correction (a few ms left) | < 0.1 m |
| GPS (M10, no RTK) | 1–2 m |

Geotags only give ODM a starting guess, which image matching then refines. The map
accuracy claim (VAL-9) comes from surveyed ground control points, so the
markers and a way to survey them belong in the BOM (handled in the BOM thread).

## 4. Compute: Pi Zero 2 W vs Pi 5

| | Pi Zero 2 W | Pi 4 (4 GB) | Pi 5 (4 GB) | AMD Kria KV260 |
|---|---|---|---|---|
| CPU / RAM | 4× A53 1 GHz / 512 MB | 4× A72 1.8 GHz / 4 GB | 4× A76 2.4 GHz / 4 GB | 4× A53 + FPGA (K26) / 4 GB |
| 12 MP still pipeline | software JPEG on slow cores, 512 MB shared with the camera buffers. Unproven at 0.55 Hz | comfortable | comfortable, has its own ISP, raw DNG possible | own camera and ISP |
| Size, mass in the model | 65 × 30 × 12 mm, 13 g | 85 × 56 × 20 mm, 55 g | 85 × 56 × 25 mm, 65 g + 10 g 5 A BEC | 119 × 140 × 36 mm, 300 g + 20 g camera **(assumed)** |
| Average power in the model | 2 W | 4 W | 5 W | 10 W **(assumed)** |
| Plan rate it unlocks | 0.55 Hz, portrait only | ~1 Hz, landscape | ~1 Hz, landscape | ~1 Hz, landscape |

Buy both Pis and run [`camera_trigger.py --bench`](../tools/pi/camera_trigger.py)
on each, inside a closed pod on a 32 °C day. It reports the sustained rate,
missed photos, the latency spread and the SoC temperature. Pass: no drops at
1.43 × the plan rate (CAM-1a). The Pi 5 needs a 5 V 5 A BEC (in the model), its
active cooler and an air path through the pod.

## 5. Dutch roll, turbulence and the pictures

**Model.** It uses the M1.4 lateral-directional matrices of the 1.92 m design
(pipeline derivatives) plus the elevon column. The inputs are MIL-F-8785C
Dryden lateral and rolling turbulence at 101.6 m (light: W20 = 15 kt; moderate:
30 kt, typical of a desert afternoon). The frequency-domain RMS is turned into
camera effects. The loop is closed the way ArduPilot flies a survey line:
elevon bank hold (time constant τ) plus a heading loop, with no rudder. Open
loop is not shown: the bare wing's slow spiral means bank and heading never
settle without the autopilot. To answer *"what did the fins cost?"*, the
bare-airframe Dutch roll damping is swept by scaling the yaw damping (a
stand-in for a different fin).

![Dutch roll vs pictures](img/imaging_dutch_roll.png)

Light turbulence, the design as it is (bare Dutch roll damping 0.095), 3-sigma values:

| | τ = 0.5 s (ArduPilot default `RLL2SRV_TCONST`) | τ = 1.0 s |
|---|---|---|
| Closed-loop yaw wag damping | **−0.01: neutral** | 0.29 |
| Roll rate / yaw rate | wag grows until something nonlinear stops it | 15 / 17 deg/s |
| Blur at 1/2000 s (rotation) | n/a | 0.44 px (plus 0.32 px forward) |
| Rolling-shutter smear across the frame (roll / yaw) | n/a | **63 / 50 px** |
| Bank footprint shift | n/a | 15 m → side overlap 65 → 45 % portrait (54 % landscape) |

What it says:

1. **The fin trade costs little image quality.** From the pessimistic 0.06 to
   the 0.095 the pipeline predicts, the 3-sigma yaw rate moves 20 → 17 deg/s
   and the roll rate does not move (15 deg/s, set by rolling gusts and the
   wing's roll damping). A very well damped wing (0.30) would reach 10 deg/s
   of yaw rate. That is worth having, but it is not the difference between
   good and bad maps.
2. **The autopilot tune matters more.** With the elevons holding bank tightly,
   the oscillation that is left is a yaw-and-sideslip wag. Its damping comes
   only from the yaw damping (Cn_r) and the elevon adverse yaw, and with the
   pipeline's Cn_r it is neutral at τ = 0.5 s. Softening the bank loop to
   τ ≈ 1 s damps it to 0.29. VSPAERO's yaw damping is 1.7× stronger (M1.7),
   which would help. **Action:** start the first survey tune at
   `RLL2SRV_TCONST` 0.8–1.0, and add a "yaw wag on a survey line" check to the
   VAL-10 yaw doublet test.
3. **The rolling shutter is the biggest image-quality risk.** It is not blur
   (blur stays under 0.5 px). The IMX708 reads its 2592 rows over about 71 ms
   (assumed from the 14 fps full-resolution mode, **to be measured**). Any roll
   rate during that time bends the frame by tens of pixels. ODM has a
   rolling-shutter option for forward motion. Rotation during readout is not
   modelled, so this is a test item for the first survey: fly mornings (light
   air), turn on the ODM option with the measured readout time, and compare
   reprojection errors. A global-shutter sensor with enough pixels is the
   long-term fix, and a reason to keep the payload bay swappable.
4. **In moderate turbulence, side overlap gets thin.** The 3-sigma bank shift is
   32 m, which leaves 24 % side overlap in portrait and 42 % in landscape.
   Landscape helps (twice the swath in metres). So does flying mornings or
   raising side overlap to 75 % on bumpy days.

Limits: linear, quasi-steady, no servo lag or rate limits, no PID integrators,
a pipeline-only Cn_r. The numbers show trends and point to the tests; the
flight logs decide.

## 6. Coverage up to the VLOS limit

The pilot stands at the centre, so the largest block is a square with its
corners at the VLOS distance: **2R²**. A 1.92 m wing is visible to roughly
700–1000 m, which gives **100–200 ha**.

![Coverage](img/imaging_coverage.png)

| Kit, camera, pack | Mass (model) | Area per flight, 30 % reserve | With the 1.25 energy cushion |
|---|---|---|---|
| Pi Zero, portrait, 3S1P (today) | 1.22 kg | 57 ha | 43 ha |
| Pi 5, portrait, 3S1P | 1.28 kg | 50 ha | 36 ha |
| **Pi 5, landscape, 3S1P** | 1.28 kg | **94 ha** | 68 ha |
| Pi 5, landscape, 3S2P | 1.51 kg | 196 ha | **148 ha** |
| KV260, landscape, 3S1P | 1.54 kg | 72 ha | 53 ha |

All at 3 cm/px, the L/D 12 planning polar, 5 m/s wind and the SiK radio on board.
Masses are the weights model's. The CAD comes out about 120 g heavier
(M2.7), and the Pi 5 + 3S2P version would then be ~1.63 kg, **over this wing's
hand-launch ceiling** (section 7).

Two findings:

* **The camera, not the battery, limits coverage.** Turning the camera to
  landscape doubles the swath, so a Pi 5 alone nearly doubles the area on
  today's pack. The users/novelty brief reached the same conclusion
  independently.
* **Even today's baseline sits on the energy edge.** With the SiK radio
  (+0.6 W), the 50 ha planning case lands with 29.6 % (rule: 30 %). With the
  Pi 5, the 3S1P pack also fails the MIS-4a 1.25 cushion (41.3 Wh usable
  against 41.8 Wh needed). 3S2P fixes both, but with the 10x6 prop it pulls
  23.6 A static, 91 % of the motor rating against our 85 % rule. That needs a
  launch throttle cap or a 9x6 prop, which a payload-driven optimizer run
  sorts out.

**Recommendation:** make *Pi 5, landscape, 100 ha with every margin kept* the
new mission point. Then re-run the optimizer at a **1.7 kg design mass** with
the payload envelope, so the wing grows a little and hand launch keeps its
margin. The other way is to keep the wing and launch from the stretch-goal
catapult.

## 7. Weight margin

The pipeline has always sized at **1.5 kg**. Stall, launch, climb, trim and
modes are all computed at that mass, so the as-built weight shows up as
margin, not as a smaller wing.

| Estimate | Mass | Margin to 1.5 kg |
|---|---|---|
| Weights model (M1.6b) | 1189 g | 311 g (21 %) |
| CAD as built, molded pod (M2.7) | ~1308 g | **192 g (13 %)** |
| CAD + Pi 5 + 5 A BEC + SiK | ~1395 g | 105 g (7 %) |

At a fixed airframe, adding mass (Pi Zero + SiK, 3S1P):

| Mass | Stall (fwd CG) | Wing loading | Cruise power | Climb | Area |
|---|---|---|---|---|---|
| 1.2 kg | 7.82 m/s | 2.83 kg/m² | 35.6 W | 4.8 m/s | 58 ha |
| 1.5 kg | 8.74 m/s | 3.53 kg/m² | 40.6 W | 3.6 m/s | 50 ha |
| 1.6 kg | 9.03 m/s | 3.77 kg/m² | 42.4 W | 3.3 m/s | 46 ha |
| 1.8 kg | 9.58 m/s | 4.24 kg/m² | 46.5 W | 2.8 m/s | 42 ha |

The **hand-launch stall limit (9.0 m/s) is reached at 1.59 kg**, or at 1.52 kg
with the 0.2 m/s robust margin. 1.5 kg is the real ceiling of this wing.
Everything above it needs a bigger wing or the catapult.

## 8. Room for bigger payloads (M1.8)

**The problem.** The pod is the MH 78 (14.5 %) at 423 mm chord: 61 mm deep
outside, 55 mm inside at the thickest point. The fit check only compared
total floor area, and only for the Pi Zero boxes.

**What changed in the pipeline:**

1. `weights.CAMERA_KITS` (Pi Zero, Pi 4, Pi 5, KV260) and the SiK radio as
   `BuildChoices` / optimizer `Settings`. Each kit's boxes go into the AC-12 fit
   checks, its mass into the CG, and its power into the mission energy.
2. The centre-body section is the MH 78 with its **thickness scaled and the
   camber line kept** (`"mh78*1.400"`), so the reflex, and with it the
   self-trimming moment, is unchanged. The setting flows through every
   module that reads the section: VLM, NeuralFoil drag, the weights, the CAD
   and the CFD.
3. A new board-fit check: the largest board needs a *continuous* stretch of
   chord with board height + 10 mm inside.
4. The optimizer CLI takes `--camera-kit`, `--pod-thickness`, `--design-mass` and `--sik`.

![Centre-body sections](img/payload_sections.png)

The sweep runs the full chain on the M1.6b outer wing at a 1.5 kg design mass
([payload_report.txt](payload_report.txt)):

![Sweep](img/payload_sweep.png)

* **Thickness is cheap.** Going from 14.5 % to 20 % costs about 0.3 of L/D
  (17.2 → 16.9) and a few grams in the model. Stall, trim, camera pitch and
  Dutch roll do not move, because the camber line is kept.
* **Thickness also buys CG range.** In a deeper pod the battery can slide
  further aft, because the shallow rear of the pod is what stops it. With the
  SiK radio in the nose, today's 14.5 % pod cannot get the pack far enough aft
  for the 5 % static-margin end of the CG band (28 mm short). At 20 % there is
  13 mm to spare.
* **The Pi 5 board fits today's pod, but the layout does not.** The pack
  cannot reach the aft CG limit until ~23 % thickness, and at 1.28 kg as built
  the aircraft passes the 85 %-of-design-mass cap (1.275 kg). So the Pi 5 needs
  the thicker centre body *and* a higher design mass.
* **The KV260 does not fit at 14.5 %.** It needs twice the floor that is
  there, and even at 23 % the total floor is still marginal (0.98 of needed).
  Its assumed 320 g sits forward of the CG, so the pack cannot balance it
  (45–97 mm short). It is a 1.8 kg-class aircraft. A first optimizer run at
  1.8 kg (`--camera-kit kv260 --pod-thickness 1.4 --design-mass 1.8 --sik`)
  stopped at calibration: **no motor, prop and pack in the catalogue gives
  0.6 static thrust-to-weight at 1.8 kg on a hot day**. The AMD kit would
  also need a bigger motor (a 2814-class motor would have to be added to the
  catalogue).
* **Every point misses one energy rule by a hair.** Even the baseline with
  only the SiK radio added lands the 50 ha planning case with 29.6 % against a
  30 % rule. That is section 6's finding: the pack is the next thing to grow.

**Recommendation, the pod design for CAD v4:**

1. **Payload envelope as a mission input**: the Pi 5 + Camera Module 3 + SiK
   as the baseline set, and a growth box sized for the AMD kit once it is
   weighed. The optimizer must fit the chosen set.
2. **Centre body at ~20 % thickness** (scale 1.4): an 80 mm-deep pod for about
   2 % of L/D.
3. **A swappable payload tray** under the top hatch: one printed cassette per
   camera kit on common rails and connectors (power, trigger, feedback,
   ribbon), with a belly window sized for the largest lens. The airframe stays
   the same when the camera changes.
4. **No belly gondola.** It would be the first thing to hit the ground in a
   belly landing (AC-13).

## Next steps

1. Weigh and measure the AMD kit (board, camera, cooler, power at 12 V). Swap
   the assumed numbers in `CAMERA_KITS["kv260"]`.
2. CAM-1 bench test on both Pis with `camera_trigger.py --bench`, including
   the rolling-shutter readout time (LED strobe test).
3. Re-run the optimizer with the payload envelope, a free centre-body
   thickness and a 1.7 kg design mass. That gives the next CAD iteration (v4),
   next to v2.1 and v3.1.
