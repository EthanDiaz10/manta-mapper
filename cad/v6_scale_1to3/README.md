# Manta Mapper v6 — 1:3 desk model (assembly rehearsal)

A one-third-scale print of the **v6 printed test build**, made to rehearse how the pieces go together before printing
the full-size pod. It is not meant to fly.

Made by `python tools/v6_scale_model.py` (use `--scale 4` for 1:4). The geometry matches `cad/v6_printed`. Some thin
features are thickened so they still print at this scale (sizes below are at model scale):

| Feature | Full size | 1:3 model |
|---|---|---|
| Pod skin | 0.8 mm LW-ASA | 1.2 mm (3 perimeters) |
| Spigot bands at the section joints | 1.6 mm, glued tight | 1.2 mm thick, 0.2 mm sliding clearance |
| Spar sleeves | 16x14 carbon | printed, 1.2 mm wall, same 4.7 mm bore |
| Inner ribs | 4 mm PETG | 2 mm |
| KR260 deck | 2 mm ply | 1.2 mm |
| Spar | 14x12 > 12x10 > 10x8 carbon tubes | one printed stepped rod per side, 0.25 mm under the bore |
| Panels, elevons, fins | hot-wired EPP | printed PLA (2 walls, 10 % infill) |
| Motor + spinner, battery, KR260 | real parts / steel dummy | printed dummies, to show where they sit |

Left out at this scale: pack rails (0.6 mm tall), servos, horns, pushrods, prop, skid, tow hook, electronics.

Overall size: 749 mm span, 215 mm long, 39 mm tall. There are 28 STL files with about 300 cm³ of solid volume.
At 10 % infill on the panels, that is roughly 150 g of PLA. Every part fits the K2 Pro bed. The spar rods are 318 mm
long, so lay them diagonally.

The clash check between all printed parts as assembled reports none. The sleeve ends are trimmed flush with the
panel root face.

## Printing

Ready-made plates are in `plates/`. Each `.3mf` keeps every part as its own object. The `.stl` is the same plate as
one piece. The parts are already turned to their print orientation (see `plates_top_view.png`):

| Plate | Contents | Height |
|---|---|---|
| `plate_1_pod` | 4 pod sections on the flat outer end wall (where the panel root butts), nose cap halves, hatch lid and ring, ribs, sleeves | 73 mm |
| `plate_2_wing_R`, `plate_3_wing_L` | panel and elevon lying flat (bottom down, tree supports under the curve) + fin | ~19 mm |
| `plate_4_spar_rods_PETG` | both stepped rods, diagonal | 7 mm |
| `plate_5_internals_optional` | deck, posts, battery / KR260 / motor dummies (only to rehearse the inside layout) | small |


- PLA, 0.4 mm nozzle, 0.16–0.2 mm layers.
- **Pod sections:** stand each one on its flat outer end wall, the face with the spar hole where the panel root
  butts. The airfoil then builds straight up with almost no overhang. Use 3 walls (the 1.2 mm skin prints solid), a
  3–5 mm brim, and tree supports set to "everywhere" for the nose and hatch ledge.
- **Wing panels:** lay them flat, bottom down, with tree supports under the curved bottom. Standing them on the root
  face (263 mm tall) puts the layer lines across the span, so they are weak in bending and could be knocked over.
- **Elevons and fins:** stand them on an end face.
- **Spar rods:** lay them flat on the bed, diagonally. Print them in PETG if you have it, because it bends instead
  of snapping.

## Assembly order (the same as full size)

1. Glue each pair of pod halves along the centreline spigot (front L + R, rear L + R). Then join the front and rear
   halves at the chordwise spigot.
2. Glue the inner ribs and sleeves into the pod ends, then the four deck posts. Put the battery dummy on the floor,
   the deck on the posts, and the KR260 plate on the deck.
3. Glue the hatch landing ring under the roof opening. The lid sits on it; sand the lid edge if it is tight.
4. Glue the nose cap halves to the front of the pod, and push the motor dummy into the nacelle.
5. Glue each spar rod into its panel. The panel slides onto the pod **along the swept spar line**, not straight
   sideways.
6. Hinge the elevons with tape on top (1 mm gap at full size, 0.3 mm here), and glue the fins to the tips.

The full-size steps, measurements and templates are in `cad/v6_printed/wing_guide/`.
