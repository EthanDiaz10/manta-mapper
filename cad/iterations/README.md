# CAD iterations

Each design iteration is kept as it was built, so the design's evolution stays visible. New iterations get new
files and new Fusion script folders; nothing earlier is overwritten.

| Iteration | What | Recipe | Fusion script | Status |
|---|---|---|---|---|
| **v1** | 1.84 m wing (M1.7), printed LW-ASA pod in four sections, EPP panels, detailed electronics (M2.5, PR 14) | [`v1_printed_1p84m/manta_cad.json`](v1_printed_1p84m/manta_cad.json) (frozen) | `cad/fusion/MantaMapperCAD` with this JSON beside it (Ethan's first Fusion run, 2026-11-28) | superseded by the 1.92 m wing |
| **v2** | 1.92 m wing (M1.6b, PR 19), same printed pod | [`v2_printed_1p92m/manta_cad.json`](v2_printed_1p92m/manta_cad.json) (frozen) | `cad/fusion/MantaMapperCAD` (on the laptop as `MantaMapperCAD_v2_1p92m`) | superseded by v2.1 (same printed parts) |
| **v3** | 1.92 m wing, **molded fiberglass pod** (M2.7): glass shell with a PVC belly, printed internals bonded in, eight PETG mold tiles | [`v3_molded/manta_cad_molded.json`](v3_molded/manta_cad_molded.json) (frozen) | `cad/fusion/MantaMapperCAD_v3_molded` | superseded by v3.1 (same printed parts and molds) |
| **v2.1** | v2 with the bought **BlueMark db120 Remote ID** at its real size (48 x 38 x 28 mm, 25 g) beside the battery (M2.7b) | [`v2_1_printed_rid/manta_cad.json`](v2_1_printed_rid/manta_cad.json) (frozen copy); live as `cad/manta_cad.json` | `cad/fusion/MantaMapperCAD_v2_1_rid` | **the EPP test build**: printed pod + EPP panels under film |
| **v3.1** | v3 with the db120 beside the battery (M2.7b) | [`v3_1_molded_rid/manta_cad_molded.json`](v3_1_molded_rid/manta_cad_molded.json) (frozen copy); live as `cad/manta_cad_molded.json` | `cad/fusion/MantaMapperCAD_v3_1_rid` | **the composite build** |
| **v6** | 2.0 m standoff observer + mapper (KR260 flies, hi-start, 4S2P), layout-first pod 420 x 260 mm | STEP export, not a recipe: [`../v6/`](../v6/README.md) (`tools/export_v6_step.py`) | none yet: import `cad/v6/manta_mapper_v6.step` into SolidWorks / Fusion | **current design**, OML + blocks for hand CAD |
| **v6 full** | v6 scripted full model: moulded shell halves, hatch, ribs, sleeves, deck, skid, tow hook, elevons, servos, motor, prop, every component at datasheet size | [`../v6_full/`](../v6_full/README.md) (`tools/cad_v6.py`, CadQuery) | none: open `cad/v6_full/manta_mapper_v6_full.step` in SolidWorks / Fusion | **current design model** |
| **v6 printed** | v6 test build: LW-ASA pod in 4 sections + TPU nose cap, EPP panels under film, mass dummies for the KR260 / IMX547 / Pi 4, hot-wire templates | [`../v6_printed/`](../v6_printed/README.md) (`tools/cad_v6.py --build printed`) | none: open `cad/v6_printed/manta_mapper_v6_printed.step` | **the EPP test build** |
| **v6 1:3** | 1:3 desk model of the v6 printed build to rehearse assembly: thickened skin and spigots with clearance, printed spar rods and dummies | [`../v6_scale_1to3/`](../v6_scale_1to3/README.md) (`tools/v6_scale_model.py`) | none: print `stl/` | assembly rehearsal print |

Regenerate any iteration the current code can still build (`--iteration v2`, `v3`, `v2.1` or `v3.1`; the live
recipes are v2.1 and v3.1, which are also the `--build printed` / default `molded` builds):

```bash
python -m manta_mapper.cad config/mission.toml --iteration v3.1 --json cad/manta_cad_molded.json --stl cad/stl_molded \
    --report docs/cad_molded_report.txt --render docs/img/cad_molded_parts.png --plots docs/img      # v3.1
python -m manta_mapper.cad config/mission.toml --iteration v2.1 --json cad/manta_cad.json --dxf cad/templates \
    --report docs/cad_report.txt --plots docs/img                                                     # v2.1
python -m manta_mapper.electronics --build printed --report docs/electronics_report.txt --render docs/img/electronics.png
python -m manta_mapper.electronics --report docs/electronics_molded_report.txt
```

`tests/test_remote_id.py` checks that v2, v3, v2.1 and v3.1 all still come out byte for byte the same as their
frozen recipes, and that v2.1/v3.1 change no printed part and no mold tile (so `cad/stl`, `cad/stl_molded` and the
templates serve both). v1 needs the M1.7 geometry and is kept only as its frozen recipe.

What changed from v2 to v3, and why: [docs/molded_pod.md](../../docs/molded_pod.md). From v2/v3 to v2.1/v3.1: [docs/remote_id.md](../../docs/remote_id.md).


Superseded layout plots are kept in `docs/img/cad_v2/` and `docs/img/cad_v3/`.
