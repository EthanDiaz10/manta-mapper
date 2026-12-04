# Advisor review (2026-12-02): every point, the decision, and why

The advisor reviewed the one-pager and the BOM. This table traces each of her
points to what we decided, why, and where the work is.

* **PR 27** covers users and novelty (`brief/users_novelty.md`).
* **PR 28** is the BOM revision.
* **PR 29** (merged) covers imaging and the payload study ([payload_imaging.md](payload_imaging.md)).
* **v4 PR** covers the v4 design: sizing, the Pi 5 reasons and launch ([design_v4.md](design_v4.md)).

| # | Advisor's point | Decision | Why | Where |
|---|---|---|---|---|
| 1 | Figures show the earlier 1.84 m iteration | Re-render the one-pager figures from the current design. Once Ethan accepts v4, the figures show v4 | The one-pager has to show the airplane we are building | one-pager thread, after v4 |
| 2 | "Remove the expensive tools used only on the final design line" | Software (Ansys, SolidWorks, etc.) stays out of the budget: the university partnership provides it. Physical tooling stays only where a build needs it | Ethan, 2026-12-02 | PR 28 |
| 3 | Resolution budget is tight; above 330 ft kills it | 3.0 cm/px needs ≤ 101.6 m (333 ft). **Plan at 92 m (300 ft)** so 5 m of altitude-hold error plus 5 m of terrain still gives ≤ 3.0 cm (+11 % flight path). Use terrain following on rangeland | Keeps 3 cm as a worst case, not a best case | PR 29, M1.9 §1 |
| 4 | Doesn't account for bad imaging | Image-quality budget: forward blur 0.32 px at 1/2000 s, rotation blur 0.44 px (3σ, light turbulence), focus margin (hyperfocal 4.5 m), **rolling-shutter smear identified as the main risk** (to be measured, CAM-7) | Each effect gets a number, and the largest one gets a test | PR 29, M1.9 §2, §5 |
| 5 | Kill autofocus, glue the lens at infinity | AF off, lens locked at infinity in software (CAM-5). Shake test, then glue if the focus moves; a spare module costs $25 | Infinity is the voice-coil's unpowered rest position, so try that before glue | PR 29, `tools/pi/camera_trigger.py` |
| 6 | Timing control: does ArduPilot do this? | Yes. Distance triggering (`CAM1_TRIGG_DIST`), TRIG and CAM logs, feedback pin. The Pi also logs each photo's trigger-to-exposure latency, so geotags use the real exposure time (CAM-6) | Takes 50 ms of jitter (0.95 m) down to < 0.1 m | PR 29, M1.9 §3 |
| 7 | AMD camera kit to compare | **The pod has a bay the size of the AMD KV260 board** (119 × 140 × 36 mm), so the kit drops in for testing without a redesign. It flies once it is weighed against the Pi 5's mass and power allowance | The kit is coming either way (Ethan) | PR 29, v4 PR |
| 8 | Still happy to buy the Pi camera | Camera Module 3 stays the baseline camera | Known, cheap, and covered by the imaging study | PR 28 |
| 9 | Skeptical of the weight; state the margin; analyse at 1.5 kg | The 1.92 m design was always sized at 1.5 kg: 192 g (13 %) margin against the CAD mass. **v4 is sized at 2.0 kg, and its built mass must stay ≤ 85 % of that (a 15 % margin)** in BOTH builds. Result: glass 1.644 kg, printed 1.682 kg | A stated, enforced margin, not an estimate | PR 29, M1.9 §7, v4 PR |
| 10 | Cost per hectare vs the eBee X | We don't claim cost per hectare. The claim is low entry cost, open design and repairability. v4 roughly doubles hectares per flight, which narrows the gap | The eBee wins on cost per hectare; we say so | PR 27, v4 |
| 11 | Dutch roll: did we trade image quality for breakaway tips? | **Not measurably.** Going from 0.06 to 0.095 damping changes the yaw rate by 15 % and leaves the roll rate unchanged. Bigger levers: the roll-loop tune (`RLL2SRV_TCONST` 0.8–1.0 s) and the rolling shutter. v4 keeps the 0.09 robust damping floor | Modelled with turbulence and the autopilot loop closed | PR 29, M1.9 §5 |
| 12 | Hz cadence at full resolution; Pi Zero is risky; Pi 4/5 safer; buy both and test | **Settled on the Raspberry Pi 5** (Ethan). The bench test (CAM-1) must prove 1.5 Hz at full resolution; the plan uses ≤ 70 % of that. The AMD kit is tested when it arrives | The Pi 5 has rate headroom, and landscape doubles the swath | PR 29, PR 28 |
| 13 | UBECs good | Kept; the Pi 5 gets its own 5 V 5 A BEC | Pi 5 power | PR 28 |
| 14 | Hinges for the elevons? | Blenderm hinge tape | Cheap, light, repairable | PR 28 |
| 15 | Shipping and tax are real | Per-seller shipping and Las Cruces GRT 8.39 % | | PR 28 |
| 16 | Crash replacement for the reused spar tubes | A full spare spar set | | PR 28 |
| 17 | Flight spares (servos, blades, a battery), 15 % contingency | Two servos, blade pairs, a second 3S2P pack and a crash spar set. **No contingency** (added in PR 28, dropped by Ethan on 2026-12-04): the budget is parts + shipping + tax, $2,480 for the whole project | The spares cover the likely failures | PR 28, PR 32 |
| 18 | No markers or GPS in the BOM for map accuracy | 10 checkerboard targets, stakes, tape, phone GNSS. RTK is optional (borrow from NMSU) | VAL-9 needs surveyed points | PR 28 |
| 19 | "I want telemetry" | SiK 915 MHz MAVLink pair. **The air unit is sized into the v4 pod** (mass, power, place) | Full telemetry, not just ELRS link stats | PR 28, PR 29 |
| 20 | Compare with quadcopters; why and for what use | At 3 cm, a quad covers about a quarter of the area per battery, and heat and altitude hurt it more | Who we beat, and where | PR 27 |
| 21 | Identify the user community: what is mapped, why, by whom; Las Cruces heat and height | Pecan and chile fields, rangeland (Jornada), arroyo flood mapping. 3 cm repeat surveys of 50–100 ha | Gives the design a reason | PR 27 |
| 22 | Case is stronger if the coverage limit is higher | **v4 mission: 100 ha per flight at 3 cm** (with a 15 % energy margin and a 30 % reserve), 50 ha even at pessimistic drag. v4 lands from 100 ha with 54 % (3S2P pack); 150 ha still leaves 37 % | About the VLOS limit with the pilot at the centre | v4 PR |
| 23 | Looks like an eBee; agree on the claimed novelty | We claim the automated design-to-cost pipeline validated against flight data, now with the **payload as a design input**, not the shape | v4 shows it: the camera bay sized the airframe | PR 27, PR 29 |
| 24 | Raise coverage to the VLOS maximum | Same as #22. A pilot at the centre with 700–1000 m of VLOS sees 100–200 ha | | PR 29, M1.9 §6 |

## Decisions Ethan made on 2026-12-02

* One camera computer: **Raspberry Pi 5**. The AMD kit is tested when it arrives.
* **Hand launch stays.** A heavier plane gets more lifting area, not a
  catapult. A stronger motor doesn't fix a hand launch, because the release
  speed has to exceed the stall speed, which depends on wing loading, not
  thrust. v4 stalls at 8.78 m/s at 2.0 kg and 8.05 m/s as built. That is a
  running throw in calm air, or a standing throw in a breeze.
* **Bungee hi-start as the backup** (about $40), for calm, hot days or if the
  mass grows. A flush hook point goes in the v4 belly. The rail catapult is out
  of scope ([design_v4.md](design_v4.md#launch-hand-launch-vs-bungee-hi-start)).
* **Bigger battery** for more endurance, with a 15 % margin.
* **One design for both builds**: the printed/EPP test build and the glass
  build share the outer geometry, and every check must pass in both.
* Options A + B from the pod study: the payload as a design input, and the
  centre-body thickness as a design variable.
