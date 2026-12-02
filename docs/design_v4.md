# M1.10: design v4, sized around the payload

v4 is the version of Manta Mapper that answers the advisor review (2026-12-02).
It is a new version. The 1.84 m, 1.92 m and v2.1/v3.1 CAD designs stay in the
repository as they were.

The sizing case changed in four ways:

1. **The payload sizes the airframe.** The pod carries a bay the size of the
   AMD KV260 board (119 × 140 × 36 mm), with Raspberry Pi 5 mass and power
   in it (kit `pi5_bay`), plus the SiK telemetry radio.
2. **Bigger mission.** 100 ha per flight at 3 cm/px, with a 15 % energy
   margin on top of the 30 % landing reserve. It must also do 50 ha at
   pessimistic drag ([mission_v4.toml](../config/mission_v4.toml)).
3. **Stated weight margin.** Every aero, stall and propulsion check runs at a
   **2.0 kg design mass**. The as-built mass must stay at or below 85 % of
   that (1.70 kg), which is a 15 % margin.
4. **One design for both builds.** The printed-pod/EPP test build and the
   glass build share the outer geometry, and the optimizer makes each design
   pass in both. Mass checks use the heavier build, and CG checks use the
   tighter one.

The centre-body thickness is now a design variable (option B of the pod study).
The propulsion catalogue adds 2814 motors, 11–12 in folding props, 3S2P/3S3P
packs and a 60 A ESC (`propulsion.catalogue("m110")`).

Run (about 16 min on 4 cores):

```
python -m manta_mapper.optimize config/mission_v4.toml --camera-kit pi5_bay --sik --design-mass 2.0 \
  --catalogue m110 --builds glass,printed --free-pod-thickness --wide-pod \
  --screen 160 --polish 4 --maxiter 80 \
  --report docs/optimizer_v4_report.txt --json docs/optimizer_v4_result.json --plots docs/img/v4
```

Full report: [optimizer_v4_report.txt](optimizer_v4_report.txt).

## Why the Raspberry Pi 5

Ethan settled on one camera computer on 2026-12-02. The reasons:

* **Frame-rate headroom.** v4 flies the camera in landscape (long side across
  the track). That doubles the swath but needs about 0.98 photos per second at
  full resolution. The plan holds the camera to 70 % of what it proves on the
  bench. A Pi 5 has to show 1.5 Hz at full resolution in the CAM-1 test, so it
  has room to spare. The Pi Zero 2 W is unproven even at the 0.55 Hz that
  portrait needs.
* **Coverage.** Landscape is what takes the mission from about 50 ha to
  100 ha. Without the Pi 5's rate, the bigger battery buys flight time that
  the camera can't use.
* **One board, not two.** A Pi 4 costs about the same as a Pi 5 and is
  slower, so there's no reason to carry both.
* **Cost and installation.** It costs about $60 more than the Zero. It needs
  its own 5 V 5 A BEC, the active cooler, and an air path through the pod.
  All three are in the weights model.
* **The AMD kit still fits.** The bay is sized to the KV260 board, so the
  advisor's kit drops in for testing without a redesign. Before it flies it
  has to be weighed against the Pi 5's allowance. Its 300 g and 10 W are
  **assumed** until it arrives.

## Result

The optimizer found 146 feasible designs out of 477. All three finalists
pass at full resolution, and they agree within $1 and 8 g. Calibrating the
coarse model against the full one took 1.5 minutes. The screen found no
feasible design, but the polish found the feasible region, which is narrow
around the optimum, as it was in M1.6.

| | v4 optimum | 1.92 m design (M1.6b) |
|---|---|---|
| span | **1.872 m** | 1.916 m |
| wing area | 0.465 m² | |
| aspect ratio | 7.5 | 8.6 |
| outer panel: root chord, taper, LE sweep | 0.306 m, 0.42, 25.6° | |
| washout, dihedral | 4.2°, 0.8° | |
| tip fins | 109 mm at 16° droop (breakaway) | 94 mm at 2° |
| centre pod: chord × width | 0.387 × 0.222 m | 0.423 × 0.197 m |
| centre-body thickness | **1.69 × MH 78 (about 24.6 %)** | 14.5 % |
| design (sizing) mass | **2.0 kg** | 1.5 kg |
| as-built mass, glass / printed | **1.644 / 1.682 kg** (both ≤ 1.70) | 1.189 kg |
| wing loading at design mass | 4.3 kg/m² (limit 6) | |
| stall at forward CG, design mass | **8.78 m/s** (limit 8.8) | 8.74 m/s at 1.5 kg |
| Dutch roll damping | 0.092 (robust floor 0.09) | 0.095 |
| cruise L/D (model) | 17.9 | |
| parts cost (airframe model) | $659 | $554 |

