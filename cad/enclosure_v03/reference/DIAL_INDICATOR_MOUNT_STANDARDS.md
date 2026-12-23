# Dial-indicator mounting standards: stem and dovetail (recorded 2026-12-23)

Purpose: reference data for the rear mount of the diff-probe enclosure (magnetic dial-indicator stand). **Decision of the user (2026-12-23 11:49): record both standards, BUILD ONLY THE CYLINDRICAL STEM dia 8 mm (h6). The dovetail is "recorded, not built"; keep it as a possible later option.**
Labels: **user-provided [?]** = summary given by the user, not verified against the standards; **[V]** = read from a document found by the research (`STAND_REFERENCE.md` in this folder, URLs there); differences between the two are listed in section 3.
Language: English. Same text is pointed to from `D:\Ansys_proj\Mechanical_Hardware_Database\MOUNT_STANDARDS_DIAL_INDICATOR.md`.

## 1. Dovetail rail ("jaskolczy ogon") - recorded, NOT built (user-provided [?])

Mainly on lever-type dial test indicators (Mitutoyo 513 series, TESA / Interapid, Brown & Sharpe, Insize, Limit). Two dimension standards, both with a 60 degree undercut:

| Standard family | W_max (wide base) | W_min (neck) | Rail height H | Note |
|---|---|---|---|---|
| (a) TESA / Brown & Sharpe / Interapid | about 8.54 mm (0.336 in) | about 6.4 mm (0.252 in) | about 1.85 .. 2.0 mm | |
| (b) Mitutoyo / Starrett / Asian (e.g. Insize) | about 6.0 .. 6.35 mm (1/4 in) | about 4.0 .. 4.3 mm | about 1.7 .. 2.0 mm | |

Stand clamp sockets (one fixed jaw, one jaw pressed by a screw or an eccentric) with 60 degree flanks usually take both sizes (TESA holders may need deeper tightening for the narrower Mitutoyo rail). For a rigid push-in socket measure the actual indicator: the two standards differ by more than 2 mm.

## 2. Cylindrical mounting stems (user-provided [?]) - BUILT: dia 8 mm h6

| Use | Metric | Inch |
|---|---|---|
| (A) plunger dial indicators per DIN 878 / ISO 463 / PN-M-53260 (guide sleeve of the measuring spindle) | **dia 8 mm h6 (8.000 / -0.009 mm)** = the absolute standard for dial diameters 40 .. 60 mm; dia 4 mm h6 for miniature indicators (dials 28 .. 32 mm) | dia 3/8 in (9.525 mm) (US / UK, AGD) |
| (B) auxiliary stems for lever indicators (pushed into the dovetail with a clamping nut) | dia 4, 6 and 8 mm (h6) | 0.157 in (4 mm), 1/4 in (6.35 mm), 3/8 in (9.525 mm) |

Consequences for the design:
- Stem diameter is a tunable parameter `STEM_D` (nominal 8.0). The stand's bore is made for 8.000 / -0.009 mm, so the printed peg should land at about 7.90 .. 8.00 mm after PETG shrinkage and elephant-foot compensation. The fit coupon DP-M-109-C prints pegs of 7.80 / 7.90 / 8.00 / 8.10 (the v02 set); measure them with a caliper, push them into the real clamp, then set `STEM_D` (assumption until printed [?]).
- 3/8 in (9.525 mm) stands exist (inch market) and a 6 mm / 6.35 mm stem would be a later variant (the multi-bore universal clamps found in the research hold 6, 8 and 3/8 in at once: `STAND_REFERENCE.md`). Not built.

## 3. Cross-check with the researched documents (`STAND_REFERENCE.md`)

| Item | User-provided [?] | Research [V] / [?] | Difference |
|---|---|---|---|
| Stem dia 8 mm h6 | 8.000 / -0.009 | ISO 463 Table 1: 8 h6 for all bezel classes; Mitutoyo 2046S-60 drawing shows 8 -0.005 / -0.020 [V] | consistent (the Mitutoyo drawing shows a tighter / lower band: print towards 7.9) |
| Stem straight length | not given | ISO 463 minimum 8.5 / 10 / 12 / 15.5 mm by bezel class; real indicator 12.3 mm [V]; **bore depth of the holder not found in any source** | printed stem length chosen 16 mm (see README, acceptance sheet) |
| Dovetail angle | 60 deg undercut | 60 deg included [V, Mitutoyo F-61 drawing] | consistent |
| Dovetail width, Mitutoyo family | W_max 6.0 .. 6.35, W_min 4.0 .. 4.3 | drawing shows "6.4" and "1.4" next to the groove; Noga calls the slot "1/4 in" [V]; my reading 6.4 = opening width, 1.4 = depth [?] | width consistent (6.35 .. 6.4); **height differs: 1.4 (drawing) vs 1.7 .. 2.0 (user)**; not built, so open |
| Dovetail width, TESA family | W_max 8.54, W_min 6.4 | not found in the research | unverified |
| Stem 6 / 4 mm and 3/8 in | listed | multi-bore clamps 6, 8, 3/8 in; 4 mm on Mitutoyo 7010S / INSIZE [V] | consistent |
