# Manta Mapper plan

Three stages, the way the project is told in the README and the portfolio:
the concept is designed and analysed by an automated pipeline, the airframe
is designed as a composite structure, then it is built and flown and every
prediction is checked. Each milestone ends with something that runs, builds
or flies, so mistakes surface early. Milestone numbers are historical (M2.x
started as "CFD and generated CAD"), so a stage can hold M1, M2 and M3 numbers.

## Stage 1: concept design and analysis

The pipeline from mission to a sized, checked aircraft, and the fidelity
ladder: NeuralFoil and VLM, then VSPAERO, CFD and the structure on the final
design. Since 2026-12-08 the design is made **layout first** (freeze the
requirements, place the real parts by CG, draw the pod around them, then size
and check the wing with chosen margins); the optimizer became a trade-study
tool. Milestone numbers after M1.10 follow the docs they came with.

| Milestone | Done when |
|---|---|
| M1.1 Requirements + constraint analysis | `python -m manta_mapper` prints survey geometry, the constraint-chart design point and first-cut sizing; tests pass in CI (done) |
| M1.2 Airfoil selection | NeuralFoil polars for reflexed candidates at the real Reynolds numbers, clean and as built; S5010 outer, MH 78 centre ([airfoils.md](airfoils.md)) |
| M1.3 Parametric geometry | `geometry.py` builds the BWB (centre pod, swept outer panels, drooped tip fins) from 14 design variables; baseline 1.53 m, 0.40 m², 5° washout ([geometry.md](geometry.md)) (done) |
| M1.4 Aero + stability | VLM + NeuralFoil strip drag: neutral point 33.6 % MAC, CG band 261–275 mm, trims within ±3° at cruise, stall 8.7 m/s starting inboard, short period 1.8 Hz; camera mount tilted 6° ([aero_stability.md](aero_stability.md)) (done) |
| M1.5 Weights + propulsion | 1.20 kg as built (EPP panels, LW-ASA pod), CG on 261 mm with no ballast, real inertia; X2216 1100KV + 10x6 folding + 3S1P P45B; 25 ha lands with ≥ 51 %, 50 ha with ≥ 33 % except at 1.5 kg and L/D 10; ~$470 ([weights_propulsion.md](weights_propulsion.md)) (done) |
| M1.6 Optimizer | design-to-cost optimizer returns a feasible lowest-cost/lightest design. Re-run after the M1.7 rate fix, span bound raised to 2.4 m: 1.84 m span, AR 8.0, 1182 g as built, $470, Dutch roll 0.093, stall 8.71 m/s. **M1.6b** re-run for the composite build, with fins free to point up and a tip-strike bank-angle check: 1.92 m, AR 8.6, no dihedral, near-flat 94 mm fins, Dutch roll 0.095, 1189 g, $554; 18 N fin breakaway ([optimizer.md](optimizer.md)) (done; VSPAERO re-check pending) |
| M1.7 VSPAERO check | top 3 designs run in VSPAERO 3.57 (VLM; panel mesh broken). Lift and drag agree, neutral point 3 % MAC forward (borderline PIPE-4). Found and fixed a rate-derivative bug: Dutch roll is really ~0.07, below the 0.09 margin. Re-checked on the 1.84 m re-run optimum: Dutch roll 0.11 with VSPAERO derivatives (0.07 pessimistic), NP still 3 % MAC forward, so CG band moves 8 mm forward ([vspaero.md](vspaero.md)) (done) |
| M1.8 Payload-driven centre body | camera kit (Pi Zero, Pi 4, Pi 5, AMD KV260) and SiK radio are design inputs (fit, mass, CG, power); centre-body thickness is a design setting (MH 78 thickness scaled, camber kept); board-fit check. Sweep on the 1.92 m wing: 20 % thick costs ~2 % L/D and buys CG range; Pi 5 needs a thicker pod and a ~1.7 kg design; the KV260 makes it a 1.8 kg aircraft ([payload_imaging.md](payload_imaging.md)) (done; payload-envelope optimizer run and CAD v4 next) |
| M1.9 Imaging margin | resolution budget (plan 92 m AGL for 3.0 cm worst case), focus/exposure, ArduPilot trigger timing, Dutch roll in turbulence with the autopilot closed (fin trade costs little; roll-loop tune and rolling shutter matter more), coverage to VLOS (Pi 5 landscape ~94 ha on 3S1P), weight margin (hand-launch ceiling 1.52–1.59 kg) ([payload_imaging.md](payload_imaging.md)) (done) |
| M1.10 Design v4 (payload-sized) | KV260-size bay with Pi 5 + SiK, centre-body thickness free, 100 ha at 3 cm with 15 % energy margin + 30 % reserve, sized at 2.0 kg with as-built ≤ 85 % in both the printed and glass builds. Result: 1.87 m span, 0.465 m², 1.69× thick centre body, stall 8.78 m/s, 1.64/1.68 kg built, X2814 1100KV + 11x6 + 3S2P; hand launch kept, bungee hi-start as backup; review traceability table ([design_v4.md](design_v4.md), [review_traceability.md](review_traceability.md)) (done; VSPAERO check and CAD v4 next) |
| v5 baseline, layout first (M3.1 in its doc) | process reset after the v4 3-D fit check; `layout.py` places true-size parts by CG; 1.80 m, 1.8 kg design, built 1.44 / 1.48 kg, 4S1P P45B, 20 % landing reserve; VSPAERO Dutch roll ~0.08 accepted, CG band 12 mm forward (v5b) ([design_v5_baseline.md](design_v5_baseline.md), [review_traceability_v5.md](review_traceability_v5.md)) (done) |
| M4.0 / M4.1 Wildfire study and dual-use span trade | in-plume sensing, crown fire and catapult variants studied; span 1.8–2.4 m traded for a mapper and a fire setup; crown fire later dropped ([wildfire_feasibility.md](wildfire_feasibility.md)) (done) |
| M5.0 KR260 flight trade | stand-off fire observation with the AMD KR260 + IMX547 flying: +0.45 kg built; 1.8 m fails stall; 2.0 m with a hi-start works ([standoff/README.md](standoff/README.md)) (done) |
| **M6 Design v6** | 2.0 m wing, 420 x 260 mm pod, 2.65 kg design / 2.22 kg built, KR260 + Pi 4 + Camera Module 3, X2820 920KV + 11x7 + 4S2P P45B, hi-start, net recovery, spar and propulsion sized for 3.5 kg, spare bay with 12 V / 5 V; VSPAERO spiral 14.1 s, Dutch roll 0.080; **frozen 2026-12-15** ([v6/README.md](v6/README.md)) (done) |
| M2.1 CFD | final design run in OpenFOAM (or ANSYS Student) at cruise and near stall; compared with VSPAERO. OpenFOAM v2406, k-ω SST, 0° to 14°: NP 279 mm (34.8 % MAC), between AeroSandbox and VSPAERO, so the M1.4 CG band holds; cruise CD 0.028 fully turbulent (upper bound); fin junction clean; stall starts inboard as predicted, CL_max not resolvable by SST at this Re ([cfd.md](cfd.md)) (done) |
| M2.2 Structure | spar sized for AC-10 and AC-13: telescoping pultruded 12x10 > 10x8 > 8x6 tubes in a 14x12 roll-wrapped sleeve, carbon strip carry-through; set by fin tip strikes and gusts (+5.7 g), not the 4 g manoeuvre; +32 g, +$27 ([structures.md](structures.md)) (done, analytic; joint FEA replaced by the M2.4 pull test and the AC-10 wingtip load test) |

