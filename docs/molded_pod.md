# Molded fiberglass pod and its molds (milestone M2.7, stage 2: composite design)

The composite build (M2.6) lays the pod up in fiberglass instead of printing it. This milestone regenerates
the CAD for that build: the glass shell, the printed parts bonded inside it, the new internal layout the
forward CG needs, and the PETG molds the shell is laid up in. It is **CAD iteration v3**. The printed pod
(v2) stays exactly as it was, because it is the EPP test build (see [cad/iterations](../cad/iterations/README.md)).

```bash
python -m manta_mapper.cad config/mission.toml --json cad/manta_cad_molded.json --stl cad/stl_molded \
    --render docs/img/cad_molded_parts.png --report docs/cad_molded_report.txt --plots docs/img
python -m manta_mapper.electronics --report docs/electronics_molded_report.txt
```

Fusion 360: `cad/fusion/MantaMapperCAD_v3_molded/`, which reads `cad/manta_cad_molded.json` (or a copy
beside the script). The mold tiles enclose the pod, so they are built hidden; switch the `mold_*`
components on to see them. Full numbers: [cad_molded_report.txt](cad_molded_report.txt) and
[electronics_molded_report.txt](electronics_molded_report.txt). **All 61 checks pass** (32 layout and
mold checks, 29 electronics, wiring and CG checks).

![Molded pod and molds](img/cad_molded_parts.png)

## The answer

| | |
|---|---|
| **Shell** | 4 oz glass at ±45° + 2 oz at 0/90 everywhere (0.21 mm). Under the pack and the front of the skid, the floor is a 3.3 mm sandwich: 3 mm PVC H60 core plus a 4 oz inner face, from x = 59 to 206 mm, ±65 mm. The core stops 5 mm short of the floor carbon strip, so the strip bonds to solid laminate |
| **Printed internals** (LW-ASA, bonded in with flox) | root plates with the spar sleeve bosses, panel-catch magnets, pin and servo-lead holes; inner ribs with notches for the carbon strips; a ladder-frame battery tray; hatch frames; lid frames; a nose ring the TPU nose cap pushes onto. The nacelle, camera mount, battery stops and nose cap are the same parts as on the printed build |
| **Hatches** | cut out of the cured shell with a thin disc. Before cutting, a frame is bonded under the roof round the cut line: an 8 mm bond flange, a wall, and a ledge. The cut-out glass gets its own printed frame and becomes the lid. A tab on the lid's frame slides into a slot under the front rim, the lid rests on the ledge flush with the roof, and two 6x2 mm magnets hold the back |
| **Layout** | pack nominal at **145 mm** (printed build: 194 mm), camera moved aft of the floor strip to **254 mm**, under the rear hatch, GPS at the front of the front lid. Shorter nacelle tongue (45 mm) |
| **Molds** | flat parting plane, **eight PETG tiles** (two halves of four), each 236 x 194 mm and 52 or 30 mm deep, with 44 mm to spare inside the 280 mm printable square. 25 mm flange, 10 cone keys, 6 M5 clamp bolts, 16 dowels |
| **Mass** | glass 118 g + printed internals 98 g. The CAD puts the airframe at **~1308 g** as built, 1294 g without the structure allowance (weights.py: 1189 g; printed test build: ~1301 g). See below |

## Why the camera moved

The composite build's CG sits further aft, so the pack has to come forward. On paper (weights.py) it goes to
128 mm. That is right where the camera sat in the printed build (106 mm). Re-running the old packing with
the new pack position pushed the camera to the nose (x = 51 mm). The pack could not pass over it, the camera
ribbon came up 46 mm short, and the compass ended up 92 mm from the battery wires (the limit is 100).

The camera now sits just aft of the spar carry-through, on the centreline, between the floor strip and the
nacelle tongue. To make room:

- The strip has no printed land in the glass shell (1 mm flox fillet instead of 3 mm).
- The nacelle tongue is 15 mm shorter.
- The mated XT60 lies across the floor right behind the tray.

The camera is 21 mm from its M1.5 position. The ribbon is now 31 mm, straight across to the Pi, which the
packer turned so its connector faces the camera. The XT60 lead now runs out to the flight controller's front
edge, and the servo extension crosses over the Remote ID. The GPS moved to the front of the front lid, which
puts the compass 128 mm from the nearest high-current wire.

## Closing the CG on the CAD's own masses

weights.py only seeds the pack position. For the molded build, `cad.closed_layout` then:

1. builds the recipe;
2. takes the CG from every CAD mass (glass from the shell areas, printed parts from their meshes, electronics
   at their datasheet masses and CAD positions);
