# Who it is for, where it wins, and what is new

A brief for the next project meeting (December 2026). It answers four points from the
first-pass review: who the users are, how Manta Mapper compares with a mapping
quadcopter, how to frame the comparison with the senseFly eBee X, and what novelty we
claim. It also covers a fifth point raised since: the centre pod is sized as an
airfoil, which leaves little room for a bigger camera or computer.

Coverage numbers below come from the project's own survey planner
(`src/manta_mapper/survey.py`) at **3 cm/px, 75 % / 65 % overlap, 5 m/s wind, 30 %
battery reserve, 4 min for launch, climb and landing**. The quadcopter is modelled
with the same planner from its published specs, so all three aircraft are compared
the same way. Published figures are marked as such.

## 1. Bottom line

1. **Users.** The strongest local users are rangeland scientists (NMSU Extension and
   USDA-ARS Jornada): large, open, flat sites; they already flew fixed-wings at
   Jornada. Pecan growers in the Mesilla Valley and arroyo/flood mapping are second.
2. **Against a quad, the airframe wins, but our camera gives the gain back.** Manta
   Mapper flies 26–30 km of survey lines per battery against about 16 km for a DJI
   Mavic 3 Enterprise. Its Pi camera covers only half as wide a swath at 3 cm/px. On
   today's baseline (Pi Zero, camera in portrait) the quad covers more ground per
   flight (about 79 ha against 56 ha). With a faster computer (Pi 5) and the camera
   turned to landscape, Manta Mapper reaches **about 100 ha**. That is roughly the
   line-of-sight limit, before margins. Keeping every energy margin at that area needs a
   bigger pack and a ~1.7 kg design (Section 7).
3. **Against the eBee X**, we lose on hectares per flight (220 ha published) and win
   on cost: about $1,240 for the test build against about $17,500 for the eBee.
   The case is low entry cost, open design, repairability and freedom to carry the
   user's own sensor. Cost per hectare is not the argument.
4. **Novelty.** We do not claim the shape. A tailless BWB with a centre pod and
   elevons is a well-known layout. We claim a **mission-to-manufacture pipeline**.
   The mapping requirements (GSD, overlap, trigger rate, blur, payload size) are
   constraints inside a design-to-cost optimizer. One mission file regenerates the
   aircraft, its CAD and its molds. Each prediction is then checked against
   flight-test data.
5. **Pod space.** Make the payload an input that sizes the pod, not something that
   has to fit in it afterwards. Concretely, add pod thickness as an optimizer
   variable, size against named payload sets (the Pi baseline, a Pi 5, the AMD
   kit), and study a swappable payload bay for the composite build.

## 2. Users: what is mapped, why, and by whom

| User | What they map | Why | Site size | Fit for a fixed wing |
|---|---|---|---|---|
| **NMSU Extension range specialists** (Casey Spackman, CR-708) and students | Vegetation condition and density, bare ground, erosion, invasive woody shrubs; in 2026, AI maps of a toxic plant (*Drymaria arenarioides*) after cattle and elk deaths on a ~24,000-acre ranch [1, 2] | Ground surveys are slow; drones "complement rather than replace" them [1] | Pastures of tens to hundreds of hectares | **Strong.** Open, flat, few obstacles, large areas; repeat surveys through the season |
| **USDA-ARS Jornada Experimental Range** (Las Cruces) | Rangeland vegetation and plant condition, timed with satellite passes (baseline, peak biomass, die-back) [3]; shrub/grass cover mosaics compared with ground plots [4] | Satellites lack the resolution land managers need; ground surveys are costly [4] | Hundreds of acres per site (700 acres in one 2011 study [4]) | **Strong, and proven.** Jornada has flown fixed-wing UAS since 2006 (MLB Bat 3 and the 13-ft Bat 4, ~1 h 40 min flights) [3] |
| **Mesilla Valley pecan growers** and NMSU agricultural science centres | Canopy cover and vigour, irrigation uniformity, freeze or storm damage, tree counts | Doña Ana County had 30,200 bearing acres in 2024, about 65 % of New Mexico's pecan crop; NM is the #2 US producer [5]. NMSU puts 70 % of the state's pecan acreage in the Mesilla Valley [6] | Orchards from a few to hundreds of hectares | **Good for large orchards and multi-orchard runs;** a quad is simpler for a single small block |
| **City of Las Cruces / Doña Ana County flood work** | Arroyo channels, erosion and sediment after monsoon storms, earthen flood-control dams | The 2015 Arroyo Management Plan sets out to "protect and manage major arroyos" and improve flood control [7]; the county declared a flood disaster after the July 2025 Vado flooding [8] | Long, narrow corridors (km) | **Good.** Corridors suit fixed wings; flying right after a storm matters |
| **Universities and agencies that cannot buy DJI** | Any of the above | The FCC added all foreign-made drones and critical components to its Covered List on 22 Dec 2025: no new foreign models get authorized [9, 10]. China-made drones are now barred from almost all federally funded projects [11], and non-Chinese equivalents can cost "5 to 10 times more" [11] | — | **A real opening for a low-cost, open, US-built airframe.** Caveat: the flight controller, ESC and motors in our BOM are probably made in China. A federally funded user would have to swap those parts first. Checking this is an open action |

