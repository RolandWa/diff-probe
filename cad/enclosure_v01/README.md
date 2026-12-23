# diff-probe enclosure v0.1 (rev 2026-12-18 ~23:00, rear-exit layout after the user answers of ~22:00)

Low, flat, snap-together enclosure for the active differential probe PCB (`..\..\kicad\diff-probe.kicad_pcb`), white PETG, Bambu Lab H2D, 0.4 mm nozzle. Language: English.
Requirements and all user corrections / answers: [../DIFFPROBE_ENCLOSURE_REQUIREMENTS.md](../DIFFPROBE_ENCLOSURE_REQUIREMENTS.md). Workflow: AutoProbe enclosure v0.5.
Labels: [V] verified by a file or a check run here, [O] observed in a render or slicer result, [?] assumption / not verified. **Nothing is printed yet.**
Archived earlier states (not deleted): `_superseded\README_2026-12-18_first_build_before_user_corrections.md`, `_superseded\README_2026-12-18_second_build_side_cable_exit.md`, `_superseded\BOM*_with_dowel.csv`, `_superseded\renders_2026-12-18_side_bush_dowel\`.
Lessons: `D:\Ansys_proj\Mechanical_Hardware_Database\case_studies\DIFFPROBE_ENCLOSURE_V01_LESSONS.md`.

## What changed after the user answers (~22:00)

| # | Answer | Change |
|---|---|---|
| 1 | LED beam goes to -x | Confirmed, window kept (y +-8.5, z -8.4..-4.8 below the port). Re-check: the **roof is now horizontal** (a 1.6 mm bridge) and only the window floor follows the sight line: the 0.58 mm skewed roof was a 71 deg overhang and made the slicer add 36 support blocks in front of the wall (found by slicing); now **0 support**, and the ray test improved to **345 / 405 rays clear (85 %)**, centre ray clear. |
| 2 | No side exit; both cables at the REAR; cable clip | **4-wire cable through the printed snap-in bush in the REAR wall** (reference design `cable_bush.py`, Params only: bore 4.3, hole 7.6, wall 1.6), axis y +11.0, z -5.6, x along the cable. To make room next to the J3 plug the housing got a **+y rear bay** (cap and tray outline widened by 4.45 mm for x >= 160.5). **RF cable = external SMA cable on J4** (SMA axis y 0, z 0). **Cable clip DP-M-104-A**: two C-rings side by side (RF cable ring OD **2.7 mm assumed** [?]; 4-wire LiYY ring OD **3.9 mm** [BOM]); bore = cable + 0.2, slot = cable - 0.3; 4 pieces on plate 1. Housing size: **55.2 x 33.15 x 16.6 mm** (was 55.2 x 28.7 x 16.6); height unchanged, the extra width is the +y bay beside the plug (reason: the plug 12 x 6.6 mm and the SMA mating nut block a rear exit on the SMA axis). |
| 3 | Snap-fits only | Unchanged: snap-fits only, 8 snap tongues (4 per side; was 6, two more for the wider cap), no screws, no inserts. |
| 4 | Assembly order: SMA nut, then J3 plug, then cap | Sweeps replaced (below). The wrench zone r 8 about the SMA axis is **kept free of every printed tray part** (old tail 1.4 mm: removed). The nut is tightened with the PCB assembly outside or in the open tray; the wrench is swept from above with the **bush installed and the cap closed** (A2 PASS). **Deviation:** the J3 plug cannot be mated **in place** with the PCB already in the tray (the plug needs 1.40 mm more room than the 2.5 mm rear wall leaves, see sweep 3b), so the plug is mated first (cores stripped about 50 mm, cable already through the bush) and the PCB assembly with plug and cable is lowered into the open tray, then the cap is snapped on. |
| 5 | Stem printed, at the rear, behind the strain relief | **Printed stem dia 8.0 (tunable `STEM_D`) as part of the tray**, lying along +x behind the rear wall, free length 26 mm, root cone r 4.8 -> 4.0 over 7 mm, lower arc cut flat at the back face (z -11.6): **printed lying on the bed = loads act ALONG the layer lines, no support**. Position: y -10.0, z -8.77 (on the -y side at the level of the back face), **9.30 mm outside the wrench zone**, 21 mm from the bush axis, cable bend free. Metal dowel removed from the BOM. Stem fit coupon `DP-M-109-A` (pegs 7.8 / 7.9 / 8.0 / 8.1, lying). Drawing `drawings\DP-M-111-A_stem_joint.pdf` (rear view, joint, hand calculation). |

Rear layout chosen (and why): SMA axis in the centre (fixed by the PCB), 4-wire bush in the +y bay (the plug and the nut leave only that side free), stem on the -y side low (a stem below the nut would need z < -8.3 = a housing about 7 mm taller; a stem in the middle of the back face is not behind the strain relief; a vertical printed stem would load the layers across).

## Files (full paths)

Folder `C:\Users\RWache\OneDrive - Rockwell Automation, Inc\Simulation tools\kicad_proj\diff-probe\cad\enclosure_v01\`

| What | File |
|---|---|
| Print-orientation STL | `out\print\DP-M-101-A_tray.stl`, `DP-M-102-A_cap.stl`, `DP-M-103-A_cable_bush.stl` (print 2), `DP-M-104-A_cable_clip.stl` (print 4), coupons `DP-M-106-A_bush_fit_coupon.stl`, `DP-M-107-A_snap_coupon_tray.stl`, `DP-M-108-A_snap_coupon_cap.stl`, `DP-M-109-A_stem_fit_coupon.stl` |
| Bambu project (2 plates) | `bambu\DiffProbe_v01_H2D_PETG.3mf`, report `bambu\slice_report.txt` |
| **ISO drawing set + print cards (PDF, A3)** | `drawings\DP-M-000-A_assembly.pdf`, `DP-M-101-A_tray.pdf`, `DP-M-102-A_cap.pdf`, `DP-M-103-A_cable_bush.pdf`, `DP-M-104-A_cable_clip.pdf`, `DP-M-110-A_led_beam_window.pdf`, `DP-M-111-A_stem_joint.pdf`, `DP-M-200-A_print_cards.pdf`; PNG checks in `drawings\png\` |
| BOM / purchase | `BOM.csv`, `BOM_PURCHASE.csv` |
| Checks | `out\checks.txt`, `out\checks.json`, `out\calcs.txt`, `out\slice_parts.txt`, `out\led_beam.json`, `out\pcb_extract.json` |
| Renders / sections | `renders\` (`sec_X182`, `sec_X176`, `sec_stem`, `sec_Zm8p8`, `sec_led`, `iso_rear`, `iso_exploded`, `iso_clip`, ...) |
| Scripts (5a headers) | `extract_pcb.py`, `step_to_stl.py`, `diffprobe_enclosure_builder.py`, `diffprobe_checks.py`, `diffprobe_calcs.py`, `make_bambu_project.py`, `make_drawings.py`, `render_views.py` |

Rebuild: `python -B extract_pcb.py`; `python -B step_to_stl.py "C:\Program Files\KiCad\9.0\share\kicad\3dmodels\Connector_Coaxial.3dshapes\SMA_Amphenol_901-10511-3.stp" out\models\sma.stl 0.2`; `python -B diffprobe_enclosure_builder.py` (about 20 min; `--no-thin` 4 min);
`python -B diffprobe_calcs.py`; `bambu_slice_stl.py --out bambu_check out\print\*.stl > out\slice_parts.txt`; `python -B make_bambu_project.py`; `python -B make_drawings.py`; `python -B render_views.py out renders`. KB copy: `D:\Ansys_proj\KnowledgeBase_sim_tools\scripts\library\geometry\diffprobe_enclosure_v01\`.

## Result in one paragraph

Two printed halves, a snap-in cable bush, four cable clips and **no purchased mechanical hardware**. **Tray** (floor, walls, PCB ledges, front port for the card-edge nose, wide LED window, rear U-notch for the SMA neck, +y rear bay with the bush hole, printed stem) and **cap** (1.6 mm plate with the 12.6 x 32 x 0.2 sticker recess, 4 hold-down pillars, skirts with 8 snap tongues) click together, no screws.
Housing **55.2 x 33.15 x 16.6 mm** (length x width x height); **81.2 mm long with the stem** (stem free length 26 mm). Both cables leave at the rear: SMA cable on J4 (axis), 4-wire cable through the bush in the +y bay; the clip bundles them.

## Layout and decisions

Frame: x = KiCad X, y = 98 - KiCad Y, z up from the F.Cu surface; PCB z -1.6..0. Top = F.Cu (label), back = B.Cu, front = -x (J1 nose, LED), rear = +x (SMA). PCB facts [V, `extract_pcb.py`]: outline X 124.68..173.85, Y 87.75..108.25, 1.6 mm, 47 footprints, no mounting holes.
**LED D3 [V, `out\led_beam.json`]: KiCad (137.414, 98.044), rotation -90 deg, B.Cu; my frame x 137.414, y -0.044, axis z -2.3; beam axis -x (confirmed by the user), assumed half-angle 60 deg [?] (120 deg viewing angle from the vendor listing, no datasheet in the project).**

| Topic | Decision | Basis |
|---|---|---|
| Nose J1 | Inside a front port (10 x 5 mm, 45 deg top corners); R1/R2 pads start 1.3 mm behind the J1 pads, so no slot through the wall. | PCB [V] |
| LED window | one wide window y +-8.5, z -8.4..-4.8 below the port; floor skewed to the sight line, roof horizontal, top corners chamfered 3 x 3; webs 1.5 mm (to the port) and 2.6 mm (to the back face), all >= 1.2 mm. Covers plan +-35 deg, 11..26 deg downwards. Open slot, no diffuser; light bleed through the white PETG walls accepted [?, not measured]. | rays [V] |
| SMA | Flange (x 173.7..175.3) bears on the rear wall inner face (0.1 gap); neck through a top-open U-notch (5.8 mm wide); thread starts x 178.2, rear face x 177.9: nut face gap 0.3. Wrench zone r 8 x 178.2..190 kept free. | STEP + Amphenol drawing [V], nut AF 8 [?] |
| Height 16.6 | top cavity 3.4 (SMA flange 3.10), back cavity 8.0: J3 header 6.8 [?] + 1.2, plug 12 x 6.6 x 9.65 | models |
| Cable exits | SMA cable on J4 (axis); **4-wire cable through the bush in the rear wall, y +11.0, z -5.6**; the 4 cores (bundle dia 2.2 [?], jacket stripped about 50 mm) run around the front of the header and the -y corridor to the plug. Pull relief: cable tie on the jacket against the inner end of the bush tube (the bush is a bending relief). | `renders\sec_Zm5p6.png`, `sec_X176.png` |
| Stem | see change 5; joint load path through the 2.5 mm rear wall is the weakest link (margin 1.13). | `out\calcs.txt` sec. 3 |
| Cable clip | two C-rings, arms 8 mm, wall 1.6, width 8, 45 deg lead-in; printed standing on its plan profile (arms bend in the layer plane). | `calcs.txt` sec. 3b |
| Snaps | 8 hooks, class `once` (<= 3 openings): tongue 1.6 x 9 x 12.35, hook 0.4, 45/45 deg; strain 0.63 % vs 0.80 %, 5.7 N per hook, assembly 46 N total. `frequent` not met (ratio 1.57). | `calcs.txt` sec. 1 |
| PCB support | ledges 1.6 mm wide, 4 hold-down pillars dia 2.4 at (141, +-7.5), (162.25, 7.5), (164, -7.5). | `free_pillar_spots` |
| Label | 12.6 x 32 x 0.2, R1.5, on the cap plate; printed face down = one-layer bridge (slicer: 1 support block). | AutoProbe numbers |

## Assembly order (every step swept with `assembly_sweep.py`, `out\checks.txt`)

1. **SMA cable plug + nut tightened on J4** (8 mm open-end wrench; sweep **A2 PASS**: wrench lowered from above onto the nut with the bush installed and the cap closed, 61 positions, 0.00 mm3; the wrench zone is free of printed parts).
2. **Bush on the 4-wire cable, J3 plug crimped and mated** (outside the tray: in-place mating is impossible by 1.40 mm, line 3b), bush pressed into the rear wall from outside (**A0 PASS**, barbs flexed, 17 positions).
3. **PCB assembly (with SMA cable, plug, cores) lowered into the open tray**, SMA neck into the notch (**A1 PASS**, 61 positions, 0.00 mm3; PCB removal = same path reversed).
4. **Cap lowered over the tray: snaps click** (**A3 PASS**, 31 positions, the cap closes over the connected parts without collision); A4 service lift-off PASS. Cable tie on the jacket; cable clip around both cables (**C2 / C3 PASS**: cable dia 2.7 and 3.9 pushed through the slot, 40 / 41 positions).
Negative control (3.9 mm notch instead of 5.8 mm) makes A1 fail as it must [V]. Snap coupon C1 PASS.

## Verification [V] (`out\checks.txt`, RESULT PASS; thin-feature gate was run on the final geometry)

- Single watertight solids; **all seated overlaps < 0.1 mm3** (largest: wires x J3 header 0.09 mm3).
- Dimensional audit: cavity vs PCB (nose gap 0.40, flange gap 0.10, side gap 0.30), stem 9.30 mm outside the wrench zone.
- LED rays 345 / 405 clear (85 %), centre ray clear.
- **Thin-feature gate PASS** for tray, cap, bush, clip and all four coupons (both thin-feature rules: geometry gate + load-path hand calculation in `out\calcs.txt` section 4). Tray: two 0.6 mm3 clusters 0.65 mm thick at the junction of the R4 end-wall corner and the skirt recess (x 123.8..124.0, y +-12.6..12.9), listed only (acute tip, same as AutoProbe corner). No wall around the LED window, bush hole, notch or stem root is under 1.2 mm.
- Hand calculations (`out\calcs.txt`): hooks 0.63 % vs 0.80 %; bush strain 1.66 %, insertion 13.8 N, pull-out 159 / 122 N; **printed stem**: M = 514 N.mm (5 N pull at 100 mm lever + weight 0.33 N), root stress **7.5 MPa along the layers (allowable 20 MPa assumed, margin 2.7)**, interlayer shear 0.11 MPa (allowable 8), **load into the 2.5 mm rear wall 13.3 MPa across the layers (allowable 15 [?]: margin 1.13, weakest link)**, limit 13.7 N at 100 mm lever; **clip** strain 0.56 % vs 1.0 % (frequent), insertion 7.0 N, release 17.8 N per arm.
- Overhang screening (print orientation): tray 11 patches > 45 deg (the largest: the 59 deg bush countersink roof, 14.5 mm2; the others are groove roofs and bridges <= 1.6 mm), cap 1 (label recess bridge 12.6 mm); the slicer decides: see the table.

### Slicer (Bambu Studio headless, user's H2D PETG template; rc 0 everywhere)

| Part | Time (model / total) | PETG | Support blocks |
|---|---|---|---|
| Tray (with stem) | 29 min / 35 min | 10.4 g | **0** (14 overhang-wall, 27 floating-shell and 1 bridge features: slicer notes in the 2 mm floor and groove roofs, not investigated [?]) |
| Cap | 28 min / 34 min | 5.2 g | 1 (label recess first layer) |
| Cable bush | 17 min / 23 min | 0.9 g | 0 |
| Cable clip | 9 min / 14 min | 0.9 g | 0 |
| Bush fit / snap tray / snap cap / stem fit coupon | 4 / 14 / 8 / 14 min | 0.8 / 0.9 / 0.5 / 4.8 g | 0 |
| **3MF plate 1** (coupons, 2 bushes, 4 clips) | 52 min / 57 min | 12.1 g | 0 |
| **3MF plate 2** (tray + cap) | 47 min / 52 min | 15.5 g | 1 |

## Not verified [?]

1. Nothing printed: PETG fits (gap 0.2, bush hole 7.6, stem dia 8.0, clip slot), snap forces, strain across layers, the allowables (20 / 15 / 8 MPa are assumptions), friction.
2. **RF cable OD 2.7 mm** (RG-174 class) is an assumption; the user's real SMA cable OD and the clip fit are unknown (set `RF_D`).
3. **J3 plug in-place mating is impossible (1.40 mm short)**: the plug is mated before the PCB assembly goes into the tray; the stripped cores (about 50 mm) are routed by hand (not swept, flexible).
4. Stand clamp and stem dia 8 mm of the user's magnetic stand not checked; the wrench dimensions (head r 7.3, arms 2.9, 3.5 thick) and nut AF 8 / 8 mm long are assumptions; a different wrench could touch the bush edge (y 7.25) or the stem.
5. Heights: J3 6.8 mm from the 0370 STEP (the 0470 model is not installed), plug 12.0 x 6.6 x 9.65 (RS / Arrow), C_0306 0.6 (no model); SMA axis height; probe mass 34 g assumed.
6. LED half-angle 60 deg assumed (no datasheet in the project); light bleed through the white PETG not measured.
7. Wall bending under the stem root (margin 1.13) is thin; a gusset is limited by the wrench zone. The stem is stronger along the layers than the rear wall behind it: a drop of the stand with the full probe weight is not covered.
8. Slicer notes (floating-shell, overhang-wall) not examined; cap label recess bridge; no real print.
9. Crimp terminals for the CLIK-Mate plug and 0.14 mm2 wire not identified (HOLD in the BOM); purchases not rechecked (AutoProbe stocks of 2026-12-18).
10. Drawings are generated from the model with model dimensions, not reviewed by the user; toleranced fits are [?] until the coupons are printed.

## Open questions for the user (defaults used)

1. RF cable: the real SMA cable OD (default 2.7 mm) and the 4-wire cable OD (3.9 mm from the BOM)? Do you accept mating the J3 plug before the PCB goes into the tray (default: yes; in-place mating needs a 12 mm slot through the rear wall)?
2. Stem dia 8 mm of the stand and the wrench (open-end 8 mm); is a 26 mm free stem length right (default 26)? Should the rear wall be thicker or the stem root gusseted (margin 1.13 now)?
3. Housing grew to 33.15 mm wide and 16.6 mm high (81.2 mm long with the stem): acceptable, or should the bush move to the underside (taller, narrower)?
4. LED half-angle (default 60 deg) and whether an opaque light pipe is wanted.
5. Crimp terminals for the Molex CLIK-Mate plug (part number) and J3 / J2 part numbers.

## Deviations from the requirements

Housing 33.15 mm wide and 16.6 mm high (instead of about 12); J3 plug mated before the PCB is lowered (not in place); nose in a port; snap class `once` (not `frequent`); no light pipe (open slot window); stem 26 mm free length but the load path into the rear wall has a low margin; AutoProbe screwed shell not copied (snap-fit instead, as the user decided: snap-fits only).
