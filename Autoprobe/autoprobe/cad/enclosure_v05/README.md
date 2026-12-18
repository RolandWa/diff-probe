# AutoProbe plug enclosure v0.5 (2026-12-18)

3D-printed plug housing for the user's Keysight-style AutoProbe interface PCB (diff-probe). v0.5 = v0.4 + every finding of the v0.4 review applied + **the cable bush carries two cables** (RF lead and the 4-wire power cable)
and the old lower LiYY hole is blind. Language of this project: English. Nothing has been printed: every print statement is a slicer or calculation result.
Details that did not change are in [../enclosure_v04/README.md](../enclosure_v04/README.md) (assembly of lever, body, screws, set screw, soldering fixture procedure). Lessons: `D:\Ansys_proj\Mechanical_Hardware_Database\case_studies\AUTOPROBE_ENCLOSURE_V05_LESSONS.md`.
Reference design: `D:\Ansys_proj\Mechanical_Hardware_Database\reference_designs\CABLE_BUSH_SNAP_IN.md` (the bush AP-M-107-B, user decision 2026-12-18).

## Ready to print

`bambu\AutoProbe_v05_H2D_PETG.3mf` (user's H2D / PETG / support settings inside; generator [make_bambu_project.py](make_bambu_project.py), report `bambu\slice_report.txt`). Slice return code 0 for both plates.

| Plate | Contents | Time (model / total) | PETG | Support blocks |
|---|---|---|---|---|
| 1 "Fit test and fixture (print first)" | bush fit coupon AP-M-106-B, 2 x two-cable bush AP-M-107-B, 2 x PCB pin AP-M-105-B, soldering fixture AP-M-201-A | 1 h 01 / 1 h 07 | 19.1 g | 108 (54 per bush, inside the tube) |
| 2 "Enclosure body, shell, lever" | body AP-M-101-B (front face up), shell AP-M-102-E (rear end down), reinforced lever AP-M-104-B | 1 h 38 / 1 h 43 | 19.4 g | 25 (body front block only) |

Per part (single slices): shell 1 h 17 / 1 h 22, 12.3 g, **no support**; bush 27 min, 1.7 g, 54 small tree blocks; pin 0.09 g; coupon 0.64 g; body 5.5 g (25 blocks); lever 1.04 g; fixture 15.1 g.
Print plate 1 first: the coupon tests the bush fit (dia 11.5 hole with the 60 degree countersink) before the shell is committed. The support inside the bush tube is removed through the bore and the windows.

## What changed against v0.4 (all user remarks and review findings)

| Item | v0.5 |
|---|---|
| **Two cables through the bush** (user, 2026-12-18) | AP-M-107-B: tube dia 11.4 (wall 1.6), bore 8.2, relief 14 mm blending from the round collar (dia 12.6) into a stadium 11.0 x 7.6 with two lobes dia 4.4; RF lead (2.7) on the slit side, LiYY (3.9) beside it; slit 2.9 on the RF axis (the LiYY is threaded endwise, its free end must not carry a connector wider than the lobe [?]). |
| **Lower LiYY hole blinded** | The hole at X 2.98 is gone; both cables leave through the rear hole dia 11.5 centred at X 4.9, Y 0 (7.1 mm off the BNC axis). |
| **Shell 8.6 mm longer** (consequence) | The J3 plug (Z to 63.85, X to 5.78, Y +-6.5) blocks the rear: the bush tube must start behind it. Shell Z_END 76.5 (was 67.9), dome shifted back with the same shape, flat side straight (no taper; rim 1.55 mm round the hole). Total plug length about 96 mm (was about 87). |
| RF lead route | S-bend from the BNC axis (X 12) to X 7.35 between Z 42 and 62 (radius about 21 mm [?], RG-174 minimum about 15 mm [?]); passes the J3 plug with 0.27 mm clearance. LiYY straight at X 2.98. |
| Bush layout | 3 tongues (90 deg incl. slit, 32, 36) + 3 posts (53 across the flat housing wall, 32.5, 32.5); window roof 50 degrees; relief in the flat wall (0.2 mm deep) where the tube comes closer than 0.2 mm. |
| Thin features (v0.4 review) | Ear boss pads: every insert hole has >= 1.5 mm plastic all round (was 0.3 mm); pin head recess 0.7 deep, head 1.2 thick standing 0.5 mm proud (floor was 0.5 to 0.84 mm); pin slot 0.8, shaft 3.1; J2 opening cut ends beyond the inner wall face (no 0.4 mm lip); window ends squared (WIN_CLIP_X 17); rear card-guide ledge tapered at 45 degrees (the slicer wanted 113 supports without it). |
| Gate | `thin_feature_check.py` runs in the builder for every part; shell, pin, coupon, bush and fixture must pass (no cluster >= 3 mm3 below 1.2 mm, none unprintable). |
| Part numbers | shell 102-E, pin 105-B (head stands 0.5 mm proud: accepted by the user), coupon 106-B, bush 107-B, lever 104-B (reinforced); body 101-B and fixture 201-A unchanged. LiYY free end: soldered directly or crimped terminals after threading (user, 2026-12-18): slide the bush on before terminating. |

## Assembly order (every step swept in `autoprobe_enclosure_builder.py`)

| Step | Action | Result |
|---|---|---|
| A0 | SMA end of the lead pulled out through the dia 11.5 rear hole (before anything is inside) | PASS |
| A1 | PCB + needles + J3 plug + LiYY slide in from the front, the RF lead already in its S-bend, the BNC plug hanging outside in front | PASS |
| A2 | Retaining pin pushed through the flat wall and the PCB hole H1 (+X), barb flexed | PASS |
| A3 | BNC plug slides in from the front to its seat | PASS |
| A3a | Bush pressed sideways onto the RF lead outside the wall (slit 2.9, lead 2.7); the LiYY is threaded endwise through its lobe (slide the bush on from the free end before crimping the J3 plug) | PASS (LiYY not swept) |
| A3b | Bush pressed into the rear hole, tongues flexed, barbs snap behind the wall, collar seats in the countersink | PASS (barbs swept flexed) |
| A4 to A7 | Lever over the plug nut, body onto the front, 2 x M3x10 into the inserts, M2.5x3 set screw | PASS (unchanged) |

All seated overlaps 0.00 mm3 (set screw in the lever 0.04, intended nut indentation 0.86). Lever free -45..+45 degrees (unchanged).

## Hand calculations (`..\analysis\bush_snap_check_v05.py`, exit 0) [?]

Flex force 11.9 N (all tongues), strain 1.66 % (limit 2 %), insertion 22 N, pull-out 255 N (tongues) / 242 N (posts), relief 20 N sideways pull 2.3 MPa at the collar. PETG allowables are assumptions (15 MPa across the layers, 2 %, mu 0.3).

## Thin-feature review (`thin_feature_check.py`, results in `out\checks.txt`)

Own parts (shell, pin, coupon, bush, fixture): PASS; small clusters < 3 mm3 remain on acute edges (e.g. 0.8 mm skin where the collar cone meets the window roof) and the pin prongs measure 1.0 to 1.15 mm (the PCB hole dia 3.2 limits the shaft).
Reused parts (not changed, third-party geometry): **body** PASS (clusters < 1 mm3 only). **Lever**: one cluster of 25 mm3 on the ring side facing -X (X 3.3 to 5.2, Y +-5, Z 0 to 4.8), about 1.1 mm thick: picture `renders\thin_review_lever.png`.
**Lever (user decisions 2026-12-18): keep the author's ring as it is; reinforce only the lever, housing unchanged, strength factor 1.5 at the design torque 0.5 N.m** -> variant **AP-M-104-B** (`lever_reinforce.py`, `out\print\AP-M-104-B_lever.stl`, 35.7 x 19.5 x 17.0 mm, 1.65 g, 17.5 min, slicer: no support):
elliptical handle post 9.2 x 5.6 mm (centre moved 2.6 mm outwards, full height from the arm bottom: prints upright without support; section modulus 28.3 mm3 = 6.2 x the original dia 3.6), arm web 5.6 mm wide from X 24.5 to the post (45 degree start, outside the body).
Hand calculation at 0.5 N.m (assumed allowables 15 MPa across the layers [?]): post stress 9.6 MPa, margin 1.56; arm torsion 9.3 MPa (original arm 20.4 MPa, margin 0.73 = the real weak link of the author's lever), margin 1.61; arm bending 11.4 MPa (margin 2.6); set screw bearing margin 2.4.
Free swing -50..+50 degrees (need -45..+45) against the unchanged shell and body. **Clearance check `lever_b_check.py` (results `out\lever_b_check.txt`, -45..+45, minimum distances, original lever A as control):** shell 1.56 mm (A: 1.74), body 0.42 mm (same as A: author's ring in the body pocket), plug nut 0.26 mm (same as A: ring bore to knurl), screws 3.4, inserts 4.2, PCB 4.9, bush 45, RF lead 22, LiYY 45 mm; all overlaps 0. Steps A4 (slide over the nut), A5 (body on), A7 (set screw) PASS. Hex key path to the set screw free for lever angles -15..+45 degrees (same as A). The two small gaps (0.42 and 0.26 mm) are nominal values of the author's geometry: PETG holes shrink, so print the lever alone first and try it on the BNC plug [?]. The lever is 6.2 mm longer than the original (X to 38.7). The thin ring side (1.1 mm, X 3.3 to 5.2) is the author's and stays; the original lever AP-M-104-A remains in `out\print` for comparison. Not printed: break-test the first lever.

## Risks and open points [?]

- Bush: PETG fit 0.05 per side, snap forces, strain across the layers, the 54 small support blocks (cause: window skin; not removed), LiYY free end threaded endwise, the 0.1 mm slit tolerance for the 2.7 lead.
- Cable route: S-bend radius, the 0.27 mm clearance between the RF lead and the J3 plug (plug dimensions assumed: Molex 502439-0400 not verified; plug on HOLD).
- The pin head stands 0.5 mm proud of the flat wall (decision: acceptable?).
- Shell: dome slope 23 degree start, 1.5 mm rim round the bush hole, flat wall relief 0.2 mm deep.

## Files

`autoprobe_enclosure_builder.py` (constants with sources at the top; `python -B autoprobe_enclosure_builder.py` about 25 min incl. thin checks), `make_bambu_project.py`, `render_views.py`, `thin_review.py`, `out\print\*.stl`, `out\checks.txt`, `renders\`, `BOM.csv`, `BOM_PURCHASE.csv` (purchase list unchanged: 273.28 PLN net), `..\analysis\bush_snap_check_v05.py`.