## Stage 2: composite design

The airframe as a fiberglass composite structure: laminate sizing, surfaces
and scripted CAD, molds, ply book, FEA of the skins and coupons that check
the numbers before anything is built.

| Milestone | Done when |
|---|---|
| M2.6 Composite skins | laminate theory for the skins; face wrinkling sets the core (XPS 250) and a 20 N fin breakaway (18 N after M1.6b); elevon reversal 45 → 123 m/s (113 on the 1.92 m wing); sandwich pod belly; weights.py defaults to the composite build (1185 g model, battery 53 mm further forward) ([composites.md](composites.md)) (done) |
| M2.3 Scripted CAD | Fusion 360 Python script builds the printable sections from the pipeline output. The layout, cut search, payload packing and checks are in `cad.py`; one recipe drives the Fusion script and a manifold3d mesh build. Four LW-ASA half-sections + TPU nose fit the K2 Pro with 22 mm spare; 23 of 23 checks pass; printed parts +67 g on M1.5 ([cad.md](cad.md)) (Fusion script ran first time on the laptop, 2026-11-28) |
| M2.5 Detailed electronics | every bought part modelled from its datasheet (STEP files swap in when present), wiring routed, elevons cut free with horns and pushrods; 29 of 29 checks pass. Found: camera lens 10.5 mm (mount +5 mm), servos must lie on their side, 200 mm camera cable and motor-lead extension needed, M2.3 CG bookkeeping bug (pack is 2.4 mm forward of nominal, not 15 mm aft) ([electronics.md](electronics.md)) (done; Fusion run pending) |
| M2.4 Test prints | calibration box, fit gauge, joint-gap ladder and five slices of the real pod parts generated from the CAD recipe; slicer settings per material; 35 pass/fail checks and a weigh-in log that `testprints check` judges against the budget (mass, foamed density, battery position for the CG) ([test_prints.md](test_prints.md)) (plan ready; printing next) |
| M2.7 Molded pod CAD and molds | CAD regenerated for the molded pod: glass shell with a PVC belly, printed internals (root plates, ribs, tray, hatch frames, nose ring), pack about 50 mm forward with the CG closed on the CAD masses, camera moved aft of the floor strip, wiring rerouted; flat parting plane (no undercuts), eight PETG mold tiles (2 halves x 4, a half is too big for two) with flanges, cone keys, M5 clamp bolts and dowels; new Fusion script folder `MantaMapperCAD_v3_molded`; the printed pod kept unchanged as the test build. 61 of 61 checks pass. Found: internals weigh ~100 g, not the 40 g assumed, so the CAD puts the airframe at ~1308 g (printed test build: ~1301 g); molds need ~3.7 kg PETG ([molded_pod.md](molded_pod.md)) (done; Fusion run pending) |
| M6.1 CAD v6 STEP | frozen outer mould line + part blocks as STEP for hand CAD ([cad/v6](../cad/v6/README.md)) (done) |
| M6.2 CAD v6 full model | CadQuery script, 56 parts, glass build, all checks pass ([cad/v6_full](../cad/v6_full/README.md)) (done) |
| M6.3 CAD v6 printed test build | four LW-ASA pod sections + TPU nose, EPP wing build guide and templates, mass dummies ([cad/v6_printed](../cad/v6_printed/README.md)) (done) |
| 1:3 desk model | assembly rehearsal print of the printed build ([cad/v6_scale_1to3](../cad/v6_scale_1to3/README.md)) (printing, Dec 2026) |
| Carbon-printed parts | Markforged Mark Two motor mount, tow hook, sleeve ribs ([cad/v6_markforged](../cad/v6_markforged/README.md)) (files done) |
| M2.8 Ply book | flat patterns for every ply (orientation, overlaps, drop-offs, areal mass) generated from the surfaces; doubles as the layup instructions |
| M2.9 Shell FEA | layered-shell FEA of a panel and the pod (Ansys Student with ACP, or CalculiX) agrees with M2.6, in particular wrinkling and shear lag at the root and at the spar tube steps |
| M2.10 Sandwich coupon | glass on XPS 250 in four-point bend measures the wrinkling strain; first panel weighed against the ply book |

