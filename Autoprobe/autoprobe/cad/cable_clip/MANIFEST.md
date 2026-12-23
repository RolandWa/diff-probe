# cable_clip - master folder manifest (DP-M-104-B, shared AutoProbe-interface cable clip), 2026-12-23

Folder: `C:\Users\RWache\OneDrive - Rockwell Automation, Inc\Simulation tools\kicad_proj\diff-probe\Autoprobe\autoprobe\cad\cable_clip\` (README.md = dimensions, params, calcs, reuse). Reference page: `D:\Ansys_proj\Mechanical_Hardware_Database\reference_designs\CABLE_CLIP_TWO_CABLE_AUTOPROBE.md`. KB library copy: `D:\Ansys_proj\KnowledgeBase_sim_tools\scripts\library\geometry\autoprobe_cable_clip\`.
Status: build / sweeps (RF 25, LiYY 26 positions, 0.00 mm3) / negative control / thin-feature gate / hand calculation verified [V]; slicer rc 0 [O]; **NOT printed**; PETG numbers [?]. Superseded revision A (DP-M-104-A): `D:\Ansys_proj\_ARCHIVE\2026-12-23_diffprobe_clip_104A_superseded\`.
Tools: Python 3.12, numpy, trimesh, shapely, manifold3d, matplotlib, Bambu Studio 2.9; Mechanical_Hardware_Database `scripts\` and `snapfit\snapfit_sim.py` (sys.path set in the scripts).

| File | SHA-256 (16) | Status | Run / last result |
|---|---|---|---|
| `cable_clip.py` | B8DE7FD21B49D7F9 | verified (generator, checks, calcs) | `python -B cable_clip.py` -> RESULT PASS, exit 0 (2026-12-23) |
| `make_clip_plate.py` | 55C85BCCB90D90E8 | verified (3MF + headless slice) | `python -B make_clip_plate.py --copies 20` -> rc 0, 36 min 46 s, 9.90 g, 0 support |
| `make_clip_drawing.py` | E8E2FD295C809133 | verified (drawing viewed as PNG) | `python -B make_clip_drawing.py` -> 2 PDFs |
| `out\DP-M-104-B_cable_clip.stl` | 622303B52405943D | print-orientation STL (use this) | 14.8 x 11.8 x 8, 417 mm3, watertight single solid |
| `out\DP-M-104-B_cable_clip_flexed.stl` | 875FE25AB726E2B3 | sweep model (long arms flexed) | - |
| `out\DP-M-104-A_cable_clip_legacy.stl` | B3BE25E41274B5E1 | revision A for comparison (identical to the archived DP-M-104-A STL) | - |
| `out\checks.txt`, `out\calcs.txt`, `out\profile_B.json`, `out\slice_parts.txt` | BC75F16360BCFDD5 / 05474D8DE85FC21E / 4BBF8A71AA737D92 / 4D393924718E4917 | results 2026-12-23 | RESULT PASS |
| `bambu\Clips_x20_H2D_PETG.3mf`, `bambu\slice_report.txt` | E461EAE144C7C290 / D46209AADEC0315A | 20-clip batch plate, sliced rc 0 | - |
| `drawings\DP-M-104-B_cable_clip.pdf` (+ png), `drawings\DP-M-104-B_print_card.pdf` (+ png) | 2D9A837DA24F26CE / 1246ADB23F3DDF2E (png 9689DE11DC0AAD12 / 62EAAB00C0F09D86) | generated from the model | before / after, interpretation, print card |

Related consumers: diff-probe enclosure v03 (`...\diff-probe\cad\enclosure_v03\`, imports `cable_clip.py` for sweeps C2 / C3; BOM 20 pieces; 3MF plate 3). Lessons: `D:\Ansys_proj\Mechanical_Hardware_Database\case_studies\DIFFPROBE_ENCLOSURE_V01_LESSONS.md` (section v03 rev D, clip).