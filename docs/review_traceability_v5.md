# Advisor review (2026-12-02): status on the v5 baseline

This table traces each of the advisor's points to what we decided, why, and where the work is, for the
v5 baseline. The v4 version, [review_traceability.md](review_traceability.md), is kept unchanged. The
**Status** column reads:

* **Covered**: answered by analysis, design or BOM.
* **Open**: needs a test or an answer we don't have yet.
* **Dropped**: dropped by Ethan's decision.

Sources:

* **PR 27**: users and novelty ([users_novelty.md](users_novelty.md)).
* **PR 29**: imaging and payload study ([payload_imaging.md](payload_imaging.md)).
* **PR 35**: layout-first process and the v5 baseline ([design_v5_baseline.md](design_v5_baseline.md)).
* **PR 36**: BOM rev 6 (v5 parts, 15 % contingency).

| # | Advisor's point | Status | Decision on v5 | Where |
|---|---|---|---|---|
| 1 | Figures show an old iteration | Open | Re-render the one-pager from v5 once it is frozen | one-pager, after freeze |
| 2 | Remove expensive tools | Covered | Software stays out of the budget (university licences). Physical tools are listed only where a build needs them | PR 28 |
| 3 | Resolution budget is tight | Covered | 3.0 cm/px needs ≤ 101.6 m. Plan at 92 m (300 ft), with terrain following on rangeland | PR 29 §1 |
| 4 | Bad imaging not accounted for | Covered (one test open) | Image-quality budget for blur, rotation and focus. The largest risk is rolling-shutter smear, which gets measured in CAM-7 | PR 29 §2, §5 |
| 5 | Kill autofocus, glue the lens | Open (bench) | AF off, lens locked at infinity in software. Shake test, then glue if the focus moves | PR 29, `tools/pi/camera_trigger.py` |
| 6 | Trigger timing with ArduPilot | Open (bench) | Distance triggering, TRIG/CAM logs and a feedback pin. The Pi logs trigger-to-exposure latency. The CAM-6 measurement needs the hardware | PR 29 §3 |
| 7 | AMD camera kit to compare | Open (kit model) | **Bench comparison only. The kit does not fly** (Ethan, 2026-12-07). Dropping the bay is what lets v5 shrink. Still to confirm: KV260 or KR260 | PR 35 |
| 8 | Pi camera is fine | Covered | Camera Module 3 is the baseline | PR 28 |
| 9 | State the weight margin; analyse at 1.5 kg | Covered | Design mass 1.8 kg. Built mass is 1.44 kg (glass) and 1.48 kg (printed), 82 % of design, under the 85 % cap. v5 is about the 1.5 kg aircraft she asked about. Stall is 8.58 m/s at 1.8 kg and about 7.8 m/s as built | PR 35 |
| 10 | Cost per hectare vs eBee X | Covered | No cost-per-hectare claim. The claim is low entry cost, an open design and repairability | PR 27 |
| 11 | Dutch roll vs image quality | Open (verify) | Coarse model gives 0.087 damping. That meets the 0.08 requirement but is just short of the 0.09 robust target. The PR 29 study found the effect on images small next to the roll tune and the rolling shutter. **VSPAERO check next** | PR 29 §5, PR 35 |
| 12 | Frame rate; Pi 4/5 vs Zero | Covered (bench open) | Raspberry Pi 5. CAM-1 must prove 1.5 Hz at full resolution | PR 29, PR 28 |
| 13 | UBECs | Covered | Pi 5 gets its own 5 V 5 A BEC (in the v5 layout) | PR 28, PR 35 |
| 14 | Elevon hinges | Covered | Blenderm hinge tape | PR 28 |
| 15 | Shipping and tax | Covered | Per-seller shipping, Las Cruces GRT 8.39 % | PR 28, PR 36 |
| 16 | Crash spar tubes | Covered | Full spare spar set | PR 28 |
| 17 | Flight spares, 15 % contingency | Covered | Spare servos, blades, a second 4S1P pack and the spar set. **15 % contingency added back** (Ethan, 2026-12-07). Whole project $2,680 | PR 36 |
| 18 | Markers / GPS for map accuracy | **Dropped** | Dropped by Ethan's decision. Resolution is shown by measuring known objects in the map. We make no absolute-accuracy claim, and a marker test is optional | Ethan, 2026-12-08 |
| 19 | Telemetry | Covered | SiK 915 MHz pair, placed in the v5 layout | PR 28, PR 35 |
| 20 | Quad comparison | Covered | At 3 cm a quad covers about a quarter of the area per battery | PR 27 |
| 21 | User community | Covered | Rangeland (Jornada, NMSU Extension), pecans and chile, arroyos | PR 27 |
| 22 | Higher coverage | Covered | 100 ha per flight at 3 cm, with a 15 % energy margin and a **20 % landing reserve** (lowered from 30 % by Ethan). A 100 ha flight (~37 min) lands with 34 % at 1.8 kg, 42 % as built, and 24 % at pessimistic drag. Built flight time to the reserve is about 53 min | PR 35 |
| 23 | Novelty vs eBee | Covered | The claim is the mission-to-manufacture pipeline with the payload as an input. The process is now layout first, with analysis checking chosen margins (see the process-change doc) | PR 27, PR 35 |
| 24 | Coverage to the VLOS maximum | Covered | Same as #22. 100 ha is about the VLOS limit with the pilot at the centre | PR 29 §6 |

## What changed from v4 to v5, in one paragraph

The v4 3-D fit check showed that the optimizer's floor-area check was too loose: the AMD bay, the 3S2P pack and the
camera did not fit where the CG needed them. We moved to a layout-first process. The requirements are frozen and the
real parts are placed as true-size blocks. The wing is then sized and checked with stated margins. The AMD kit became
bench-only and the pack became a 4S1P Molicel. v5 came out with a 1.80 m wing (v4: 1.87 m), a 1.8 kg design mass (v4:
2.0 kg) and about 200 g lighter as built, and every part fits with 5 mm clearance.

## Still open, in order

1. VSPAERO check of Dutch roll and spiral on v5 (laptop).
2. Bench tests on the real Pi 5 and camera: CAM-1 frame rate, CAM-5 focus lock, CAM-6 trigger latency, CAM-7 rolling shutter.
3. Which AMD kit (KV260 or KR260), for the bench comparison.
4. Weigh the real parts (Pi 5 with cooler, db120, 4S1P pack) and update the layout.
