# diff-probe enclosure v0.1 (2026-12-18)

Low, flat, snap-together enclosure for the active differential probe PCB (`..\..\kicad\diff-probe.kicad_pcb`), white PETG, Bambu Lab H2D, 0.4 mm nozzle. Language of this project: English.
Requirements: [../DIFFPROBE_ENCLOSURE_REQUIREMENTS.md](../DIFFPROBE_ENCLOSURE_REQUIREMENTS.md). Workflow: AutoProbe enclosure v0.5 (parametric Python builder, sweeps, thin-feature gate, headless slice).
Labels: [V] verified by a file or a check run in this folder, [O] observed in a render or slicer result, [?] assumption / not verified. **Nothing is printed yet: every fit, force and strength statement is a calculation or a slicer result.**
Lessons: `D:\Ansys_proj\Mechanical_Hardware_Database\case_studies\DIFFPROBE_ENCLOSURE_V01_LESSONS.md`.

## Result in one paragraph

Two printed halves plus a snap-in cable bush and a purchased 8 mm dowel stem. **Tray** (back half: floor, walls, PCB ledges, front port for the card-edge nose, two LED windows, rear U-notch for the SMA neck, bush hole, stem boss)
and **cap** (label half: 1.6 mm plate with the 12.6 x 40 x 0.2 mm sticker recess, 4 hold-down pillars, two skirts with 3 snap tongues each) click together with **6 snap hooks, no screws**. Size 55.2 x 28.7 x **16.6 mm** (X x Y x Z).
The PCB drops into the tray from above (SMA neck into the notch), the cap drops over it.

## Files (full paths)