The wing got **shorter but not smaller**. The thicker, wider centre body
carries more of the lift, so the aircraft holds an 8.8 m/s stall at 2.0 kg on
a 1.87 m span. A long, thin outer panel would have cost spar depth at the tip
and Dutch roll damping.

### Propulsion

| Part | Pick |
|---|---|
| motor | **SunnySky X2814 1100KV** |
| prop | **folding 11x6** |
| pack | **3S2P Samsung 50S** (21700, 91.8 Wh usable) |
| ESC | **60 A BLHeli_32** |

The set costs $130. Its checks at the 2.0 kg design mass on the hot design day:

* Static thrust to weight is 0.69 (minimum 0.6).
* The climb rate is 3.9 m/s and the top speed 24.5 m/s.
* The peak motor current is 32 A against its 38 A rating.
* The motor runs at 52 % throttle in cruise.

The X2814 900KV with a 12x6 prop is an $11 cheaper alternative that also
passes.

**Energy**, at the 2.0 kg design mass:

* **100 ha at L/D 12** (planning drag): lands with **54 %** (the rule is ≥ 30 %).
* 50 ha at L/D 10 (pessimistic drag): lands with 68 %.
* 150 ha at L/D 12: lands with 37 %.
* About 80 minutes of cruise down to the 30 % reserve, on the model polar.
* The 15 % margin rule needs 52.8 Wh. The pack gives 91.8 Wh.

The pack looks oversized because packs come in whole steps. The step below,
3S1P (45.9 Wh), is 13 % short of the margin rule. It would land from 100 ha
with only 7 %, and its cells would be over their current rating. So 3S2P is
the smallest pack that passes, and the energy it adds over the rule is spare
margin. With the pilot at the centre, 150 ha needs about 870 m of
visual-line-of-sight radius.

### What is tight

* **Printed build mass**: 1.682 kg against the 1.70 kg cap, which leaves 18 g.
  The glass build has 56 g. Weigh the printed pod as it is built. If it runs
  over, the first things to cut are the printed-pod wall thickness and the
  extra EPP skin.
* **Stall at forward CG**: 8.78 m/s against the robust 8.8 m/s (the
  requirement itself is 9.0).
* **Spiral divergence**: the doubling time is 12.2 s against a 12 s floor.
  The autopilot holds this easily, but a manual pilot will feel it.
* **Payload floor**: the bay is exactly as deep as the KV260 box needs.

## Launch: hand launch vs bungee hi-start

Hand launch stays the baseline. A catapult (rail, carriage, release and
safety) would be a design project of its own, so it is out of scope.

### Why a stronger motor doesn't fix a hand launch

The plane has to leave the hand above its stall speed. Stall speed depends on
wing loading, not on thrust. The pusher prop must be stopped while the plane
is in the hand, and ArduPilot starts it only after it senses the throw
(`TKOFF_THR_MINACC`, `TKOFF_THR_DELAY`). That gives about 0.3 to 0.5 s of
glide before full thrust. More thrust shortens the dip after release, but it
doesn't lower the speed the throw has to reach. That is why v4 grew its lifting
area instead of its motor.

### Margins

The target release airspeed is 1.15 × stall at the forward CG, so the wing
keeps some control authority. The two masses are the design mass and the
heavier as-built build.

| Mass | Stall (fwd CG) | Release target |
|---|---|---|
| 2.0 kg (design) | 8.78 m/s | 10.1 m/s |
| 1.68 kg (printed build, as built) | 8.05 m/s | 9.3 m/s |

Typical release speeds and the margin over that target:

| Method | Release speed | Margin at 2.0 kg | Margin at 1.68 kg |
|---|---|---|---|
| standing hand throw | about 9–10 m/s | −1.1 to −0.1 m/s | −0.3 to +0.7 m/s |
| running hand throw | about 11–12 m/s | +0.9 to +1.9 m/s | +1.7 to +2.7 m/s |
| bungee hi-start | about 12–15 m/s, released at 20–30 m height | +1.9 to +4.9 m/s, plus height | +2.7 to +5.7 m/s, plus height |

