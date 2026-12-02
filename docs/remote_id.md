# M2.7b: the db120 Remote ID in both pods (CAD v2.1 and v3.1)

The BOM audit settled on the **BlueMark DroneBeacon db120** standalone Remote ID: 48 x 38 x 28 mm, 25 g, with
its own GPS and 600 mAh battery, so it isn't wired to the flight controller. The CAD had reserved a 35 x 25 x 12 mm,
12 g placeholder for it behind the rear hatch. At its real size the module doesn't fit there: aft of the battery
the pod is too shallow for something 28 mm tall, and the right servo extension ran straight through it.

Ethan chose to keep the db120 and move it in the CAD. Following the rule that iterations stay side by side, this is
a new iteration of each pod, and the old ones still rebuild byte for byte
([cad/iterations/README.md](../cad/iterations/README.md)):

| | Printed pod (EPP test build) | Molded pod (composite build) |
|---|---|---|
| Iteration | v2 -> **v2.1** | v3 -> **v3.1** |
| Fusion folder | `cad/fusion/MantaMapperCAD_v2_1_rid` | `cad/fusion/MantaMapperCAD_v3_1_rid` |
| Recipe | `cad/manta_cad.json` | `cad/manta_cad_molded.json` |

## Where it goes

The only part of the pod deep enough is the bay beside the battery. The module is **pinned at x = 172 mm,
y = -66 mm** (left side, the flight-controller side), turned so its 38 mm side runs fore and aft
(x 153-191 mm, y -42 to -90 mm). It sits on velcro on the floor, clear of the pack's whole travel and of the
spar rib and sleeve behind it. It goes in and out through the front hatch (52 mm of opening, then it slides
45 mm under the skin), so it can be lifted out to charge. Its GPS looks up through the roof: LW-ASA in the
printed pod, glass in the molded one, and no carbon above it.

The left side was picked over the right because the camera ribbon runs along the right-hand lane. On the left,
the GPS and airspeed leads now lie over the top of the module instead of running past it at mid height. Those
leads are flexible, so this is only a re-route on paper. The airspeed lead's route grows about 19 mm. The
"Remote ID lead" to the flight controller is gone, and the servo extension only climbs over the Remote ID when
the module actually sits under its crossing (it no longer does).

## What stays put

The module is 13 g heavier and about 130 mm further forward than the placeholder, so the CG moves forward.
Letting the packer re-centre everything cascades: the pack moves aft, the tray pushes the camera forward, the
camera ribbon comes up 20 mm short, the mold's camera window moves and the pack runs off the PVC belly core.
Instead, **the battery tray is held at its v2/v3 slot and only the pack slides inside it** to hold the CG:

| | v2.1 printed | v3.1 molded |
|---|---|---|
| Tray (stops) | 194 mm nominal, pack 174-214 mm, as v2 | 145 mm nominal, pack 125-165 mm, as v3 |
| Pack to sit on the CG target | ~200 mm (CAD masses) | ~153 mm (CAD masses; slot set at 156 for 261.5 mm) |
| CG with the pack at its slot | 262.1 mm | 261.5 mm |
| Travel left at the tighter end | 13 mm | 12 mm (aft) |
| Aircraft mass | 1300 g | 1307 g |

The CG stays in the 261-275 mm band (static margin 9-10 %) in both. Every printed part, the templates and all
eight PETG mold tiles are **identical** to v2/v3 (`tests/test_remote_id.py` checks this), so `cad/stl`,
`cad/stl_molded` and `cad/templates` serve both iterations. The camera, its window, the belly core, the hatches
and their magnets are all where they were.

The one cost: the molded pack now sits about 10 mm aft of the middle of its tray, so about 12 mm of travel is
left aft instead of 17. If the built aircraft comes out nose-heavy by more than about 2 mm of CG, that's a few
grams of tail ballast or a longer tray.

## Code

- `cad.CadSettings.remote_id` ("db120", or "generic" for the v1-v3 placeholder) and `cad.REMOTE_ID` /
  `cad.payload_specs()`; `PayloadSpec.fixed` pins an item, and `PayloadSpec.weights_mass_g` lets the CG loop
  count the 25 g module against the 12 g weights.py still books.
- `cad.CadSettings.hold_tray` and `cad.HELD_TRAY_SLOT_MM`: the tray is held, and `layout(tray_x_mm=...)` places it.
- `cad.ITERATIONS` and `python -m manta_mapper.cad --iteration v2|v3|v2.1|v3.1`.
- `electronics.PARTS["remote_id_db120"]` (the component keeps the name `elec_remote_id`), `payload_key()`.
- weights.py is unchanged (still 12 g for the Remote ID): the CAD's own CG checks use the real 25 g.
