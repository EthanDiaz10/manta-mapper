# Manta Mapper: project status report

**Written 2026-12-03, updated 2026-12-17.** A single, complete summary of the
project for anyone new to it: where the design stands, every decision and the
reasoning behind it, and the working rules. The 2026-12-17 update adds the
layout-first process (v5), the wildfire/dual-use studies, the 2026-12-14
direction change and design v6 (frozen 2026-12-15) with its CAD, and is true
for `main` on 2026-12-17 (through PR 40). Older sections are kept and marked where v6
supersedes them. The repository is the source of truth for code and numbers. This
report is the source of truth for **why** things are the way they are, for
Ethan's preferences, and for anything that only lived in chat.

Repository: <https://github.com/EthanDiaz10/manta-mapper> (aircraft name:
**Manta Mapper**). Owner: Ethan (GitHub `EthanDiaz10`).

---

## Contents

1. [What the project is](#1-what-the-project-is)
2. [Current state in one page](#2-current-state-in-one-page)
3. [Mission, requirements and targets](#3-mission-requirements-and-targets)
4. [The current design (v6)](#4-the-current-design-v6)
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

**Direction since 2026-12-14 (advisor meeting).** The aircraft keeps the
100 ha mapping job and adds **standoff fire observation**: watching prescribed
burns and local weed burns from outside (perimeter, spread) with the AMD
**KR260 + IMX547** vision kit running on-board ML. It does not fly into plumes,
and crown fire and in-plume sensing are out. It launches from a **bungee
hi-start every flight** and is recovered in a **net**. This made the aircraft
bigger (design v6, 2.0 m, section 4).

**Design process since v5 (2026-12-08): layout first.** The real parts are laid
out as true-size blocks where the CG needs them, the pod is drawn round them,
and the wing is then sized and checked with margins chosen up front. The
optimizer code is now a checking and trade-study tool, not the designer. See
`docs/optimizer.md` ("Current method") and `docs/design_v5_baseline.md`.

**Novelty claim (agreed in the PR 27 brief).** The claim is the integrated
mission-to-manufacture pipeline, validated against flight data, with the
**payload as a design input**. The BWB shape is **not** the novelty, because it
looks like an eBee, and we say so.

---

## 2. Current state in one page

*As of 2026-12-17.*

* **PRs 35–40 are merged** (PRs 36–40, the v5 follow-ups and all v6 work, on
  2026-12-17). Old branches still open or unmerged on GitHub (#23/#24 molded
  pod, #27 pod brief, later commits on #33/#34 for the handoff report) are
  superseded by this report and the v6 docs.
* **The current design is v6, frozen 2026-12-15** (`docs/v6/README.md`):
  2.0 m wing span (2.25 m tip to tip with the drooped fins), pod 420 × 260 mm at
  1.9 × MH 78, **2.65 kg design mass, 2.22 kg built (glass)**. It carries the
  **KR260 + IMX547** for on-board ML and a **Pi 4 + Camera Module 3** colour
  mapping camera, flies 100 ha and lands with 45 % (L/D 12). Propulsion is a
  **SunnySky X2820 920KV, 11x7 folding prop, 4S2P Molicel P45B, 80 A ESC**,
  chosen up front so it never needs swapping for future add-ons (it still
  passes at 3.5 kg). Launch is a **bungee hi-start**, recovery a **net**.
* **Checks:** stall 9.76 m/s at the forward CG (limit 10 for the hi-start);
  VSPAERO spiral 14.1 s (≥ 12), Dutch roll 0.080 (≥ 0.08, measured in flight as
  VAL-10); neutral point 13.6 mm forward of the VLM, carried in the layout as
  `np_shift_mm = -14`. **Tight:** the airspeed window is 2.7 m/s against 3.0,
  set by the Pi 4's 1.5 Hz trigger cap; a 2 Hz bench result widens it.
* **CAD exists for v6**, all scripted (CadQuery, `tools/cad_v6.py`):
  `cad/v6/` (frozen STEP of the shape plus blocks), `cad/v6_full/` (glass
  aircraft, 56 parts), `cad/v6_printed/` (EPP/LW-ASA test build with mass
  dummies, print-ready STLs, wing build guide), `cad/v6_markforged/` (Mark Two
  carbon-printed motor mount, tow hook, ribs) and `cad/v6_scale_1to3/` (1:3
  desk model to rehearse assembly). All checks pass.
* **Budget (BOM rev 7, v6):** **$1,755 to buy** for the whole project
  ($1,300 test build plus flights, $455 composite add-on), including shipping
  and tax, no contingency. The true all-in cost is $2,413, because $693 was
  already bought by the professor and $228 is owned or borrowed by Ethan.
* **Next (section 12):** bench-test the KR260 (mass, 12 V power, hot box), the
  Pi 4 camera rate, and the hi-start release speed on the test build.

### State on 2026-12-04 (v4), kept for history

* **All PRs 1–33 are merged.** PR 30 (design v4) and PR 31 (BOM rev 3) were
  merged on 2026-12-03, PR 32 (BOM sized to the v4 planform, contingency
  removed) and PR 33 (this report, first version) on 2026-12-04, all at
  Ethan's request.
* **The current design is v4 (M1.10).** It has a 1.872 m span, is sized at a
  2.0 kg design mass, and builds to 1.644 kg in glass and 1.682 kg printed.
  It carries a Raspberry Pi 5 in a bay the size of the AMD board, flies
  100 ha per flight at 3 cm/px and lands with 54 % battery. Propulsion is an
  X2814 1100KV with a folding 11x6 prop on a 3S2P Samsung 50S pack. It is
  hand launched, with a bungee hi-start as the backup.
* **Flagged risk: the weight margin on the printed (test) build is only
  18 g** (1.682 kg against the 1.70 kg cap, which is 85 % of 2.0 kg). The glass
  build has 56 g. Weigh the printed pod as it is built. If it runs over, cut
  the printed-pod wall thickness and the extra EPP skin first.
* **No v4 CAD exists yet.** The newest CAD is v2.1 (printed) and v3.1
  (molded), both at the old 1.92 m wing. CAD v4 is the next big design step.
* **The budget is about $2,480 for the whole project** ($1,774 for the test
  build plus flights, $706 for the composite add-on), including shipping and
  tax. **No contingency:** Ethan dropped the 15 % contingency on 2026-12-04.
* **Paused until Ethan says go:** the CAD → Ansys → SolidWorks workflow, the
  ply book (M2.8), shell FEA (M2.9), the one-pager refresh, and all
  ordering and printing.
* **New finding from writing this report.** The AMD datasheet Ethan uploaded
  is for the **Kria KR260** Robotics Starter Kit: 132 × 140 × 36 mm, 235 g,
  **12 V 3 A input**. The v4 bay was sized to the **KV260** (119 × 140 ×
  36 mm). If the professor's kit is the KR260, the bay is **13 mm too narrow**
  and the board needs a 12 V supply, which a 3S pack can't give directly
  (9.9–12.6 V). Confirm which kit is coming. See section 12.

---

## 3. Mission, requirements and targets

The numbered requirements are in `docs/requirements.md` and the mission is
data in `config/mission.toml` (original), `config/mission_v4.toml`,
`config/mission_v5.toml`, `config/mission_fire.toml` (fire setup study) and
`config/mission_v6.toml` (**current**). Each new design gets a new file and the
old ones stay. The history:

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

### 3.2a v5 and v6 targets (2026-12-07 to 2026-12-14)

* **v5 (`mission_v5.toml`, frozen by Ethan 2026-12-07/08):** as v4, but the
  **landing reserve is 20 %** (Ethan lowered it from 30 % on 2026-12-08), with
  the 15 % energy margin still on top. Pi 5 only, AMD kit on the bench. Hand
  launch, stall ≤ 8.8 m/s at the design mass. Smaller than v4 where possible.
* **v6 (`mission_v6.toml`, 2026-12-14, current):** the same as v5 except the
  launch limits. **Bungee hi-start every flight**, so **stall ≤ 10 m/s** (release
  at about 12–15 m/s, 1.2–1.5 × stall) and **wing loading ≤ 8 kg/m²** (the
  hand-launch cap of 6 is lifted). The camera trigger rate cap is **1.5 Hz** (the
  Pi 4 + Camera Module 3 must prove it on the bench, CAM-1), and the plan uses
  ≤ 70 % of it. Still 100 ha at 3 cm/px, landscape camera, 92 m plan altitude,
  1220 m / ISA + 25 °C design day. Recovery is by net.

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

## 4. The current design (v6)

From `docs/v6/README.md`, `docs/v6/analysis_v6.json`, `docs/vspaero_v6_report.txt`
and `cad/v6*/README.md`. Sized with the layout-first process (section 1 and
`docs/optimizer.md`): layout fit and CG, then design mass = built / 0.85, then
the analysis chain at that mass, then the fixed propulsion and the spar at the
3.5 kg growth mass, then VSPAERO.

| | v6 (current) | v5 (2026-12-08) | v4 (2026-12-02) |
|---|---|---|---|
| wing span (fin roots) / tip to tip | **2.00 m / 2.25 m** | 1.80 m / 2.02 m | 1.872 m / 2.08 m |
| pod chord × width, thickness | **420 × 260 mm, 1.9 × MH 78** | 387 × 222 mm, 1.60 × MH 78 | 387 × 222 mm, 1.69 × MH 78 |
| design mass / built (glass) | **2.65 / 2.22 kg** | 1.8 / 1.44 kg | 2.0 / 1.64 kg |
| payload | **KR260 + IMX547 (ML), Pi 4 + Camera Module 3 (mapping)** | Pi 5 + CM3 | KV260-size bay + Pi 5 |
| launch / recovery | **bungee hi-start / net** | hand / belly | hand (hi-start backup) / belly |
| stall at forward CG | **9.76 m/s** (limit 10) | 8.58 (limit 8.8) | 8.78 (limit 8.8) |
| Dutch roll damping | **0.080 VSPAERO**, 0.098 model | 0.081 VSPAERO, 0.087 model | 0.092 model |
| spiral (time to double) | **14.1 s VSPAERO** (≥ 12) | 14.2 s model, stable in VSPAERO | 12.2 s model |
| cruise L/D (model) | 18.4 | 17.2 | 17.9 |
| propulsion | **X2820 920KV, 11x7, 4S2P P45B, 80 A** | X2814 900KV, 10x7, 4S1P P45B | X2814 1100KV, 11x6, 3S2P 50S |
| 100 ha lands with (L/D 12 / 10) | **45 % / 38 %** (need 20 % + 15 %) | 34 % / 24 % at design mass | 54 % (need 30 %) |
| spar | **14x12 > 12x10 > 10x8**, 0.63 of allowable at 3.5 kg | not re-sized | 12x10 > 10x8 > 8x6 (M2.2, 1.92 m) |

**Layout** (`config/layout_v6.toml`, 5 mm clearance, CG solved): the 4S2P pack
(cells across) on floor rails, with a lite-ply deck above it carrying the KR260
under a scooped, louvred hatch for its fan. The IMX547 and Camera Module 3 sit
in the nose over belly windows with the Pi 4 beside them; FC, ESC and radios
outboard; a 50 × 50 × 25 mm spare add-on slot aft with 12 V and 5 V rails. CG
243 mm at the forward end of the 243–258 mm band (CAD: 241–256 mm); the pack
slides ±10 mm to trim. Avionics power 22.8 W, of which the KR260's 15 W is an
**estimate**.

**Future add-ons:** at 3.5 kg the propulsion still passes (T/W 0.61) and 100 ha
lands with 30 %, but the stall rises to about 11.2 m/s, which needs a stronger
launcher. Thermal (FLIR Lepton) is a future add-on only.

**Two builds, one shape** (CAD section 11):
* **Glass flight aircraft** (`cad/v6_full/`): molded glass shell in two halves,
  XPS-core panels, 2,276 g in CAD against 2,218 g in the layout (within 5 %).
* **Printed test build** (`cad/v6_printed/`): LW-ASA pod in four sections plus
  a two-piece TPU nose cap, hot-wired EPP panels under film, the same spar.
  **Mass dummies** (KR260 = 235 g steel plate, IMX547 60 g, Pi 4 55 g) fly on
  the first hi-start launches so a bad launch only breaks foam and plastic. The
  KR260 dummy sits 50 mm aft of the real board's spot to keep the CG on the
  band; the real board in this airframe needs about 50 g of tail ballast or
  longer pack rails.

**What is tight / open:** the airspeed window (2.7 against 3.0 m/s, camera
rate), Dutch roll right at 0.08 (flight test, VAL-10), and every KR260 number
(mass of the camera kit assumed, 15 W estimated, 0–35 °C lab rating with an
open fan). The optimizer's old `fit_problems` pod check still flags the KR260;
the layout tool's 3-D fit supersedes it.

### 4.1 Design v4 (superseded by v5 and v6, kept for history)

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
the call in chat or on a decision card. Section 5.0 is new in the 2026-12-17
update. Where it overrides an older entry below, the older entry is kept as
history and 5.0 says so.

### 5.0 Decisions from 2026-12-07 to 2026-12-17 (v5, wildfire study, v6)

**Process**
* **2026-12-08, layout first (M3.1).** After the first true 3-D fit showed
  v4's parts did not fit where the CG needed them, the order changed: freeze
  the requirements, lay out the real parts, draw the pod round them, then size
  and check the wing with chosen margins. The optimizer became a checking and
  trade tool (`docs/optimizer.md`, "Current method"). The write-up for the
  professor is the Claude Doc "Manta Mapper: Why the Concept Design Process
  Changed".
* **2026-12-08, every limit is a config number.** "One airframe, two setups":
  each mission is its own config file kept side by side, and the tools report
  what each choice costs (`mission_v5.toml`, `mission_fire.toml`,
  `mission_v6.toml`).

**v5 (2026-12-07/08), superseded by v6**
* Requirements frozen 2026-12-07: Pi 5 flies, the AMD kit is **bench-only**
  (reversed on 2026-12-14), hand launch, as small as the mission allows.
* **Landing reserve 30 % → 20 %**, 15 % energy margin kept on top (2026-12-08).
* **Dutch roll of about 0.08 accepted** (meets the 0.08 requirement, short of
  the 0.09 robust target), measured in flight with yaw doublets (VAL-10). The
  v5b layout carried the CG band 12 mm forward for the VSPAERO neutral point.
* **Map-accuracy survey gear dropped** (2026-12-08): GSD is shown from objects
  of known size in the map; no absolute-accuracy claim; marker test optional.
* **BOM rev 6** (2026-12-08/09): the professor's purchases taken out of the
  to-buy totals and her 40 A ESC reused (later a bench ESC); contingency
  removed again "for now"; EPP bought as two 14 × 48 in sheets.

**Wildfire study and dual use (M4.0/M4.1, 2026-12-08/09)**
* M4.0 feasibility study only (`docs/wildfire_feasibility.md`): a real fire
  aircraft is a second program (catapult, net, TFR partner). Two cheap pieces
  fit now: the aircraft as a turbulence sensor from its own logs, and a small
  weather pod.
* **Ethan: make the wildfire case work with one airframe and two setups, span
  left open.** The span trade picked **2.0 m** (about 1.0 kg of sensor room in
  the fire setup, stock pultruded spar, more hand-launch margin for the mapper).
  2.2 m bought only about 0.16 kg more room and needed a custom spar.

**The 2026-12-14 advisor meeting → v6**
* **Use case:** 100 ha mapping plus **standoff observation** of prescribed and
  local weed burns (perimeter and spread). No flight into plumes; crown fire and
  in-plume sensing are out, so the heavy catapult fire setup with about 1 kg of
  in-situ sensors is no longer the target.
* **The KR260 + IMX547 kit flies** and does the on-board ML (reverses the v5
  bench-only call). The AMD board is confirmed as the **KR260** (132 × 140 ×
  36 mm, 235 g, 12 V), which closes the KV260/KR260 question in 12.2. It
  needs a 12 V buck-boost, a ducted air path and a hot-day bench test.
* **Colour mapping camera: Pi 4 (8 GB, already owned) + Camera Module 3**; the
  Pi 5 is dropped from the BOM (−$130). The trigger cap is 1.5 Hz.
* **Thermal (FLIR Lepton) is a future add-on only**, not in the KR260 kits.
* **Bungee hi-start every flight** (stall ≤ 10 m/s, wing loading ≤ 8 kg/m²) and
  **net recovery**. The M5.0 trade showed hand launch with the KR260 sits right
  at the 9 m/s edge at 2.0 m, and growing the span does not fix it because the
  airframe grows too. This replaces hand launch (5.3) as the baseline.
* **Propulsion and spar are bought once, sized for 3.5 kg of future add-ons:**
  X2820 920KV + 80 A ESC + 11x7 + 4S2P P45B, spar 14x12 > 12x10 > 10x8.
* **2.0 m wing kept** from the dual-use trade; the pod is redrawn layout-first
  round the KR260 (420 × 260 mm, 1.9 × MH 78).

**v6 freeze and CAD (2026-12-15)**
* **Frozen with the baseline fins** (16° droop) after VSPAERO. The fin-droop 8°
  and dihedral 2° variants were rejected: they buy spiral margin the baseline
  already has (14.1 s) at the cost of Dutch roll (0.070 / 0.061 against 0.080).
  NP 13.6 mm forward of the VLM, carried in the layout as `np_shift_mm = -14`.
* **Scripted CadQuery CAD is the source of truth for v6** (`tools/cad_v6.py`),
  with STEP out for SolidWorks / Fusion / Ansys. v6 went straight from the
  layout to a scripted CadQuery model, with no JSON recipe or Fusion script
  (the 5.6 plan had a CadQuery reader of the recipe). The Ansys and SolidWorks
  steps of 5.6 are still on hold.
* **The printed test build is its own model** (`cad/v6_printed/`) so the two
  builds never get mixed up, and it flies **mass dummies** first.
* **Wing build guide** with 1:1 plans and hot-wire templates for the EPP panels
  (`tools/v6_wing_guide.py`).
* **1:3 desk model** (`tools/v6_scale_model.py`) to rehearse the assembly
  before the full-size pod is printed. Not meant to fly.

**2026-12-17**
* **Markforged Mark Two** (NMSU has one): print the motor mount (was a hand-cut
  G10 firewall), the tow hook (was an aluminium hook) and the spar-sleeve inner
  ribs (were PETG) in Onyx with continuous carbon. +4.4 g in all. The tow hook's
  finger now points **aft**, the usual glider tow hook, which also fixes the
  forward-pointing finger in `cad_v6.py`.
* **Files reorganized:** the laptop repo is on `main`; generated run output
  (VSPAERO runs, results zips, plots, renders) moved out of the repo to
  `C:\Users\ethan\Projects\manta-mapper-runs`; the fabrication exports (STEP,
  print plates, STLs, wing guide) sorted in the OneDrive `Manta Mapper` folder
  (section 13).

### 5.1 Redesign direction (v4), Ethan, 2026-12-02

*v4 is superseded by v5 and v6 (5.0). The payload-as-input and both-builds
rules carried forward; the hand launch, the Pi 5 and the optimizer-led sizing
did not.*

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

*Superseded on 2026-12-14: v6 maps with the Pi 4 Ethan already owns, and the
KR260 does the ML (5.0). Kept for the reasoning.*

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

*Superseded on 2026-12-14: v6 uses the hi-start for every flight (5.0). The
hi-start kit and tow-hook notes below still apply.*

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
(`src/manta_mapper/bom.py`).

**Current budget: BOM rev 7 (2026-12-14/15, design v6).** No contingency
(Ethan, 2026-12-08). The professor's purchases ($693) and what Ethan owns or
borrows ($228) are listed but not in the to-buy totals.

| | Test build + flights | Composite add-on | Whole project |
|---|---:|---:|---:|
| Parts to buy | $1,118.56 | $374.49 | $1,493.05 |
| Shipping | $88.00 | $49.00 | $137.00 |
| Tax (8.39 %) | $93.43 | $31.42 | $124.85 |
| **Budget** | **$1,299.99** | **$454.91** | **$1,754.90** |

All-in project cost including what is already bought or owned: $2,413.39.
Rev 7 changes: X2820 920KV ($34.99), V-Good 80 A ESC ($44.49; the professor's
40 A ESC becomes a bench ESC), 11x7 folding blades, 4S2P Molicel P45B
shop-built pack (spare is a second 4S2P), Pi 5 removed (Pi 4 owned), 12 V
buck-boost for the KR260, Pi 4 heatsink, hi-start, 14x12 root spar. The
Mark Two parts (2026-12-17) use NMSU's printer and are not yet in the BOM.

The v4-era budget (PR 32) below is kept for history.

**PR 32 (merged 2026-12-04)** sized the BOM to the 1.87 m v4 planform and
removed the contingency (Ethan, 2026-12-04).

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
* **The laptop can push branches over HTTPS** (first done 2026-12-17; before
  that it had no GitHub sign-in and results came back as text for a cloud
  session to commit). It has **no `gh` CLI**, so pull requests are opened and
  merged from the cloud or on github.com.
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
  repo. Not the "Torpedo" folder, which is unrelated. Since 2026-12-17 it is
  kept on `main`, with generated run output (VSPAERO runs, results zips, plots,
  renders) in **`C:\Users\ethan\Projects\manta-mapper-runs`**, outside git, and
  the fabrication exports in the OneDrive `Manta Mapper` folder (section 13).
  The laptop-only branches and an old stash are backed up there as git bundles.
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
* **Markforged Mark Two at NMSU** (from 2026-12-17): Onyx (nylon + chopped
  carbon) with continuous carbon, glass or Kevlar in chosen layers, bed
  320 × 132 × 154 mm. Used for the v6 motor mount, tow hook and inner ribs
  (`cad/v6_markforged/`, print settings in its README).
* v6 printed pod sections are cut at x = 200 mm and the centreline, the
  largest is 236 × 210 × 91 mm, so every printed part fits the K2 Pro with
  10 mm margin.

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
| 35 | **M3.1 layout first + v5 baseline** | Dec 8 | layout tool (3-D fit, CG solve); v5 1.80 m, 1.8 kg; 20 % reserve; v5 VSPAERO; v5b forward CG band; v5 traceability |
| 36 | BOM rev 6 + manifold3d < 4 pin | Dec 8–9 (merged Dec 17) | v5 parts; survey gear dropped; professor purchases subtracted, her 40 A ESC reused; contingency removed; manifold3d 4.0 broke the byte-for-byte CAD tests |
| 37 | v5 VSPAERO, v5b layout, Dutch roll accepted | Dec 8 (merged Dec 17) | VSPAERO `--mass`; v5b CG band 12 mm forward; VAL-10 |
| 38, 39, 40 | **M4.0/M4.1, M5.0, M6 design v6** and its CAD | Dec 9–17 (merged Dec 17; the branches build on each other) | wildfire study and dual-use span trade (2.0 m); KR260 standoff trade; v6 layout, analysis, VSPAERO and freeze; BOM rev 7; full, printed and 1:3 CAD; wing guide; Mark Two parts (tow hook finger aft) |
| (this update) | Docs catch-up | Dec 17 | optimizer method, this report, README and requirements brought up to v6 |

Each milestone has its own doc in `docs/` (the README table links them). Doc
names: `requirements, airfoils, geometry, aero_stability, weights_propulsion,
optimizer, vspaero, cfd, structures, composites, cad, electronics,
test_prints, molded_pod, remote_id, payload_imaging, users_novelty,
design_v4, review_traceability, bom, plan`.

---

## 11. Design iterations (CAD versions)

| Version | What | Status |
|---|---|---|
| v1 | 1.84 m wing, printed LW-ASA pod, EPP panels, electronics | superseded, frozen recipe only |
| v2 | 1.92 m wing, same printed pod | superseded by v2.1 |
| v3 | 1.92 m wing, molded fiberglass pod, 8 PETG mold tiles | superseded by v3.1 |
| v2.1 | v2 + db120 Remote ID | was the test build; superseded by v4 |
| v3.1 | v3 + db120 Remote ID | was the composite build; superseded by v4 |
| v4 | 1.872 m, payload bay, thicker pod, X2814, 3S2P | sized (PR 30); never got CAD, superseded |
| v5 / v5b | 1.80 m, Pi 5 + 4S1P, layout-first | layout only (`config/layout_v5*.toml`), superseded |
| **v6** | 2.0 m, KR260 + Pi 4, hi-start, 4S2P | **frozen STEP of the shape plus blocks (`cad/v6/`)** |
| **v6 full** | glass flight aircraft, every component, 56 parts | **current design model (`cad/v6_full/`)** |
| **v6 printed** | LW-ASA + EPP test build, mass dummies, wing guide | **the test build (`cad/v6_printed/`)** |
| v6 Mark Two | carbon-printed motor mount, tow hook, ribs | swap-in parts for both builds (`cad/v6_markforged/`) |
| v6 1:3 | desk model of the printed build | assembly rehearsal print (`cad/v6_scale_1to3/`) |

The full table with commands is `cad/iterations/README.md`. The v6 models are
made by scripts in `tools/` (CadQuery), not by Fusion scripts.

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

### 12.0 v6 open items (2026-12-17, current)

From `docs/v6/README.md` and the v6 CAD READMEs:

1. **Bench the KR260 + IMX547:** weigh the kit (the camera mass is assumed),
   log the 12 V current while it runs a model (15 W is an estimate), and run a
   hot-box test with the ducted, louvred hatch (the kit is rated 0–35 °C).
2. **Bench the Pi 4 + Camera Module 3 at 1.5–2 Hz** (CAM-1). A 2 Hz pass widens
   the airspeed window past 3 m/s.
3. **Hi-start release speed** on the EPP test build: it needs ≥ 1.2 × 9.76 =
   11.7 m/s.
4. **Print the 1:3 desk model** to rehearse assembly, then the full-size
   printed pod and the Mark Two parts. Pull-test the tow hook on a luggage scale.
5. **CAD detail pass** (not yet modelled): wiring runs, magnets and panel
   bolts, the separate TPU nose cap on the glass model, mold tiles, glass ply
   zones for Ansys ACP, net-recovery contact pads.
6. When the real KR260 goes into the printed airframe: about 50 g of tail
   ballast or longer pack rails (re-check with the layout tool).
7. Re-render the one-pager from v6 (on hold until Ethan says go).
8. Shared trim item from M4.1: cruise elevon at the aft CG about 3.6° against
   3°; fix with reflex or washout, or narrow the aft CG limit.

Sections 12.2 and 12.3 below are the v4-era list, kept for history. Items 1–3
of 12.2 are done or replaced (VSPAERO on v6, v6 CAD, KR260 confirmed).

### 12.1 On hold until Ethan says go

* The CAD → CadQuery STEP → Ansys ACP/Mechanical → SolidWorks workflow (5.6).
* **M2.8 ply book, M2.9 shell FEA, M2.10 sandwich coupon.**
* **The one-pager and summary refresh.** They still show the 1.92 m design and
  PR 25 numbers, and get re-rendered from v4 once the concept is settled.
* All of **Part 2**: ordering, test prints (M2.4), the build and flights
  (M3.1–M3.6). The timeline in the one-pager was design and electronics
  mock-ups Dec 2026–Jan 2027, test build Feb 2027 at the earliest, composite
  build after the test flights.

### 12.2 Next steps (recommended order)

1. **VSPAERO on the v4 finalists** (laptop). Watch Dutch roll and spiral.
2. **CAD v4** in a new folder (`MantaMapperCAD_v4`), with the old folders
   kept. Include the payload bay, the Pi 5 air path, the SiK radio, the
   **flush tow-hook point** and the db120. Then **check the printed-build
   mass against the 18 g margin** with real CAD masses. CAD has run heavier
   than the weights model before (1308 g against 1189 g).
3. **Resolve the AMD board size.** The uploaded datasheet is the **KR260**:
   132 × 140 × 36 mm, 235 g, 12 V 3 A input. The bay is sized for the **KV260**
   at 119 × 140 × 36 mm. If the professor's kit is the KR260, widen the bay
   13 mm and add a 12 V boost/buck-boost supply. Its 235 g is under the 300 g
   assumed. Weigh the real kit and re-run with `--camera-kit kv260` (or a new
   `kr260` kit).
4. Before ordering, confirm the 11x6 blade root and the X2814 shaft (BOM
   PR 32 is merged).
5. **CAM-1 bench test** on the Pi 5 (`tools/pi/camera_trigger.py`): 1.5 Hz at
   full resolution, for ≥ 40 min. Also CAM-5 focus, CAM-6 latency, CAM-7
   rolling shutter.
6. Re-render the **one-pager** from v4 when Ethan accepts it.
7. Re-size the spar (M2.2) and composite laminate for the v4 planform and
   2.0 kg.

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
| `C:\Users\ethan\OneDrive\Desktop\Manta Mapper\` | Fabrication exports, regenerated from the repo: `01_STEP\glass`, `01_STEP\printed`, `02_Print\v6_printed`, `02_Print\markforged`, `02_Print\scale_1to3` (with the print plates), `03_Wing_guide`, empty `04_SolidWorks`, `05_Ansys`, `06_Reports`, and `_archive` (superseded plate, git bundles of the laptop-only branches and stash, move log). Its README names the repo commit it came from |
| `C:\Users\ethan\Projects\manta-mapper-runs\` | Generated analysis output kept out of git: VSPAERO v5, v6 and M1.6b runs, results zips, plots, v6 renders, the 1:3 model build folder. README plus a move log |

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

> Manta Mapper: Ethan's engineering portfolio project, a hi-start-launched BWB
> flying-wing UAV for 100 ha mapping and standoff fire observation, designed
> layout-first with an automated Python analysis pipeline. Repo:
> EthanDiaz10/manta-mapper. Read docs/PROJECT_STATUS.md first.
>
> * Only merge a PR when Ethan says "merge it".
> * Prefer robust, comfortable margins over tight optimized ones.
> * Never overwrite old designs. New CAD iterations get new recipe files and
>   Fusion folders.
> * Ethan runs Fusion 360 scripts himself. Ship them as standalone zips.
> * Long runs (over 10 min, full suites, VSPAERO, big CFD) go on his laptop
>   via Remote Control in C:\Users\ethan\Projects\manta-mapper. The laptop
>   can push branches but has no gh CLI, so PRs are opened from the cloud.
> * BOM: US sellers only, no AliExpress, lean orders, no contingency line.
>   Software is not a cost item.
> * Paused until Ethan says go: the Ansys/SolidWorks workflow, ply book, shell
>   FEA, one-pager refresh, ordering and printing.
> * The current design is v6, frozen 2026-12-15 (docs/v6/README.md): 2.0 m,
>   2.65 kg design, KR260 + Pi 4, X2820 + 4S2P, hi-start and net. CAD is
>   scripted CadQuery in tools/ (cad/v6_full, cad/v6_printed). Don't change a
>   frozen design: a change is a new version.
> * Fabrication exports live in OneDrive\Desktop\Manta Mapper; run output in
>   Projects\manta-mapper-runs. The repo is the source of truth.
