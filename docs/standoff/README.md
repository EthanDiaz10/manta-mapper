# M5.0 Standoff fire + mapper: can the AMD KR260 kit fly? (2026-12-14)

Direction after the 2026-12-14 advisor meeting: crown fire and in-plume sensing are out. The aircraft
watches fire from outside (prescribed burns, local weed burns, perimeter and spread mapping) with the
AMD KR260 + IMX547 vision kit doing on-board ML, and keeps the original 100 ha mapping job. The heavy
catapult "fire setup" with ~1 kg of in-situ sensors (PR 38) is no longer the target.

Method: `tools/standoff_kr260_trade.py SPAN KIT [POD_SCALE]`. Pod and outer panels from
`config/layout_v5.toml` (outer panels scaled with span, as in PR 38), mapper mission
`config/mission_v5.toml` (hand launch, 100 ha, 20 % reserve + 15 % energy margin), full analysis chain
(`optimize.evaluate`, full VLM), propulsion catalogue m41. Design mass is raised in 50 g steps until the
as-built rule holds (built <= 85 % of design); stall is checked at that design mass, forward CG.

Kit data (`weights.CAMERA_KITS`): KR260 235 g, 132 x 140 x 36 mm, 12 V (AMD DS988); 15 W average is an
ESTIMATE; IMX547 camera kit 60 g ASSUMED; 12 V buck-boost 25 g; FLIR Lepton 3.5 thermal 12 g, 1 W.
`kr260_pizero` also keeps the Pi Zero 2 W + Camera Module 3 already bought as the colour mapping camera.

| Span | Kit | Pod | Design / built kg | Stall m/s (limit 9.0, target 8.8) | Propulsion picked | Fails |
|---|---|---|---|---|---|---|
| 2.0 | pi5 (reference) | 1.6 | 1.90 / 1.59 | 8.04 | X2820 800KV, 10x7, 4S1P P45B | aft-CG elevon 3.9 deg |
| 1.8 | kr260 | 1.6 | 2.35 / 1.96 | 9.90 | X2820 920KV, 12x8, 3S2P 50S | stall, spiral, window, pod fit |
| 2.0 | kr260 | 1.6 | 2.45 / 2.05 | 9.07 | same | stall (just), pod fit |
| 2.0 | kr260_pizero | 1.6 | 2.45 / 2.06 | 9.07 | same | stall (just), pod fit |
| 2.0 | kr260_pi5 | 1.6 | 2.55 / 2.13 | 9.24 | same | stall, pod fit |
| 2.1 | kr260_pizero | 1.6 | 2.50 / 2.12 | 8.88 | same | pod fit, elevon 3.2 deg |
| 2.2 | kr260_pizero | 1.6 | 2.60 / 2.17 | 8.86 | same | pod fit, elevon 3.3 deg |
| 2.0 | kr260_pizero | 2.0 | 2.45 / 2.07 | 10.22 | same | thick pod stalls early; still no fit |

Findings
1. Flying the KR260 adds about 0.45 kg built (board + camera + regulator + the bigger pack its 15 W needs).
   100 ha still closes in every case.
2. The 1.80 m v5 cannot carry it. 2.0 m lands at 9.1 m/s stall (hand launch limit 9.0); 2.1-2.2 m only
   reaches ~8.9 because the airframe grows with the span. Hand launch with the KR260 sits right at the
   edge; a bungee hi-start (already the backup) gives a robust launch at 2.0 m.
3. The KR260 board does not fit the current pod (half the floor needed, two parts too tall). A thicker
   MH78 pod makes stall worse, so the bay has to come from the layout-first pod redesign (wider, flatter bay).
4. The KR260 starter kit is rated 0-35 C, lab use, with an open fan: it needs a ducted air path in the
   pod and a hot-day bench test before flight. A custom/third-party K26 carrier is the long-term
   lighter route.
5. Everything here uses assumed camera-kit mass and estimated board power: weigh the kit and log its
   12 V current running a model on the bench first.