Folder `C:\Users\RWache\OneDrive - Rockwell Automation, Inc\Simulation tools\kicad_proj\diff-probe\cad\enclosure_v01\`

| What | File |
|---|---|
| **Print-orientation STL** (one part per file) | `out\print\DP-M-101-A_tray.stl`, `DP-M-102-A_cap.stl`, `DP-M-103-A_cable_bush.stl` (print 2), coupons `DP-M-106-A_bush_fit_coupon.stl`, `DP-M-107-A_snap_coupon_tray.stl`, `DP-M-108-A_snap_coupon_cap.stl`, `DP-M-109-A_dowel_fit_coupon.stl` |
| **Ready-to-print Bambu project (2 plates)** | `bambu\DiffProbe_v01_H2D_PETG.3mf` (plate 1 = fit coupons, plate 2 = tray + cap); slice report `bambu\slice_report.txt` |
| BOM / purchase list | `BOM.csv`, `BOM_PURCHASE.csv` |
| Checks | `out\checks.txt` (overlaps, sweeps, LED rays, overhang screening, thin gate), `out\checks.json`, `out\calcs.txt` (hand calculations), `out\slice_parts.txt` (single-part slices) |
| Renders and sections | `renders\` (`sec_*.png` sections, `iso_*.png` views; hook and bush zooms) |
| Scripts (5a headers) | `extract_pcb.py`, `step_to_stl.py`, `diffprobe_enclosure_builder.py`, `diffprobe_checks.py`, `diffprobe_calcs.py`, `make_bambu_project.py`, `render_views.py` |
| Assembly-pose meshes and check models | `out\tray.stl`, `cap.stl`, `bush.stl`, `dowel.stl`, `ref_*.stl` (PCB, parts keep-outs, J3 header, plug, LED, SMA, nut), `jacket.stl`, `wires.stl` |

Rebuild: `python -B extract_pcb.py` then `python -B step_to_stl.py "C:\Program Files\KiCad\9.0\share\kicad\3dmodels\Connector_Coaxial.3dshapes\SMA_Amphenol_901-10511-3.stp" out\models\sma.stl 0.2`,
`python -B diffprobe_enclosure_builder.py` (about 15 min with the thin gate; `--no-thin` 4 min), `python -B diffprobe_calcs.py`, `python -B make_bambu_project.py`, `python -B render_views.py out renders`. KB copy: `D:\Ansys_proj\KnowledgeBase_sim_tools\scripts\library\geometry\diffprobe_enclosure_v01\`.

## Layout and decisions (what was decided, why)

Frame: x = KiCad X, y = 98 - KiCad Y, z up from the F.Cu surface; PCB z -1.6 .. 0. Top (label side) = F.Cu, back = B.Cu. Facts re-extracted from the PCB with `extract_pcb.py` [V]:
outline X 124.68..173.85, Y 87.75..108.25 (49.17 x 20.50), 1.6 mm, 47 footprints, no mounting holes (the 159 vias are signal/ground vias).

| Topic | Decision | Basis |
|---|---|---|
| "Front" / "back" | **Front = -x (nose end, LED direction), rear = +x (SMA). Label on the top (F.Cu) face, stem on the back (B.Cu) face.** | The D3 footprint has its lens bump on the local +y side, which maps to -x [V, `pcb_extract.json`]; user: "LED shines forward". |
| Nose J1 | Sits **inside a front port** (10 x 5 mm opening with 45 degree top corners, front wall 0.4 mm ahead of the nose tip). It cannot protrude through a slot: R1/R2 pads start at X 128.51, only 1.3 mm behind the J1 pads (X 126.2..127.2) [V]. | The tip adapter enters through the port. Adapter size unknown (open question). |
| LED | **Two skewed windows** (3.0 x 1.2 mm) in the front wall at y = +-7.5, aimed at the LED emitting face, 31 degrees off the LED axis (LED viewing angle 120 degrees [DS]). They stay visible when an adapter fills the port. LED height 1.4 mm [DS], axis z -2.3. | Rays from the emitting face: centre ray clear, 82 / 77 % of 225 rays clear per window [V, `checks.txt`]. |
| SMA J4 | Flange (x 173.7..175.3) bears against the rear wall inner face (0.1 gap); neck dia 5.3 passes a **U-notch open to the top** (so the PCB can be dropped in); wall face at x 177.9, thread starts at 178.2: **0.3 mm free for the mating nut**. Notch round bottom at z -1.0 covers an axis height of 0 .. -0.8 (the KiCad model puts the axis at the F.Cu surface, the datasheet slot suggests mid-board [?]). | SMA STEP model (gmsh), Amphenol drawing 901-10511-3 [V]. |
| Height 16.6 mm (target was "about 12 [?]") | Top cavity 3.4 (SMA flange top 3.10 + 0.3; tallest component 2.15), back cavity **8.0**: J3 header 6.8 + 1.2 and the 7.5 mm bush tube + 0.5. | J3 height 6.8 from the CLIK-Mate STEP (0370 file with the footprint's offset/rotation) [?]. |
| Cable exit | **Power cable leaves through the +y side wall at x 153.7, not at the rear.** The plug mates towards +x; behind it the cable would run under the SMA mating nut (nut corners r 4.62), and a bush tube (9.2 mm) does not fit between the plug end (x 170.8) and the rear wall (x 175.4). The four loose cores run around the header through the -y corridor (cores dia 2.4 [?], jacket stripped about 35 mm). | See `renders\sec_Zm5p6.png`. A Y-offset exit in the rear wall would need a 31 mm wide housing. |
| Snap classes | **6 hooks, class `once`** (opened at most 3 times for PCB service). Tongue 1.6 x 9 x 12.35 mm, hook 0.4 mm, 45 degree flanks, bending across the layers (printed standing up). `frequent` (200+) is **not** met (ratio 1.57). | `diffprobe_calcs.py`, snapfit_sim.py. |
| PCB support | Ledges 1.6 mm wide on both side walls (top at z -1.6), open around the bush tube; 4 hold-down pillars dia 2.4 on free spots of the F side (x 141 and 164, y +-7.5), 0.6 mm clear of every pad box. The front 16 mm of the board (nose, R1/R2, U1/U2) has no free spot for a pillar: it is held by the ledges, the front wall and the ceiling (3.4 mm gap). | `extract_pcb.py`, builder `free_pillar_spots`. |
| Stem | **Steel dowel 8 m6 x 30** pressed into a boss (OD 11.4, wall 1.7) on the floor at x 143.5, y 0; 22.6 mm stands out of the flat back face; the back face has only a bore, so the probe lies flat without the stem and the stem pulls out. | Requirement default (8 mm); 5 N at 100 mm lever. |
| Label | 12.6 x 40 mm recess, 0.2 deep, on the cap plate (Brother DK-22214, cut to 40 mm). Printing the cap label face down makes the recess a one-layer bridge: the slicer adds 1 support block there. | AutoProbe approach. |

## Assembly order (every step swept in `diffprobe_checks.py`)

| Step | Action | Sweep |
|---|---|---|
| A1 | Slide the bush on the cable jacket (free end first), press it into the +y side wall from outside (-y): barbs flex, collar seats in the 60 degree countersink | PASS (barbs flexed) |
| A2 | Mate the J3 plug (crimped cores, cable tie on the jacket against the tube end), then lower the PCB + plug + cores vertically into the tray; the SMA neck slides into the rear notch, the board rests on the ledges. The same path reversed removes the PCB for service | PASS, 46 positions, max 0.12 mm3 |
| A3 | Lower the cap over the tray side walls; the hooks flex and click into the grooves; the skirt edge seats on the floor rim; the 4 pillars touch the PCB | PASS, hooks swept flexed |
| A4 | Press the dowel into the boss from the back | PASS |
| A5 | Service: lift the cap off (6 hooks, about 34 N together [?]) | PASS |

Negative control: a 3.9 mm SMA notch makes A2 fail [V] (the sweep is sensitive).

## Verification results [V] (`out\checks.txt`, exit 0, RESULT PASS)

- Single watertight solid: tray, cap, bush, dowel, coupons, both snap-coupon slabs.
- **All seated overlaps 0.00 mm3** (44 pairs: tray and cap against PCB, parts, header, plug, LED, SMA, nut keep-out, dowel, bush, jacket, cores; bush against the PCB side parts and the cables; the J3 plug does not touch the SMA model).
- Sweeps A1..A5 and the snap coupon C1: PASS; the cap hooks, snaps and bush barbs relaxed are tested as seated overlaps (0).
- Clearances: PCB side gap 0.30 per side, nose 0.40, SMA flange 0.10, ceiling over the tallest part 1.25, J3 header to the floor 1.2, bush tube to PCB / floor 0.25.
- **Thin-feature gate PASS** for tray, cap, bush and all four coupons (no cluster >= 3 mm3 below 1.2 mm). The first bush layout failed it (posts 20 degrees = 1.0 mm wide) and was widened to 33 degrees.
- Overhang screening: bush, coupons no support; tray one 60 degree patch (top of the bush hole) and cap one 12.6 mm bridge (label recess first layer); the slicer confirms (below).
- **Hand calculations** (`out\calcs.txt`): hook strain 0.63 % vs 0.80 % allowed (once, across the layers), flex force 2.7 N, insertion / release 5.7 N per hook; bush tongue strain 1.66 %, insertion 13.8 N, pull-out 159 N (tongues) / 122 N (posts), sideways pull 20 N 3.9 MPa;
  stem: dowel 9.9 MPa (steel), bore bearing 5.1 MPa, boss root 5.2 MPa across the layers at 5 N x 100 mm; limit about 14.6 N at 100 mm lever.

### Slicer (Bambu Studio headless, user's H2D / PETG template, `bambu_slice_stl.py`; rc 0 for everything)

| Part | Time (model / total) | PETG | Support blocks |
|---|---|---|---|
| Tray (floor down) | 28 min / 34 min | 9.4 g | **0** (8 "floating vertical shell" and 3 internal bridge warnings in the 2 mm floor: not investigated [?]) |
| Cap (label face down) | 28 min / 33 min | 5.2 g | 1 (label recess first layer) |
| Cable bush | 17 min / 23 min | 0.9 g | 0 |
| Bush fit coupon / snap tray slab / snap cap slab / dowel coupon | 4 / 14 / 8 / 18 min | 0.8 / 0.9 / 0.5 / 5.5 g | 0 / 0 / 0 / 0 |
| **3MF plate 1** (fit coupons: coupon, 2 bushes, 2 snap slabs, dowel coupon) | 47 min / 53 min | 9.4 g | 0 |
| **3MF plate 2** (tray + cap) | 45 min / 50 min | 14.6 g | 1 |

Print plate 1 first (bush hole, hook fit, dowel bore), then plate 2. Assign **white PETG** in Studio (the template's PETG filament is slot 2 of the Parkside project; the process settings are the template's) [?].

## Requirements trace

| Requirement | Where / status |
|---|---|
| Low, flat, snap-together, white PETG | 55.2 x 28.7 x 16.6 mm; 6 snap hooks; no screws. Height above the "about 12 mm [?]" target: J3 (6.8) and the 7.5 mm bush tube set the 8 mm back cavity |
| 1. Sticker recess 12 mm tape | 12.6 x 40 x 0.2 on the cap plate [V geometry]; depth 0.2 [?]; first-layer bridge risk |
| 2. LED window / light pipe | two front windows, rays checked [V]; no light pipe needed (open slots) |
| 3. Snap assembly, class + hand calculation | `once`, `diffprobe_calcs.py` section 1 [V calculation, [?] material] |
| 4. Back mount for a dial-indicator stand | dowel 8 m6 x 30, boss, load check section 3; stand's stem type not confirmed [?] |
| 5. Connector openings, strain relief, PCB seat without screws | port, U-notch, side-wall bush (reference design, one-cable Params) + cable-tie pull relief, ledges + pillars + end gaps |
| 6. Sweeps, thin gate, slicer, STL + 3MF + BOM + README | done (above); ISO drawings (AGENTS.md 8a) **not done**, the design is not frozen |
| Fit coupon first | plate 1 of the 3MF |
| Final overlap check 0.00 mm3 | [V] |
| Stem load check, overhang screening, LED line of sight, PCB removal path | [V] (calcs, screening, rays, A2/A5) |
| Keep-outs for mating SMA and Molex plug | nut cylinder r 4.62 from x 178.2 (0 overlap with all parts); plug 12.0 x 6.6, 3.65 mm protruding [?] |

## Not verified [?] (read before printing)

1. **Nothing printed.** PETG fits (GAP 0.2, bush hole 7.6, dowel bore 8.0), snap forces, tongue strain across the layers (limit 0.8 %), allowable 15 MPa across the layers, friction 0.35 are assumptions; the coupons exist to measure them.
2. Component heights: J3 header 6.8 mm from the 0370 STEP (the 0470 model is not in the KiCad install), plug 12.0 x 6.6 x 9.65 mm (RS / Arrow listing), plug protrusion 3.65, C_0306 height 0.6 (no model), LED 1.4 mm [DS]; D1/D2/U/L/C heights come from the KiCad models [V].
3. SMA axis height relative to the board (model: F.Cu surface; datasheet slot: mid-board); SMA legs vs J3 plug (no overlap in the model; margin 0.6 mm in x to the lower-leg pad is only a model result).
4. The loose cores (dia 2.4 bundle) and the jacket strip length (about 35 mm) are modelled as rigid cylinders; real threading is by hand. The CLIK-Mate crimp terminals for 0.14 mm2 (AWG 26) wire are not identified (AutoProbe BOM line H2): **HOLD**.
5. The bush is a bending relief only; pull relief is a cable tie against the tube end (50 N: 1.7 MPa on the ring) - not modelled as a part.
6. The nose region (front 16 mm of the board) is not clamped from above. Adapter size for J1 unknown: the port is 10 x 5 mm.
7. Label recess printed face down (bridge at the first layer); tray "floating vertical shell" warnings; screening flags a 60 degree patch at the bush hole top (slicer: no support) - first print decides.
8. Tolerance stack, vibration, thermal, ESD and RF effects of a steel dowel 2.5 mm below the board were not analysed. No shield: nothing of the shell touches the input pads or the amplifier area except the PCB edge ledges (B side, 1.6 mm wide at the long edges) and 4 pillars on free spots.
9. Purchases: dowel 8M6-30 at TME is not verified (403 from plain HTTP); stock and prices of the AutoProbe lines were not rechecked.

## Open questions for the user (defaults used)

1. Is "front" the nose / LED end and "back" the B.Cu face? (default yes)
2. Is the nose in a front port acceptable, and how large is the tip adapter body? (default port 10 x 5 mm)
3. Cable exit at the side (+y, x 153.7) instead of the rear: acceptable? (rear is blocked by the SMA nut and the plug; alternative = 31 mm wide housing with a wing)
4. Stem of the user's magnetic stand: dia 8 mm round? (default 8 m6 dowel; 4 mm / 3/8 in dovetail would need another boss)
5. Total height 16.6 mm accepted? (J3 6.8 mm dictates the back cavity)
6. Label size (default 12.6 x 40) and recess depth 0.2.
7. J3 / J2 part number: the PCB footprint is the header 502494-0470 and the mating plug is 502439-0400 (as in the schematic note); wire range of the terminals for LiYY 0.14 mm2.
8. Class `once` (3 openings) acceptable for the snaps, or do you need frequent opening (then a longer tongue / taller housing)?

## Deviations from the requirements

Height 16.6 mm instead of about 12; power cable through the side wall instead of the rear; no ISO drawings yet; snap class `once`, not `frequent`; nose in a port, not protruding; no light pipe (open windows).
