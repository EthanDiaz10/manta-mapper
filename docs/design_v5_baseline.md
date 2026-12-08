# Design v5 baseline (M3.1, layout first)

Status: **draft baseline, 2026-12-08**. This is the first design from the reworked process. The requirements
are frozen first. The real parts are then laid out as true-size blocks where the CG needs them, and the pod is
drawn around them. Finally the wing is sized and checked with chosen margins. The analysis code is the same as in
M1.6 to M1.10, but it is now a checking tool and no longer picks the design. The write-up of the process change
for the professor is the Claude Doc "Manta Mapper: Why the Concept Design Process Changed".

## Frozen requirements (Ethan, 2026-12-07)

- The Raspberry Pi 5 is the flight computer. The AMD Kria kit is **bench-only** and has no bay in the aircraft.
- 100 ha per flight at 3 cm/px, with a 15 % energy margin on top of a **20 % landing reserve** (config/mission_v5.toml;
  Ethan lowered the reserve from 30 % on 2026-12-08).
- Hand launch: stall <= 8.8 m/s at the design mass and forward CG, held 0.2 m/s inside the limit (robust margins).
- As-built mass <= 85 % of the design mass, in both the printed/EPP test build and the glass build.
- The professor's other asks stay (telemetry radio, Remote ID, spares and so on).
- Smaller than v4 where the mission, the professor's asks and the weight allow it.

## Result

| | v4 (PR 30) | **v5 baseline** |
|---|---|---|
| Wing span, tip to tip (projected) | 1.872 m | **1.80 m** |
| Overall width incl. drooped fins | 2.08 m | **2.02 m** |
| Wing area (analysis) / AR | 0.465 m^2 / 7.5 | **0.449 m^2 / 7.2** |
| Design mass | 2.0 kg | **1.8 kg** |
| Built mass, glass / printed | 1.644 / 1.682 kg | **1.440 / 1.479 kg** (82 % of design) |
| Stall at forward CG | 8.78 m/s | **8.58 m/s** (limit 8.8) |
| Cruise L/D (model) | | 17.2 |
| Dutch roll damping | 0.092 | **0.087** (requirement 0.08, robust target 0.09) |
| Spiral doubling time | 12.2 s | **12.0 s** (limit 12 s) |
| Propulsion | X2814 1100KV, 11x6, 3S2P Samsung 50S | **X2814 900KV, folding 10x7, 4S1P Molicel P45B** |
| 100 ha survey lands with (L/D 12) | 54 % (need 30 %) | **34 % at 1.8 kg / 42 % built** (need 20 %); 24 % / 33 % at L/D 10 |
| Flight time to 20 % reserve, built, 14 m/s | | **~53 min** (L/D 12; ~46 min at L/D 10, ~69 min on the model polar) |
| Payload | KV260-size bay + Pi 5 | **Pi 5 only** |
| Pod | 387 x 222 mm, 1.69 x MH 78 | 387 x 222 mm, **1.60 x MH 78** |

Wing: root chord 0.290 m, taper 0.46 (tip chord 0.137 m), LE sweep 25 deg, washout 6 deg, dihedral 0.8 deg,
115 mm tip fins drooped 16 deg.

### What sets the size

- **The pack drove most of the weight cut.** 4S1P P45B (296 g) instead of 3S2P 50S (455 g) still passes the
  100 ha energy check with the 15 % margin and the 30 % reserve. Dropping the AMD bay also cut weight and
  freed the pod.
- **The wing area is set by the hand-launch stall**: 8.8 m/s, held 0.2 m/s inside, at the 1.8 kg design mass.
- **The span is set by the lateral modes.** At a 1.70 m span, Dutch roll damping and spiral both miss their
  limits for every twist, sweep, dihedral and fin combination tried (72-point grid plus a local search). At
  1.80 m they meet the requirement. 1.75 m was in between.
- **The pod is not the limit any more.** With everything on the floor the parts fit with 5 mm clearance all round
  down to 1.33 x MH 78. The pod is kept at 1.60 because a thinner pod saves only about 3 g and costs fin ground
  clearance, and the spare depth leaves room for wiring and the Pi's cooling air.

### Open items (not yet robust)

- **Dutch roll damping is 0.087.** That meets the 0.08 requirement but is short of the 0.09 robust target.
  **Spiral is right at 12 s.** Both come from the coarse model. In M1.6b, VSPAERO read Dutch roll lower than the
  coarse model (0.06-0.08), so this is the first thing to verify on the laptop.
