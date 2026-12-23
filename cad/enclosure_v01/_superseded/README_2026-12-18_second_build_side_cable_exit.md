# diff-probe enclosure v0.1 (rev 2026-12-18 21:xx, after the user corrections of 21:17)

Low, flat, snap-together enclosure for the active differential probe PCB (`..\..\kicad\diff-probe.kicad_pcb`), white PETG, Bambu Lab H2D, 0.4 mm nozzle. Language: English.
Requirements and the user corrections: [../DIFFPROBE_ENCLOSURE_REQUIREMENTS.md](../DIFFPROBE_ENCLOSURE_REQUIREMENTS.md). Workflow: AutoProbe enclosure v0.5.
Labels: [V] verified by a file or a check run here, [O] observed in a render or slicer result, [?] assumption / not verified. **Nothing is printed yet.** The first build (before the corrections) is archived in `_superseded\`.
Lessons: `D:\Ansys_proj\Mechanical_Hardware_Database\case_studies\DIFFPROBE_ENCLOSURE_V01_LESSONS.md`.

## What changed after the user corrections (21:17)

| # | Correction | Change |
|---|---|---|
| 1 | Stem holder at the REAR, behind the cable strain relief (Keysight DP0013A style) | The stem moved from the middle of the back face to a **rear tail** of the tray (x 177.9..191.0, y +-10, z -11.6..-6.0, 13.1 mm behind the rear wall, below the SMA mating nut): **steel dowel 8 m6 x 30 at x 185.0, y 0**, 7.1 mm behind the rear wall and **30 mm behind the cable bush** (bush axis x 155.0, +y side wall). 24.4 mm stands out of the flat back face; the back face is still flat. Hand calculation of the joint: `out\calcs.txt` section 3; drawing `drawings\DP-M-111-A_stem_joint.pdf`. |
| 2 | Model closely on AutoProbe v0.5 | Plan outline with **R4 corners** (AutoProbe: large corner radii), **sticker recess 12.6 x 32.0 x 0.2, R1.5** (same numbers as AutoProbe), walls 1.6 / 2.0 (AutoProbe bush and shell: 1.6), PCB ledge = card-guide logic, same snap-in bush (reference design, one-cable Params), same assembly-sweep / thin-gate / headless-slice / 2-plate 3MF workflow, plus the **ISO drawing set and print cards** (`drawings\`). The AutoProbe shell is a screwed (heat-set insert) body + shell; the snap-fit tray + cap with skirt tongues is the closest flat snap-fit equivalent I could derive (open question 1). |
| 3 | LED window for an angled beam | Extracted **D3: KiCad (137.414, 98.044), rotation -90 deg, B.Cu** (`out\led_beam.json`); my frame x 137.414, y -0.044, axis z -2.3. Footprint: lens bump on the local +y side = board **-x** (towards J1 and the front wall). The two small windows were replaced by **one wide window below the card-edge port** (y +-8.5, z -8.4..-4.8, skewed 0.58 mm over the wall), covering the beam **plan +-35 deg and 11..26 deg downwards** of an assumed **+-60 deg half-angle (120 deg viewing angle, OptoSupply OSXX4008C1F series as listed by TME)**; no LED datasheet is in the project folder. 405 / 405 rays from the emitting face clear. Webs around the window 1.5 mm (to the port) and 2.6 mm (to the back face). Drawing `drawings\DP-M-110-A_led_beam_window.pdf`. |
| - | Consequences | Cable bush moved from x 153.7 to **155.0**, tongue centres 131 / 143 / 167, skirt ends 4.02 mm in from the housing ends (corner radius), tray 68.3 mm long (tail), tray 9.9 g, cap 5.0 g. |

## Files (full paths)

Folder `C:\Users\RWache\OneDrive - Rockwell Automation, Inc\Simulation tools\kicad_proj\diff-probe\cad\enclosure_v01\`

| What | File |
|---|---|
| Print-orientation STL | `out\print\DP-M-101-A_tray.stl`, `DP-M-102-A_cap.stl`, `DP-M-103-A_cable_bush.stl` (print 2), coupons `DP-M-106-A_bush_fit_coupon.stl`, `DP-M-107-A_snap_coupon_tray.stl`, `DP-M-108-A_snap_coupon_cap.stl`, `DP-M-109-A_dowel_fit_coupon.stl` |
| Bambu project (2 plates) | `bambu\DiffProbe_v01_H2D_PETG.3mf`, report `bambu\slice_report.txt` |
| **ISO drawing set + print cards (PDF, A3)** | `drawings\DP-M-000-A_assembly.pdf` (stem position), `DP-M-101-A_tray.pdf`, `DP-M-102-A_cap.pdf`, `DP-M-103-A_cable_bush.pdf`, `DP-M-110-A_led_beam_window.pdf`, `DP-M-111-A_stem_joint.pdf`, `DP-M-200-A_print_cards.pdf`; PNG checks in `drawings\png\` |
| BOM / purchase | `BOM.csv`, `BOM_PURCHASE.csv` |
| Checks | `out\checks.txt`, `out\checks.json`, `out\calcs.txt`, `out\slice_parts.txt`, `out\led_beam.json`, `out\pcb_extract.json` |
| Renders / sections | `renders\` |
| Scripts (5a headers) | `extract_pcb.py`, `step_to_stl.py`, `diffprobe_enclosure_builder.py`, `diffprobe_checks.py`, `diffprobe_calcs.py`, `make_bambu_project.py`, `make_drawings.py`, `render_views.py` |

Rebuild: `python -B extract_pcb.py`; `python -B step_to_stl.py "C:\Program Files\KiCad\9.0\share\kicad\3dmodels\Connector_Coaxial.3dshapes\SMA_Amphenol_901-10511-3.stp" out\models\sma.stl 0.2`; `python -B diffprobe_enclosure_builder.py` (about 15 min; `--no-thin` 4 min);
`python -B diffprobe_calcs.py`; bambu_slice_stl.py on `out\print\*.stl`; `python -B make_bambu_project.py`; `python -B make_drawings.py`; `python -B render_views.py out renders`. KB copy: `D:\Ansys_proj\KnowledgeBase_sim_tools\scripts\library\geometry\diffprobe_enclosure_v01\`.

## Result in one paragraph

Two printed halves, a snap-in cable bush and a purchased 8 mm dowel. **Tray** (back half: floor, walls, PCB ledges, front port for the card-edge nose, wide LED window, rear U-notch for the SMA neck, bush hole, rear stem tail) and **cap** (label half: 1.6 mm plate with the 12.6 x 32 x 0.2 sticker recess,
4 hold-down pillars, two skirts with 3 snap tongues each) click together with **6 snap hooks, no screws**. Housing 55.2 x 28.7 x **16.6 mm**; with the tail 68.3 mm long. The PCB drops into the tray from above, the cap over it.

## Layout and decisions

Frame: x = KiCad X, y = 98 - KiCad Y, z up from the F.Cu surface; PCB z -1.6..0. Top = F.Cu (label), back = B.Cu. PCB facts [V, `extract_pcb.py`]: outline X 124.68..173.85, Y 87.75..108.25, 1.6 mm, 47 footprints, no mounting holes.

| Topic | Decision | Basis |
|---|---|---|
| Nose J1 | Inside a front port (10 x 5 mm, 45 deg top corners); cannot protrude through a slot: R1/R2 pads start at X 128.51, 1.3 mm behind the J1 pads [V]. | adapter size unknown |
| LED | wide window below the port, see correction 3; the LED sees it from 31 deg (plan) / 11..26 deg (down). | rays [V], half-angle [?] |
| SMA | Flange (x 173.7..175.3) bears on the rear wall inner face (0.1 gap); neck through a top-open U-notch (PCB drops in); thread starts x 178.2, rear face x 177.9: nut face gap 0.3. Notch round bottom z -1.0 covers axis height 0..-0.8 [?]. | STEP + Amphenol drawing [V] |
| Height 16.6 | top cavity 3.4 (SMA flange 3.10), back cavity 8.0: J3 header 6.8 [?] + 1.2 and the 7.5 mm bush tube + 0.5 | models |
| Cable exit | **+y side wall, x 155.0**, bush axis z -5.6. A rear exit is blocked by the plug (12 mm wide, mates towards +x), the SMA mating nut (corner r 4.62) and the 9.2 mm bush tube. 4 loose cores (dia 2.4 bundle [?], jacket stripped about 35 mm) run around the header through the -y corridor. Outside the housing the cable bends freely: the free bend (R >= 20 mm for LiYY 3.9 [?]) turning rearwards stays more than 40 mm from the stem (stem axis y 0, bush side y 14..26). | `renders\sec_Zm5p6.png` |
| Stem | dowel 8 m6 x 30 pressed from the back into the rear tail (solid block, 2.0 mm minimum around the bore, tail top 1.4 mm below the nut corner radius: **a wrench on the nut has little room below**); inner end flush with the tail top | correction 1 |
| Snaps | 6 hooks, class `once` (<= 3 openings): tongue 1.6 x 9 x 12.35, hook 0.4, 45/45 deg; strain 0.63 % vs 0.80 %, 5.7 N per hook. `frequent` not met (ratio 1.57). | `calcs.txt` sec. 1 |
| PCB support | ledges 1.6 mm wide, 4 hold-down pillars dia 2.4 at x 141 / 164, y +-7.5 (0.6 mm from every pad box); the front 16 mm has no free spot | `free_pillar_spots` |
| Label | 12.6 x 32 x 0.2, R1.5, on the cap plate; printed face down = one-layer bridge (slicer: 1 support block) | AutoProbe numbers |

## Assembly order (all steps swept)

A1 bush on the cable and into the +y wall (PASS, barbs flexed) -> A2 mate the J3 plug, drop PCB + plug + cores into the tray, SMA neck into the notch (PASS, 46 positions, max 0.12 mm3; same path reversed removes the PCB) -> A3 cap over the tray, hooks click (PASS) -> A4 press the dowel in from the back (PASS) -> A5 service lift-off (PASS). Cable tie on the jacket against the tube end for pull relief.
Negative control (3.9 mm notch) makes A2 fail [V].

## Verification [V] (`out\checks.txt`, RESULT PASS)

- Single watertight solids; **all seated overlaps < 0.05 mm3** (tray, cap, bush, dowel, tail against PCB, parts, header, plug, LED, SMA, nut keep-out, cables).
- Sweeps A1..A5 and the snap coupon C1 PASS.
- LED rays: 405 / 405 clear (centre ray clear); window covers plan +-35 deg, 11..26 deg down.
- **Thin-feature gate PASS** for tray, cap, bush and all coupons (two 0.6 mm3 clusters, 0.65 mm thick, at the junction of the R4 end-wall corner and the skirt recess, listed only: x 123.8..124.0, y +-12.6..12.9). No wall around the LED window or the bore under 1.2 mm.
- Hand calculations (`out\calcs.txt`): hooks 0.63 % / 0.80 %; bush strain 1.66 %, insertion 13.8 N, pull-out 159 / 122 N; **stem joint: M = 515 N.mm (5 N at 100 mm + weight 0.42 N), dowel 10.2 MPa (steel), bore bearing 9.2 MPa (allowable 25 [?]), tail root 5.3 MPa (allowable 15 [?]); limit 15.3 N at 100 mm lever**.

### Slicer (Bambu Studio headless, user's H2D PETG template; rc 0 everywhere)

| Part | Time (model / total) | PETG | Support blocks |
|---|---|---|---|
| Tray | 30 min / 36 min | 9.9 g | 0 (8 floating-shell and 5 bridge blocks in the 2 mm floor: not investigated [?]) |
| Cap | 28 min / 33 min | 5.0 g | 1 (label recess first layer) |
| Cable bush | 17 min / 23 min | 0.9 g | 0 |
| Bush fit / snap tray / snap cap / dowel coupon | 4 / 14 / 8 / 18 min | 0.8 / 0.9 / 0.5 / 5.5 g | 0 |
| **3MF plate 1** (coupons, 2 bushes) | 47 min / 53 min | 9.4 g | 0 |
| **3MF plate 2** (tray + cap) | 47 min / 52 min | 15.0 g | 1 |

## Not verified [?]

1. Nothing printed: PETG fits (gap 0.2, bush hole 7.6, dowel bore 8.0), snap forces, strain across the layers, allowables, friction.
2. **LED beam direction**: the footprint gives -x with a 120 deg cone; the user's picture shows an angled beam towards J1 that I could not see or measure. No datasheet in the project. If the tilt is different (e.g. upwards through the board side, or sideways) the window must change.
3. Heights: J3 6.8 mm from the 0370 STEP (the 0470 model is not installed), plug 12.0 x 6.6 x 9.65 (RS / Arrow), C_0306 0.6 (no model); SMA axis height; probe mass (42 g assumed).
4. Cores bundle (rigid dia 2.4 in the sweep), CLIK-Mate crimp terminals for 0.14 mm2 wire not identified (HOLD in the BOM).
5. Wrench access to the SMA nut with the tail 1.4 mm below the nut corner; tail and stem not tested with a real stand; stand clamp 24 mm below the back face.
6. Label recess printed face down (bridge); tray floor slicer warnings; the nose region is not clamped from above.
7. Tolerance stack, thermal, ESD / RF effects of the steel dowel; light bleed through white PETG (accepted, not measured).
8. Purchases: dowel DIN6325-8M6-30-ST at TME unverified (403); AutoProbe stock / prices not rechecked.
9. Drawings are generated from the model with model dimensions; they have not been reviewed by the user; toleranced fits are [?] until the coupons are printed.

## Open questions for the user (defaults used)

1. Is the snap-fit tray + cap the layout you want, or should the body be the AutoProbe-like screwed (M3 + insert) shell + body? (default: snap-fit, closest flat equivalent)
2. LED: where exactly does the orange arrow point (plan angle and elevation)? (default: axis -x, window covers +-35 deg plan, 11..26 deg down; half-angle 60 deg)
3. Stem 8 mm round on a rear tail accepted? Is the cable exit at the side (x 155, +y) acceptable, or should the cable also leave at the rear (needs a taller housing / wing)?
4. Stem type of your magnetic stand (dia 8 mm?) and the wrench clearance for the SMA nut.
5. Nose port size (adapter), label 12.6 x 32, height 16.6 mm, class `once` for the snaps.
6. J3/J2 part numbers and the crimp terminals for LiYY 0.14 mm2.

## Deviations from the requirements

Height 16.6 mm instead of about 12; cable through the side wall, not the rear; nose in a port; snap class `once`; no light pipe (open slot window); AutoProbe screwed shell not copied (snap-fit instead).
