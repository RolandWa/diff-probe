# diff-probe enclosure v0.2 (2026-12-18 ~23:50): front ends at R1 / R2, AutoProbe strain relief, SMA plug inside

Low, flat, snap-together enclosure for the active differential probe PCB (`..\..\kicad\diff-probe.kicad_pcb`), white PETG, Bambu Lab H2D, 0.4 mm nozzle. Language: English.
Requirements and all user corrections / answers (v02 section at the end): [../DIFFPROBE_ENCLOSURE_REQUIREMENTS.md](../DIFFPROBE_ENCLOSURE_REQUIREMENTS.md). Reference version v01 (untouched): `..\enclosure_v01\`. Workflow: AutoProbe enclosure v0.5.
Labels: [V] verified by a file or a check run here, [O] observed in a render or slicer result, [?] assumption / not verified. **Nothing is printed yet.**
Lessons: `D:\Ansys_proj\Mechanical_Hardware_Database\case_studies\DIFFPROBE_ENCLOSURE_V01_LESSONS.md` (section "v02").

## What changed against v01 (user answers + new requirements of 2026-12-18 22:57)

| # | Requirement | Change |
|---|---|---|
| 5 | **FRONT ends at R1 / R2, J1 nose completely exposed** (most important) | Derived from the PCB file [V] (`out\front_geometry.json`): R1 / R2 pads x **128.506 .. 130.066**, KiCad Y 96.380..97.020 / 98.994..99.634; J1 pads x 126.200..127.200, KiCad Y 95.230..100.770; nose tip x 124.68, nose width 5.0, **board shoulder x 129.85** (|y| 3.8..8.55), second step x 130.35, full width from x 133.4. **Centre front face x 130.37 = R pad rear edge 130.066 + 0.30 clearance** (resistors uncovered and untouched, notch |y - (-0.03)| < 4.1). **Wing blocks** (|y - (-0.03)| > 4.1) stand at x **128.35 .. 129.75**: front face 0.16 in front of the R pad front edge (128.506; the wings are far from R1 / R2 which sit at |y| < 1.7), rear face 0.10 in front of the board shoulder. J1 pads are 1.15 mm in front of the wings; the exposed nose is 3.67 mm (wings) / 5.69 mm (centre) long, exposed PCB area **30.8 mm2**, no plastic above, below or around the pads. The PCB passes through a slit z -1.75 .. +0.15 (0.15 above and below the board); below the board the front is OPEN (floor starts at x 130.37). Cavity front face x 131.70 (U1 / U2 pads from x 131.80: 0.10 clearance); centre wall 1.33 thick (tray below the slit, cap above). Drawing `drawings\DP-M-110-B_front_end.pdf` (plan with red hatch = exposed region, sections, front view, position tables). |
| 1 | One strain relief identical to the AutoProbe one | **AP-M-107-B, preset `autoprobe_v05` of `cable_bush.py`, unchanged** (`cb.build_bush(PRESETS["autoprobe_v05"])`): hole 11.5, 60 degree countersink, wall **2.4**, groove 2.5, bore 8.2, tube 9.2, 3 tongues + 3 posts, slit 2.9; printed twice (once here, once for the AutoProbe). Seat in the **full-height rear wall** (z -11.6 .. 6.5) with the same hole / countersink as the AutoProbe shell. Both cables pass through it: **RF lead on the SMA axis (z 0, local x +2.45, slit side) and LiYY below it (z -4.35, local x -1.9)**. The v01 one-cable bush, its bay (+4.45 mm width) and the second bore are gone; the clip DP-M-104-A stays only as an optional 2-piece accessory (bundling the two cables outside; the strain relief itself is the bush). |
| 1 | Cables as documented in the AutoProbe project | RF lead = Amphenol RF **095-850-249-018** (BNC plug - SMA plug, RG-174 **dia 2.7**, SMA hex 8 mm = 9.24 across corners, hex part 12 long [?], heat-shrink sleeve dia 5.6 x 25.4 REF); LiYY = HELU 4x0.14 **dia 3.9** (AutoProbe `ENCLOSURE_REQUIREMENTS.md`, `enclosure_v05\README.md`, `BOM*.csv`). The lead's SMA plug is screwed on J4 **inside** the housing, the lead passes straight through the bush. Final path: `drawings\DP-M-112-B_cable_path.pdf`. |
| 2 | Assembly: J3 plug before closing, no 12 mm slot | Done, but the order that the sweeps prove is slightly different from the one you gave (see "Assembly order"): the SMA plug is passed through the hole and parked first, because it cannot pass the 11.5 mm hole together with the LiYY and cannot be placed under the J3 plug path. |
| 3 | Width 33.15 acceptable, stem 26 mm enough, wall margin >= 1.1 | The rear bay is gone: housing back to **28.7 mm wide**. Printed stem unchanged (dia 8, lying, 26 mm). The 2.4 mm rear wall alone gives a stem-load margin of only **1.00**: an **inner wall pad** (x 227.7..228.9, y -10.55..-6.5, wall 3.6 there, cost: 1 small block) raises it to **2.26**. |
| 4 | CLIK-Mate terminals in the purchase list | Housing 502439-0400 and terminals **502438-0100** verified against the Molex pages; see "Purchase list". The family is **2.00 mm pitch** (not 1.50 mm). |

**Consequences of putting the SMA plug inside (user requirement 1) - please check, these are the big ones:**
- **Housing length 103.0 mm** (x 128.35 .. 231.30; v01 55.2 mm; 129.0 mm with the stem). The length is set by the lead's plug: hex 12 + sleeve 25.4 (AutoProbe drawing REF) = sleeve end x 215.6, + 4.0 to the bush tube mouth, + 11.7 tube behind the wall. **Trimming the sleeve shortens the housing 1:1** (`SLEEVE_KEEP` in the builder; e.g. 6 mm sleeve: about 84 mm).
- **Height 18.1 mm** (v01 16.6): the nut corners (r 4.62, nut can be turned any way) need ceiling z 4.90 inside the housing.
- Width 28.7 mm.

## Files (full paths)

Folder `C:\Users\RWache\OneDrive - Rockwell Automation, Inc\Simulation tools\kicad_proj\diff-probe\cad\enclosure_v02\`

| What | File |
|---|---|
| Print-orientation STL | `out\print\DP-M-101-B_tray.stl`, `DP-M-102-B_cap.stl`, `AP-M-107-B_cable_bush.stl` (print 2), `DP-M-104-A_cable_clip.stl` (optional, 2), coupons `DP-M-106-B_bush_seat_coupon.stl`, `DP-M-107-B_snap_coupon_tray.stl`, `DP-M-108-B_snap_coupon_cap.stl`, `DP-M-109-A_stem_fit_coupon.stl` |
| Bambu project (2 plates) | `bambu\DiffProbe_v02_H2D_PETG.3mf`, report `bambu\slice_report.txt` |
| **ISO drawing set + print cards (PDF, A3)** | `drawings\DP-M-000-B_assembly.pdf`, `DP-M-101-B_tray.pdf`, `DP-M-102-B_cap.pdf`, `DP-M-110-B_front_end.pdf` (exposed region, R1/R2/J1 tables), `DP-M-112-B_cable_path.pdf`, `DP-M-111-B_stem_joint.pdf`, `DP-M-104-A_cable_clip.pdf`, `DP-M-200-B_print_cards.pdf`; PNG checks in `drawings\png\` |
| BOM / purchase | `BOM.csv`, `BOM_PURCHASE.csv` |
| Checks | `out\checks.txt`, `out\checks.json`, `out\calcs.txt`, `out\slice_parts.txt`, `out\front_geometry.json`, `out\led_beam.json`, `out\pcb_extract.json` |
| Renders / sections | `renders\` (`sec_Zm0p8_front`, `sec_Y0_front`, `sec_Y6_front`, `sec_Zm5p6`, `sec_Z0_rear`, `sec_X181`, `sec_X225`, `sec_X233`, `iso_front`, `iso_open`, `iso_rear`, ...) |
| Scripts (5a headers) | `extract_pcb.py` (v01 copy), `step_to_stl.py`, `diffprobe_enclosure_builder.py`, `diffprobe_checks.py`, `diffprobe_calcs.py`, `make_bambu_project.py`, `make_drawings.py`, `render_views.py` |

Rebuild: `python -B diffprobe_enclosure_builder.py` (about 25 min with the thin-feature gate; `--no-thin` 1 min); `python -B diffprobe_calcs.py`; `bambu_slice_stl.py --out bambu_check out\print\*.stl > out\slice_parts.txt`; `python -B make_bambu_project.py`; `python -B make_drawings.py`; `python -B render_views.py out renders`.
KB copy: `D:\Ansys_proj\KnowledgeBase_sim_tools\scripts\library\geometry\diffprobe_enclosure_v02\`. (`out\pcb_extract.json` and `out\models\sma.stl` were copied from v01; `_start_copy_v01\` holds the v01 scripts used as the starting point and two stale logs.)

## Result in one paragraph

Two printed halves, the AutoProbe bush AP-M-107-B and an optional clip; no screws, no purchased mechanical hardware. **Tray** (floor, side walls with PCB ledges, front wing blocks + slit, open front below the board, +x PCB stop blocks, full-height rear wall with the bush seat, printed stem) and **cap** (1.6 mm plate with the 12.6 x 32 x 0.2 sticker recess, front wall behind the resistors above the slit, 4 hold-down pillars, skirts with 10 snap tongues) click together.
Housing **103.0 x 28.7 x 18.1 mm** (129.0 long with the 26 mm stem). The housing starts at the R1 / R2 line; the J1 nose and the resistor pads stick out. The lead's SMA plug sits on J4 inside, both cables leave through the one AutoProbe bush at the rear.

## Front end: retention, adapter space, LED (items a-d of the requirement)

| Topic | Result |
|---|---|
| (a) Retention with the open front | **-x** (pulling out of the adapter): the wing blocks stand 0.10 in front of the board shoulders (x 129.85) = positive stop, web 1.4 thick, 5 N per side -> 2.4 MPa across the layers, limit 63 N total [calc, allowable 15 MPa ?]. **+x** (insertion): two stop blocks x 174.0..178.0 (4.0 thick, |y| 5.6..10.55) behind the PCB rear edge (173.85) -> 6.5 MPa at 20 N (a 1.6 mm block would see 41 MPa: thickened). **z**: slit 0.15 above / below the board, two ledges 1.6 wide, 4 cap pillars dia 2.4. **y**: side gaps 0.30. Forces 10 / 20 N are assumptions [?]. |
| (b) Insertion path / tip adapter | Nothing in front of x 128.35 over the whole height; the adapter may be as wide as the notch (8.2 mm) at the resistors and use the 3.67 mm of exposed nose in front of the wings (5.69 mm in the centre); the 5.0 mm nose and the pads (0.3 wider than the nose) are free on all sides. Adapter size itself unknown [?]. |
| (c) LED D3 | D3 [V]: KiCad (137.414, 98.044), rotation -90, B.Cu, axis z -2.3, beam -x (confirmed). The v01 window is gone: the beam leaves through the open front under the board. Ray test [V]: **673 / 675 rays clear (100 %), centre ray clear**; plan +-26 deg, downwards up to 42 deg, upwards 5 deg (the PCB covers the rest of the +-60 deg cone [?]). Light bleed through the white PETG walls not measured. |
| (d) Stem / bush / SMA layout | Stem unchanged (y -10, z -8.77, lying, 26 mm). Bush now on the SMA axis column (y 0), stem root to bush collar gap 0.73 mm. |

## Cable path and assembly order (every step swept, `out\checks.txt` A1..A9; drawing DP-M-112-B)

1. **PCB assembly into the open tray** (A1, 61 positions, 0.00 mm3).
2. **Lead's SMA plug (hex 9.24 + sleeve 5.6) through the dia 11.5 rear hole along the hole axis** (A2a), then **parked** on the floor beside the LiYY route (A2b). Reason [V, negative control]: plug and LiYY cannot pass the hole together (9.24 + 3.9 > 11.5) and the plug cannot be placed after the J3 plug.
3. **J3 plug** (4 circuits; LiYY threaded through the hole with the bush already on it; terminals crimped / inserted inside the open tray) **lowered behind the J4 jack and slid onto the header** (A3a). [V negative control: with the SMA plug already screwed on, lowering the J3 plug FAILS - the nut (z -4.62) is in the way.] So your order "SMA first, then plug" is reversed for the *screwing*: **J3 first, SMA screwed second**. No 12 mm slot is needed.
4. **SMA plug lifted, moved onto the SMA axis, screwed on J4** (A4a-c); **8 mm wrench from above** (A5, 61 positions, 0.00 mm3; cap still open; the nut can be turned flat-down before closing).
5. **Bush pressed sideways onto the RF lead through its slit** (A6, 2.9 for 2.7) and **into the rear hole** (A7, barbs flexed) - LiYY already in its lobe (slid on from the free end before crimping the plug, as in AutoProbe).
6. **Cap snapped on** (A8, closes over everything connected; A9 service lift-off PASS).
Negative controls: a plug 30 % larger fails A2a [V].
**Cable geometry:** RF lead straight on the SMA axis (z 0) through the sleeve-end gap (4.0) into the bush RF lobe; LiYY from the J3 plug (z -5.1) down to z -6.95 **below the nut** (corners down 4.62) and rising to z -4.35 at the tube mouth (0.45 step beside the sleeve end): the bend radius at the plug end is only about 9 mm [?] (guide 5 x D = 19.5); turning a hex flat downwards gives 0.6 mm more room.

## Verification [V] (`out\checks.txt`, RESULT PASS; thin-feature gate and all sweeps run on the final geometry)

- Single watertight solids; all seated overlaps < 0.05 mm3 (49 pairs).
- Sweeps A1..A9, snap coupon C1, clip C2 / C3 PASS; negative controls (a), (b) fail as they must.
- **Thin-feature gate PASS** for tray, cap, AP-M-107-B, clip and the four coupons (both rules: geometry gate + load-path hand calculation `out\calcs.txt`). The first run failed on the 1.2 mm wing blocks (0.94 mm measured at the 0.16 mm pitch): wings thickened to 1.4 (front face 0.16 ahead of the R pad edge). The AutoProbe bush shows its two known small clusters (1.0 / 1.2 mm3 at 0.8 mm, below the 3 mm3 limit).
- Hand calculations: hooks 10 x 4.0 N, strain 0.50 % vs 0.80 % (class once; `frequent` 0.50 vs 0.40 not met), assembly about 40 N; **bush: AutoProbe numbers** (strain 1.66 %, insertion 22 N, pull-out 255 / 242 N); **stem** root 7.8 MPa along the layers (allowable 20 [?], margin 2.6), **wall into the stem: 14.9 MPa (margin 1.00) without the pad, 6.6 MPa (margin 2.26) with the 1.2 mm inner pad**; wing stop and stop blocks as above; clip strain 0.56 %.
- **INFO, board level, not gated** [?]: the J3 plug (9.65 x 12.0 x 6.6, top z -1.80) collides with the J4 flange (x 173.7..175.3, bottom z -3.10) by up to 10 mm3 during the last 6 mm of mating, because the SMA flange hangs 1.5 mm below the PCB. This is independent of the enclosure (same in v01); check the real plug on the real board.

### Slicer (Bambu Studio headless, user's H2D PETG template; rc 0 everywhere)

| Part | Time (model / total) | PETG | Support blocks |
|---|---|---|---|
| Tray DP-M-101-B (with stem) | 47 min / 52 min | 17.3 g | **0** (8 overhang-wall, 10 bridge, 48 floating-shell notes in the floor / groove roofs: not investigated [?]) |
| Cap DP-M-102-B | 42 min / 47 min | 10.4 g | 1 (label recess first layer) |
| AP-M-107-B bush | 27 min / 33 min | 1.7 g | 54 small tree blocks inside the tube = same as the AutoProbe slice (removed through the bore) |
| Cable clip (optional) | 9 min / 14 min | 0.9 g | 0 |
| Bush seat / snap tray / snap cap / stem coupon | 4 / 14 / 9 / 14 min | 0.9 / 0.9 / 0.6 / 4.8 g | 0 |
| **3MF plate 1** (coupons, 2 bushes, 2 clips) | 53 min / 58 min | 12.1 g | 108 (2 bushes) |
| **3MF plate 2** (tray + cap, two rows) | 1 h 21 min / 1 h 27 min | 27.7 g | 1 |

## Purchase list (verified MPNs; price / stock "to be checked" - Mouser and Molex pages timed out, TME returned 403 earlier)

| Item | MPN | Source | Status |
|---|---|---|---|
| Plug housing 4 circuits, 2.00 mm, positive lock (J3 mate; header 502494 series) | **Molex 502439-0400** | Mouser 538-502439-0400 [listing found]; TME MX-502439-0400 (2700 pcs on 2026-12-18 per the AutoProbe BOM) | MPN verified (Molex page 5024390400); qty 1 + 1 spare |
| Crimp terminals 2.00 mm male, tin, 26-22 AWG, insulation dia 0.9-1.5 | **Molex 502438-0100** (bag; -0000 = reel) | Mouser 538-502438-0100 [listing found: price break only shown at 5000 pcs, 0.04 USD] | MPN verified (Molex page 5024380100 + Mouser); 4 needed + spares; bag size / price to be checked; **LiYY core dia about 0.9 mm [?]: try one terminal** |
| Hand crimp tool for these terminals | **Not bought: the user owns an Engineer crimping tool** (user answer 2026-12-23); Molex 63819-2800 stays only as the reference tool | - | Check on a spare terminal that the Engineer jaw / die suits the 502438 open-barrel terminal (2.00 mm pitch, 26-22 AWG) [?: Engineer model and die not stated] |
Correction to the request: the CLIK-Mate series of the 502494 header / 502439 housing / 502438 terminal is **2.00 mm** pitch (502381 / 502579 are the 1.5 mm family). The RF lead and the LiYY are already in the AutoProbe BOM (shared); label tape shared.

## Not verified [?]

1. **The blue area**: I could not see your drawing; the exposed region is derived from the PCB (J1 nose + R1 / R2 pads, housing face 0.30 behind the resistors in the centre, wings at the resistor line). Confirm it matches.
2. Nothing printed: PETG fits (gap 0.2, bush seat 11.5, stem 8.0), snap forces, strain across layers, allowables (20 / 15 / 8 MPa), adapter forces 10 / 20 N.
3. Heights: J3 6.8 mm from the 0370 STEP (0470 not installed), plug 12.0 x 6.6 x 9.65 (RS / Arrow), C_0306 0.6; SMA axis height (z 0 = F.Cu surface); SMA plug hex 12 long, wrench (head r 7.3, arms 2.9, 3.5 thick) and nut AF 8.
4. LiYY bend radius about 9 mm at the plug; LiYY core diameter for the 502438 terminals; the RF lead's SMA plug dimensions come from the AutoProbe drawing only (measure the real lead).
5. J3 plug vs J4 flange collision during mating (board level, above).
6. Wall into the stem is the weakest load path (margin 2.26 with the pad); the stand's weight is assumed (49 g probe).
7. LED: half-angle 60 deg assumed; light bleed not measured; the nose is not clamped from above (pillars start behind the resistors).
8. Slicer notes (floating-shell, overhang-wall) not examined; the tray is 128.9 mm long: check the bed fit in Studio (plate built for 350 x 320 bed, two rows; fits 256 x 256 as well).
9. Purchases: prices / stock not read; Mouser numbers for 502439 / 502438 / tool [?]; TME terminal code not verified.
10. Drawings are generated from the model, not reviewed by the user.

## User answers (2026-12-23)

1. **Exposed region:** the area over the J1 connector up to the resistors R1 and R2 is exposed; the covered (housing) area starts at R1 / R2. Accepted as built (the blue drawing itself was never seen). Residual point [?]: whether the R1 / R2 bodies themselves should be covered or stay exposed (now: exposed, the centre face is 0.30 mm behind their pads).
2. Housing 103 x 28.7 x 18.1 mm: **accepted**.
3. Assembly order J3 first, then SMA: **accepted**. Still to check on the real board: J3 plug vs J4 flange collision.
4. Crimping: the user has an **Engineer** crimping tool; the Molex tool is not bought.

## Open questions for the user (remaining)

1. Should the R1 / R2 bodies be covered by the housing (face moved to just in front of them) or left exposed as now?
2. Engineer crimper model / die for the Molex 502438 terminals (check with a spare terminal).

## Deviations from the requirements

Assembly order (J3 before the SMA screwing; SMA plug parked first); housing 103 x 28.7 x 18.1 (long and 1.5 mm higher than v01: SMA plug inside); sleeve kept at its drawing length; LED window replaced by the open front; wing blocks 0.16 mm in front of the R pad edge; snap class `once`; inner wall pad added to keep the stem margin; the bush is not a DP part but AP-M-107-B (as requested).