**The use case we design for:** *repeat 3 cm/px surveys of 50–100 ha of open rangeland
or orchard per flight, from a dirt field near the site, by a student or extension
team, with a sensor of the user's choice.*

## 3. Quadcopter vs Manta Mapper vs eBee X at 3 cm/px

| | **Manta Mapper**, baseline (Pi Zero 2 W + Cam Module 3, portrait) | **Manta Mapper**, Pi 5 + Cam Module 3, landscape | **DJI Mavic 3 Enterprise** (typical mapping quad) | **senseFly eBee X** |
|---|---|---|---|---|
| Price | ~$1,240 all-in test build (BOM, PR 25) | about $60 more for the Pi 5 (needs a BOM check) | ~$3,800–4,600 [12] | ~$17,500 dealer price (checked 2026-12-01) |
| Take-off mass | 1.2 kg as built; checked at 1.5 kg | same | 0.92 kg (1.05 kg max) [13] | 1.4–1.6 kg [14, 15] |
| Camera | 12 MP, 1.4 µm pixels, rolling shutter | same | 20 MP 4/3", mechanical shutter [13] | 20–24 MP (S.O.D.A., Aeria X) [14, 15] |
| Height for 3 cm/px | 102 m (333 ft) | 102 m | 112 m | ≈ 120 m (2.5–2.8 cm/px at 122 m) |
| Swath across track / line spacing | 78 m / 27 m | 138 m / 48 m | 158 m / 55 m | — |
| Trigger rate needed (downwind) | 0.55 Hz | 0.98 Hz (needs ≥ 1.4 Hz proven) | 0.57 Hz | — |
| Survey time per battery, 30 % reserve | 34–40 min (1.5 kg → 1.2 kg, L/D 12) | 34–40 min | ~28 min (45 min max, no wind [13]) | 59 min max (90 min with endurance kit), reserve not stated [15] |
| Survey line flown per battery | 26–30 km | 25–30 km | ~16 km | — |
| **Area per flight** | **56–67 ha** | **103–124 ha** | **~79 ha** (planner); DJI claims "up to 2 km²", GSD not stated [16] | **220 ha** published (S.O.D.A., 122 m, standard battery) [15] |
| Launch / landing | hand / belly skid | same | vertical, any small clearing | hand / belly [15] |
| Sensor | anything that fits the pod (Section 6) | same | fixed camera | interchangeable, proprietary cameras [15] |
| Field repair | replace skid, tips, outer panel; all files open | same | send to service | dealer |
| New units for US federal-funded users | yes if the electronics are compliant | yes | no new models after 22 Dec 2025 [9, 10, 11] | not checked |

Notes on the table:

- The quad figure is a best case: no wind on the published 45 min, at 12 m/s. Our
  planner already charges it for 5 m/s wind and turns. An independent study found a
  multirotor needed two flights where a fixed wing needed one for a ~50 ha block. It
  also found the multirotor's map more accurate (0.2 m RMSE against 2 m) [17], so
  accuracy is not automatically on our side.
- The eBee figures are maker's numbers for its best case, not our planner.
- **Heat and height are not quad-only problems.** Hover power and fixed-wing cruise
  power both scale with 1/√(air density). On our design day (1220 m, 32 °C) both
  need about 11 % more power than at sea level. Heat matters in other ways. The
  Mavic 3E is rated only to 40 °C [13], and a hovering motor gets no cooling airflow
  from forward flight. The real height problem is regulatory. With a small sensor,
  3 cm/px needs 102 m, which leaves only 20 m below the 122 m (400 ft) ceiling. So
  we cannot climb to widen the swath, and the professor is right that flying above
  about 330 ft breaks the GSD.

