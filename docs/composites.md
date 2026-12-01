# Composite skins (milestone M2.6, stage 2: composite design)

`composites.py` sizes the fiberglass skins of the outer panels and the molded
pod against the M2.2 load cases, and makes the composite build the default in
`weights.py`. It runs on the merged 1.84 m optimum and reuses the M2.2 model
(lift shape, load cases, the chosen telescoping spar, the reversal model).

```bash
python -m manta_mapper.composites config/mission.toml --report docs/composites_report.txt --json docs/composites_result.json --plots docs/img
```

Full numbers: [composites_report.txt](composites_report.txt). The route
comparison, costs and process steps that led here are in the
[home composite airframe study](https://claude.ai/artifact/KoarB9QQuJVbMa8PGArW1p).

## The answer

| | |
|---|---|
| **Outer panels** | Hot-wired **XPS 250** cores, **one ply of 2 oz E-glass at ±45°**, vacuum bagged under Mylar. The M2.2 carbon spar stays: the tube carries bending, the skin carries torsion and dings |
| **Pod** | **Molded** in printed PETG molds: topside 4 oz glass at ±45° + 2 oz at 0/90; belly a **sandwich** of 4 oz glass faces on 3 mm PVC foam; printed LW-ASA ribs, sleeve bosses, battery tray and hatch lips bonded in. Hatches are cut out of the cured shell and become their own lids |
| **Fins** | Still EPP, pegged and taped, but the tape is set to let go at **18 N** (30 N in M2.2, 20 N on the 1.84 m wing; 18 N since the M1.6b 1.92 m re-run). The M2.4 fin pull test sets it |
| **Mass** | weights.py model on the 1.84 m wing: 1214 g → **1185 g** as built (skin +79 g, molded pod −101 g, XPS core −8 g). On the M1.6b 1.92 m wing: 1224 g → 1189 g |
| **Parts cost** | $498 → **$554** in the aircraft (cloth, cores, epoxy share). Tooling and consumables are in [bom.md](bom.md) (sections 4 and 5) |

Checks on the M1.6b 1.92 m optimum, all at ultimate (1.5 × limit), with the same robust cap of 0.8 as M2.2. The M2.6 numbers were for the 1.84 m wing, where a 20 N breakaway sat exactly at the cap. The longer wing took it to 0.82, so the breakaway is now 18 N:

| Check | Value | Limit |
|---|---|---|
| Skin wrinkling, tip strike at the 18 N breakaway | 0.74 of the wrinkling strain (1.84 m wing at 20 N: 0.80) | ≤ 0.80 |
| Skin wrinkling, every flight, launch and landing case | 0.58 (hard landing) | ≤ 0.80 |
| Skin strain vs design allowable (0.5 %) | 0.60 | ≤ 0.80 |
| Elevon reversal speed | **113 m/s** (film over EPP: 43) | ≥ 36 m/s |
| Spar utilisation, skin sharing bending (tip strike kept at 30 N for the spar) | 0.41 | ≤ 0.80 |
| Pod belly face stress, 27 g hard landing | 0.15 | ≤ 0.80 |
| Pod belly core shear, 27 g hard landing | 0.14 | ≤ 0.80 |

## Laminates

Classical laminate theory on woven E-glass, wet laid up and vacuum bagged
(fibre volume 35 % for 2 oz cloth, 40 % for 4 oz, typical for hand work):

| Layup | Thickness | E spanwise | G in-plane | Areal mass (incl. resin in the foam surface) |
|---|---|---|---|---|
| L1: 1 × 2 oz at ±45° (**chosen**) | 0.076 mm | 9.6 GPa | 7.5 GPa | 155 g/m² |
| L2: 1 × 2 oz at 0/90 | 0.076 mm | 17.0 GPa | 3.2 GPa | 155 g/m² |
| L3: 2 × 2 oz [±45, 0/90] | 0.153 mm | 13.8 GPa | 5.4 GPa | 280 g/m² |

±45° is the right orientation because the skin's job is torsion, where it is
2.3 times stiffer than 0/90. A second ply (L3) adds 73 g and buys nothing the
checks need.

## Face wrinkling sets the core

![Skin strain along the span](img/composites_strain.png)

A thin skin on soft foam doesn't break in compression. It buckles into the
core, at a strain set by the face and core stiffness together:

```latex
\varepsilon_{wr} = \frac{0.5\,(E_f\,E_c\,G_c)^{1/3}}{E_f}
```

| Core | L1 wrinkles at | L3 wrinkles at |
|---|---|---|
| EPS 1.5 lb (24 kg/m³) | 0.29 % | 0.23 % |
| **XPS 250** | **0.41 %** | 0.32 % |
| PVC H60 | 1.17 % | 0.92 % |

The skin bends with the spar (plane sections), so its strain follows the spar
loads. The fin tip strike at the M2.2 30 N gives 0.49 % at the panel root,
which would wrinkle the skin on any foam core cheap enough to hot-wire. Adding
plies doesn't help: a stiffer face also wrinkles at a lower strain. Two
changes fix it:

1. **XPS 250 instead of EPS or EPP.** XPS also hot-wires cleanly and takes
   epoxy; epoxy barely sticks to EPP.
2. **A 20 N fin breakaway instead of 30 N** (18 N on the M1.6b 1.92 m wing). The fins were already meant to be
   the part that lets go. The spar stays sized for 30 N, which becomes its
   margin on the release force.

That lands at exactly the 0.8 cap, so the **sandwich-beam coupon** (glass on
XPS in four-point bend) is the test the whole layup hangs on. If it wrinkles
early, the fallback is a 150 mm PVC insert at each panel root.

The strain peaks where each smaller spar tube takes over (303 mm and 467 mm),
because the skin picks up load the thinner tube can't. Shell FEA should look
there first.

## Pod belly

A 27 g hard landing (M2.2's once-off 2.5 m/s arrival) puts the 237 g battery,
63 N, onto a 100 mm floor bay. A solid two-ply floor would see about 1300 MPa,
five times what woven glass takes. With the same two plies split around 3 mm
of PVC foam, the faces see 37 MPa and the core 0.10 MPa of shear. Belly
landings themselves are taken by the replaceable EPP skid rails; the sandwich
is what stops the pod floor cracking after many of them.

## What changes elsewhere

- **weights.py** now defaults to this build (`panel_foam="XPS 250"`,
  `panel_skin="glass"`, `pod_construction="molded"`). The old build is
  `BuildChoices(**FOAM_PRINTED)`.
- **The CG moves aft, so the battery must come forward about 53 mm.** The
  panels gain mass behind the CG and the pod loses mass ahead of it: the pack
  centre goes from 205 mm to 152 mm (still inside its 51 to 235 mm reach, no
  ballast). The M2.3 tray and camera don't allow that, so **M2.7 regenerates
  the CAD for the molded pod** (tray forward, camera clear of the pack). Done:
  see [molded_pod.md](molded_pod.md). With the CAD's own masses the pack ends
  up at 145 mm (about 50 mm forward of the printed build), not 128 mm.
- **structures.py:** `reversal_speed` takes the skin stiffness as an argument.
  The M2.2 spar search still uses film over EPP for reversal, which is the
  conservative case.

## Assumptions to test

- Woven glass at 35 to 40 % fibre volume under a bag; 0.5 % ultimate design
  strain. Check by weighing the first panel against the ply book.
- XPS 250: E 10 MPa, G 5 MPa through the thickness; the 0.5 knock-down in the
  wrinkling formula. Check with the sandwich-beam coupon.
- Plane sections between tube and skin. Shell FEA (Ansys Student with ACP, or
  CalculiX) checks shear lag at the root and at the tube steps.
- Pod skin area from the geometry strips (belly taken as 30 % of it);
  internals 40 g. M2.7 replaces both with the molded CAD.
