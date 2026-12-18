# v6 printed pod: full-size print pack

Every plate fits a 250 mm square, so it prints on both the K2 Pro and a Bambu X1 Carbon (256 mm).

These are the files to print the test-build pod on the K2 Pro (300 mm cube, 280 mm usable). Made by
`python tools/v6_print_pack.py` from the same model as `cad/v6_printed`. Every part was checked to:

- be a single valid solid,
- fit the bed in its print orientation, and
- not overlap any other part when assembled.

Two print fits are applied here; the design model leaves them out:

- **Spigot joints:** 0.2 mm clearance on each side of a lap. Each joint band also runs 4 mm into its own section's
  wall and is fused to it, so it can't snap off.
- **Inner-rib bore:** 16.4 mm for the 16 mm carbon sleeve.

Not in the pack:

- wing panels, elevons and fins: hot-wired EPP (see `../wing_guide/`)
- belly skid: EPP + HDPE
- KR260 deck: 2 mm ply
- motor mount and tow hook: Markforged parts (`cad/v6_markforged/`). The inner ribs are also Markforged parts; the
  PETG ribs here are the fallback.

## Plates (`plates/*.3mf`, each part stays a separate object)

| Plate | Parts | Material | Height | Est. mass |
|---|---|---|---|---|
| A_front_sections | pod section front L + R | LW-ASA | 218 mm | 43 + 45 g |
| B_rear_sections | pod section rear L + R | LW-ASA | 218 mm | 76 + 81 g |
| C1_hatch_lid | hatch lid | LW-ASA | 31 mm | 14 g |
| C2_hatch_ring | hatch landing ring | LW-ASA | 35 mm | 9 g |
| D_nose_cap | nose cap L + R | TPU 95A | 25 mm | 13 + 14 g |
| E_small_parts | 2 inner ribs (fallback), 2 pack rails, 4 deck posts | PETG | 39 mm | 63 g |

Masses for the LW-ASA parts assume foamed LW-ASA at 0.70 g/cm³. One 650 g spool covers the ~270 g of pod plus
calibration and supports.

The pod sections stand on their flat outer end wall (where the wing root butts). This is the same orientation that
printed cleanly in the 1:3 model. Don't use Auto-orient.

## Settings

### LW-ASA: pod sections, hatch lid, hatch ring

- **Calibrate first.** LW-ASA foams, and the hotter it prints, the lighter it gets. Start at **250 °C with flow about
  65 %**. Print a 30 mm single-wall box and adjust until the wall measures **0.8 mm**, which is about 0.7 g/cm³.
- **Layers:** 0.2 mm.
- **Walls:** **2**. The 0.8 mm skin is all wall.
- **Top / bottom:** 3 / 3 layers.
- **Infill:** 15 % gyroid. It only shows up in the joint bands and thick spots.
- **Supports:**
  - Pod sections: **tree, "everywhere"** (under the nose and the hatch ledge). Threshold 40°.
  - Lid and ring: normal (snug), build plate only.
- **Brim:** 8 mm. Each section stands 218 mm tall on its end wall.
- **Bed:** 100 °C with glue stick.
- **Chamber:** keep the lid closed and let the chamber warm up before starting.
- **Fan:** 0–20 %. ASA warps with strong cooling.
- **X-Y compensation:** 0, so the joints keep their clearance.

### TPU 95A: nose cap halves

- 225 °C nozzle, 50 °C bed, **20–30 mm/s**
- 3 walls, 15 % gyroid
- No supports, 10 mm brim
- Feed it from the external spool holder, not the CFS

### PETG: ribs, rails, deck posts

- 240 °C nozzle, 80 °C bed
- **4 walls, 40 % gyroid** (these are structural)
- No supports, 5 mm brim

## Why not PLA

PLA works for a full-size **fit-check** pod, but don't fly it:

- **Weight:** the shell is about 1.8× heavier than LW-ASA (+~210 g). That means about 5 % higher stall speed and
  less endurance.
- **Heat:** PLA softens at 55–60 °C, so it can sag in sun or a hot car.

## After printing

1. Weigh each part against the table above.
2. Dry-fit the joints before gluing. If a joint is tight, sand the band, not the skin.
3. Push the sleeves through the ribs.
4. Check that the hatch lid drops into its ring.
