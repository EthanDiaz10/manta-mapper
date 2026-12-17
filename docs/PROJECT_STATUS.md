# Manta Mapper: project status report

**Written 2026-12-03, updated 2026-12-08 and 2026-12-17.** A single, complete summary of the
project for anyone new to it: where the design stands, every decision and the
reasoning behind it, and the working rules. Sections 2, 4.0, 5.0, 10, 11 and 12
were updated on 2026-12-17 with PRs 1–40 merged into `main`; the rest is as
of 2026-12-08 and describes the history up to v4/v5. The repository is the source of truth for code and numbers. This
report is the source of truth for **why** things are the way they are, for
Ethan's preferences, and for anything that only lived in chat.

Repository: <https://github.com/EthanDiaz10/manta-mapper> (aircraft name:
**Manta Mapper**). Owner: Ethan (GitHub `EthanDiaz10`).

---

## Contents

1. [What the project is](#1-what-the-project-is)
2. [Current state in one page](#2-current-state-in-one-page)
3. [Mission, requirements and targets](#3-mission-requirements-and-targets)
4. [The current design (v6), and v4 before it](#4-the-current-design-v6-and-v4-before-it)
5. [Decisions and the reasoning behind them](#5-decisions-and-the-reasoning-behind-them)
6. [The professor's review and how each point was answered](#6-the-professors-review-and-how-each-point-was-answered)
7. [Budget and bill of materials](#7-budget-and-bill-of-materials)
8. [Ethan's preferences and working rules](#8-ethans-preferences-and-working-rules)
9. [Tools and environment](#9-tools-and-environment)
10. [Milestone and PR history](#10-milestone-and-pr-history)
11. [Design iterations (CAD versions)](#11-design-iterations-cad-versions)
12. [On hold, open items and next steps](#12-on-hold-open-items-and-next-steps)
13. [Files outside the repository](#13-files-outside-the-repository)
14. [Working rules at a glance](#14-working-rules-at-a-glance)

---

## 1. What the project is

A **personal engineering portfolio project**, overseen by a research
professor at NMSU (she reviews the work, see section 6). Ethan designs,
builds and flies a tailless **blended-wing-body (BWB) flying-wing UAV** for
autonomous aerial mapping. An automated concept-design pipeline sizes the
aircraft from the mission requirements. Each result is checked one step up a
fidelity ladder, the airframe is designed as a fiberglass composite
structure, and in the end it is built, flown and compared against its own
predictions.

**Portfolio framing (Ethan, 2026-12-01).** The project is told in three stages,
and the README and `docs/plan.md` are grouped that way:

1. **Concept design and analysis.** The automated pipeline: requirements,
   constraints, airfoils, geometry, aero and stability, weights and
   propulsion, optimizer, VSPAERO, CFD, spar sizing, payload and imaging.
2. **Composite design.** Laminate analysis, scripted CAD, molds, ply book,
   shell FEA, coupons.
3. **Manufacture and flight.** First a cheaper **test build** (printed pod +
   EPP foam wings), then the **composite build**, then flight tests against
   predictions and the maps.

**Two-part split (Ethan, 2026-11-28).** Part 1, *now*, is simulation plus
mechanical/CAD design and is the portfolio centerpiece. Part 2, *later and on
hold*, is the physical build and flight. All ordering and test printing is
paused.

**Concept design automation stays the centerpiece.** CFD is a final
verification step at the top of the ladder: NeuralFoil/XFOIL → AeroSandbox
VLM → VSPAERO → CFD.

**Visual inspiration.** A "Super Stingray"-style BWB, fixed-wing layout only:
thick lifting centre pod, swept outer panels, drooped swept tips acting as
winglets, a trailing-edge pusher, outer-panel elevons, top hatches and
removable outer panels. The design must be original and sized by the pipeline.
The idea of scripting a UAV concept design end to end came from
*openvsp-scripts* by prahaas123. That was the approach only, and all code is
original.

**Novelty claim (agreed in the PR 27 brief).** The claim is the integrated
mission-to-manufacture pipeline, validated against flight data, with the
**payload as a design input**. The BWB shape is **not** the novelty, because it
looks like an eBee, and we say so.

---

## 2. Current state in one page

*Updated 2026-12-17.*

* **All PRs 1–40 are merged** (36–40 on 2026-12-17 at Ethan's request).
* **The design process changed (2026-12-08): layout first.** Requirements are
  frozen, the real parts are placed as true-size blocks where the CG needs
  them, the pod is drawn around them, and the wing is sized and checked with
  chosen margins. The optimizer is now a trade-study tool, not the design
  picker (5.0.1).
* **The current design is v6, frozen 2026-12-15.** 2.0 m wing (2.25 m tip to
  tip with the 16° drooped fins), 420 x 260 mm pod (MH 78 x 1.9), 2.65 kg
  design mass, 2.22 kg built (glass). The AMD KR260 + IMX547 kit flies and does
  on-board ML; a Pi 4 + Camera Module 3 is the colour mapping camera. X2820
  920KV + folding 11x7 on a 4S2P Molicel P45B pack with an 80 A ESC. Bungee
  hi-start every flight, net recovery. Stall 9.76 m/s, VSPAERO spiral 14.1 s
  and Dutch roll 0.080, 100 ha lands with 45 % battery. Spar (14x12 > 12x10 >
  10x8) and propulsion are sized for 3.5 kg so future add-ons need no swaps.
  See [v6/README.md](v6/README.md).
* **Use case (Ethan and the advisor, 2026-12-14):** 100 ha mapping plus
  stand-off observation of prescribed burns and weed burns (perimeter and
  spread). Crown fire and in-plume sensing are dropped as unrealistic.
* **CAD v6 exists in four forms**, all generated by Python/CadQuery: the STEP
  for hand CAD (`cad/v6`), the full glass model (`cad/v6_full`, 56 parts), the
  printed test build (`cad/v6_printed`, four LW-ASA pod sections + TPU nose,
  EPP wing guide, mass dummies) and a 1:3 desk model (`cad/v6_scale_1to3`).
  Carbon-printed parts for NMSU's Markforged Mark Two (motor mount, tow hook,
  sleeve ribs) are in `cad/v6_markforged`.
* **Build status (Dec 2026):** the 1:3 desk model is being printed. Many
  parts were bought from the first BOM and some are still shipping; the
  X2216 arrived but v6 uses the X2820. Electronics bench work will be done
  by someone other than Ethan, working from a standalone playbook.
* **Budget (BOM rev 7, [bom.md](bom.md)):** **$1,755 to buy** for the whole
  project ($1,300 test build plus flights and spares, $455 composite add-on),
  including shipping and Las Cruces tax, **no contingency** (Ethan,
  2026-12-08). The all-in cost is $2,413, because $693 was already bought by
  the advisor and $228 is owned or borrowed by Ethan. The Mark Two parts use
  NMSU's printer and are not in the BOM yet.
* **Still on hold until Ethan says go:** ply book (M2.8), shell FEA (M2.9),
  the Ansys/SolidWorks workflow, and the composite build.

---

## 3. Mission, requirements and targets

The numbered requirements are in `docs/requirements.md` and the mission is
data in `config/mission.toml` (original) and `config/mission_v4.toml`
(current). The history:

### 3.1 Original targets (2026-11-25, still in `requirements.md`)

* **MIS-1:** 25 ha per flight minimum, 50 ha stretch.
* **MIS-2:** ground sample distance ≤ **3.0 cm/px** at image centre.
  **MIS-2a:** the GSD is *never* relaxed. If the camera rate falls short, in
  order: (1) forward overlap 75 → 70 %, (2) Camera Module 3 Wide. 4 cm/px is
  impossible under 400 ft with the standard lens, because it needs 135 m.
* **MIS-3:** overlap is planned at 75 % forward / 65 % side and never goes
  below 70 / 60 %. The original plan had the camera in **portrait** (long side
  along track, about 0.55 Hz). v4 uses **landscape**, which doubles the swath
  and needs about 0.98 Hz. That needs the Pi 5.
* **MIS-4:** ≥ **30 % battery** left on landing after the full mission plus
  4 min for launch, climb, transit and landing. **MIS-4a** (original): the
  battery is sized for 50 ha × 1.25 energy cushion.
* **MIS-4b design day:** field elevation **1220 m** (NMSU / Las Cruces, about
  3900–4030 ft MSL), ISA + 25 °C (about 32 °C).
* **MIS-5:** survey still meets the GSD and overlap in 5 m/s steady wind
  (stretch 7 m/s).
* **MIS-6:** WebODM orthomosaic, DSM and 3D model.
* **MIS-7:** fully autonomous survey in ArduPilot AUTO, with autonomous
  landing as a stretch goal.
* **AC-1:** stall ≤ **9 m/s** at max take-off mass on the design day (hand
  launch). The robust optimizer margin is 8.8 m/s at forward CG.
* **AC-13:** 20 belly landings needing only skid or tip replacement (the
  durability requirement). AC-10 is the 4 g manoeuvre. AC-15 is build
  tolerance.
* **Other constraint findings:** distance-based triggering, the plan uses
  ≤ 70 % of the proven camera rate, the airspeed window is ≥ 3 m/s wide, and
  the hand-launch wing-loading cap is about 6 kg/m².
* **Operations:** visual line of sight, under 400 ft AGL, FAA recreational
  rules (registration, TRUST certificate, Remote ID). Fixed wing only, no
  VTOL. Belly landing on a sacrificial skid.

### 3.2 Current targets (v4, 2026-12-02, `config/mission_v4.toml`)

* **100 ha per flight at 3 cm/px**, with a **15 % energy margin on top of
  the 30 % landing reserve**. It must also manage **50 ha at pessimistic
  drag** (L/D 10). 100 ha is about the VLOS limit with the pilot at the
  centre.
* **Design (sizing) mass 2.0 kg.** Every aero, stall and propulsion check
  runs at 2.0 kg. The **as-built mass must be ≤ 85 % of that (1.70 kg)**, a
  stated 15 % weight margin.
* **One design for both builds.** The printed/EPP test build and the glass
  build share the outer geometry. Mass checks use the heavier build and CG
  checks use the tighter one.
* **Hand launch kept.** Stall ≤ 8.8 m/s at forward CG at 2.0 kg.
* **Survey altitude:** 3.0 cm/px needs ≤ 101.6 m (333 ft). **Plan at 92 m
  (300 ft)**, so 5 m of altitude-hold error plus 5 m of terrain still gives
  ≤ 3.0 cm (+11 % flight path). Use terrain following on rangeland.

### 3.3 Validation targets (stage 3)

The VAL list in `requirements.md` §6 is predicted against measured: drag
polar from motor-off glides, cruise power from battery logs, stall speed,
pitch doublets against the predicted short-period mode, launch speed,
coverage rate, endurance, mass and CG (VAL-4), and the achieved GSD (VAL-9,
shown by measuring objects of known size in the map). The ground-marker
map-accuracy test is optional and deferred (Ethan, 2026-12-08: survey gear
dropped from the BOM, absolute-accuracy claim dropped). **VAL-10** (added 2026-12-01) measures Dutch roll damping with
yaw doublets.

### 3.4 Flying site and conditions

NMSU area, Las Cruces NM, about 3900–4030 ft MSL (the model uses 1220 m).
Summer is about 35 °C. Winter flying helps the aero because cold air is
denser, but keep the battery warm. Ethan has flown RC before, so the
simulator phase is skipped.

---

## 4. The current design (v6), and v4 before it

### 4.0 Design v6 (current, frozen 2026-12-15)

From [v6/README.md](v6/README.md), `config/mission_v6.toml`,
`config/layout_v6.toml` and `docs/vspaero_v6_report.txt`.

| | v6 | v5 (2026-12-08) |
|---|---|---|
| Wing span / overall incl. fins | **2.00 m / 2.25 m** | 1.80 m / 2.02 m |
| Pod | 420 x 260 mm, MH 78 x 1.9 | 387 x 222 mm, MH 78 x 1.6 |
| Design / built mass | **2.65 / 2.22 kg** (glass) | 1.8 / 1.44 kg |
| Payload | KR260 + IMX547, Pi 4 + Camera Module 3, spare slot with 12 V / 5 V | Pi 5 + Camera Module 3 |
| Propulsion | X2820 920KV, folding 11x7, 4S2P P45B, 80 A | X2814 900KV, 10x7, 4S1P P45B |
| Launch / recovery | bungee hi-start / net | hand launch / belly (net from 12-09) |
| Stall (fwd CG) | 9.76 m/s (limit 10) | 8.58 m/s (limit 8.8) |
| Dutch roll / spiral (VSPAERO) | 0.080 / 14.1 s | ~0.08 / stable |
| 100 ha lands with | 45 % (L/D 12), 38 % (L/D 10) | 34–42 % |
| Airspeed window | 2.7 m/s (needs 3.0; a 2 Hz Pi 4 bench result fixes it) | |

CG band 241–256 mm (shifted 14 mm forward for the VSPAERO neutral point);
the pack slides ±10 mm on rails to trim. At 3.5 kg of future add-ons the
propulsion still passes (T/W 0.61) and 100 ha lands with 30 %, but stall
rises to ~11.2 m/s, so a stronger launcher would be needed.

### 4.1 Design v4 (superseded)


From `docs/design_v4.md` and `docs/optimizer_v4_report.txt`. The optimizer
found 146 feasible designs out of 477, and the three finalists agree within
$1 and 8 g.

| | v4 (current) | 1.92 m design (M1.6b, superseded) |
|---|---|---|
| span | **1.872 m** | 1.916 m |
| wing area | 0.465 m² | |
| aspect ratio | 7.5 | 8.6 |
| outer panel: root chord, taper, LE sweep | 0.306 m, 0.42, 25.6° | sweep 16° |
| washout, dihedral | 4.2°, 0.8° | dihedral 0 |
| tip fins | 109 mm at 16° droop (breakaway) | 94 mm at 2° |
| centre pod chord × width | 0.387 × 0.222 m | 0.423 × 0.197 m |
| centre-body thickness | **1.69 × MH 78 (about 24.6 %)** | 14.5 % |
| design mass | **2.0 kg** | 1.5 kg |
| as built, glass / printed | **1.644 / 1.682 kg** | 1.189 kg (model) |
| wing loading at design mass | 4.3 kg/m² (limit 6) | |
| stall, forward CG, design mass | **8.78 m/s** (limit 8.8) | 8.74 m/s at 1.5 kg |
| Dutch roll damping | 0.092 (floor 0.09) | 0.095 |
| cruise L/D (model) | 17.9 | |
| airframe parts cost (model) | $659 | $554 |

**Airfoils:** S5010 on the outer panels (9.8 %) and MH 78 on the centre body,
now scaled to 1.69× its thickness with the camber kept (airfoil keys like `"mh78*1.400"`). The
fallbacks are MH 45 and MH 80.

**Payload bay:** the size of the KV260 board (119 × 140 × 36 mm), with Raspberry
Pi 5 mass and power in it (kit `pi5_bay`), plus the SiK telemetry radio. The
camera is a Camera Module 3, with the mount tilted 6° forward on a swappable
wedge.

**Propulsion** (costs $130 as a set): **SunnySky X2814 1100KV**, a **folding
11x6** prop, a **3S2P Samsung 50S** 21700 pack (91.8 Wh usable) and a **60 A
32-bit ESC**. The design text says BLHeli_32, which is discontinued as a
single plane ESC. ArduPilot drives the ESC with PWM, so nothing depends on it.
At 2.0 kg on the hot day it gives static T/W 0.69 (minimum 0.6), climbs at
3.9 m/s, tops out at 24.5 m/s, peaks at 32 A against a 38 A rating, and
cruises at 52 % throttle. The X2814 900KV with a 12x6 prop is an $11 cheaper
alternative that also passes.

**Energy at 2.0 kg:** 100 ha at L/D 12 lands with **54 %**. 50 ha at L/D 10
lands with 68 %. 150 ha lands with 37 %. That is about 80 min of cruise down to
the reserve. The margin rule needs 52.8 Wh. **3S1P (45.9 Wh) fails**: it
lands from 100 ha with 7 % and its cells would be over their current rating.
So 3S2P is the smallest pack that passes.

**Structure** (from M2.2, not yet re-sized for v4): telescoping pultruded
carbon spar 12x10 > 10x8 > 8x6 mm with 50 mm bonded overlaps, a 14x12
roll-wrapped sleeve in two printed ribs, a 3 mm anti-rotation pin and 10x1
carbon strip caps in the pod floor and roof. The panel catch is ≥ 19 N, by
magnets. Fin tip strikes and gusts (+5.7 to +6.3 g) size it, not the 4 g
manoeuvre.

**Composite build:** vacuum-bagged ±45° 1x2 oz glass over XPS 250 wing
panels. The pod is molded fiberglass with a 3 mm PVC sandwich belly and **one
5 oz aramid (Kevlar) ply on the belly only, under an outer glass ply**. The
hatches are cut from the molded shell. Carbon is used only in the spar. The fin
breakaway is aimed at **18 N** (T-FIN test range 10–20 N).

**Test build:** printed LW-ASA pod in sections, hot-wired EPP outer panels
under laminating film, EPP skid rails, TPU nose cap.

**What is tight:**
* Printed build mass: **18 g** under the cap (glass has 56 g).
* Stall at forward CG: 8.78 against 8.8 m/s (the requirement itself is 9.0).
* Spiral doubling time: 12.2 s against a 12 s floor. The autopilot holds it
  easily, but a manual pilot will feel it.
* Payload bay: exactly as deep as the KV260 box (and see the KR260 note in
  section 12).

**Launch margins** (release target = 1.15 × stall at forward CG):

| Mass | Stall | Release target | Standing throw (9–10 m/s) | Running throw (11–12 m/s) | Hi-start (12–15 m/s at 20–30 m) |
|---|---|---|---|---|---|
| 2.0 kg design | 8.78 | 10.1 | −1.1 to −0.1 | +0.9 to +1.9 | +1.9 to +4.9 |
| 1.68 kg built | 8.05 | 9.3 | −0.3 to +0.7 | +1.7 to +2.7 | +2.7 to +5.7 |

Headwind adds directly, so the 5 m/s design wind adds 5 m/s to every row. The
release speeds are typical figures, not measurements. Measure them on the EPP
test build with ballast up to 1.68 kg. So the as-built plane is a running throw
in calm air, or a standing throw in a breeze. At the full 2.0 kg on a calm,
hot day, use the hi-start.

---

## 5. Decisions and the reasoning behind them

Dated decisions, newest first within each topic. "Ethan chose" means he made
the call in chat or on a decision card.

### 5.0 Decisions 2026-12-07 to 2026-12-17 (newest last)

1. **Layout-first process (2026-12-07/08).** The v4 3-D fit check found the
   AMD bay, the 3S2P pack and the camera could not all sit where the CG
   needed them; the optimizer's pod check only compared floor areas, and it
   had pushed every limit to the edge. Ethan chose to freeze requirements,
   lay the parts out first and use the pipeline as an analysis tool with
   robust margins. A smaller plane was wanted where the mission allowed it,
   and 100 ha per flight stays (stronger case against competitors).
2. **Landing reserve 30 % → 20 % (2026-12-08)**, with the 15 % energy margin
   kept on top.
3. **Survey markers dropped (2026-12-08).** Resolution is shown by measuring
   objects of known size in the map; the absolute-accuracy claim is dropped
   and the marker test is optional.
4. **Contingency removed from the BOM again (2026-12-08).** Purchases already
   made from the first BOM are marked bought.
5. **v5 VSPAERO (2026-12-08):** Dutch roll ~0.08 accepted and to be measured
   in flight (VAL-10); CG band moved 12 mm forward (v5b).
6. **Net recovery (2026-12-09)** replaces belly landing to cut recovery
   damage; the skid stays as a backup.
7. **One drone, minimal swapping (2026-12-09).** Upgrade parts up front rather
   than swap them per mission; don't waste parts already bought; RTK optional.
8. **Use case narrowed (2026-12-14, with the advisor):** crown fire and
   in-plume sensing dropped. Stand-off observation of controlled and weed
   burns with the AMD KR260 + IMX547 doing on-board ML, plus 100 ha mapping.
9. **v6 (2026-12-14):** the KR260 flies, so the wing grows to 2.0 m with a
   bungee hi-start every flight (1.8 m failed stall at 9.9 m/s). The colour
   mapping camera is the Pi 4 already owned (Pi 5 dropped). Spar and
   propulsion sized for 3.5 kg; spare bay with 12 V and 5 V rails. A thermal
   camera is a future add-on only. The BOM should stop changing; only the
   pack could still move after the KR260 power bench test.
10. **v6 frozen (2026-12-15)** with the baseline fins (16° droop) after
    VSPAERO; the 8° droop and 2° dihedral variants were rejected (they trade
    Dutch roll for spiral margin).
11. **Electronics handoff (2026-12-15):** someone other than Ethan does the
    electronics, so those docs are a standalone playbook.
12. **Markforged parts (2026-12-17):** use NMSU's Mark Two for parts that
    would otherwise be cut by hand or bought (motor mount replaces the G10
    firewall, tow hook pointing aft, sleeve ribs).

### 5.1 Redesign direction (v4), Ethan, 2026-12-02

Triggered by the professor's review and Ethan's worry that the generated pod
limited payload room.

* **One camera computer: the Raspberry Pi 5.** The Pi Zero 2 W and Pi 4 are
  dropped (reasons in 5.2).
* **The pod gets an AMD-board-size bay**, so the professor's AMD camera kit
  can be tested without a redesign. It flies only after it is weighed against
  the Pi 5's mass and power allowance.
* **The payload box is a pipeline input** (option A of the pod study) and the
  **centre-body thickness is a design variable** (option B). The swappable bay
  (option C) was not chosen. The thicker centre body (about 20 % thicker or
  more) costs about 2 % L/D and buys CG range.
* **A bigger battery** for 100 ha with a 15 % energy margin on top of the
  30 % reserve.
* **Built weight ≤ 85 % of design weight**, with the design weight at 2.0 kg.
* **ONE design must pass both** the printed/EPP test build and the glass
  build.
* **Hand launch kept by growing the wing** (stall ≤ 8.8 m/s at 2.0 kg), with a
  2814 motor. **A stronger motor does NOT fix a hand launch.** The plane must
  leave the hand above its stall speed, and stall depends on wing loading, not
  thrust. The pusher can't spin in the hand, and ArduPilot starts it after it
  senses the throw (`TKOFF_THR_MINACC`, `TKOFF_THR_DELAY`), which gives about
  0.3–0.5 s of glide before full thrust.

### 5.2 Why the Raspberry Pi 5

* **Frame-rate headroom.** Landscape needs about 0.98 Hz at full resolution
  (4608 × 2592). The plan uses ≤ 70 % of the bench-proven rate, so the Pi 5
  must show **1.5 Hz** in the CAM-1 bench test. The Pi Zero 2 W is unproven
  even at the 0.55 Hz that portrait needs.
* **Coverage.** Landscape takes the mission from about 50 to 100 ha. Without
  the Pi 5's rate, the bigger battery buys flight time the camera can't use.
  The camera, not the airframe, was the coverage bottleneck.
* **One board, not two.** A Pi 4 costs about the same and is slower. The
  professor had suggested buying both and testing. Ethan settled on the Pi 5
  alone, and the reason is recorded in `docs/bom.md`.
* **Cost and installation.** About $60 more than the Zero. It needs its own
  5 V 5 A BEC, the active cooler, and an air path through the pod, and all
  three are in the weights model.

### 5.3 Launch comparison (hand vs bungee hi-start)

Ethan asked for hand launch against a bungee hi-start only. A rail catapult
(rail, carriage, release, safety) would be a design project of its own, so it
is out of scope and stays a stretch goal.

* **Hand launch is the baseline.** Pros: nothing to carry, free, any
  clearing, no airframe hardware. Cons: depends on the thrower and the wind,
  the margin is thin at the top of the weight range, the hands are close to
  the pusher (motor start delay and arming discipline are the safety
  measures), and a bad throw lands on the belly.
* **Bungee hi-start (about $40) is the backup.** The kit is a ground stake,
  10–15 m of latex tubing, 30–45 m of braided line, a parachute or streamer,
  and a steel ring on a belly tow hook. Tension it to about 3–4 × the
  plane's weight. It releases at 20–30 m and 12–15 m/s, and the motor starts
  after release. Pros: repeatable, gives height, works at full mass on a calm
  hot day, cheap. Cons: 5–10 min setup, a 60–70 m clear lane, a hook hard
  point in the belly (flush or replaceable, 5–10 mm ahead of the CG, about
  10 g), a tailless wing can pitch up on the line (a few test launches with
  down-trim), and the motor stays off on the line.
* **Action:** design a flush, replaceable tow-hook point into the v4 belly
  now, so the backup needs no redesign later. The hi-start is listed in the
  BOM as optional and outside the totals.

### 5.4 Materials

* **2026-11-25:** Ethan does not want the plane breaking every flight. The
  material is not locked to LW-PLA, because LW-PLA is brittle in the cold and
  softens at about 55 °C in a hot Las Cruces car. That led to the AC-13
  durability requirement.
* **M1.5 (2026-11-26):** the hybrid test build. Hot-wired EPP panels (1.9 lb)
  under film, a printed LW-ASA pod (not PLA), EPP skid and fins, a TPU nose.
* **2026-12-01, all-fiberglass baseline.** Ethan wanted the project to be a
  composite-design portfolio piece. The study (route C) chose
  **vacuum-bagged glass over XPS 250 panels plus a molded fiberglass pod with
  a PVC belly core**, hatches cut from the molded shell, and carbon only in
  the spar. Ethan chose:
  * **bagging over no-vacuum methods**, and
  * **fiberglass skins over carbon or aramid skins** ("fiberglass is fine,
    it's better").
* **Key finding:** face wrinkling governs. On EPS a 30 N tip strike wrinkles
  the skin. The fix is an XPS 250 core plus a fin breakaway at 20 N, later
  18 N. The glass skin raises elevon reversal from 43 to about 115 m/s and cuts
  spar utilisation from 0.56 to 0.38.
* **2026-12-02:** Ethan **added one aramid (Kevlar) ply on the pod belly
  only** (glass ply over it), about +$44, into the baseline composite totals.
* **Fins (2026-12-01):** Ethan chose to **keep drooped breakaway fins**.
  Raising the fins for tip clearance kills Dutch roll damping (flat fins
  0.036, flat with 5° dihedral 0.018). He accepted lightly damped Dutch roll
  (0.06–0.08 in VSPAERO on the 1.92 m design), measured in flight as VAL-10.
* **The test build stays:** printed pod plus EPP panels (cheaper, first).
  **No generic foam trainer wing.** The EPP test build uses the custom
  design. Only the pod mold is printed (eight PETG tiles). The wing panels are
  moldless (Mylar and foam beds).

### 5.5 Budget decisions

* **2026-11-28:** Ethan expected about $400 at first (the design estimate
  counted only grams used and no tools or spares). He wants **lean BOMs**:
  order the minimum now and reorder later (for example 1 LW-ASA spool, not 2).
  **No filament dryer.**
* **US sellers only, no AliExpress.** An AliExpress pass was tried, and
  branded parts cost the same or more once duty is in, so everything moved to
  US sellers (PR 22/25).
* **2026-12-01:** he aimed for $1,000–1,200 but **accepted going over (about
  $1,325–1,420) for the all-fiberglass build**.
* **2026-12-02 (professor's review):** shipping per seller, Las Cruces gross
  receipts tax 8.39 % and **15 % contingency** were added, plus flight spares,
  a crash spar set, survey markers and telemetry. **2026-12-04: Ethan took the
  15 % contingency back out** ("take off contingency"). The spares and crash
  spar set stay. **Software (Ansys,
  SolidWorks and so on) is NOT a cost item**, because the university
  partnership provides it. Only physical tools count.
* **Current budget (PR 32):** see section 7.

### 5.6 CAD and analysis workflow (decided 2026-12-01, NOT started)

* **The Python recipe is the CAD source of truth.**
* A CadQuery reader of the recipe will export **STEP** plus **zoned shell
  surfaces** (one per laminate zone) and the load cases.
* **Ansys** runs on the laptop: a **full licence (not student)** with
  **ACP and Mechanical**, so there are no node limits, driven from Python with
  PyACP/PyMechanical so it stays automated:
  * ACP Pre: materials, rosettes, plies, draping, flat patterns and the ply
    book.
  * Mechanical: the load cases.
  * ACP Post: Tsai-Wu/Puck failure, face wrinkling, core shear.
* **SolidWorks** (Ethan owns it) is the presentation model (assembly,
  drawings, renders) from the same STEP.
* **Fusion 360** stays as the viewer and for iteration.
* **No CATIA** (Ethan asked whether he needed CATIA CPD: no). Fusion can't do
  composites.
* The Ansys version and whether PyAnsys is installed on the laptop are **not
  yet confirmed**.
* **Ethan said DON'T START yet.** Wait for his go.

### 5.7 Iteration and versioning rules (Ethan, 2026-12-01)

* **Never overwrite old designs.** Keep every iteration side by side, because
  the evolution has portfolio value.
* New CAD iterations get **new recipe files and new Fusion script folders**
  (for example `MantaMapperCAD_v4`). Superseded recipes are frozen in
  `cad/iterations/<version>/`, and superseded plots go in `docs/img/cad_vN/`
  or `docs/img/vN/`.
* `tests/test_remote_id.py` checks that v2, v3, v2.1 and v3.1 still
  regenerate byte for byte.
* New designs are new docs (v4 got `docs/design_v4.md` and `mission_v4.toml`,
  and `mission.toml` was left alone).

### 5.8 Other decisions worth knowing

* **No hard wingspan limit** (2026-11-27/28). The optimizer span bound is
  2.40 m.
* **Remote ID:** BlueMark db120 **standalone** module (48 × 38 × 28 mm, 25 g,
  $60). The Holybro option needs a custom ArduPilot OpenDroneID build that may
  not fit the F405's 1 MB flash. It is pinned beside the battery in both pods
  (CAD v2.1/v3.1). `weights.py` still books 12 g for it.
* **Flight controller:** SpeedyBee F405 WING APP (full size).
* **Telemetry:** SiK V3 915 MHz MAVLink pair (the professor wants telemetry),
  on top of the ELRS control link.
* **Camera trigger:** ArduPilot distance triggering (`CAM1_TRIGG_DIST`),
  TRIG/CAM logs and a feedback pin. The Pi logs trigger-to-exposure latency
  so geotags use the real exposure time (CAM-6). Autofocus is off and the lens
  is locked at infinity in software (CAM-5). Shake test it, and glue the lens
  only if the focus moves. A spare module is $25.
* **Roll tune for survey:** `RLL2SRV_TCONST` 0.8–1.0 s. A stiff 0.5 leaves yaw
  wag in the model. **Rolling shutter** (about 71 ms readout, assumed) is the
  biggest image risk (CAM-7, to measure).
* **Camera mount:** tilted 6° forward on a swappable wedge. The alternative,
  +11° panel incidence, breaks trim and stall.
* **Long runs go on the laptop** (section 8).

---

## 6. The professor's review and how each point was answered

Ethan's research professor reviewed the one-pager and BOM on 2026-12-02. Her
own comments are in a 2-page PDF (section 13). She called it "a really solid
first pass". The full traceability table is in `docs/review_traceability.md`,
and in summary:

| # | Her point | Answer |
|---|---|---|
| 1 | Figures show the old 1.84 m iteration | Re-render the one-pager from v4 (**pending, one-pager on hold**) |
| 2 | Remove expensive tools used only on the final line | Software is out of the budget (university). Physical tools stay only where needed |
| 3 | Resolution budget is tight, and above 330 ft kills it | Plan at 92 m / 300 ft for a worst-case 3.0 cm, with terrain following |
| 4 | Doesn't account for bad imaging | Image budget: forward blur 0.32 px at 1/2000 s, rotation blur 0.44 px, focus margin. Rolling shutter is the main risk (CAM-7) |
| 5 | Kill autofocus, glue the lens | AF off, lens at infinity, glue only if the shake test moves it |
| 6 | Timing control, does ArduPilot do it? | Yes: distance triggering, logs, feedback pin, Pi latency logging |
| 7 | She is sending an AMD camera kit | AMD-size bay in the pod. Weigh it before it flies |
| 8 | Still happy to buy the Pi camera | Camera Module 3 stays |
| 9 | Skeptical of the weight; state the margin; analyse at 1.5 kg | v4 sized at 2.0 kg, built ≤ 85 % in both builds |
| 10 | Cost per hectare against the eBee X | We don't claim cost per hectare. We claim low entry cost, open design and repairability. v4 doubles hectares per flight |
| 11 | Did Dutch roll trade away image quality? | Not measurably (0.06 → 0.095 changes the yaw rate 15 %, roll unchanged). The roll tune and rolling shutter matter more |
| 12 | Pi Zero risky at full-res cadence; buy a Pi 4 and Pi 5 | Settled on the **Pi 5** only (Ethan). CAM-1 must show 1.5 Hz |
| 13 | UBECs good | Kept, and the Pi 5 gets its own 5 V 5 A BEC |
| 14 | Hinges for the elevons? | Blenderm hinge tape |
| 15 | Shipping and tax | Per-seller shipping, Las Cruces GRT 8.39 % |
| 16 | Crash replacement spar tubes | A full spare spar set |
| 17 | Flight spares, 15 % contingency | 2 servos, blade pairs, a second pack. The 15 % contingency was added, then removed by Ethan on 2026-12-04 |
| 18 | No markers or GPS for map accuracy | Rev 2 added 10 checkerboard targets, stakes, a 100 m tape, phone GNSS; rev 6 dropped them (Ethan, 2026-12-08): GSD is shown from known objects in the map, marker test optional later |
| 19 | "I want telemetry" | SiK pair, sized into the v4 pod |
| 20 | Compare with quadcopters | At 3 cm a quad covers about a quarter of the area per battery. Density altitude hurts both about equally (about 11 % power), so don't claim otherwise |
| 21 | Identify the users | NMSU Extension rangeland (Spackman) and USDA-ARS Jornada first; pecans, chile and arroyo flood mapping second; non-DJI buyers after the FCC Covered List (22 Dec 2025) |
| 22, 24 | Raise coverage to the VLOS max | v4: 100 ha per flight, 150 ha still lands with 37 % |
| 23 | Looks like an eBee; agree on the novelty | The pipeline plus flight validation plus payload-driven sizing, not the shape |

Market references checked 2026-12-01: eBee X $17,500 (Geo Networking), 220 ha
at 2.5 cm/px. WingtraOne GEN II dealer quote only, 460 ha at 2.7 cm/px, now
superseded by WingtraRAY. Skywalker X8 $290 kit / $469.99 with power. Mavic 3E
about 79 ha at 3 cm. Details are in `docs/users_novelty.md`.

---

## 7. Budget and bill of materials

The source is `docs/bom.md` and `docs/bom.csv`, generated by `python -m
manta_mapper.bom --md docs/bom.md --csv docs/bom.csv`
(`src/manta_mapper/bom.py`). **PR 32 (merged 2026-12-04) is the current
budget.** It sizes the BOM to the 1.87 m v4 planform and
removes the contingency (Ethan, 2026-12-04).

| | Test build + flights | Composite add-on | Whole project |
|---|---:|---:|---:|
| Parts to buy | $1,545 | $606 | $2,151 |
| Shipping | $100 | $49 | $149 |
| Tax (8.39 %) | $129 | $51 | $180 |
| **Budget** | **$1,774** | **$706** | **$2,480** |

**Rules for the BOM:**
* US sellers only, no AliExpress.
* Every line is a real product link. ✓ means the price was read on the page,
  and *est.* means an estimate.
* Amazon prices date from about 2026-11-28 and need re-checking in the cart.
* Items Ethan owns are listed and marked, so there are two totals: the true
  project cost and what is left to buy.
* Nothing is to be ordered yet, because the build is on hold.

**Rev 3 changes:** X2814 1100KV ($29.99, ReadyMadeRC), 60 A 32-bit plane ESC
(V-Good RC, $23.99, GetFPV), 11x6 folding blades on the same 30 mm spinner
and collet, and a 3S2P Samsung 50S pack (6 cells at $4.99 plus about $30 for a
battery-shop build). The spare pack is 3S2P and the spare blades are 11x6. The
hi-start and tow hook are optional, outside the totals.

**PR 32 changes:** the sizing check now reads the v4 optimizer result. The tip
tube cut is 391 mm (fits 500 mm tubes), and the root tubes and glass check out.
The v4 panel's 25.6° sweep makes the two-panel nest 1220 mm long, more than a
48 in sheet, so the BOM buys **2 EPP sheets, one panel each**. That adds $40
to parts, and the offcuts cover the fins and skids. The 15 % contingency line
is gone.

**Open BOM follow-ups:**
* Confirm the 11x6 blade root fit and the X2814 shaft size before ordering.
* Out of stock at the last check: Pi 5 4 GB ($110), the Flywoo pack (now
  replaced) and WREKD film.
* The battery strap (TPU) and control horns (PETG) are printed but not yet in
  the CAD.

**What Ethan owns:** PLA and PETG filament, calipers, luggage scale,
soldering iron, multimeter, covering iron, microSD. **He does NOT own an RC
transmitter**, so the radio stays in the BOM. He has no Li-ion charger or
bench PSU. TPU is borrowed.

**Budget history**, for context: about $570–780 in the original brief, then
about $990 (PR 17), $1,240 test / $1,846 whole (PR 25, audited), $1,942 /
$2,754 (rev 2, PR 28, professor's items), $1,990 / $2,802 (rev 3, v4
propulsion), $2,040 / $2,852 (PR 32, v4 sizing, second EPP sheet), then
**$1,774 / $2,480 with the contingency removed** (PR 32, 2026-12-04).

---

## 8. Ethan's preferences and working rules

* **Merging:** Ethan merges by telling a thread **"merge it"**. Threads never
  merge on their own, and only on his say-so. PRs are assigned to him with a
  review request.
* **Margins:** he prefers **comfortable, robust margins** over tight
  optimized ones when margin is cheap. He wants a "solid project footing". Flag
  trade-offs rather than squeezing to the limit.
* **Durability over aesthetics:** the plane must not break every flight.
* **Purchasing:** lean, order the minimum, reorder later, **US sellers only,
  no AliExpress**, no filament dryer. Software is not a budget item.
* **Fusion 360:** runs only on Ethan's machine. **Threads write the script and
  Ethan runs it himself.** Fusion scripts ship as standalone zips (recipe JSON
  beside the script).
* **Long runs** (full test suites, builds, runs over 10 min) go on **his
  laptop via Remote Control** (Ethan chose 2026-11-28). Ask again after 30
  days or 3 failed laptop runs. If the laptop lacks the tool or isn't
  reachable within 2 min, run in the cloud and say so. The optimizer has been
  run in the cloud (about 15–16 min on 4 cores).
* **The laptop can't push to GitHub** (no GitHub sign-in there). Results come
  back as text through Remote Control, and a cloud session commits them.
* **Versioning:** never overwrite old designs (5.7).
* **Portfolio documentation:** at each milestone, suggest a short shot list
  (hero, exploded, section cut, process) and offer cloud renders. When he
  drops screenshots in, add them to the repo docs with captions. During the
  build: photos of printed parts, test fits and the weigh-in.
* **Writing style he asked for:** for the one-pager, a **strict 1 page**,
  two-column research-paper style (serif, prose, numbered captions), with the
  BOM as a separate PDF. He asked for research-paper style over slide style.
* **Don't start paused work** (the CAD/Ansys workflow, ply book, FEA, ordering,
  printing) until he says go.
* **He has flown RC**, so skip the simulator phase.

---

## 9. Tools and environment

### 9.1 Ethan's laptop ("Ethans_Laptop")

* 2023 ASUS ROG Zephyrus G16, Intel i7-13620H (10 cores / 16 threads),
  **16 GB RAM, upgrading to 32 GB soon**.
* Project folder: **`C:\Users\ethan\Projects\manta-mapper`**, a clone of the
  repo. Not the "Torpedo" folder, which is unrelated.
* **OpenVSP 3.57.1** in `%USERPROFILE%\OpenVSP`. OpenVSP is blocked in the
  cloud, so VSPAERO always runs here. The 3.57 API uses GeomSet/ThinGeomSet to
  pick VLM or panel and `UnsteadyType=STABILITY_DEFAULT`. VLM takes about
  30 s a run, panel about 10 min. **Panel mode fails** (broken mesh at the
  fin/wing-tip joint). VSPAERO's built-in sideslip derivatives (0.01° step)
  are noise, so use explicit ±4° beta runs. The F1/F3 stability file on the
  1.92 m design was broken (Cm_q +0.86), reproducibly. `vspaero analyse`
  crashed if the `--plots` dir was missing (fixed in PR 21).
* **WSL 3.0.5 + Ubuntu-24.04** (root, no first-run user) with **OpenFOAM
  v2406** (`/usr/lib/openfoam/openfoam2406/etc/bashrc`).
  `C:\Users\ethan\.wslconfig`: memory=11GB, processors=16, swap=8GB. Raise it
  to about 26 GB after the RAM upgrade, then `wsl --shutdown`. Sparse VHD is
  on.
  * Run a case with `wsl -d Ubuntu-24.04 -u root -- bash -lc 'source
    /usr/lib/openfoam/openfoam2406/etc/bashrc; cd
    /mnt/c/Users/ethan/Projects/manta-mapper/cfd/runs/<case> && ./Allrun'`.
  * CFD cases live in `manta-mapper\cfd\runs` (Ethan's choice). Solving on
    WSL's own disk (`~/runs`) and copying back is faster.
  * Quirks: Allrun skips creating `0/` when the mesh was copied by hand, and a
    detached nohup in WSL dies when the wsl call ends.
  * Measured: the laptop is **not faster per cell** than the cloud (about
    4 s per M cells per iteration at 8 ranks, against about 1.7 s on 4 cloud
    cores; memory-bandwidth bound). Use both in parallel: cloud sweeps, laptop
    big meshes.
* **Ansys** full licence with ACP + Mechanical (version and PyAnsys not
  confirmed).
* **SolidWorks** (owned) and **Fusion 360** (he runs scripts himself).
* Laptop Fusion script folders: `MantaMapperCAD` (v1, 1.84 m),
  `MantaMapperCAD_v2_1p92m` (v2 printed), `MantaMapperCAD_v3_molded`, plus
  `MantaMapperCAD_v2_1_rid` and `MantaMapperCAD_v3_1_rid`. Ethan ran v2.1 and
  v3.1 in Fusion on 2026-12-02, and both are now superseded by v4.

### 9.2 Cloud

* The Python pipeline, optimizer, tests and most analysis run in the cloud
  container. `pip install -e ".[dev]"`, then `pytest`.
* **OpenFOAM in the cloud:** Ubuntu's apt OpenFOAM v1912 is **broken** for
  function objects ("sha1" IOstream error). Use Docker
  `opencfd/openfoam-run:2406` (start dockerd first). Renders need apt
  `libosmesa6` plus pyvista.
* The GitHub CLI works through `gh api` (REST).

### 9.3 Printer and shop

* **Creality K2 Pro, 300 × 300 × 300 mm.** Printed parts must fit or be split
  into sections. The printed pod is split at the centreline plus one cut at
  x = 173 mm plus a 25 mm TPU nose. The pod prints with the x = 173 cut face
  down.
* LW-ASA is the pod material (240–260 °C, about 0.43 g/cm³ at 40 % flow; the
  CAD assumes 0.70). The M2.4 calibration plan prints three runs: 250/65,
  255/55 and 260/48.
* PETG for the mold tiles (8 tiles, about 3.7 kg at 15 % infill, 3 spools).

### 9.4 Software stack in the repo

Python, AeroSandbox (VLM), NeuralFoil, OpenVSP/VSPAERO, OpenFOAM, manifold3d
(mesh CAD), Fusion 360 API, ArduPilot and Mission Planner (with SITL planned),
WebODM, CadQuery (planned) and PyAnsys (planned).

**Key run commands** (also in the README):

```bash
python -m manta_mapper.optimize config/mission_v4.toml --camera-kit pi5_bay --sik --design-mass 2.0 \
  --catalogue m110 --builds glass,printed --free-pod-thickness --wide-pod \
  --screen 160 --polish 4 --maxiter 80 \
  --report docs/optimizer_v4_report.txt --json docs/optimizer_v4_result.json --plots docs/img/v4   # ~16 min
python -m manta_mapper.cad config/mission.toml --iteration v3.1 --json cad/manta_cad_molded.json ...  # see cad/iterations/README.md
python -m manta_mapper.bom --md docs/bom.md --csv docs/bom.csv
python -m manta_mapper.testprints generate | check
```

### 9.5 Bugs and gotchas already found

* **AeroSandbox VLM rate derivatives** turn p, q, r about the geometry origin
  (pod nose), not `xyz_ref`. This is fixed in `aero.run_vlm`
  (`_operating_point`). The fix dropped Dutch roll from 0.092 to about 0.07 on
  the first optimum and forced the M1.6 re-run.
* **AeroBuildup** is rejected for the neutral point (biased 6–8 % MAC
  forward).
* **CFD SST** can't resolve CL_max at this Re (S5010 2-D peaks at cl 0.76
  against NeuralFoil's 1.2). Fully turbulent CFD drag is an upper bound.
* The M2.3 CG bookkeeping bug (battery stops at x = 5 mm) is fixed in M2.5.
* The 1.8 kg KV260 optimizer run needs a bigger motor than the old catalogue
  had (now covered by `m110`).

---

## 10. Milestone and PR history

All merged. Dates are 2026.

| PR | Milestone | Date | Result |
|---|---|---|---|
| 1 | M1.1 requirements + constraints | Nov 25 | survey geometry, constraint diagram. 4 cm/px impossible under 400 ft; energy is easy and stall drives the design |
| 2 | M1.2 airfoils | Nov 25 | S5010 outer, MH 78 centre (NeuralFoil at real Re, Cm gates) |
| 3 | M1.3 geometry | Nov 25 | 14-variable BWB, baseline 1.525 m, 0.402 m², AR 5.8 |
| 4 | M1.4 aero + stability | Nov 26 | NP 33.6 % MAC, CG 261–275 mm, stall 8.7 m/s inboard first, camera tilt 6° |
| 5 | M1.5 weights + propulsion | Nov 26 | 1.20 kg built, X2216 + 10x6 + 3S1P P45B, ~$470 |
| 6 | M1.6 optimizer | Nov 26 | design-to-cost optimizer (LHS screen + COBYLA) |
| 7, 8 | M1.7 VSPAERO | Nov 28 | rate-derivative bug fixed; re-run optimum 1.84 m; NP 3 % MAC fwd; CG band 8 mm fwd |
| 9 | M2.2 structure | Nov 28 | telescoping spar, sleeve, carry-through; gusts and tip strikes govern |
| 10 | M2.1 CFD | Nov 28 | OpenFOAM: fine-mesh NP 284.6 mm, SM 9.3 % at CG 260.5; CG band holds |
| 11, 12 | M2.3 scripted CAD | Nov 28 | one recipe → Fusion script + manifold3d STLs; first Fusion run built everything |
| 13 | M2.4 test prints | Nov 28 | coupons, fit gauges, 35 checks, weigh-in checker |
| 14, 15 | M2.5 electronics | Nov 28 | every bought part modelled; 56/56 Fusion parts built |
| 16, 17 (closed), 20 | BOM v1 | Nov 28 – Dec 1 | first shopping list, then real links, then sectioned test/composite |
| 18 | M2.6 composite skins | Dec 1 | fiberglass baseline, wrinkling → XPS 250 + breakaway, three-stage README |
| 19 | M1.6b optimizer re-run | Dec 1 | 1.92 m, AR 8.6, drooped breakaway fins kept, 18 N breakaway |
| 21 | M1.7c VSPAERO of 1.92 m | Dec 2 | Dutch roll 0.06–0.08 accepted, VAL-10 added |
| 22 (closed), 25 | BOM audit | Dec 2 | US sources, fit checks, aramid belly; $1,240 / $1,846 |
| 23, 24 | M2.7 molded pod + molds | Dec 1 | glass shell CAD, 8 PETG mold tiles, CAD v3; internals 98 g vs 40 assumed |
| 26 | M2.7b Remote ID fit | Dec 2 | db120 beside battery, CAD v2.1/v3.1, no printed part or mold changed |
| 27 | Users and novelty brief | Dec 2 | users, quad/eBee comparison, novelty claim |
| 28 | BOM rev 2 | Dec 2 | professor's items; Pi 5 only; tax, shipping, contingency |
| 29 | M1.8/M1.9 payload + imaging | Dec 2 | camera kit as a design input, imaging budget, Dutch roll vs images |
| 30 | **M1.10 design v4** | Dec 3 | 1.872 m, 2.0 kg design, Pi 5 bay, 100 ha, hand launch + hi-start backup, traceability table |
| 31 | **BOM rev 3** | Dec 3 | v4 propulsion; $1,990 / $812 / $2,802 |
| 32 | BOM v4 sizing, no contingency | Dec 4 | 2 EPP sheets; $1,774 / $706 / $2,480 |
| 33 | Project status report | Dec 4 | this document (first version) |
| 34 | Status report rename | Dec 8 | HANDOFF.md → PROJECT_STATUS.md |
| 35 | **Layout-first tool + v5 baseline** | Dec 8 | `layout.py`, 1.80 m, 1.8 kg, 4S1P, 20 % reserve, traceability v5 |
| 36 | BOM rev 6 | Dec 17 (merged) | v5 propulsion, purchases marked bought, survey gear dropped |
| 37 | v5 VSPAERO + v5b layout | Dec 17 (merged) | Dutch roll ~0.08 accepted, CG band 12 mm forward |
| 38 | M4.0/M4.1 wildfire study + span trade | Dec 17 (merged) | dual-use study; crown fire later dropped |
| 39 | **M5.0 KR260 trade + design v6 + BOM rev 7 + CAD v6** | Dec 17 (merged) | 2.0 m, hi-start, net; STEP, full, printed and 1:3 CAD |
| 40 | Markforged Mark Two parts | Dec 17 (merged) | motor mount, tow hook, sleeve ribs (+4.4 g) |

Each milestone has its own doc in `docs/` (the README table links them). Doc
names: `requirements, airfoils, geometry, aero_stability, weights_propulsion,
optimizer, vspaero, cfd, structures, composites, cad, electronics,
test_prints, molded_pod, remote_id, payload_imaging, users_novelty,
design_v4, review_traceability, bom, plan, design_v5_baseline,
review_traceability_v5, wildfire_feasibility, standoff/README, v6/README`.

---

## 11. Design iterations (CAD versions)

| Version | What | Status |
|---|---|---|
| v1 | 1.84 m wing, printed LW-ASA pod, EPP panels, electronics | superseded, frozen recipe only |
| v2 | 1.92 m wing, same printed pod | superseded by v2.1 |
| v3 | 1.92 m wing, molded fiberglass pod, 8 PETG mold tiles | superseded by v3.1 |
| v2.1 | v2 + db120 Remote ID | was the test build; superseded by v4 |
| v3.1 | v3 + db120 Remote ID | was the composite build; superseded by v4 |
| v4 | 1.872 m, payload bay, thicker pod, X2814, 3S2P | sized (PR 30); superseded before CAD by the layout-first reset |
| v5 | 1.80 m, Pi 5, 4S1P, layout first | sized (PR 35); superseded by v6 before CAD |
| **v6** | 2.0 m, KR260 + Pi 4, hi-start, net, sized for 3.5 kg | **frozen; CAD in `cad/v6`, `cad/v6_full`, `cad/v6_printed`, `cad/v6_scale_1to3`, `cad/v6_markforged` (CadQuery, `tools/`)** |

The aerodynamic design lineage: 1.525 m baseline (M1.3) → 1.668 m (M1.6,
invalidated by the rate bug) → 1.836 m (M1.6 re-run) → 1.916 m (M1.6b,
composite) → 1.872 m v4 → 1.80 m v5 (layout first) → **2.00 m v6**.

Molded pod details (v3/v3.1, carry into v4): a flat parting plane
z = −0.68 + 0.0016x with no undercuts, 8 tiles (2 halves × 4) of 236 × 194 mm,
PVC belly x 59–206 mm ±65 mm. The pack slot is set from CAD masses. The CAD
airframe came out about 1308 g against 1189 g in `weights.py`, because the
printed internals were 98 g against 40 g assumed. Trim candidates: root plates
and ribs, and the 34 g nacelle.

---

## 12. On hold, open items and next steps

### 12.1 On hold until Ethan says go

* **M2.8 ply book, M2.9 shell FEA, M2.10 sandwich coupon**, and molds resized
  for the v6 pod.
* The CAD → Ansys ACP/Mechanical → SolidWorks workflow (5.6). The v6 STEP
  files are ready for it.
* The composite build.

### 12.2 Next steps (updated 2026-12-17)

1. **Finish the 1:3 desk model** and note anything that is hard to assemble
   before printing the full-size pod.
2. **Wind-tunnel scale test** (planned internally): compare lift slope,
   pitching moment and neutral point with VLM/VSPAERO.
3. **Printed test build** from `cad/v6_printed`: four LW-ASA pod sections,
   TPU nose, EPP wing from the wing guide. Weigh the parts against the plan
   (CAD 2,249 g vs layout 2,278 g). The KR260 dummy sits 50 mm aft for the CG;
   the real board needs ~50 g tail ballast or longer pack rails.
4. **Still to model:** wiring runs, magnets and bolts, net and belly pads, the
   hi-start rig.
5. **Electronics bench** (playbook): flight controller, receiver, GPS and
   airspeed first; KR260 + IMX547 weight, 12 V power and hot-box test (the
   last thing that could change the pack); Pi 4 + Camera Module 3 at 1.5–2 Hz
   (CAM-1); trigger/geotag software against ArduPilot SITL.
6. **Before first flight:** FAA registration, TRUST, Remote ID, v6 SITL
   setup, flight test plan (VAL list), hi-start release speed ≥ 11.7 m/s.
7. Markforged: which fibres the lab stocks and its cost rules; the X2820 bolt
   pattern for the printed mount.

### 12.3 Other open items

* `weights.py` still books 12 g for Remote ID (the db120 is 25 g).
* The battery strap and control horns are not in the CAD.
* Test items from M2.2: fin tape pull force, rib boss/sleeve pull test, AC-10
  sandbag wing test, landing IMU g.
* The Camera Module 3 hole pattern and pitot exit were open in M2.3, and
  were partly addressed in M2.5.
* **Stretch goals:** bungee catapult, export the pipeline model to ArduPilot
  SITL (suggested, still open), autonomous landing.
* Grams to trim on the printed build if needed: the printed-pod wall
  thickness, the extra EPP skin, root plates and ribs, the nacelle.

---

## 13. Files outside the repository

**On Ethan's laptop (since 2026-12-17):**

| Folder | What it is |
|---|---|
| `C:\Users\ethan\Projects\manta-mapper\` | the git repo, kept on `main` |
| `C:\Users\ethan\OneDrive\Desktop\Manta Mapper\` | fabrication exports, regenerated from the repo: `01_STEP\glass`, `01_STEP\printed`, `02_Print\v6_printed`, `02_Print\markforged`, `02_Print\scale_1to3` (with the print plates), `03_Wing_guide`, empty `04_SolidWorks`, `05_Ansys`, `06_Reports`, and `_archive` (superseded plate, git bundles of the old laptop-only branches and stash, move log). Its README names the repo commit it came from |
| `C:\Users\ethan\Projects\manta-mapper-runs\` | generated analysis output kept out of git: VSPAERO v5, v6 and M1.6b runs, results zips, plots, v6 renders, the 1:3 model build folder. README plus a move log |

**In the project's shared file folder:**

Some deliverables live in the project's shared file folder
(`/mnt/project-files/`) rather than in the repository. This is what each item
is and whether the repo has a copy.

| Folder / file | What it is | In the repo? |
|---|---|---|
| `bom/bom.md`, `bom/bom.csv` | BOM rev 2 copies | yes, and newer (`docs/bom.*`) |
| `bom/v2/Manta_Mapper_BOM_rev6.pdf`, `bom/v2/bom_rev6.html` | **designed PDF of the current BOM** (rev 6, v5 baseline, no contingency for now, survey gear dropped, professor purchases subtracted) and its HTML source | **no**, the only PDF of the current BOM |
| `bom/v2/Manta_Mapper_BOM_rev5.pdf` | rev 5 PDF (PR 32, v4, no contingency, $2,480) | no, superseded |
| `bom/v2/Manta_Mapper_BOM_rev3.pdf`, `rev4.pdf` | earlier BOM PDFs (with the 15 % contingency) | no, superseded |
| `bom/v2/Manta_Mapper_BOM_rev2.pdf`, `bom/v2/bom.html` | rev 2 PDF and its HTML source | no, superseded |
| `brief/users_novelty.md` | users/novelty brief | yes (`docs/users_novelty.md`) |
| `composites/composite_study.py`, `profile.py` | scratch scripts for the composite study | no; the results are in `composites.py` + `docs/composites.md` |
| `m23/` | Fusion zip v1, cad.md copy, renders, portfolio images and exploded GIF/MP4 | yes (`cad/fusion/`, `docs/cad.md`, `docs/img/fusion/`) |
| `m24/` | test-print STL/CSV zip, plan copy, coupons image | yes (`cad/testprints/`, `docs/test_prints.md`); regenerate with `testprints generate` |
| `m25/` | Fusion zip with electronics, showcase script, renders | yes (`cad/fusion/`, `docs/electronics.md`, `docs/img/`) |
| `m27/` | molded pod Fusion zip v3, layout images, doc copy | yes (`cad/fusion/MantaMapperCAD_v3_molded`, `docs/molded_pod.md`) |
| `m28/` | Fusion zips v2.1 / v3.1, layout images, Remote ID doc | yes (`cad/fusion/*_rid`, `docs/remote_id.md`) |
| `manta-mapper/laptop_cases/` | two OpenFOAM fine-mesh case setups (α 2.5°, 5.2°) | case writer in `src/manta_mapper/cfd.py`; raw results only on the laptop in `cfd\runs` |
| `manta-mapper/spanwise_loading_F1.png`, `vspaero_comparison_v2.png` | plots | yes (`docs/img/v2/`) |
| `onepager/Manta_Mapper_OnePager.pdf` | **strict 1-page project summary** (1.92 m design, PR 25 numbers) | **no** |
| `onepager/Manta_Mapper_Project_Summary.pdf` / `.docx` | about 5-page research-paper-style summary | **no** |
| `onepager/Manta_Mapper_BOM.pdf` | BOM appendix to the one-pager (PR 25 numbers) | no, superseded by the BOM rev 5 PDF |
| `onepager/one.html`, `paper.html`, `bom.html`, `f1–f4.png`, `strip.png`, `timeline.png` | HTML sources and figures for the PDFs (rendered with Playwright `page.pdf`, letter size) | no; only needed to edit the PDFs |
| `uploads/` professor's review (2-page PDF) | **her written comments on the one-pager and BOM** | **no** (paraphrased in `docs/review_traceability.md`) |
| `uploads/` AMD Kria KR260 datasheet (12-page PDF) | the AMD kit's datasheet | **no** |
| `uploads/` about 20 PNGs and 1 AVI | Ethan's Fusion screenshots and screen recording | partly (selected ones in `docs/img/fusion/`) |
| `handoff/Manta_Mapper_Handoff.pdf` | the 2026-12-04 version of this report as a PDF | the markdown is `docs/PROJECT_STATUS.md` |
| `handoff/Professor_Review_2026-12-02.pdf`, `handoff/AMD_Kria_KR260_Datasheet.pdf` | named copies of the two uploaded PDFs above | no |

Three Claude Docs also exist outside the repo: the editable one-pager (about
6 pages), the "Project Briefing" with talking points and likely Q&A, and the
composite study doc. Their content is covered by the repo docs and this
report.

---

## 14. Working rules at a glance

The short version of section 8, for quick reference:

> Manta Mapper: Ethan's engineering portfolio project, a hand-launched BWB
> flying-wing mapping UAV designed by an automated Python pipeline. Repo:
> EthanDiaz10/manta-mapper. Read docs/PROJECT_STATUS.md first.
>
> * Only merge a PR when Ethan says "merge it".
> * Prefer robust, comfortable margins over tight optimized ones.
> * Never overwrite old designs. New CAD iterations get new recipe files and
>   Fusion folders.
> * Ethan runs Fusion 360 scripts himself. Ship them as standalone zips.
> * Long runs (over 10 min, full suites, VSPAERO, big CFD) go on his laptop
>   via Remote Control in C:\Users\ethan\Projects\manta-mapper. The laptop
>   can't push to GitHub.
> * BOM: US sellers only, no AliExpress, lean orders, no contingency line.
>   Software is not a cost item.
> * Paused until Ethan says go: the Ansys/SolidWorks workflow, ply book, shell
>   FEA, one-pager refresh, ordering and printing.
> * The current design is v4 (docs/design_v4.md). The printed build has only
>   18 g of weight margin.
