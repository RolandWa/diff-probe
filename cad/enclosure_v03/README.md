# diff-probe enclosure v0.3 rev D (2026-12-23 12:40; ACCEPTED by the user 2026-12-23 20:50; clip DP-M-104-C 21:15; raised IN + / IN - marks on the cap 2026-12-24): short rounded housing with a TILTED FLAT UNDERSIDE for placing the probe on the DUT

Low, flat, rounded (oblate) snap-together enclosure for the active differential probe PCB (`..\..\kicad\diff-probe.kicad_pcb`), white PETG, Bambu Lab H2D, 0.4 mm nozzle. Language: English.
Requirements and all user answers (v03 and v03-D sections at the end): [../DIFFPROBE_ENCLOSURE_REQUIREMENTS.md](../DIFFPROBE_ENCLOSURE_REQUIREMENTS.md). Earlier versions (untouched): `..\enclosure_v01\`, `..\enclosure_v02\`; revision C of v03 is archived in `D:\Ansys_proj\_ARCHIVE\2026-12-23_diffprobe_v03C_before_tilted_underside\` (REGISTER.md rows).
**User accepted 2026-12-23 20:50:** rev D as built (wedge 18.45 deg, 190 support blocks, stem dia 8 x 10 parallel to the PCB for his Noga stand with a central positioning screw, J1 pads on the top face: he will use short wires / pins from a male goldpin soldered to the pads to reach the DUT). Open questions 1-3 and 5 are closed as accepted; the tie pull test, the Engineer crimper and the R1 / R2 bodies are checked by the user at the prototype. The same message asked for the cable clip to be redone: **DP-M-104-C** (compact curls, snap class once), see the table below.
Labels: [V] verified by a file or a check run here, [O] observed in a render or slicer result, [?] assumption / not verified. **Nothing is printed yet.**
Lessons: `D:\Ansys_proj\Mechanical_Hardware_Database\case_studies\DIFFPROBE_ENCLOSURE_V01_LESSONS.md` (sections "v03" and "v03 rev D").

## Wedge and final dimensions (model values [V], `out\checks.txt`, `out\wedge_v03d.json`, `out\outline_v03.json`)

| | v0.2 | v0.3-C | **v0.3-D** |
|---|---|---|---|
| Housing length | 103.0 | 49.40 | **49.40** (x 128.35 .. 177.75) |
| Length with the stem | 129.0 | 65.40 | **62.40** (stem tip x 190.75: 3 mm cone + 10 mm dia 8 part behind the rear face) |
| Width | 28.7 | 28.70 | **28.70** |
| Height (housing frame) | 18.1 | 15.55 | **15.55** (z -11.00 .. +4.55); **16.15** at the front with the raised marks (z top 5.15, marks x 131.7 .. 138.8 only) |
| Underside | flat | flat | **inclined flat plane (DUT plane) + flat rear bottom** |

**Wedge (answer to item a):**
- **Angle 18.45 deg** (slope 0.3337), NOT the 11 deg of the sketch. The plane is anchored at the nose-tip bottom edge (x 124.68, z -1.60: the tip edge lies IN the DUT plane, nose standoff 0 and nothing of the PCB below it) and must stay 1.6 mm (perpendicular; 1.69 vertical) + 0.2 clearance below every B-side part. The parts that bind are **C5 (x 132.13, bottom z -2.20: slope 0.334), C21 (x 132.08, z -2.10: 0.322) and the LED D3 lens (x 135.9, z -3.00: 0.293)**: they sit only 7 .. 11 mm behind the nose tip. The J3 header (0.245) / plug (0.205) / LiYY do not bind. The C_0306 height 0.6 mm is an assumption [?] (no 3D model).
- Options NOT built (angle if one rule is relaxed): floor 1.2 under those parts -> 15.3 deg; nose tip 0.5 above the DUT -> 14.7 deg; both -> 12.3 deg; floor open under C5 / C21 -> 16.3 deg. 11 deg would need the LED / caps relocated or openings in the underside.
- **Two-segment underside** (the user's second blue line): the plane from the housing front (x 128.35, z -2.82) down to x 152.85 where it reaches the flat rear bottom z -11.00; behind that the bottom is flat (floor 2.0) ABOVE the plane. A single plane to the rear would need the rear bottom at z -19.3 (housing height 23.9).
- **Thickness:** at the wing front (x 128.35) the body is 7.37 high on the plane; at R1 / R2 (x 129.29) the plane is at z -3.14; PCB ledges start at x 129.73 where they are 1.6 thick; floor 1.6 perpendicular (vertical 1.69, minimum measured by ray casting **1.60 mm**) parallel to the plane from the cavity front x 131.70; at the rear 15.55 high with a 2.0 floor.
- **Flat underside for taping (item b):** the tray's inclined face is a real plane: **623 mm2**, x 128.35 .. 152.85 (25.8 mm along the incline), full width 28.7 at the front narrowing to about 20.6 where the section corner radius R4 starts; the cap skirt edges add strips beside it. No screw heads, ribs or pockets in it (the tie pocket and the slot are in the flat rear bottom area). First-layer friendly: it is the face that lies on the bed.
- **Front (item c):** the front block under the board between the wings and the cavity (x 129.75 .. 131.70) is removed (the floor there would be thinner than 1.6): the front is open under the board, nothing in front of or under the exposed J1 area; wings (-x stop, 0.10 gap to the shoulder), +x stop blocks, pillars and ledges are unchanged and compatible with the sloped floor (gravity component along the incline 0.09 N [?], the PCB is stopped by the wings).
- **LED (item d):** no window. Ray test (INFO, not gated): 398 of 675 rays reach the front plane under the nose, the centre ray is blocked by the rising floor: the light goes toward the DUT surface and is not visible from the top (accepted by the user).

**Heights above the DUT plane when the probe lies on it** (rotation about y by the wedge angle, drawing `DP-M-115-D`; h = perpendicular distance, s = along the plane from the nose tip) [V model]:

| Point | s | h |
|---|---|---|
| nose tip bottom edge | 0.00 | 0.00 |
| J1 pad face (top of the pads, x 126.7) | 1.38 | **2.25** |
| housing front bottom (wing, x 128.35) | 3.87 | 0.00 |
| housing top, front / rear | 1.53 / 48.39 | 7.00 / **22.63 (highest point)** |
| housing rear bottom (flat) | 53.32 | 7.88 |
| **SMA axis** at the rear face | 49.83 | **18.32** |
| **LiYY axis** at the rear face | 52.02 | **11.77** |
| stem axis, root / tip (x 190.75) | 52.42 / 64.75 | 10.57 / 14.68 |

Length along the plane 64.1 mm (s 1.5 .. 65.6). Lowest points above the plane: B-side parts 1.79, LED 2.45, J3 header 4.79, J3 plug 6.99, **LiYY jacket 8.36, tie 7.82, lead SMA plug + sleeve 14.08**; the cables and the plug direction rise at 18.45 deg away from the DUT, so the nut / wrench / cables clear the DUT plane by 8 .. 14 mm.
**Assumption on the PCB side (item a):** J1 is on **F.Cu = the TOP face** (pads at KiCad Y 96.73 / 99.27, layers F.Cu F.Mask F.Paste only, no B.Cu pads [V, PCB file]). The probe therefore lies B.Cu side down: the nose-tip bottom edge touches the DUT and the **pad face is 2.25 mm above the DUT plane**, not at it. If the pads must face the DUT the probe has to be flipped (label side down): this housing does not support that. Tell the user.

**Rear face x = 177.75** (unchanged from rev C): wall 2.0 between the SMA flange front face (x 175.50 [mesh]) + 0.25 gap and the plug nut front face (x 178.20): clearance rear face to the nut 0.45 mm.

## What changed against rev C (user answers and change request of 2026-12-23 12:40)

| # | Request | Change |
|---|---|---|
| 1 | Stand: ONE 8 mm hole, depth 10 mm; stem dia 8 h6, free length 10 mm, only this variant | Stem **dia 8 x 10 mm** behind a conical root / stop shoulder (r 4.8 -> 4.0, 5 mm, 3 mm of it behind the rear face), tip x 190.75; coupon pegs 10 long; stem load case unchanged (root 7.4 MPa, margin 2.7; wall margin 2.57). |
| 3 | Height 15.55 mm acceptable (but see the new bottom) | Still **15.55 mm** in the housing frame (the flat rear bottom z -11.0 is unchanged); in the DUT frame the highest point is 22.63 mm above the DUT. |
| 5, 6 | Tie pull test, Engineer crimper, R1 / R2 bodies as they are | Noted; R1 / R2 stay exposed; BOM unchanged except the tape line. |
| main | **Tilted flat underside** (blue line) | Section above: inclined plane 18.45 deg + flat rear bottom, sloped floor, front block removed, PCB ledges start at x 129.73, nothing below the plane (checked), rear / front unchanged otherwise. New drawings `DP-M-113-D_outline_section` (wedge, DUT plane, red outline) and `DP-M-115-D_probe_on_DUT` (probe on the DUT with the cable directions and heights). |
| clip B (2026-12-23 20:00; superseded by C) | User mark-up of the cable clip (picture `..\Probe_clip_update.png`) | **Part DP-M-104-B**, a SHARED standard part (master `...\Autoprobe\autoprobe\cad\cable_clip\`, reference page `Mechanical_Hardware_Database\reference_designs\CABLE_CLIP_TWO_CABLE_AUTOPROBE.md`): per ring ONE long arm + ONE short stub with a diagonal end face, **14.8 x 11.8 x 8 mm** (A: 22.7 x 11.8), long arm a = 6.0 mm, strain 0.68 % (frequent limit 1.0 %), insertion about 11 N, release about 28 N, interference 0.10 (A: 0.30). 12 mm / 10 mm versions (tip 6.0 / 5.0) FAIL the `frequent` strain (1.15 % / 1.9 %). DP-M-104-A is archived in `D:\Ansys_proj\_ARCHIVE\2026-12-23_diffprobe_clip_104A_superseded\`. **BOM: 20 pieces to PRINT** (3MF plate 3: 20 clips, 36 min 46 s, 9.9 g, 0 support, ONE plate); the assembly sweeps C2 / C3 now use the shared geometry. |
| **clip C (2026-12-23 20:50)** | User proposal in red on a screenshot of the B STL (`..\Cable_clip-conception.png`): remove the tall flat plates / long straight arms, make each ring a compact rounded hook-like curl (left ring lip at the lower left, right ring lip at the upper right), rings joined side by side; and: the clip is put on at most TWICE -> snap class `once` (max 3 assemblies, strain limit 2 %) | **New part DP-M-104-C** (shared master `...\Autoprobe\autoprobe\cad\cable_clip\`, B archived in `D:\Ansys_proj\_ARCHIVE\2026-12-23_diffprobe_clip_104B_superseded\`): two rounded curls (S pair), wrap 260 / 251 deg, entry slit 2.57 / 3.70 at the bore (interference 0.13 / 0.20), wall 1.6, lip radius R0.6, **11.47 x 7.10 x 8 mm** (B 14.8 x 11.8, A 22.7 x 11.8), 248 mm3. Strain 1.88 % x 1.5 factor (limit 2.0 % once), peak insertion 9.5 N (RF) / 8.5 N (LiYY), release = retention the same (axial friction [?]). Sweeps of both cables through the flexed curls 0.00 mm3 (tolerance 0.05) with negative controls (relaxed curl blocks), thin-feature gate PASS, 0 supports; **BOM: 20 pieces to print** (3MF plate 3: 24 min 30 s, 5.79 g, ONE plate). Interpretation of the red swooshes (lip = continuation of the ring wall) is written on the drawing [?]. |
| **marks (2026-12-24 00:15)** | Raised (embossed) markings of the two J1 inputs on the cap top: "IN +" and "IN -", letters 0.4 .. 0.6 mm high, stroke >= 0.8, text height about 3 mm, each over its own pad side, clear of the snap tongues, pillars, sticker recess and front edge; modify rev D in place (archive: `D:\Ansys_proj\_ARCHIVE\2026-12-24_diffprobe_v03D_before_marking\`) | **Cap DP-M-102-D gets two raised marks** (part number and revision unchanged; no new geometry file): J1 pad P$1 = net `/Pad_P` at KiCad Y 96.73 = **y +1.27 (IN +)**, pad P$2 = net `/Pad_N` at Y 99.27 = **y -1.27 (IN -)** [V, PCB file]; "IN +" at y +1.00 .. +4.00 (centre +2.50), "IN -" at y -4.00 .. -1.00 (centre -2.50), both x 131.70 .. 138.80, letter height 3.0, stroke 0.8, **height 0.6 mm** above the label face (z 4.55 -> 5.15, outward only: the plate is not cut), gap between the marks 2.0, 1.33 behind the cap front face (x 130.37), 1.20 in front of the sticker recess (x 140), 7.7 from the snap slits, 3.7 from the pillars. No arrow (the 1.3 mm margin to the front edge has no room for a 0.8 mm stroke arrow). The IN + mark is on the R1 side, IN - on the R2 side. Gates: new `marks_audit` (own side, stroke >= 0.8, height by ray casting on the cap mesh, clearances: all PASS), overlaps / sweeps / thin gate (cap PASS) re-run, checks.txt RESULT PASS. **Print: cap stays label face down** (as before) but the marks now touch the bed and the label face floats 0.6 mm above it: thin supports under the label face (8 blocks, +1.3 g, +5 min); top-up would need 267 blocks / 8 g (tested, not chosen). Drawings: DP-M-102-D (new DETAIL M 5:1 + marks in the plan), DP-M-000-D (plan), DP-M-200-D card; 3MF plate 2; renders `cap_top_marks*.png`. |
| side effect | Cap skirt edge now ends on the plane at the front | **Snap tongues moved to x >= 144** (3 per side, **width 7** instead of 9; skirt edge z -7.0 is below the plane only from x 143.6): force about 16 N for six hooks (was 21), root strain unchanged 0.31 % (worst 0.61 %). |
| print | Tray printed with the inclined face down | Tilted print orientation by the wedge angle: the tape face is on the bed (smooth); the flat rear bottom and the stem rise up to 12 mm: **190 support blocks** (tree), tray 38 min 53 s model / 44 min total, 9.49 g (rev C: 0 support blocks, 28 min 50 s, 8.34 g). |
| stem direction | Check clearance, DUT direction, recommendation | Stem is parallel to the PCB (rises 18.45 deg above the DUT plane); recommendation and reasoning on `DP-M-114-D_stem_acceptance.pdf` (keep parallel to the PCB: more clearance for the clamp block to the DUT parts, no upright print, no collision with the cable path). The stand's reach at the tilted pose is [?]. |

## Files (full paths)

Folder `C:\Users\RWache\OneDrive - Rockwell Automation, Inc\Simulation tools\kicad_proj\diff-probe\cad\enclosure_v03\`

| What | File |
|---|---|
| Print-orientation STL | `out\print\DP-M-101-D_tray.stl` (already TILTED: inclined face on the bed), `DP-M-102-D_cap.stl`, `DP-M-104-C_cable_clip.stl` (shared clip, 20 pieces on plate 3), coupons `DP-M-106-D_rear_slot_coupon.stl`, `DP-M-107-D_snap_coupon_tray.stl` (also tilted), `DP-M-108-D_snap_coupon_cap.stl`, `DP-M-109-D_stem_fit_coupon.stl` |
| Bambu project (3 plates) | `bambu\DiffProbe_v03D_H2D_PETG.3mf` (plate 1: 4 fit coupons; plate 2: tray + cap; **plate 3: 20 cable clips DP-M-104-C**), `bambu\slice_report.txt` |
| **ISO drawing set + print cards (PDF, A3)** | `drawings\DP-M-000-D_assembly.pdf`, `DP-M-101-D_tray.pdf`, `DP-M-102-D_cap.pdf`, `DP-M-110-D_front_end.pdf`, `DP-M-112-D_rear_cable_path.pdf`, **`DP-M-113-D_outline_section.pdf`** (outline, wedge, DUT plane, options), **`DP-M-115-D_probe_on_DUT.pdf`** (new), `DP-M-111-D_stem_joint.pdf`, `DP-M-114-D_stem_acceptance.pdf`, `DP-M-104-C_cable_clip.pdf` + `DP-M-104-C_print_card.pdf` (copied from the shared master: before A / B and after C, interpretation of the red proposal, forces), `DP-M-200-D_print_cards.pdf` (+ PNG in `drawings\png\`) |
| BOM / purchase | `BOM.csv`, `BOM_PURCHASE.csv` |
| Checks | `out\checks.txt`, `out\checks.json`, `out\calcs.txt`, `out\slice_parts.txt`, `out\wedge_v03d.json`, `out\front_geometry.json`, `out\led_beam.json`, `out\led_rays.json`, `out\outline_v03.json`, `out\pcb_extract.json` (copy of v01) |
| Reference data (mount) | `reference\DIAL_INDICATOR_MOUNT_STANDARDS.md`, `reference\STAND_REFERENCE.md`, manufacturer PDFs |
| Renders / sections | `renders\` (**`cap_top_marks.png`** (oblique) and **`cap_top_marks_plan.png`** (plan) = cap top with the raised IN + / IN - marks, orange), `sec_Y0`, `sec_Y0_front`, `sec_Y6_front`, `sec_Zm0p8_front`, `sec_Zm5p6`, `sec_Z0_rear`, `sec_X150`, `sec_X176`, `sec_X181`, `sec_X186`, `iso_*`) |
| Scripts (5a headers) | `extract_pcb.py` (v01 copy), `step_to_stl.py`, `diffprobe_enclosure_builder.py` (`wedge_slope()`, `plane_z()`, `dut_frame()`), `diffprobe_checks.py` (`wedge_audit()`), `diffprobe_calcs.py`, `make_bambu_project.py`, `make_drawings.py`, `render_views.py`; `_start_copy_v02\` = v02 scripts |

Rebuild: `python -B diffprobe_enclosure_builder.py` (about 14 min with the thin-feature gate; `--no-thin` 10 s); `python -B diffprobe_calcs.py`; `bambu_slice_stl.py --out bambu_check out\print\*.stl > out\slice_parts.txt`; `python -B make_bambu_project.py`; `python -B make_drawings.py`; `python -B render_views.py out renders`.
KB copy: `D:\Ansys_proj\KnowledgeBase_sim_tools\scripts\library\geometry\diffprobe_enclosure_v03\`.

## Result in one paragraph

Two printed halves and an optional shared clip DP-M-104-C (20 printed on a batch plate); one cable tie; no screws, no inserts, no bush, no metal stem. **Tray** (inclined flat underside, rounded lower body, inset side walls with 6 hook grooves, front wing blocks + PCB slit, open front under the board, sloped floor, +x stop blocks that merge with the 2.0 mm rear wall, ONE top-open rear slot, pads + tie pocket, printed stem dia 8 x 10) and **cap** (rounded shell with the sticker recess and the raised IN + / IN - marks in front of it, 6 curved snap tongues, front wall behind the resistors, rear tab over the neck slot, 4 pillars). The J1 nose and the R1 / R2 pads stick out of the front; the probe lies on the DUT on its inclined underside (taped), nose down at 18.45 deg, the SMA jack with the lead's plug and the LiYY point up at that angle.

## Rear slot, strain relief, assembly order (unchanged from rev C; swept again)

- One top-open slot (wide 5.85 for the SMA neck, narrow 4.40 with a saddle for the LiYY axis z -6.90) in the 2.0 mm rear wall; cap tab closes it. The PCB assembly with the J3 plug mated, the cores and the LiYY drops into the open tray (A1, 61 positions, 0.00 mm3); A1b with the lead's SMA plug already on also passes; A2 cap on (hooks flexed), A3 SMA plug onto the thread outside, A4 8 mm wrench from above with the cap closed, A5 service lift-off: all PASS, 0.00 mm3. Negative controls fail as they must (relaxed hooks; jack x 1.25).
- Strain relief = mini cable tie anchor (ring OD about 4.9 > narrow slot 4.4, head on the pads, floor pocket): 50 N -> head bearing 14.7 MPa (margin 2.0), pads 8.5 MPa (margin 1.76); **tie slip on the jacket not calculable [?]: pull-test with a spring scale**. Window 5.85 x 2.27 mm between neck and cable.
- INFO (board level, not gated) [?]: J3 plug vs J4 flange collision up to 10.3 mm3 during the last 6 mm of mating.

## Verification [V] (`out\checks.txt`, RESULT PASS; thin-feature gate and all sweeps run on the final geometry)

- Single watertight solids; seated overlaps all < 0.05 mm3 (49 pairs, including the tie and the B-side parts against the sloped floor); snap slab pair 0.00 mm3.
- **Wedge audit (new, gated):** tray and cap have nothing below the DUT plane (lowest vertex -0.000 mm); PCB lowest point -0.000 mm (the nose tip edge touches the plane, nothing protrudes); B-side parts 1.79 mm and more above the plane; floor thickness minimum 1.60 mm perpendicular (ray casting at 3 widths, x 132.2 .. 171); flat underside 623 mm2 ([V] area of the coplanar faces).
- Sweeps A1, A1b, A2 .. A5, C1 .. C3 PASS; negative controls (a), (b) fail as they must.
- **Thin-feature gate PASS** for tray, cap, clip, slot coupon, snap slabs, stem coupon; remaining clusters are acute edges < 3 mm3 (tray: 2 x 0.8 mm3 at x 137.9 .. 139.6 where the plane cuts the R4 section corner, 0.5 mm3 at the rear corner; slab 0.5 mm3). The first run failed on the snap-cap slab (a cut 0.9 mm from a slit left a thin sliver): slab now x 141.5 .. 153.2.
- Hand calculations `out\calcs.txt` RESULT PASS: tongues (root strain 0.31 %, worst 0.61 % vs 0.80 %), tie anchor, stem dia 8 x 10 (root 7.4 MPa, wall 5.8 MPa), wings 2.4 MPa, stop blocks 6.9 MPa, wedge section 5b (ledges 1.60 thick, floor 1.6); clip C (shared master calc, class once): strain 1.88 % x 1.5 <= 2.0 %, insertion 9.5 / 8.5 N.

### Slicer (Bambu Studio headless, user's H2D PETG template; rc 0 everywhere)

| Part | Time (model / total) | PETG | Support blocks |
|---|---|---|---|
| Tray DP-M-101-D (TILTED, inclined face on the bed) | 38 min 53 s / 44 min 14 s | 9.49 g | **190** (under the flat rear bottom and the stem; 59 overhang-wall, 17 floating-shell notes [?]) |
| Cap DP-M-102-D (with the raised marks, printed label face down) | 28 min 31 s / 33 min 52 s | 5.16 g | 8 (thin supports under the label face, see the marking section); before the marks 23 min 8 s / 3.83 g / 1 |
| Cable clip DP-M-104-C (shared, curls) | 5 min 50 s / 11 min 11 s | 0.32 g | 0 |
| Rear slot coupon / snap tray slab (tilted) / snap cap slab / stem coupon | 3 min 51 s / 9 min 4 s / 6 min 15 s / 12 min 29 s | 0.74 / 0.55 / 0.32 / 3.28 g | 0 each |
| **3MF plate 1** (4 fit coupons) | 19 min 6 s / 24 min 27 s | 4.80 g | 0 |
| **3MF plate 2** (tray + cap, one row) | 1 h 0 min 59 s / 1 h 6 min 20 s | 14.62 g | 206 (before the marks: 55 min 43 s / 13.28 g / 199) |
| **3MF plate 3** (**20 cable clips DP-M-104-C**, all 20 on one plate; also fits 256 x 256 mm) | 24 min 30 s / 29 min 51 s | 5.79 g | 0 |

(rev C: plate 1 25 min / 7.55 g, plate 2 45 min / 12.21 g with 1 support block; v02 plate 2 1 h 21 min / 27.7 g.)

## Purchase list

Unchanged except the clip (20 clips are PRINTED, not bought): Molex CLIK-Mate housing **502439-0400** and terminals **502438-0100** (MPNs verified in v02), user-owned Engineer crimper (Molex tool not bought), one mini cable tie (band <= 1.8 x 0.5 [?], no SKU invented), stem hardware none. New own line: double-sided tape / UHU Patafix-style mass / paper tape to fix the probe on the DUT (user supplies). See `BOM.csv`, `BOM_PURCHASE.csv`.

## Not verified [?]

1. Nothing printed: PETG fits (slot 5.85 / 4.40, stem 8.0, hooks), snap forces (now 16 N), allowables, adapter forces 10 / 20 N, the first-layer quality of the tilted print and the 190 support blocks (surface under the rear bottom).
2. **C_0306 height 0.6 mm (C5)** binds the wedge angle; the real height decides 18.45 vs less; the LED lens x 135.9.
3. **Which DUT features are near the nose**: the DUT may have parts that hit the 2.25 mm pad height or the 1.79 mm B-side parts; the DUT is not modelled. Pad face 2.25 mm above the DUT (pads on the top face).
4. Tie slip on the jacket; tie band size; the cable from the J3 plug rear (z -5.1) to the jacket start (z -6.9).
5. SMA plug dimensions (hex 12, nut front face x 178.2), wrench 8 mm (head r 7.3); the nut / wrench access with the tilted probe: the clearances (14 mm above the DUT) are model values.
6. Stem: stand reach at the tilted pose, clamp bore tolerance (fit coupon); probe weight 30 g / centre of mass x 150 assumed.
7. **Cable clip DP-M-104-C**: PETG fit of the bores 2.9 / 4.1 and slits 2.57 / 3.70, snap forces and retention on the real cables (about 9 N, limited by the 2 % strain), E 1400 / mu 0.35 / 2 % once allowables, the flexed-lip sweep model (more open than the real flex), axial friction, the user's acceptance of 11.5 x 7.1 mm and of my reading of the red swooshes (lip = continuation of the ring).
8. **Marks:** legibility and stroke fidelity of the 0.6 mm raised letters in PETG, and the roughness of the label face from the thin supports (the sticker needs a flat face: sand it) [?]; J3 plug vs J4 flange collision (board level); LED half-angle 60 deg; slicer notes (floating shell, overhang wall) not examined; drawings generated, not reviewed by the user.

## Open questions for the user

Closed by the user on 2026-12-23 20:50 (accepted as built): 1 wedge 18.45 deg, 2 pads on the top face (short wires / male goldpin), 3 190 support blocks, 4 stem parallel to the PCB (Noga stand), 5 window in the rear slot (tie pull test and Engineer crimper at the prototype).
Open: (a) clip DP-M-104-C: is 11.5 x 7.1 mm with a retention of about 9 N acceptable, and are the lips (continuation of the ring wall, entry to the lower left / upper right) what the red swooshes meant? (b) The first prototype tests: stem fit coupon in the Noga bore, slot coupon with the real LiYY + tie, clip on the real cables, R1 / R2 bodies.

## Deviations from the requirements

Wedge angle 18.45 deg instead of about 11 deg (bound by C5 / C21 / the LED); pad face 2.25 mm above the DUT (pads on the top face); the front block under the board between the wings and the cavity removed (open front); snap tongues width 7 and moved to x >= 144; 190 support blocks in the tilted tray print; the earlier deviations (49.4 mm length, 15.55 mm height, tie anchor instead of the bush, window in the rear slot, dovetail not built) stand.