**Where Manta Mapper beats a quad:** single-flight coverage of 50–100+ ha of open
ground. Long corridors (arroyos, canals). Carrying a heavier or custom sensor: a
wing with L/D 12–17 pays only a little extra power for each extra 100 g, while a quad
pays for it in hover power for the whole flight. Users who cannot buy a new DJI.

**Where a quad wins:** sites under ~20 ha, take-off from a small clearing,
obliques around structures, low-altitude detail, and survey-grade accuracy.

## 4. Reframing the eBee X comparison

Per flight, the eBee X covers about 2–4 × more ground than we do. It has a better
camera and a longer-endurance pack, so we cannot win on hectares per flight and
should not try. Per dollar of hardware, it is the other way round:

| | Hardware | Area per flight | ha per flight per $1,000 |
|---|---|---|---|
| eBee X | ~$17,500 | 220 ha | ~13 |
| Manta Mapper, baseline | ~$1,240 | 56 ha | ~45 |
| Manta Mapper, Pi 5 landscape | ~$1,300 | ~100 ha | ~77 |

The pitch: **an eBee-class mission at one-tenth of the entry cost, in a design the user
owns, can repair from printed and moulded parts, and can re-size for a new sensor by
editing one mission file.** A team mapping 100 ha a few times a season does not need
220 ha per flight. A team that has just cracked a wing does need a cheap repair.

## 5. Novelty: what we claim and what we don't

**Not claimed:** the BWB layout. Tailless mapping wings with a centre pod, hand launch
and belly landing are established (eBee family; Jornada's earlier fixed wings; many
foam flying wings flown with ArduPilot). The resemblance to the eBee is expected,
because both are shaped by the same job.

**Claimed (proposed for agreement at the meeting):**

1. **Mission-to-manufacture automation.** One mission file (area, GSD, overlap, wind,
   site altitude and temperature, payload) drives the whole chain: constraint
   analysis, airfoils, parametric geometry, aero, stability, weights, propulsion and
   cost. A design-to-cost optimizer then searches the design space. Its winner flows
   into scripted Fusion 360 CAD, printable parts, composite molds and the BOM.
   Mapping-specific limits sit inside the optimizer as constraints: GSD vs the 400 ft
   ceiling, trigger rate vs ground speed downwind, motion blur, and camera pitch at
   cruise.
2. **A fidelity ladder with stated agreement bands.** NeuralFoil → AeroSandbox VLM →
   VSPAERO → OpenFOAM, with pass bands between rungs (PIPE-4).
3. **Prediction-vs-flight validation, published openly.** Every predicted number
   (drag polar, cruise power, stall, short-period and Dutch-roll modes, coverage rate,
   achieved GSD, map accuracy) has a flight test with a pass band (VAL-1 to VAL-11).
   That closes the loop. When the flight data disagree, the model is corrected and
   the aircraft re-sized.
4. **Payload-driven sizing** (if adopted, Section 6). The user's sensor is the design
   input, and the airframe is regenerated around it.

**Prior art to cite and position against:** general conceptual-design and MDO tools
(AeroSandbox, SUAVE, OpenVSP scripting such as prahaas123's openvsp-scripts, our
stated inspiration). These size aircraft but stop before manufacture and flight
validation. Low-cost survey-drone builds such as Kauhanen et al. 2020 [18] are
hand-designed multirotors with no automated sizing. Fixed-wing vs multirotor field
comparisons such as Boon et al. 2017 [17] compare products and do not design one.
We have not found an open, end-to-end pipeline for a mapping UAV that is validated
against its own flight data. A short literature search before the claim goes in
writing is an open action. We should claim "integrated and validated", not "first".

## 6. The pod-space problem

**What limits it today.** The pod is the MH 78 section scaled to the pod chord. At
the optimum (423 mm chord, 197 mm wide), that gives:

| | Value |
|---|---|
| Section thickness | 14.5 % → 61 mm deep at the thickest point |
| Inside height after walls | 55 mm peak, and only over ~17 mm of length |
| Length with ≥ 45 mm inside | 142 mm |
| Length with ≥ 35 mm inside | 207 mm |
| Current margin over the tallest item | 22 mm (battery, 23 mm) |

The battery has to sit in the tallest part for CG. So a 36 mm board 140 mm long,
like the AMD Kria KV260 kit (119 × 140 × 36 mm with fan [19, 20]), would compete
with the battery for the only stretch of pod that is tall enough. A Pi 5 with a
cooler (about 85 × 56 × 27 mm) fits. The KV260 also lists 0–35 °C operation [20],
which is below our 32 °C design day once it is inside a sunlit pod, and its weight and
power draw are not published. Those need measuring on the professor's unit.

