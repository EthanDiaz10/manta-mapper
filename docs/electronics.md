# Detailed electronics, wiring and elevons (milestone M2.5)

M2.3 placed the payload as boxes. M2.5 replaces every bought part with a
detailed model built from its datasheet, routes the wiring, cuts the elevons
free of the panels, and checks that it all fits, plugs in and balances.

Fusion's Electronics workspace is for designing circuit boards. It has no
library of off-the-shelf drone parts. So each part is built by
`src/manta_mapper/electronics.py` from its datasheet: the three 21700 cells
of the pack, the motor's bell and cross mount, the folding prop's pitched
blades, the servo's ears and output spline, the connectors on the flight
controller, Pi and camera, and the GPS patch antenna. The models use the same
recipe operations as the airframe, so the Fusion script and the manifold3d
build both draw them. Each one is its own component, so the exploded view
picks them up.

Where a maker or the community publishes a STEP model, the Fusion script uses
it instead. See [STEP models](#step-models).

```bash
python -m manta_mapper.cad --build printed --json cad/manta_cad.json --stl cad/stl --report docs/cad_report.txt   # recipe incl. electronics
python -m manta_mapper.electronics --build printed --report docs/electronics_report.txt --render docs/img/electronics.png --steps
```

Full numbers: [electronics_report.txt](electronics_report.txt). **All 29 checks pass.**

![In Fusion 360](img/fusion/m25_electronics.png)

*Straight out of the Fusion script (first run, 2026-11-28), with the airframe
at 30 % opacity: the packed bay, the wiring, the camera on its wedge and the
pitot through the nose. The servos sit in the panels with pushrods to the
orange elevons, and the pusher prop is behind the nacelle.*

![From above the nose](img/fusion/m25_electronics_top.png)

*From above the nose: the pitot and the airspeed sensor at the front, then the
camera, the battery pack between the spar sleeves, and the Pi, flight controller,
ESC and XT60 around the rear hatch. The servo extensions run out to the root
plates and on to the servos and pushrods in each panel.*

![Electronics, installed and exploded (manifold3d preview)](img/electronics.png)

## What modelling it properly found

| Finding | Before (M2.3) | Now |
|---|---|---|
| **Camera lens length** | lens assumed to stick 5 mm out of the board | Camera Module 3 is 11.5 mm thick, so the lens sticks out 10.5 mm. On the old mount its tip would sit 0.6 mm above the skin, not 6 mm. The mount wedge is **5 mm taller** (board 15 mm above the floor), which puts the lens back 5.6 mm inside its window. The pack still clears the camera on its way in, by 5.7 mm (limit 5) |
| **Camera mount holes** | hole pattern centred on the lens, 13 mm lens hole | On the board the lens sits 1.2 mm off the centre of the 21 x 12.5 mm hole pattern. The holes are now offset to match, and the lens hole is 14 mm for the 8.5 mm square housing. Check both with calipers when the camera arrives |
| **Servos don't fit upright** | 24 x 12 mm pocket for an upright ES08MD II | The panel is only 12-21 mm deep where the pocket was, and the servo is 24 mm tall. It now **lies on its side** (11.5 mm) in a pocket cut from below at 22 % span and 45 % chord. That leaves 5 mm of EPP over it and 24 mm of clearance to the spar, with the horn down through the skin. The DXF panel plan shows the new pocket |
| **Camera ribbon too short** | 15 cm Zero ribbon | The route from the camera, down the side wall past the battery bay to the Pi's connector, is 153 mm, plus bends. Buy the **Raspberry Pi Standard-Mini camera cable, 200 mm** (about $2) |
| **Motor leads too short** | not looked at | From the ESC, round the outside of the nacelle, in through its open front and down the bore to the motor, it's 187 mm. The ESC (60 mm) and motor (50 mm) leads don't reach. Add a **100 mm 16 AWG extension set with 3.5 mm bullets** (about $4) |
| **Flight controller** | 54 x 36 x 15 mm, 25 g | SpeedyBee F405 WING per the ArduPilot board page: 52 x 32 x 19 mm, 35 g. It still packs in the same place, with 3.9 mm under the roof for the tightest item |
| **CG bookkeeping** | M2.3 reported "the pack slides +15 mm aft" | That came from counting the two battery stops at x = 5 mm, which is where they are modelled, instead of at the pack. With that fixed, and the datasheet masses at the CAD positions, the CG is **261.4 mm** with the pack in its nominal slot (band 261-275). Sliding the pack 2.4 mm forward puts it on 261. That leaves 17.6 mm of the ±20 mm travel for the weigh-in |

## Elevons (now modelled)

The M2.3 panels were one solid each, with the elevon only drawn on the
template. Now each panel is cut along the hinge line (25 % chord, 15 to 90 %
of the panel span):

- the elevon is its own body, hinged on the top skin with a 0.5 mm gap and a
  45° bevel underneath, so it can be rotated about the hinge line in Fusion to
  check the throws;
- the fixed panel has the servo pocket, the horn's slot through the lower skin,
  and a 4 mm lead channel to the root plate;
- a nylon horn sits 12 mm behind the hinge on the elevon's underside. A 1.5 mm
  steel pushrod runs to the servo horn.

## Layout

| Part | Where | Notes |
|---|---|---|
| 3S1P P45B pack | tray, centre 211 mm | three 21700 cells, wrap, end strips, leads out the back; goes in at the front hatch over the camera |
| XT60 (mated) | across the pod just behind the tray, on the nacelle tongue | pack lead 100 mm (build the pack with that) |
| SpeedyBee F405 WING | left of the tray, under the rear hatch | PDB pads at the aft inner corner; servo headers on top |
| ESC | behind the FC | power from the PDB; motor leads round the nacelle and in at its front |
| Pi Zero 2 W | right of the tray, SD card aft, camera connector forward | 5 V from the BEC to the GPIO pins |
| Camera Module 3 | x = 124 mm on the 6° wedge | ribbon connector to the right, towards the Pi |
| GPS M10Q-5883 | under the front lid at x = 93 mm, patch up | 160 mm from the nearest high-current wire; +100 mm service loop so the lid comes off |
| ASPD-4525 | x = 46 mm, ports forward | 4 mm pitot-static tube through the TPU nose cap (hole now in the cap), 45 mm ahead of it |
| Receiver, Remote ID, BEC | around the rear hatch | short leads to the FC |
| Servos | panels, 22 % span, 45 % chord, on their side | servo lead to a plug at the root plate, 300 mm extension to the FC, so the panels still come off |
| X2216 + folding 10x6 | firewall; disc 49 mm behind the pod trailing edge | |

Wiring lanes: a lane runs down each side of the battery bay, halfway between
the tray rails and the spar sleeves. The camera ribbon uses the right lane
(on edge, so the pack slides past it), and the GPS and airspeed leads use the
left. The servo extensions cross behind the battery travel, over the XT60. Every
route is checked against the pod skin, every part, the battery's whole travel,
the ribs, sleeves and nacelle tongue. The tightest is 0.7 mm, the right servo
extension passing the Remote ID module. The modelled harness weighs about
23 g, inside the 37 g weights.py allows for wiring.

A mesh check confirms that no part or wire cuts into any airframe part, and
no two bought parts overlap (`tests/test_electronics.py`).

## STEP models

The datasheet models are the right size, mass and position, so the CAD is
complete without any STEP files. A STEP model only adds the maker's finer
detail. Only the Raspberry Pi Camera Module 3 has an official STEP that can
be downloaded directly. The Pi Zero 2 W, flight controller, GPS, airspeed
sensor, motor, servo and cells have community models on GrabCAD (free
account). The ESC, receiver, Remote ID, BEC, prop and XT60 are generic enough
that the datasheet model is the model.

None of these files are committed. The Raspberry Pi download states no
licence, and GrabCAD models are personal-use only, so neither may be
redistributed. `cad/electronics_step/` has the list, a `fetch_step.py` that
downloads the Camera Module 3, and a `.gitignore` that keeps the files out.
Save a model there under its listed name (or in `electronics_step/` next to
the standalone script). The Fusion script then imports it, turns it so its
bounding box lines up with the datasheet envelope, and centres it in the same
place. If one comes in upside down, give it a fixed turn in
`electronics_step/overrides.json`. The end-of-run message lists the models it
used.

## Bought-part changes

| Item | Cost |
|---|---|
| Raspberry Pi Standard-Mini camera cable, 200 mm (replaces the 150 mm Zero ribbon) | +$2 |
| 16 AWG motor-lead extension set, 100 mm, 3.5 mm bullets | +$4 |
| Pack built with 100 mm leads; servos turned on their side | $0 |

## Not checked here

- **Fusion run**: done on the laptop on 2026-11-28. It built 56 of 56 parts
  with no errors and the colours came through. The STEP import path hasn't run
  yet, because no STEP files were in the folder.
- **Remote ID module**: now the BlueMark db120 at its real size, beside the
  battery (M2.7b, CAD v2.1/v3.1): see [remote_id.md](remote_id.md).
- **Pitot exit**: through the nose cap is simplest, but a nose-in landing will
  bend the tube. Keep a spare, or move it to a panel leading edge later.
- Elevon throws against the bevel, horn geometry and servo arm length are left
  for the bench.

## Files

| Path | What |
|---|---|
| `src/manta_mapper/electronics.py` | parts catalogue, detailed models, placement, wiring, checks, CG, render, CLI |
| `cad/electronics_step/` | STEP list, `fetch_step.py`, overrides example (STEP files themselves not committed) |
| `cad/fusion/MantaMapperCAD/` | the Fusion script, now with STEP import and colours |
| `docs/electronics_report.txt` | the numbers |
| `tests/test_electronics.py` | fit, clash, CG, elevon and STEP hand-off tests |
