# Electronics STEP models (M2.5)

The Fusion script builds every bought part from its datasheet, so the model is
complete without any of these files. A STEP model only swaps the datasheet model
for the maker's own shape (finer detail on the boards and connectors).

1. Run `python cad/electronics_step/fetch_step.py`. It downloads the ones that
   can be fetched directly (the Raspberry Pi Camera Module 3) and lists the rest.
2. For the others, pick a model from the GrabCAD search link and save it in this
   folder under the file name in the table. For the standalone zip, put them in
   an `electronics_step` folder next to `MantaMapperCAD.py`.
3. Run the Fusion script. Each STEP it finds is imported, turned so its bounding
   box matches the datasheet envelope, and centred in the same place. The end-of-run
   message lists the models it used. If one comes in upside down, copy
   `overrides.example.json` to `overrides.json` and give that part a fixed turn.

**Don't commit the STEP files.** The `.gitignore` here keeps them out. The Raspberry
Pi file states no licence, and GrabCAD community models are for personal use under
GrabCAD's terms. Neither allows redistribution in a public repo.

| Part | File name to save as | Where to get it | How | Licence |
|---|---|---|---|---|
| 3S1P Molicel P45B 21700 pack (shrink-wrapped, 14 AWG leads) | `molicel_p45b_21700.step` | [search](https://grabcad.com/library?query=21700%20cell) | manual | GrabCAD community model: personal use under the GrabCAD terms; do not redistribute |
| SpeedyBee F405 WING (FC + PDB stack) | `speedybee_f405_wing.step` | [search](https://grabcad.com/library?query=speedybee%20f405%20wing) | manual | GrabCAD community model: personal use under the GrabCAD terms; do not redistribute |
| Raspberry Pi Zero 2 W + heatsink + microSD | `raspberry_pi_zero_2w.step` | [search](https://grabcad.com/library?query=raspberry%20pi%20zero%202%20w) | manual | GrabCAD community model: personal use under the GrabCAD terms; do not redistribute |
| Raspberry Pi Camera Module 3 (standard lens) | `camera_module_3.step` | [download](https://pip-assets.raspberrypi.com/categories/1207-design-files/documents/RP-008154-DS-1-camera-module-3-step.zip) | direct | Raspberry Pi design file (no licence stated): download it yourself, don't commit it |
| Matek M10Q-5883 GPS + compass | `matek_m10q_5883.step` | [search](https://grabcad.com/library?query=m10q-5883) | manual | GrabCAD community model: personal use under the GrabCAD terms; do not redistribute |
| Matek ASPD-4525 airspeed sensor + pitot | `matek_aspd_4525.step` | [search](https://grabcad.com/library?query=ms4525do) | manual | GrabCAD community model: personal use under the GrabCAD terms; do not redistribute |
| 40 A BLHeli_S ESC (shrink-wrapped) | (none needed) | | | the parametric model is the model |
| RadioMaster RP2 ELRS receiver | (none needed) | | | the parametric model is the model |
| Remote ID broadcast module | (none needed) | | | the parametric model is the model |
| 5 V 3 A buck BEC | (none needed) | | | the parametric model is the model |
| SunnySky X2216 1100KV + collet prop adapter | `sunnysky_x2216.step` | [search](https://grabcad.com/library?query=x2216%20motor) | manual | GrabCAD community model: personal use under the GrabCAD terms; do not redistribute |
| Folding 10x6 prop, 40 mm yoke, 30 mm spinner | (none needed) | | | the parametric model is the model |
| Emax ES08MD II digital metal-gear servo | `emax_es08md.step` | [search](https://grabcad.com/library?query=emax%20es08md) | manual | GrabCAD community model: personal use under the GrabCAD terms; do not redistribute |
| XT60 pair, mated | (none needed) | | | the parametric model is the model |