3. moves the pack's nominal slot to put the CG 0.5 mm inside the forward (10 % static margin) end of the band;
4. lays the whole pod out again.

It converges in two passes: pack at 145 mm, CG 261.5 mm, and the full ±20 mm of tray travel left for the
real build. At its aft stop the pack still sits entirely on the PVC core.

## Mass: the internals are heavier than M2.6 assumed

| | weights.py | CAD |
|---|---|---|
| Glass shell, belly, seam tape, bonding flox | 124 g | 118 g |
| Printed internals | 40 g | 98 g (root plates 33, inner ribs 20, hatch and lid frames 26, nose ring 9, tray 5) |
| Nose cap, motor mount / nacelle, camera mount, stops | 34 g | 76 g (the nacelle is 34 g against a 10 g plate, as on the printed build) |

The glass matches the M2.6 estimate. M2.6 assumed the belly sandwich covers 30 % of the skin; it covers 7 %,
and the lighter belly offsets the higher-than-assumed skin area. The internals are where the mass grew. The
two heaviest items are the root plates and ribs, which still have the printed build's M2.2 dimensions, and the
nacelle. They are the first candidates to trim once the shell FEA (M2.9) shows how much load the glass
carries. Even at ~1300 g the aircraft stays well under the 1.5 kg mass every aero and stability check used.

## Parting plane and draft

The parting plane runs through the pod centre section's leading edge and the middle of its trailing edge:
z = -0.68 + 0.0016 x mm, a 0.09° tilt. Every section's upper skin lies above the plane and its lower skin
below it, at least 0.47 mm clear once you are 3 mm behind the LE. So the top mold lifts straight up and the
bottom straight down, with no undercut anywhere. The blend sections' leading edges sit at most 0.05 mm off
the plane, below one print layer, and sand out. The faces lose their draft only on the LE line itself, as on
any wing mold. The molds run 15 mm past each root face and stay open at the ends. The shell is laid up long
and trimmed back to the face, there are no end walls to draft, and the bag goes round the whole mold.

## Why eight tiles, not four

The composites study assumed four tiles. Each mold half, with its flange, is 473 x 407 mm. A 280 mm printable
square can't hold half of that in either direction, so each half splits into four: one chordwise cut at
x = 211 mm and one on the centreline. The tiles are printed back down and face up, with 4 walls and 15 %
gyroid infill. That is about **3.7 kg of PETG** (from the meshes; the study guessed 1.5 kg), and the BOM now
has 3 spools in place of 1 (+$40, est.). If filament or print time matters more than steps, the tiles could
be printed as thin face shells and backed with foam or plaster. That would need about a third of the PETG.

Steps for the molds:

1. Glue each half's four tiles together on 4 mm dowels.
2. Fill, prime and sand the joined face to 1000 grit.
3. Apply wax and PVA release.
4. Lay up each half, adding the core in the bottom half.
5. Close the halves wet on the cone keys and clamp them with the M5 bolts.
6. Reach in through the open ends to tape the seam inside.

## Checks (molded build)

| Check | Value | Limit |
|---|---|---|
| Each of the 8 tiles fits the printer | 43.6 mm spare | ≥ 0 |
| Parting plane inside the part away from the LE | 0.47 mm | ≥ 0.2 |
| LE step off the plane (blend) | 0.05 mm | ≤ 0.2 |
| Pack on the PVC core over its whole travel (fore / aft / side) | 29 / 3 / 32 mm | ≥ 0 |
| Floor strip on solid laminate | 5 mm | ≥ 5 |
| Camera lens recessed | 5.7 mm | ≥ 3 |
| Compass to the nearest battery / motor wire | 128 mm | ≥ 100 |
| CG at the nominal pack slot | 261.5 mm | 261–275 |
| Wiring clear of parts and skin (tightest) | 1.2 mm | ≥ 0.5 |

The tests (`tests/test_cad_molds.py`) also build the meshes and prove three things:

- Each mold tile overlaps the part by less than 1 mm³.
- The top and bottom halves don't touch (keys sit in their sockets with clearance).
- Tiles plus part fill a test block with no gaps.

They also check that the printed-pod recipe still comes out byte for byte the same as v2.

## Still open

- Fusion run on the laptop (the script is new; the interpreter is the M2.3 one).
- Ply book (M2.8): ply outlines, overlaps, core chamfers, the tape over the seam, and two extra 4 oz plies
  under the nacelle tongue bolts.
- Shell FEA (M2.9): how much of the root-plate and rib material the glass makes unnecessary.
- weights.py still carries the M2.6 pod line (40 g internals). The CAD figures above replace it in the CG
  closure but not yet in the optimizer.
