# CAD iterations

Each design iteration is kept as it was built, so the design's evolution stays visible. New iterations get new
files and new Fusion script folders; nothing earlier is overwritten.

| Iteration | What | Recipe | Fusion script | Status |
|---|---|---|---|---|
| **v1** | 1.84 m wing (M1.7), printed LW-ASA pod in four sections, EPP panels, detailed electronics (M2.5, PR 14) | [`v1_printed_1p84m/manta_cad.json`](v1_printed_1p84m/manta_cad.json) (frozen) | `cad/fusion/MantaMapperCAD` with this JSON beside it (Ethan's first Fusion run, 2026-11-28) | superseded by the 1.92 m wing |
| **v2** | 1.92 m wing (M1.6b, PR 19), same printed pod | [`v2_printed_1p92m/manta_cad.json`](v2_printed_1p92m/manta_cad.json) (frozen copy); live as `cad/manta_cad.json` | `cad/fusion/MantaMapperCAD` (on the laptop as `MantaMapperCAD_v2_1p92m`) | **the EPP test build**: printed pod + EPP panels under film |
| **v3** | 1.92 m wing, **molded fiberglass pod** (M2.7): glass shell with a PVC belly, printed internals bonded in, eight PETG mold tiles | live as `cad/manta_cad_molded.json` | `cad/fusion/MantaMapperCAD_v3_molded` | **the composite build** |

Regenerate the live recipes:

```bash
python -m manta_mapper.cad config/mission.toml --json cad/manta_cad_molded.json --stl cad/stl_molded \
    --report docs/cad_molded_report.txt --render docs/img/cad_molded_parts.png --plots docs/img      # v3
python -m manta_mapper.cad config/mission.toml --build printed --json cad/manta_cad.json --dxf cad/templates \
    --report docs/cad_report.txt --plots docs/img                                                     # v2
```

`tests/test_cad_molds.py` checks that the v2 recipe still comes out byte for byte the same, so the test build
can always be printed from the current code.

What changed from v2 to v3, and why: [docs/molded_pod.md](../../docs/molded_pod.md).