The release speeds are typical figures, not measurements. Two things move
every row:

* **Headwind adds directly.** Launching into the 5 m/s design wind adds 5 m/s
  of airspeed to every row.
* **The first throws can measure the real speed.** Log the GPS and airspeed
  sensor on the EPP test build with ballast up to 1.68 kg.

The airplane we build (≤ 1.70 kg) is a running hand launch in calm air, or a
standing launch in a breeze. At the full 2.0 kg design mass on a calm, hot day,
a standing throw is not enough. That is the case the hi-start covers.

### How each one works, and the tradeoffs

**Hand launch.**

How it works:
* Grip the pod under the wing at about the CG and run 3 to 5 steps into the
  wind.
* Throw level or slightly nose-up, with the wings level.
* ArduPilot's TAKEOFF mode senses the throw and starts the motor.

Pros:
* Nothing to carry or set up, and it costs nothing.
* Works from any small clearing.
* Adds no hardware to the airframe.

Cons:
* Depends on the thrower and on the wind.
* The margin is thin at the top of the weight range.
* A two-handed throw keeps the hands close to the pusher prop. The motor
  start delay and arming discipline are the safety measures.
* A bad throw usually lands on the belly, which is what the skid and the
  Kevlar belly are for.

**Bungee hi-start.**

The kit, about $40:
* a ground stake
* 10–15 m of latex surgical tubing
* 30–45 m of braided line
* a small parachute or streamer
* a steel ring that sits on a tow hook under the belly

How it works:
1. Stake the tubing upwind.
2. Walk the plane back until the tension is about 3 to 4 times its weight.
3. Release it. It climbs on the line like a kite.
4. The ring slides off the hook as the line passes overhead, at 20–30 m and
   about 12–15 m/s.
5. The motor starts once the plane is off the line.

Pros:
* The launch speed is the same every time and doesn't depend on who throws.
* The height at release gives time to recover.
* It works at the full design mass, on a calm hot day.
* The airframe doesn't change apart from the hook.
* It's cheap, and it's the standard method for gliders this size.

Cons:
* **Setup**: 5–10 minutes to lay out, a stake in the ground, and line to
  rewind after each launch.
* **Space**: a lane about 60–70 m long that is clear of people.
* **A tow hook in the belly.** It needs a hard point in a part we land on
  every flight. It has to sit flush or be replaceable, it goes about 5–10 mm
  ahead of the CG, and it adds roughly 10 g.
* **A tailless wing can pitch up on the line.** The hook position and a
  little down-trim need a few test launches.
* **The motor stays off on the line.** The folding blades keep the line away
  from the prop.

**Recommendation:** keep hand launch as the baseline and fly the first tests at
the as-built weight. Buy the hi-start (about $40) as the backup for calm, hot
days or if the mass grows. Plan a flush, replaceable hook point in the v4 belly
now, so the backup needs no redesign later.

## What changed in the code

* `optimize.py`:
  * Variables come from the settings, through `variables(s)`. Optional
    `POD_THICKNESS` and bound overrides (`--wide-pod`) are new.
  * `Settings.catalogue` and `Settings.builds` are new. `_metrics` checks every
    build and keeps the worst one.
  * New CLI flags: `--catalogue`, `--builds`, `--free-pod-thickness`,
    `--wide-pod`.
  * With the default settings, every M1.6b result is unchanged.
* `propulsion.py`: the `m110` catalogue and `catalogue(name)`. The pack-size
  check now names the actual stretch area.
* `weights.py`: the camera kit `pi5_bay`, a KV260-size box with Pi 5 mass and
  power.
* `config/mission_v4.toml`: the v4 mission.
* `tests/test_v4.py`: the new options, the catalogue, both builds, and the
  bay size.

## Next

* Run VSPAERO on the v4 finalists, on the laptop. Dutch roll and spiral are
  the two to watch.
* CAD v4 in a new folder (`MantaMapperCAD_v4`). The old CAD folders stay.
  Include the KV260 bay, the Pi 5 air path and the hook point.
* Weigh the AMD kit when it arrives and re-run with `--camera-kit kv260`.
* Re-render the one-pager figures from v4 once Ethan accepts it.
