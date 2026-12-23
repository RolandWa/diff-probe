# cable_clip: master folder manifest (DP-M-104-C, shared AutoProbe-interface cable clip, curls, snap class once), 2026-12-23

Folder: `C:\Users\RWache\OneDrive - Rockwell Automation, Inc\Simulation tools\kicad_proj\diff-probe\Autoprobe\autoprobe\cad\cable_clip\` (README.md = dimensions, parameters, calcs, reuse). Reference page: `D:\Ansys_proj\Mechanical_Hardware_Database\reference_designs\CABLE_CLIP_TWO_CABLE_AUTOPROBE.md`. KB library copy: `D:\Ansys_proj\KnowledgeBase_sim_tools\scripts\library\geometry\autoprobe_cable_clip\`.
Status: build / insertion sweeps of both cables (RF 14, LiYY 17 positions, 0.00 mm3, tolerance 0.05) / negative controls / thin-feature gate / hand calculation (class once) verified [V]; slicer rc 0 [O]; **NOT printed**; PETG numbers [?]. Superseded revisions: A `D:\Ansys_proj\_ARCHIVE\2026-12-23_diffprobe_clip_104A_superseded\`, B `D:\Ansys_proj\_ARCHIVE\2026-12-23_diffprobe_clip_104B_superseded\`.
Tools: Python 3.12, numpy, trimesh, shapely, manifold3d, matplotlib, Bambu Studio 2.9; Mechanical_Hardware_Database `scripts\` and `snapfit\snapfit_sim.py` (sys.path set in the scripts).

| File | SHA-256 (16) | Status | Run / last result |
|---|---|---|---|
| `cable_clip.py` | 907D1CCA53892225 | verified (generator, checks, calcs) | `python -B cable_clip.py` -> RESULT PASS, exit 0 (2026-12-23 21:30) |
| `make_clip_plate.py` | E58DA9168665DDE2 | verified (3MF + headless slice) | `python -B make_clip_plate.py --copies 20` -> rc 0, 24 min 31 s, 5.79 g, 0 support |
| `make_clip_drawing.py` | F31BD7C40A7D4EC3 | verified (drawing viewed as PNG) | `python -B make_clip_drawing.py` -> 2 PDFs |
| `out\DP-M-104-C_cable_clip.stl` | 5A891E95636DAB5E | print-orientation STL (use this) | 11.47 x 7.10 x 8.0, 248 mm3, watertight single solid |
| `out\DP-M-104-C_cable_clip_flexed.stl` | A1242F78AE96B4B6 | sweep model (arms rotated 8.0 deg about their roots) | - |
| `out\DP-M-104-B_cable_clip_legacy.stl`, `out\DP-M-104-A_cable_clip_legacy.stl` | 622303B52405943D / B3BE25E41274B5E1 | revisions B / A for comparison (identical to the archived STLs) | - |
| `out\checks.txt`, `out\calcs.txt`, `out\profile_C.json`, `out\force_curve.csv`, `out\slice_parts.txt` | 490CFEA68FA56BB7 / 369037A6269899BA / BED9A7BC355E33BE / 4D09E6A05EB1C191 / 38C4347E8AF56ED0 | results 2026-12-23 | RESULT PASS |
| `bambu\Clips_x20_H2D_PETG.3mf`, `bambu\slice_report.txt` | 9896F5FD74E49FDA / 537FA74885E99AE8 | 20-clip batch plate, sliced rc 0 (`bambu\plate_1.gcode` is a check slice, not for sending) | - |
| `drawings\DP-M-104-C_cable_clip.pdf` (+ png), `drawings\DP-M-104-C_print_card.pdf` (+ png) | 6F6538B5A1E4C584 / BD3BED25D7495EA7 (png 4B7963F728DF84A2 / 455E234E06F09DA2) | generated from the model | before A / B, after C, interpretation, print card |
| `README.md` | ED4A506C81E08299 | documentation | - |

Related consumers: diff-probe enclosure v03 (`...\diff-probe\cad\enclosure_v03\`, imports `cable_clip.py` for sweeps C2 / C3; BOM 20 pieces; 3MF plate 3). Lessons: `D:\Ansys_proj\Mechanical_Hardware_Database\case_studies\DIFFPROBE_ENCLOSURE_V01_LESSONS.md` (section "Cable clip DP-M-104-C").
