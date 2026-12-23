# AutoProbe-interface cable clip DP-M-104-B (shared standard part)

Standard printed snap-around clip that bundles the TWO cables of the AutoProbe interface: the RF lead (Amphenol RF 095-850-249-018, RG-174, **dia 2.7**) and the power cable (HELU LiYY 4x0.14, **dia 3.9**).
Use it in EVERY project that uses the AutoProbe interface (AutoProbe interface plug enclosure v05, diff-probe enclosure v03, future probes). Language: English. Status: **not printed yet** - all PETG numbers are assumptions [?].
Labels: [V] verified by a check run here, [O] observed (slicer), [?] assumption / not verified.

Master folder: `C:\Users\RWache\OneDrive - Rockwell Automation, Inc\Simulation tools\kicad_proj\diff-probe\Autoprobe\autoprobe\cad\cable_clip\`
Reference design page: `D:\Ansys_proj\Mechanical_Hardware_Database\reference_designs\CABLE_CLIP_TWO_CABLE_AUTOPROBE.md`; KB library copy: `D:\Ansys_proj\KnowledgeBase_sim_tools\scripts\library\geometry\autoprobe_cable_clip\`.

## Revision history

| Rev | Part | Size (plan x width) | Arms | Interference | Status |
|---|---|---|---|---|---|
| A | DP-M-104-A (v01 / v02 / v03-C) | 22.7 x 11.8 x 8 | two straight arms 8 mm beyond each ring, both flex | 0.30 total (0.15 per arm) | superseded; archived in `D:\Ansys_proj\_ARCHIVE\2026-12-23_diffprobe_clip_104A_superseded\` (and untouched in the diff-probe `enclosure_v02\` folder) |
| **B** | **DP-M-104-B** (2026-12-23) | **14.8 x 11.8 x 8** | per ring ONE long arm (inner side) + ONE short stub (outer side), diagonal end line 38 / 33 deg | 0.10 on the long arm | verified [V] build / sweeps / thin gate / calcs; not printed |

**User mark-up (picture `diff-probe\cad\Probe_clip_update.png`, red pencil on the A drawing):** on the RF ring (left, arms up) a slanted line rising from the outer (left) side to the inner (right) side, on the LiYY ring (right, arms down) a slanted line from the lower inner side up to the outer side: the arms are to be cut much shorter with a DIAGONAL end. Interpreted as: long arm on the side facing the other ring, short stub on the outside, the end face is the straight diagonal. The user's line ends almost flush with the ring on the stub side (total about 12 mm). The calculation shows that the long arm is the only spring and needs a = 6 mm for the `frequent` class: **14.8 mm is the shortest length that keeps the strain below 1.0 %**; 12 mm (tip 6.0 -> 1.15 %) and 10 mm (tip 5.0 -> 1.9 %) fail. Ask the user whether 14.8 mm is acceptable or whether a stiffer, `once`-class variant (shorter arms, strain up to 2 %) is wanted.

## Dimensions (mm) [V, model values; `out\profile_B.json`]

| Item | Value | Note |
|---|---|---|
| Overall | 14.80 (arm direction, y) x 11.80 (x) x 8.00 (along the cables) | printed standing on the plan profile |
| Ring 1 (RF lead) | bore 2.90 (cable 2.7 + 0.2), outer R 3.05, centre x 0 | arms point +y; the RF lead snaps in from +y |
| Ring 2 (LiYY) | bore 4.10 (cable 3.9 + 0.2), outer R 3.65, centre x 5.10 | arms point -y; the LiYY snaps in from -y |
| Wall / arm thickness | 1.6 (4 perimeters) | rule: load-carrying wall 1.6, never below 1.2 |
| Long arm | outer corner 7.4 above the ring centre line, end face rising away from the slot (38.2 deg RF ring / 33.1 deg LiYY ring) | cantilever length a = 5.96 / 6.07 mm from the root y 0.81 |
| Short stub | outer corner 2.8 above the ring centre line (about 2.2 above the ring outline); 1.0 x 45 deg lead-in chamfer on its inner corner | rigid |
| Slot (unflexed) | cable dia + 0.05 - 0.10 = cable - 0.05: stub face 0.05 clear of the cable, lip of the long arm 0.10 into the cable path | |
| Chamfers / radii | none other; ring bores are true circles | |

## Parameters (constants of `cable_clip.py`, each with unit / origin / range in the source)

`RF_D 2.7`, `CABLE_D 3.9` (AutoProbe BOM), `CLIP_H 8.0`, `CLIP_WALL 1.6`, `BORE_PLUS 0.2`, `LIP 0.10` (range 0.05 .. 0.2), `STUB_CLEAR 0.05`, `LONG_TIP 7.4` (shorter = stiffer arm, strain ~ 1/a^2), `SHORT_TIP 2.8`, `LEAD_IN 1.0`, `FLEX_EXTRA 0.08` (sweep only), `ROOT_Y 0.81`.

## Strength / forces (hand calculation `out\calcs.txt`, snapfit_sim.py, PETG E 1400 MPa, limit 1.0 % `frequent` / 2.0 % `once` for arms in the layer plane) [calc, ?]

| Ring | arm a | strain | force on the arm | insertion | release | verdict (`frequent`) |
|---|---|---|---|---|---|---|
| RF (cable 2.7) | 5.96 mm | 0.68 % | 5.4 N | 11.2 N | 28.6 N | OK |
| LiYY (cable 3.9) | 6.07 mm | 0.65 % | 5.1 N | 10.7 N | 27.1 N | OK |

Tip-height trade-off (ring 1): tip 5.0 -> 1.89 % FAIL (53 N insertion); 6.0 -> 1.15 % FAIL; 7.0 -> 0.78 % OK; **7.4 -> 0.68 % (chosen)**; 8.0 -> 0.56 %; 9.0 -> 0.42 %. Revision A: 0.56 % with two arms of a = 7.2 sharing 0.30. With the same 0.30 interference the short arm would reach 2.0 % (fails `frequent`), therefore the interference was reduced to 0.10 (the soft PVC jackets compress [?]); the retention of the cable in the clip is therefore lower than in revision A: **test on the real cables** (the strain / force numbers are layer-plane beam theory, not measured).
Ring wall under a 20 N cable pull: 0.8 MPa (allowable 20 MPa along the layers [?]).

## Verification [V] (`out\checks.txt`, RESULT PASS)

Single watertight solid (417 mm3); cables at rest in the relaxed clip: 0.000 mm3 overlap (bore clearance 0.1 per side); insertion sweeps of both cables through their slots with the long arm flexed: PASS, 0.00 mm3 (RF 25, LiYY 26 positions); **negative control**: the relaxed clip blocks the RF cable (fails as it must); **thin-feature gate PASS** (0 unprintable, 0 thin clusters); calcs PASS. Slicer (Bambu Studio headless, user's H2D PETG template, rc 0): one clip 8 min 32 s model / 13 min 53 s total, 0.52 g, 0 support blocks [O]; **plate of 20 clips: 36 min 46 s model / 42 min 7 s total, 9.90 g, 0 support blocks, all 20 on ONE plate** (2 rows of 10; fits a 256 x 256 mm bed too) [O]. Drawing: `drawings\DP-M-104-B_cable_clip.pdf` (before / after / overlay, dimensions, interpretation, forces) and print card `drawings\DP-M-104-B_print_card.pdf` (+ PNG).

## Files

| File | Purpose |
|---|---|
| `cable_clip.py` | master generator + checks + calculation (`python -B cable_clip.py`, exit 0 = PASS); importable (`clip_profile`, `build_clip_mesh`, `tip_geometry`, `calcs`) |
| `make_clip_plate.py` | batch plate 3MF generator + headless slice (`python -B make_clip_plate.py --copies 20`) |
| `make_clip_drawing.py` | drawing sheet + print card (PDF / PNG) |
| `out\DP-M-104-B_cable_clip.stl` | print-orientation STL (use this one); `..._flexed.stl` for sweeps; `DP-M-104-A_cable_clip_legacy.stl` for comparison |
| `bambu\Clips_x20_H2D_PETG.3mf`, `bambu\slice_report.txt` | 20-clip batch plate project and its slice report |
| `drawings\` | DP-M-104-B_cable_clip.pdf / .png, DP-M-104-B_print_card.pdf / .png |
| `MANIFEST.md` | files with SHA-256, status, test commands |

## Print settings

White PETG (Bambu PETG Basic), H2D, 0.4 mm nozzle, the user's template `0.20mm Standard @BBL H2D - Lukasz` (layer 0.20; walls / infill as in the template [?]), tree support (none needed), lying flat on the plan profile so that the arms bend in the layer plane (the 8 mm width is the print height). No brim. First batch: print one plate of 20 and try RF lead and LiYY in 3 clips; if the cable does not stay, raise `LIP` to 0.15 (strain 1.0 %, the limit) or lengthen `LONG_TIP` to 8.0 and rebuild.

## How to reuse

1. Put `out\DP-M-104-B_cable_clip.stl` in the project's BOM (quantity: 2 per probe) and reference this folder; do NOT redesign the clip per project.
2. If a project needs other cable diameters, change `RF_D` / `CABLE_D` and run `python -B cable_clip.py` (exit 0 = all checks pass); then re-register it as a new part number.
3. Import into a builder: `sys.path.insert(0, r"...\Autoprobe\autoprobe\cad\cable_clip"); import cable_clip as cc; prof, units = cc.clip_profile(flexed=True)` (the diff-probe enclosure v03 does this for its assembly sweeps C2 / C3).

## Not verified [?]

PETG fit (bore 2.9 / 4.1, lip 0.10), snap forces and retention on the real cables, allowables, first-layer quality of the diagonal end faces, the user's acceptance of 14.8 mm (user line about 12 mm).
