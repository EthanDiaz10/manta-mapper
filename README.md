# Manta Mapper

A tailless blended-wing-body (BWB) flying-wing UAV for autonomous aerial
mapping and standoff fire observation. An automated pipeline designs it from
the mission requirements, the airframe is designed as a fiberglass composite
structure, and then it is built, flown and compared against its own
predictions.

**Mission (design v6, frozen 2026-12-15):** map 100 ha per flight at 3 cm/px
with a Raspberry Pi 4 + Camera Module 3 and land with a 20 % reserve plus a
15 % energy margin, and watch prescribed and local weed burns from outside the
smoke (perimeter, spread) with an AMD Kria KR260 + IMX547 running on-board ML.
2.0 m span, 2.65 kg design mass, bungee hi-start launch, net recovery, under
400 ft AGL in visual line of sight. Photos go to WebODM for an orthomosaic,
elevation model and 3D model. The design is in [docs/v6/README.md](docs/v6/README.md).
The original brief (25–50 ha, Pi Zero 2 W, hand launch, belly landing) is kept in
[docs/requirements.md](docs/requirements.md).

**How it is designed now (layout first, from v5):** the requirements are frozen,
the real parts are laid out as true-size blocks where the CG needs them, the pod
is drawn round them, and the wing is sized and checked with margins chosen up
front. The optimizer is now a checking and trade-study tool. See
[docs/optimizer.md](docs/optimizer.md#current-method-v5-onward-layout-first-the-optimizer-as-a-checking-tool).

![Manta Mapper in Fusion 360](docs/img/fusion/m23_hero.png)

New here? [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md) has the full project state, every decision and the working rules.

The project is told in three stages. See [docs/requirements.md](docs/requirements.md)
for the numbered requirements and validation targets and
[docs/plan.md](docs/plan.md) for every milestone.

## Stage 1: Concept design and analysis

An automated pipeline sizes the aircraft from the mission, then each result is
checked one step up a fidelity ladder.

Up to v4 (M1.1–M1.10):

```
mission requirements ─▶ constraint analysis ─▶ airfoils ─▶ parametric BWB geometry
                                                                │
     ┌──────────────────── design-to-cost optimizer ◀──────────┤
     │   aero (NeuralFoil ▶ AeroSandbox VLM), weights, propulsion, stability
     ▼
 VSPAERO panel/VLM check ─▶ OpenFOAM CFD ─▶ load cases and spar sizing
```

From v5 (M3.1) on, layout first:

```
frozen requirements ─▶ true-size part layout, pod drawn round it, CG solved (layout.py)
                                    │
                                    ▼
      design mass = built / 0.85 ─▶ analysis chain at that mass (optimize.evaluate:
      stall, trim, Dutch roll, spiral, fit) ─▶ fixed propulsion + spar at the growth mass
                                    │
                                    ▼
      VSPAERO (NP shift fed back into the layout) ─▶ freeze ─▶ scripted CadQuery CAD
```

| Step | What it found | Doc |
|---|---|---|
| Requirements and constraints (M1.1) | survey geometry for 3 cm/px, wing and power loading design point | [requirements.md](docs/requirements.md) |
| Airfoils (M1.2) | S5010 outer panels, MH 78 centre body, chosen at the real Reynolds numbers | [airfoils.md](docs/airfoils.md) |
| Geometry (M1.3) | 14-variable parametric BWB: pod, swept panels, drooped tip fins | [geometry.md](docs/geometry.md) |
| Aero and stability (M1.4) | neutral point, CG band 261–275 mm, stall starts inboard, camera tilt | [aero_stability.md](docs/aero_stability.md) |
| Weights and propulsion (M1.5) | every part weighed and placed; X2216 + 10x6 + 3S1P P45B | [weights_propulsion.md](docs/weights_propulsion.md) |
| Optimizer (M1.6, M1.6b) | 1.92 m span, AR 8.6, re-run for the glass build; fixes the baseline's weak Dutch roll; raising the fins for tip clearance costs too much damping | [optimizer.md](docs/optimizer.md) |
| VSPAERO (M1.7) | found and fixed a rate-derivative bug; neutral point cross-check; 1.92 m design: stable, Dutch roll marginal (flight-tested as VAL-10) | [vspaero.md](docs/vspaero.md) |
| CFD (M2.1) | OpenFOAM k-ω SST settles the neutral point; the CG band holds | [cfd.md](docs/cfd.md) |
| Structure (M2.2) | gusts and fin tip strikes, not 4 g, size a telescoping carbon spar | [structures.md](docs/structures.md) |
| Payload and imaging (M1.8, M1.9) | camera kit as a design input, thicker centre body; 3 cm needs ≤ 333 ft (plan 300 ft); fin trade costs little image quality, roll tune and rolling shutter matter more; Pi 5 landscape ~94 ha; hand-launch ceiling ~1.5 kg | [payload_imaging.md](docs/payload_imaging.md) |
| Design v4 (M1.10) | payload-sized: KV260-size bay, Pi 5, 100 ha per flight, 2.0 kg design with 15 % built-mass margin, both builds pass; 1.87 m span; hand launch with a bungee hi-start backup | [design_v4.md](docs/design_v4.md), [review_traceability.md](docs/review_traceability.md) |
| Layout first + design v5 (M3.1) | process change: parts laid out at true size, pod drawn round them, 3-D fit and CG solve; v5 1.80 m, 1.8 kg, Pi 5 + 4S1P; VSPAERO Dutch roll ~0.08 accepted (VAL-10) | [design_v5_baseline.md](docs/design_v5_baseline.md), [review_traceability_v5.md](docs/review_traceability_v5.md) |
| Wildfire study and dual use (M4.0, M4.1) | a full fire aircraft is a second program; one airframe with two setups; span trade picks 2.0 m (~1 kg of sensor room) | [wildfire_feasibility.md](docs/wildfire_feasibility.md) |
| KR260 standoff trade (M5.0) | flying the KR260 adds ~0.45 kg; hand launch sits at the 9 m/s edge, so hi-start; the pod has to be redrawn round the board | [standoff/README.md](docs/standoff/README.md) |
| **Design v6 (M6, current)** | 2.0 m, 2.65 kg design / 2.22 kg built, KR260 + IMX547 + Pi 4, X2820 + 4S2P sized for 3.5 kg add-ons, hi-start + net; stall 9.76 m/s; VSPAERO spiral 14.1 s, Dutch roll 0.080; 100 ha lands with 45 % | [v6/README.md](docs/v6/README.md), [vspaero_v6_report.txt](docs/vspaero_v6_report.txt) |

![Constraint diagram](docs/img/constraint_diagram.png)

## Stage 2: Composite design

The airframe is fiberglass over foam: XPS wing panels with a vacuum-bagged
±45° glass skin, a pod molded in printed molds with a sandwich belly, and the
carbon spar from stage 1. The CAD, molds and ply book come out of the same
pipeline.

| Step | What it found | Doc |
|---|---|---|
| Composite skins (M2.6) | laminate theory, face wrinkling sets the core (XPS 250) and an 18 N fin breakaway; elevon reversal 43 → 113 m/s; sandwich pod belly | [composites.md](docs/composites.md) |
| Scripted CAD (M2.3) | Fusion 360 script and mesh build from one recipe; parts split for the 300 mm printer | [cad.md](docs/cad.md) |
| Detailed electronics (M2.5) | every bought part from its datasheet, wiring routed, CG with real masses | [electronics.md](docs/electronics.md) |
| Test prints and coupons (M2.4) | fit gauges, pod slices, weigh-in log checked by script | [test_prints.md](docs/test_prints.md) |
| Molded pod CAD and molds (M2.7) | glass shell + printed internals, pack about 50 mm forward, camera behind the spar strip; flat parting plane, eight PETG mold tiles; printed pod kept as the test build | [molded_pod.md](docs/molded_pod.md) |
| Remote ID in both pods (M2.7b) | BlueMark db120 (48 x 38 x 28 mm) pinned beside the battery; tray, camera, printed parts and molds unchanged; CAD v2.1 / v3.1 kept beside v2 / v3 | [remote_id.md](docs/remote_id.md) |
| Ply book, shell FEA, sandwich coupon (M2.8–M2.10) | planned | [plan.md](docs/plan.md) |
| v6 CAD (M6.1–M6.3) | scripted CadQuery: frozen STEP, full glass aircraft (56 parts), printed test build with mass dummies and print-ready STLs, wing build guide with 1:1 hot-wire templates; all fit, clash and CG checks pass | [cad/v6](cad/v6/README.md), [cad/v6_full](cad/v6_full/README.md), [cad/v6_printed](cad/v6_printed/README.md) |
| v6 Mark Two parts and 1:3 model | carbon-printed motor mount, tow hook and ribs on NMSU's Markforged; 1:3 desk model with ready plates to rehearse assembly | [cad/v6_markforged](cad/v6_markforged/README.md), [cad/v6_scale_1to3](cad/v6_scale_1to3/README.md) |

All CAD iterations, old and new, are listed in [cad/iterations/README.md](cad/iterations/README.md).

![Skin strain against face wrinkling](docs/img/composites_strain.png)

## Stage 3: Manufacture and flight

Vacuum bag the panels, mold the pod, assemble and weigh, then fly: glide
tests, the drag polar, cruise power, stall, pitch doublets and an autonomous
survey, each compared with the prediction from stages 1 and 2 (plan
milestones M3.1–M3.6). On hold until the design work is finished. The build starts with a
cheaper test airframe (printed pod + EPP panels), then the composite one; the
sectioned bill of materials with every project cost is [bom.md](docs/bom.md).

## Running it

```bash
pip install -e ".[dev]"
python -m manta_mapper config/mission.toml --plot constraint_diagram.png
python -m manta_mapper.airfoils config/mission.toml --plots docs/img
python -m manta_mapper.geometry config/mission.toml --plots docs/img --vsp manta.vspscript
python -m manta_mapper.stability config/mission.toml --plots docs/img --report docs/stability_report.txt
python -m manta_mapper.weights config/mission.toml --plots docs/img --report docs/weights_report.txt
python -m manta_mapper.optimize config/mission.toml --report docs/optimizer_report.txt --json docs/optimizer_result.json --plots docs/img
python -m manta_mapper.structures config/mission.toml --report docs/structures_report.txt --json docs/structures_result.json --plots docs/img
python -m manta_mapper.composites config/mission.toml --report docs/composites_report.txt --json docs/composites_result.json --plots docs/img
python -m manta_mapper.payload config/mission.toml --report docs/payload_report.txt --json docs/payload_result.json --plots docs/img
python -m manta_mapper.imaging config/mission.toml --report docs/imaging_report.txt --json docs/imaging_result.json --plots docs/img
python -m manta_mapper.cad --build printed --json cad/manta_cad.json --dxf cad/templates --stl cad/stl --render docs/img/cad_parts.png --report docs/cad_report.txt --plots docs/img
pytest
```

Design v6 (layout first, analysis, CAD; CadQuery needed for the CAD tools):

```bash
python -m manta_mapper.layout config/layout_v6.toml --mission config/mission_v6.toml   # 3-D fit and CG
python tools/analyse_v6.py                                    # -> docs/v6/analysis_v6.json
python tools/make_v6_vsp_cases.py                             # VSPAERO cases (run on a machine with OpenVSP)
python tools/export_v6_step.py                                # -> cad/v6/
python tools/cad_v6.py                                        # -> cad/v6_full/
python tools/cad_v6.py --build printed                        # -> cad/v6_printed/
python tools/v6_wing_guide.py                                 # -> cad/v6_printed/wing_guide/
python tools/markforged_v6.py [--build printed]              # -> cad/v6_markforged/
python tools/v6_scale_model.py                                # -> cad/v6_scale_1to3/
python -m manta_mapper.bom --md docs/bom.md --csv docs/bom.csv
```

The report gives the survey geometry (altitude for 3 cm/px, photo footprint,
trigger interval, flight-line length), the constraint-chart design point
(wing loading and power loading), and a first-cut size for a guessed take-off
mass.

![Baseline geometry](docs/img/geometry_views.png)

## Repository layout

```
config/mission.toml     the original mission, as data (mission_v4/v5/v6, mission_fire: later missions, kept side by side)
config/layout_*.toml    true-size part layouts (v5, v5b, v6, v6_printed)
docs/                   requirements, plan, figures; docs/v6/ is the current design
tools/                  v6 analysis, trade studies, CadQuery CAD, wing guide, Mark Two parts, 1:3 model
src/manta_mapper/
  requirements.py       mission requirements and first-guess assumptions
  atmosphere.py         ISA atmosphere
  survey.py             GSD, footprint, overlap, flight lines, trigger rate
  constraints.py        wing-loading / power-loading constraint analysis, sizing
  airfoils.py           reflex airfoil comparison (NeuralFoil), gates, scores, plots
  geometry.py           parametric BWB: AeroSandbox model, reference values, checks, OpenVSP export
  aero.py               VLM + NeuralFoil strip drag, trim, stall (M1.4)
  stability.py          neutral point, CG band, flight modes, camera tilt (M1.4)
  propulsion.py         prop (BEMT), motor, Li-ion pack, parts search, mission energy (M1.5)
  weights.py            weight build-up, CG placement, inertia, M1.5 report (M1.5)
  optimize.py           design-to-cost optimizer: screen + COBYLA, coarse/full VLM (M1.6)
  payload.py            camera kit as a design input, centre-body thickness sweep (M1.8)
  imaging.py            resolution, exposure, Dutch roll in turbulence, coverage, weight margin (M1.9)
  structures.py         load cases, telescoping spar sizing, sleeve and carry-through (M2.2)
  composites.py         laminate theory, skin wrinkling, panel torsion, pod sandwich belly (M2.6)
  cad.py                scripted CAD: print split, sleeve mounts, hatches, tray, packing, checks, recipe (M2.3)
  cad_mesh.py           builds the CAD recipe as meshes (manifold3d): STLs, masses, fit checks (M2.3)
  cad_templates.py      DXF hot-wire templates for the EPP panels, fins and skid (M2.3)
  electronics.py        detailed bought parts, wiring routes, fit/CG checks, STEP hand-off (M2.5)
  layout.py             layout first: true-size blocks, 3-D fit, hatch lift-out, battery travel, CG solve (M3.1)
  vspaero.py            OpenVSP/VSPAERO case scripts and result analysis (M1.7)
  bom.py                bill of materials (docs/bom.md, docs/bom.csv)
  testprints.py         test-print coupons, fit gauges, check sheet, weigh-in log and checker (M2.4)
  validation.py         (placeholder for a later milestone)
cad/
  fusion/MantaMapperCAD/  Fusion 360 script that builds the parts from cad/manta_cad.json (v1–v3.1)
  manta_cad.json, stl/, templates/   generated recipe, printable STLs, DXF templates (v2.1 / v3.1)
  v6/, v6_full/, v6_printed/, v6_markforged/, v6_scale_1to3/   design v6 CAD (STEP, STL, reports)
  iterations/           every CAD iteration, kept side by side
tests/
```

## Credits

The idea of scripting a UAV concept design end to end was inspired by
openvsp-scripts by prahaas123. All code here is original.

## License

MIT
