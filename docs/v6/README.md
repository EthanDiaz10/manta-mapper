# Design v6 (M6, 2026-12-14): 2.0 m standoff fire observer + 100 ha mapper

Use case (decided after the 2026-12-14 advisor meeting): 100 ha mapping plus standoff observation of controlled
burns and local weed burns (perimeter, spread) with the AMD KR260 + IMX547 vision kit doing on-board ML. No flight
into plumes. Launch: bungee hi-start every flight. Recovery: net. Colour mapping camera: Pi 4 (8 GB, already owned)
+ Camera Module 3. Thermal camera = future add-on only.

Files: `config/mission_v6.toml` (v5 + hi-start limits: stall <= 10 m/s, wing loading <= 8 kg/m^2),
`config/layout_v6.toml` (layout-first pod), `tools/analyse_v6.py` -> `docs/v6/analysis_v6.json`,
`docs/v6/layout_v6_report.txt`, `docs/v6/layout_v6.png`.

## Layout (true 3-D fit, 5 mm clearance, CG solved)
Pod 420 mm chord x 260 mm wide, MH78 x 1.9. Pack (4S2P P45B, cells across) on floor rails under a deck carrying the
KR260 (4 mm gap under a scooped hatch for its fan); IMX547 (35 mm dia x 66 mm) and Camera Module 3 in the nose
over belly windows, Pi 4 beside them; FC/ESC/radios outboard; spare add-on slot (50 x 50 x 25 mm) aft with
12 V + 5 V rails. FITS; built 2.22 kg (glass); CG 243 mm at the forward end of the band (243-258 mm, VSPAERO NP
allowance; v6 VSPAERO: NP 13.6 mm forward -> np_shift -14 mm); pack at 196 mm of its 187-207 travel.

## Analysis (design mass 2.65 kg = built / 0.85)
| Item | v6 | Requirement |
|---|---|---|
| Stall (fwd CG) | 9.76 m/s | <= 10 (hi-start; release ~12-15 m/s) |
| Dutch roll damping | 0.098 evaluate / 0.080 VSPAERO | >= 0.08 (0.09 robust target): same as v5, measure in flight (VAL-10) |
| Spiral | VSPAERO 14.1 s (ASB evaluate ~7-11 s) | >= 12 s: passes in VSPAERO (docs/vspaero_v6_report.txt) |
| Airspeed window | 2.7 m/s | >= 3.0: tight, set by the 1.5 Hz Pi 4 trigger cap vs stall |
| Cruise L/D (model) | 18.4 | |
| Avionics power | 22.8 W | (KR260 15 W ESTIMATED) |
| Propulsion (fixed) | X2820 920KV + 11x7 + 4S2P P45B + 80 A | all checks pass; T/W 0.80, cruise 65 W, 44 % throttle |
| 100 ha | lands 45 % (L/D 12), 38 % (L/D 10) | >= 20 % reserve + 15 % margin |
| Future add-ons at 3.5 kg | propulsion passes (T/W 0.61), 100 ha lands 30 %; stall ~11.2 -> needs a stronger launcher | |
| Spar at 3.5 kg, 10 m/s gust | 14x12 > 12x10 > 10x8 pultruded, 0.63 of allowable | <= 0.8 |

The optimizer's simple pod check (`fit_problems`, floor ratio) still flags the KR260: that check is superseded by
the layout tool's 3-D fit (same as v5).

## Freeze and open items
0. FROZEN 2026-12-15 with the baseline fins; STEP export for hand CAD in `cad/v6/` (`tools/export_v6_step.py`).
1. DONE 2026-12-14: VSPAERO (laptop). Baseline spiral 14.1 s, Dutch roll 0.080; fin-droop 8 deg / dihedral 2 deg variants trade Dutch roll (0.070 / 0.061) for spiral margin. NP 13.6 mm forward.
2. Bench: weigh the KR260 + IMX547, log 12 V power running a model, hot-box test with the ducted hatch.
3. Bench: Pi 4 + Camera Module 3 at 1.5-2 Hz (a 2 Hz pass widens the airspeed window past 3 m/s).
4. Hi-start release speed on the EPP test build (needs >= 1.2 x 9.76 = 11.7 m/s).