**Options:**

| Option | What changes | Cost | Verdict |
|---|---|---|---|
| A. **Payload sets as a mission input** | List named payload sets in `mission.toml` (Pi Zero baseline, Pi 5, AMD kit, a multispectral camera later). Each item gets size, mass, power and heat. Add a growth allowance (e.g. +25 % volume, +150 g). The optimizer must fit the chosen set or the worst case | Code only; the fit checks (AC-12) already exist | **Do it.** This is what makes "payload-driven sizing" a real claim |
| B. **Free the pod shape** | Add pod thickness ratio as a design variable (e.g. 14–22 %). Widen the pod chord (to 0.60 m) and half-width (to 0.15 m) bounds. Optionally try a thicker reflexed centre-body section | More pod drag and pitching moment, which the aero model already counts; the CG band may move | **Do it with A.** At 20 % the pod would be ~85 mm deep, so the KV260 and the battery fit one behind the other. Let the optimizer report what the extra volume costs in drag, mass and coverage |
| C. **Swappable payload bay** | One standard bay (e.g. 150 × 100 × 70 mm) through the floor or top hatch, with a fixed interface: 5 V/12 V power, camera trigger and shutter feedback to ArduPilot, Ethernet or USB | Hatch structure, sealing, and skid placement either side of the window | **Study for the composite build.** Strong for users, but it touches the mold, which is a later decision |
| D. Move other items out | GPS to the top skin, receiver and Remote ID into the nacelle. The battery cannot go into the wing roots: the outer panel is ~24 mm deep at the root, about the same as a 21 mm cell before skins and spar | Small gains | Do the easy moves; not a fix on its own |
| E. Belly blister or gondola | Fairing under the pod | Drag; it would be the first thing to hit the ground on a belly landing | **No.** Conflicts with AC-13 durability |

**Decision (Ethan, 2026-12-02): A + B adopted.** The pod is sized for higher-end
electronics, with longer endurance at a 15 % margin, in one outer shape shared by the
printed test build and the glass build. That redesign follows on from PR 29.

**Original recommendation:** A + B now, as a short optimizer study that sizes against three
payload sets: the baseline, a Pi 5, and the AMD kit once it has been measured. The
output is one plot of payload volume against drag, mass and area per flight. That
plot is the answer to "what does a bigger sensor cost us?", and it is a strong
portfolio figure. C goes onto the composite-build list.

## 7. Coverage up to the line-of-sight limit

Line of sight is not a fixed distance. Our plan (REG-3) keeps the block within ~500 m
of the pilot. A square block centred on the pilot with corners at ~700 m is
**~100 ha**. Section 3 shows the same airframe reaches that with the camera in
landscape at ~1 Hz, before the extra margins below. Two conditions:

- the computer has to prove ≥ 1.4 Hz full-resolution stills on the bench (CAM-1/1a).
  That is the Pi 5 or AMD kit test the professor proposed;
- at 100 ha the 1.25 × energy cushion (MIS-4a) is gone. Keeping it means a second
  battery (3S2P) and a re-run of the optimizer. The wing may grow a little with that
  extra weight.

A larger-sensor camera would give more headroom. Its wider swath raises area per
flight at the same GSD.

The payload study ([payload_imaging.md](payload_imaging.md), PR 29) runs the same check
with the Pi 5's extra mass and power and the SiK telemetry radio on board. It gets
**~94 ha** on today's pack. Keeping every energy margin at 100 ha or more takes a 3S2P
pack, and that puts the aircraft at or over this wing's 1.52–1.59 kg hand-launch
ceiling. So a ~100 ha target with full margins comes with a slightly bigger wing at a
~1.7 kg design mass, or with the catapult.

## 8. Proposed decisions for the meeting

1. Primary users: rangeland monitoring (NMSU Extension, Jornada). Secondary: pecan
   orchards and arroyo corridors.
2. Comparison story: open-ground coverage and sensor freedom against quads, entry
   cost and repairability against the eBee X.
3. Novelty: integrated mission-to-manufacture pipeline with flight-validated
   predictions, plus payload-driven sizing.
4. Coverage target: raise the stretch goal from 50 ha to ~100 ha (the VLOS limit),
   provided the camera bench test passes.
5. Pod: adopt payload sets and pod thickness as optimizer inputs (A + B). Study the
   swappable bay (C) for the composite build.