## Stage 3: manufacture and flight

| Milestone | Done when |
|---|---|
| M3.0 Test build (v6 printed) | LW-ASA pod sections and EPP panels from the M6.3 files, mass dummies in place of the KR260 kit; mass and CG measured (VAL-4); hi-start release speed ≥ 11.7 m/s; net recovery checked |
| M3.1 Composite build | panels hot-wired from XPS 250 and vacuum bagged with the ply book; pod laid up in molds resized for v6; assembled; mass and CG measured (VAL-4) |
| M3.2 Bench tests | Pi 4 + Camera Module 3 trigger at ≥ 1.5 Hz for 40 min (CAM-1) and distance triggering (CAM-1b); KR260 + IMX547 weight, 12 V power and hot-box test; failsafes (REG-5); Remote ID |
| M3.3 First flights | hi-start launches, trim and CG confirmed, net recovery |
| M3.4 Manual flights | stall, glides for the drag polar, cruise power, pitch doublets, yaw doublets for Dutch roll (VAL-1 to VAL-7, VAL-10) |
| M3.5 Autonomous survey | survey in AUTO building up to 100 ha, WebODM products (MIS-1, MIS-6); stand-off observation of a controlled burn with the KR260 |
| M3.6 Correlation report | predicted vs measured for every VAL target, with what was learned |

## Stretch goals

- Bungee catapult for future add-ons up to 3.5 kg (stall ~11.2 m/s there)
- Thermal camera add-on in the spare bay
- Export the pipeline model to ArduPilot SITL
- Autonomous landing

## Approach notes

- **Layout first, analysis second.** Real parts are placed before the wing is
  sized; the pipeline checks the design with chosen, robust margins instead
  of picking it.
- **Lowest fidelity that answers the question.** Cheap tools for trade
  studies; expensive ones (VSPAERO, CFD) only to check the frozen design.
- **Requirements are data.** One mission file drives everything; requirement IDs
  appear in the code next to the numbers they set.
- **Every assumption is a placeholder.** The constraint analysis starts from
  textbook guesses (CL_max, CD0, efficiencies). Each later module replaces one
  with a computed value, and flight tests check the result.
