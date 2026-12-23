# AutoProbe-interface cable clip DP-M-104-C (shared standard part)

Standard printed snap-around clip that bundles the TWO cables of the AutoProbe interface: the RF lead (Amphenol RF 095-850-249-018, RG-174, **dia 2.7**) and the power cable (HELU LiYY 4x0.14, **dia 3.9**).
Use it in EVERY project that uses the AutoProbe interface (AutoProbe interface plug enclosure v05, diff-probe enclosure v03, future probes). Language: English. Status: **not printed yet**: all PETG numbers are assumptions [?].
Labels: [V] verified by a check run here, [O] observed (slicer), [?] assumption / not verified.

Master folder: `C:\Users\RWache\OneDrive - Rockwell Automation, Inc\Simulation tools\kicad_proj\diff-probe\Autoprobe\autoprobe\cad\cable_clip\`
Reference design page: `D:\Ansys_proj\Mechanical_Hardware_Database\reference_designs\CABLE_CLIP_TWO_CABLE_AUTOPROBE.md`; KB library copy: `D:\Ansys_proj\KnowledgeBase_sim_tools\scripts\library\geometry\autoprobe_cable_clip\`.

## Revision history

| Rev | Part | Size (plan x plan x width) | Shape | Snap class | Status |
|---|---|---|---|---|---|
| A | DP-M-104-A (v01 / v02 / v03-C) | 22.7 x 11.8 x 8 | two straight arms 8 mm beyond each ring | frequent | superseded; `D:\Ansys_proj\_ARCHIVE\2026-12-23_diffprobe_clip_104A_superseded\` |
| B | DP-M-104-B (2026-12-23 20:24) | 14.8 x 11.8 x 8 | one long arm + one stub per ring, diagonal ends | frequent (strain 0.68 %) | superseded by the user's red proposal; `D:\Ansys_proj\_ARCHIVE\2026-12-23_diffprobe_clip_104B_superseded\` |
| **C** | **DP-M-104-C** (2026-12-23 21:00) | **11.47 x 7.10 x 8.0** | **two compact rounded curls (S pair), no straight arms** | **once** (max 3 assemblies) | verified [V] build / sweeps / thin gate / calcs; not printed |

**User proposal that created revision C** (picture `diff-probe\cad\Cable_clip-conception.png`: red outlines + hatching drawn on a screenshot of the revision-B STL in STL Inspector) and the user's statement "the clip is put on at most twice" (-> class `once`).
Interpretation (drawn on `drawings\DP-M-104-C_cable_clip.pdf`): the two tall flat plates / long straight arms of revision B are removed. Each ring becomes a compact, rounded, hook-like C-curl: the ring wall continues around its cable (wrap **260 deg** RF / **251 deg** LiYY, i.e. more than 180 deg) and ends in a short rounded hook lip; between the lip and the ring body a narrow entry slit (narrower than the cable) lets the cable snap in. The RF curl (left) opens to the lower left (225 deg), the LiYY curl (right) to the upper right (45 deg) = the two red "swooshes"; the rings stay joined side by side over a shared 1.6 mm wall, an interlocking S pair. The lips are rounded R0.6 (no thin tips). The "swoosh" is read as the lip being a smooth continuation of the ring, not as a separate arm [?: confirm with the user when he sees the picture].

## Dimensions (mm) [V, model values; `out\profile_C.json`]

| Item | Value | Note |
|---|---|---|
| Overall | 11.47 (x, along the two ring centres) x 7.10 (y) x 8.00 (along the cables = print height) | printed lying flat on the plan profile, 0 supports |
| Ring 1 (RF lead) | bore 2.90 (cable 2.7 + 0.2), outer R 3.05, centre x 0 | entry towards the lower left (225 deg), wrap 260 deg, slit at the bore 2.57 (interference 0.13) |
| Ring 2 (LiYY) | bore 4.10 (cable 3.9 + 0.2), outer R 3.65, centre x 5.10 | entry towards the upper right (45 deg), wrap 251 deg, slit 3.70 (interference 0.20) |
| Wall | 1.6 everywhere (4 perimeters); shared wall between the rings 1.6 | thin-feature rule: load-carrying wall >= 1.2 |
| Lip nose / corners | R0.6 on all outer lip corners (`buffer(-r).buffer(+r)`) | no sharp tips |
| Volume / mass | 248 mm3 / 0.32 g | |

## Parameters (constants of `cable_clip.py`, each with unit / origin / range in the source)

`RF_D 2.7`, `CABLE_D 3.9` (AutoProbe BOM), `CLIP_H 8.0`, `CLIP_WALL 1.6`, `BORE_PLUS 0.2`, `R_LIP 0.6`, `PHI_RF 225`, `PHI_LIY 45` (entry directions, deg), `INTERFERENCE_BY_D {2.7: 0.13, 3.9: 0.20}` (mm, per cable: the largest value that stays below the strain limit), `EPS_ONCE 2.0 %`, `DESIGN_FACTOR 1.5`, `E_PETG 1400 MPa`, `MU 0.35`, `F_ASSEMBLE_MAX 30 N`, `F_RELEASE_MIN 5 N`, `SWEEP_TOL 0.05 mm3`.
Method (details in the source header): each curl = annulus minus a radial V wedge whose half angle is solved (bisection, `half_gap_deg`) so that the narrowest slit of the ROUNDED polygon equals cable - interference; compliance of the two curved arms by the unit-load (Castigliano) method (bending + axial + shear); inner-fibre stress by the Winkler curved-beam formula; insertion / release forces from the real-polygon slit-opening profile with F = P (+- dDelta/ds + 2 mu).

## Strength / forces (`out\calcs.txt`; PETG E 1400 MPa, class `once`: limit 2.0 % strain in the layer plane x design factor 1.5) [calc, ?]

| Curl | Interference | Max strain x 1.5 | Peak insertion | Peak release = retention | Result |
|---|---|---|---|---|---|
| RF 2.7 | 0.13 | 1.88 % (right arm) | 9.5 N | 9.5 N | OK (limits: assembly <= 30 N, retention >= 5 N) |
| LiYY 3.9 | 0.20 | 1.88 % (right arm) | 8.5 N | 8.5 N | OK |

Trade-off (strain x factor / insertion = release): interference 0.10: RF 1.47 % 7 N, LiYY 0.98 % 4 N; 0.14: RF **2.03 % FAIL**, LiYY 1.35 % 6 N; 0.20: RF 2.82 % FAIL, LiYY 1.88 % 8 N. The 2 % strain limit therefore caps the retention at about 9 N (retention equals insertion because the lip is symmetric; a ratchet-type lip would hold more but the clip would then be a `frequent`-hostile one-way part: not chosen). Radial pull on the cable: 20 N loads the wall in tension with 0.8 MPa (allowable 20 MPa along the layers [?]). Axial pull (cable sliding along its length) is friction only and NOT calculable [?]: pull-test the first print with a spring scale. The soft PVC jackets compress [?], so the real forces are lower than the rigid-cable numbers.

## Verification [V] (`out\checks.txt`, RESULT PASS)

Single watertight solid (248 mm3); cables at rest in the relaxed curl: 0.000 mm3 overlap (bore clearance 0.1 per side); insertion sweeps of both cables out through their slits with the lips flexed (model: arms rotated 8.0 deg about their roots, solved): PASS 0.00 mm3 (RF 14, LiYY 17 positions, tolerance 0.05 mm3); **negative controls**: the RELAXED curl blocks both cables (fails as it must); **thin-feature gate PASS** (0 unprintable, 0 thin clusters); calcs PASS.
Slicer (Bambu Studio headless, user's H2D PETG template, rc 0) [O]: one clip 5 min 50 s model / 11 min 11 s total, 0.32 g, 0 support blocks; **plate of 20 clips: 24 min 31 s model / 29 min 52 s total, 5.79 g, 0 support blocks, all 20 on ONE plate** (fits a 256 x 256 mm bed). Drawing `drawings\DP-M-104-C_cable_clip.pdf` (before A / B, after C, interpretation, dimensions, forces) and print card `drawings\DP-M-104-C_print_card.pdf` (+ PNG).

## Files

| File | Purpose |
|---|---|
| `cable_clip.py` | master generator + checks + calculation (`python -B cable_clip.py`, exit 0 = PASS); importable (`clip_profile`, `build_clip_mesh`, `tip_geometry`, `calcs`, `profile_A/B/C`) |
| `make_clip_plate.py` | batch plate 3MF generator + headless slice (`python -B make_clip_plate.py --copies 20`) |
| `make_clip_drawing.py` | drawing sheet + print card (PDF / PNG) |
| `out\DP-M-104-C_cable_clip.stl` | print-orientation STL (use this one); `..._flexed.stl` for sweeps; `DP-M-104-A/B_cable_clip_legacy.stl` for comparison |
| `bambu\Clips_x20_H2D_PETG.3mf`, `bambu\slice_report.txt` | 20-clip batch plate project and its slice report |
| `drawings\` | DP-M-104-C_cable_clip.pdf / .png, DP-M-104-C_print_card.pdf / .png |
| `MANIFEST.md` | files with SHA-256, status, test commands |

## Print settings

White PETG (Bambu PETG Basic), H2D, 0.4 mm nozzle, the user's template `0.20mm Standard @BBL H2D - Lukasz` (layer 0.20; walls / infill as in the template [?]), no support, no brim, lying flat on the plan profile so that the curls bend in the layer plane (the 8 mm width is the print height). First batch: print one plate of 20, try the RF lead and LiYY in 3 clips; if the RF cable does not stay, the next step is a wider cable-contact (smaller bore) rather than more interference (strain limit).

## How to reuse

1. Put `out\DP-M-104-C_cable_clip.stl` in the project's BOM (the plate makes 20; one probe uses 1-2) and reference this folder; do NOT redesign the clip per project. Applying the clip: press the RF lead into the left curl from the lower left and the LiYY into the right curl from the upper right (blue arrows on the drawing). At most twice per clip (class `once`).
2. If a project needs other cable diameters, change `RF_D` / `CABLE_D` (+ the `INTERFERENCE_BY_D` keys) and run `python -B cable_clip.py` (exit 0 = all checks pass); then re-register it as a new part number.
3. Import into a builder: `sys.path.insert(0, r"...\Autoprobe\autoprobe\cad\cable_clip"); import cable_clip as cc; prof, units = cc.clip_profile(flexed=True)`; `units` = `[(cx, bore_radius, cable_dia, entry_angle_deg)]` (the diff-probe enclosure v03 does this for its sweeps C2 / C3).

## Not verified [?]

PETG fit (bore 2.9 / 4.1, slit 2.57 / 3.70), snap forces and retention on the real cables, allowables (2 % strain once, E 1400, mu 0.35), the flexed-lip sweep model (more open than the real flex), axial friction, whether the user's "swoosh" means exactly these lips, the user's acceptance of 11.5 x 7.1 mm.