6. Actions: check whether the electronics can be NDAA/FCC-compliant; measure the AMD
   kit's size, mass, power and heat; run a short literature search before the
   novelty claim goes in writing.

## References

1. C. Spackman, *Drone Use for Rangeland Monitoring and Assessment*, NMSU Extension CR-708, Sept. 2024. https://pubs.nmsu.edu/_circulars/CR708/index.html
2. NMSU Newsroom, "Drones evaluate NMSU rangeland research," 13 May 2026. https://newsroom.nmsu.edu/news/drones-evaluate-nmsu-rangeland-research/s/84dac0d3-df49-412e-a300-949e394474eb
3. USDA-ARS, "Unmanned aircraft system used for Jornada range research" (from Las Cruces Sun-News, 27 Mar 2014). https://www.ars.usda.gov/plains-area/las-cruces-nm/range-management-research/docs/unmanned-aircraft-system-used-for-jornada-range-research
4. USDA-ARS News, "UAVs for rangeland monitoring," 27 Sept 2011 (Rango, Herrick, Winters, Laliberte). https://www.ars.usda.gov/is/pr/2011/110927.htm
5. USDA NASS, *New Mexico Pecan Production and County Estimates 2022–2024*, 23 May 2025. https://data.nass.usda.gov/Statistics_by_State/New_Mexico/Publications/News_Releases/2025/NM-Pecan-County-Estimates-05232025.pdf
6. NMSU, "The New Mexico Pecan Industry Today." https://pecans.nmsu.edu/pecans/industry.html
7. City of Las Cruces, *Arroyo Management Plan*, adopted 5 Oct 2015. https://lascruces.gov/wp-content/uploads/2024/05/Arroyo-Management-Plan-PDF.pdf
8. Source NM, "Doña Ana County declares disaster after Vado flooding, seeks state aid," 25 July 2025. https://sourcenm.com/2025/07/25/dona-ana-county-declares-disaster-after-vado-flooding-seeks-state-aid/ (headline only; the page could not be fetched)
9. Holland & Knight, "FCC Adds All Foreign-Made Drones and Critical Components to the Covered List," 23 Dec 2025. https://www.hklaw.com/en/insights/publications/2025/12/fcc-adds-all-foreign-made-drones
10. DroneLife, "FCC adds foreign-made drones and components to Covered List: what it means," 27 Dec 2025. https://dronelife.com/2025/12/27/fcc-adds-foreign-made-drones-and-components-to-covered-list-what-it-means-for-operators-and-manufacturers/
11. UC ANR IGIS, "2026 Update for Drone Rules and Regulations," 4 Feb 2026. https://ucanr.edu/node/165412
12. Slickdeals, DJI Mavic 3 Enterprise $3,799 (list $4,599), 24 Feb 2026. https://slickdeals.net/f/19245934-dji-mavic-3-enterprise-drone-3799-free-shipping
13. DJI, Mavic 3 Enterprise specs. https://enterprise.dji.com/mavic-3-enterprise/specs
14. AgEagle/EagleNXT, eBee X brochure, 2025. https://eaglenxt.com/wp-content/uploads/2025/05/eBee-X-2025-brochure-US-LETTER.pdf
15. senseFly, eBee X datasheet (EN v2). https://content.dicarlotech.com/hubfs/UAV/eBee%20X/eBee-X-EN.pdf
16. DJI Enterprise, "Top 7 features of the Mavic 3 Enterprise series," 27 Sept 2022. https://enterprise-insights.dji.com/blog/mavic-3-enterprise-series-top-features
17. M. A. Boon, A. P. Drijfhout, S. Tesfamichael, "Comparison of a fixed-wing and multi-rotor UAV for environmental mapping applications," ISPRS Archives XLII-2/W6, 47–54, 2017. https://isprs-archives.copernicus.org/articles/XLII-2-W6/47/2017/
18. H. Kauhanen et al., "Designing and building a cost-efficient survey drone," ISPRS Archives XLIII-B1-2020, 165–172. https://doi.org/10.5194/isprs-archives-XLIII-B1-2020-165-2020
19. Xilinx, Kria KV260 Vision AI Starter Kit product brief, 2021. https://www.mouser.com/pdfDocs/xilinx-kv260-product-brief.pdf
20. AMD, Kria KV260 Vision AI Starter Kit. https://www.amd.com/en/products/system-on-modules/kria/k26/kv260-vision-starter-kit.html

Web sources were read on 2 Dec 2026. Prices change; re-check them before quoting.