- **The block masses and sizes are catalogue values.** They need weighing: the Pi 5 with its cooler, the wrapped
  4S1P pack and the db120.
- **The battery margin is thinner than v4's, so the reserve was reset.** A 100 ha survey (about 37 min) lands with
  34 % at the design mass and 42 % at the built mass, against the new 20 % reserve. Even at pessimistic drag
  (L/D 10) it lands with 24 %. A lighter 3S1P pack now meets the energy rule on paper, but it fails the hot-day
  thrust and cell-current checks, so the 4S1P stays.
- **Those survey numbers plan at 101.6 m (exactly 3.0 cm).** The flight plan is 92 m (2.7 cm nominal, 3.0 cm worst
  case). At 92 m the 100 ha survey takes ~40 min and lands with 29 % at 1.8 kg and 37 % as built (L/D 12). At
  L/D 10 it lands with 27 % as built and 18 % at the full design mass, the one corner under the 20 % reserve. A 4S1P Samsung 50S would add about 10 % energy,
  but its cells exceed their current rating (26.9 A vs 25 A) in the full-throttle climb.
- **The printed/EPP build is the heavier one** (1.479 kg) and sets the 85 % check.

## Layout (config/layout_v5.toml)

![v5 layout](img/layout/layout_v5.png)

Front to back: the Pi 5, the SiK radio, the Remote ID db120 and the airspeed sensor in the nose. Then the 4S1P pack
on rails at x = 177 +- 10 mm (it trims the CG). Then the camera at 254 mm with the flight controller, ESC, BEC and
receiver beside and behind it. The GPS sits under the front lid. The CG band is 236.5 mm (SM 10 %) to 249.9 mm
(SM 5 %), and the pack puts the CG on the forward end. Full check list: docs/layout_v5_report.txt.

Re-run: `python -m manta_mapper.layout config/layout_v5.toml --min-thickness`.

## v5 check (2026-12-08, laptop, OpenVSP 3.57.1, VLM only)

Run with `python -m manta_mapper.vspaero prepare|analyse config/mission_v5.toml --optimizer docs/design_v5_result.json --mass 1.8`.
Report: [vspaero_v5_report.txt](vspaero_v5_report.txt). The plots (pressure render, spanwise loading, comparison) and the
JSON are in `vsp_v5_results.zip` on the laptop.

| | F1 baseline | F2 fin 120, dihedral 1.0 | F3 fin 130 |
|---|---|---|---|
| Dutch roll, AeroSandbox full model | 0.073 | 0.072 | 0.079 |
| Dutch roll, VSPAERO derivatives | 0.081 | 0.078 | 0.082 |
| Dutch roll, VSPAERO with AeroSandbox yaw-rate terms | 0.049 | 0.048 | 0.052 |
| Spiral (+ halves / - doubles), AeroSandbox / VSPAERO | -14.2 / +22.3 s | -14.7 / +21.5 s | -12.4 / -25.2 s |
| NP shift, VSPAERO vs AeroSandbox | -4.5 % MAC (12 mm fwd) | -4.5 % | -4.6 % |

Lift slope (-6 %) and cruise drag (+12 %) agree. Spiral is fine: stable or slower than 12 s in VSPAERO. Dutch roll sits at
about the 0.08 requirement, short of the 0.09 robust target, as with M1.6b (VSPAERO 0.079). The forward NP fails PIPE-4
(3 % limit). In M2.1 the CFD put the NP aft of the VLM, so CFD settles it, but the layout should hold a CG band that
is safe for the VSPAERO NP: about 12 mm forward, which needs the pack about 60 mm further forward (x ~117 mm).

### v5b layout: CG band held for the VSPAERO neutral point

`config/layout_v5b.toml` (the v5 layout is kept beside it) moves the CG band 12 mm forward (`np_shift_mm = -12`), to
224.5-237.9 mm. The pack is turned (90 mm along x) and sits at x = 89 +- 10 mm in the nose with the SiK and the db120
beside it. The Pi 5 is turned and sits behind the spar at x = 196 mm. Everything fits with 5 mm clearance and the CG
sits at the forward end of the band. Report: [layout_v5b_report.txt](layout_v5b_report.txt).

![v5b layout](img/layout/layout_v5b.png)

**Decision (Ethan, 2026-12-08):** accept Dutch roll damping of about 0.08 (meets the 0.08 requirement, short of the 0.09
robust target) and measure it in flight with yaw doublets (VAL-10), as for the 1.92 m design. The v5b layout carries the
forward CG band until CFD settles the neutral point.
