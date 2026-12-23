# Probe and AutoProbe enclosure requirements

Recorded from the user's instructions on 2026-12-17.

## Reference and scope

- Both the differential probe PCB and the AutoProbe PCB have already been manufactured and must not be modified.
  Design the enclosures and their mechanical interfaces around the existing boards and components.
- Use the appearance of the Keysight DP001xA differential probe and AutoProbe plug as a visual reference:
  <https://www.keysight.com/us/en/product/DP0011A/differential-active-probe-500-mhz.html>.
  The user-supplied reference image is labelled DP0013A. Do not copy branding.
- Adapt `AutoProbePartsV24.stl` for the AutoProbe PCB in `..\autoprobe.kicad_pcb`.
  The user reports that this STL's oscilloscope interface was checked by printing and fits.
  The assistant has not independently verified that fit.
- Preserve the tested mating geometry; fit the user's PCB inside the housing and provide access for debug wires to
  the PCB's existing male 1x5 goldpin header J2 through an opening closed by a removable plug. With the plug
  removed, the pin tips must remain recessed inside the housing, below its outside surface, while allowing
  female debug leads to be connected. The exact wire connector and required access envelope remain open.
- The user confirmed that the AutoProbe interface contacts are the common alignment reference: keep their positions
  and their printed housing features unchanged. The BNC connector is separate and does not mount on the PCB.
- The differential probe housing is a separate part for `..\..\..\kicad\diff-probe.kicad_pcb`.
  Provide two removable probe-tip sockets for square goldpins on a 2.54 mm pitch, a clear path for the
  side-emitting white LED D3, and rear access to the SMA and the right-angle power/offset connector to AutoProbe.
  The socket's external dimensions and attachment to the board remain open.

## Source of the STL

`AutoProbePartsV24.stl` is the 3D-printed AutoProbe adapter housing by the author of "Using the Keysight AutoProbe
Interface in Your Own Projects" (electronicprojectsforfun, 2018): <https://electronicprojectsforfun.wpcomstaging.com/using-the-keysight-autoprobe-interface-in-your-own-projects/>.
The author describes it as a draft print that works mechanically. The licence of the model has not been checked.
The printed plug photographed by the user (2026-12-18) matches the STL: BNC with a red locking lever on a D-shaped
front flange with a row of contact pins. Interface pin functions (patent US5939875): 1 programmable V+, 2 programmable V-,
3 offset, 4 data, 5 probe ID, 6 clock, 7 programming resistor, 8 -12 V, 9 +12 V.

## Measured STL geometry (2026-12-18, [V] from the STL; scripts and images in `analysis\`)

Coordinates are STL millimetres; Z is the plug axis, Z increases from the oscilloscope side towards the rear.
The file contains four separate watertight parts laid out in an exploded stack.

| Part | Z range | Content |
|---|---|---|
| 0 plate + D frame | -15 ... -5 | Plate 40.64 x 44.45 mm with four dia 3 mm holes at (-12.55, +-18.4) and (20.5, +-18.4); D-shaped wall, inner X -2.2...22.3, Y +-15.2, outer X -3.7...23.8, Y +-16.8. Role not confirmed. |
| 1 body (front flange) | -4 ... 9 | Outline X -1.5...21.0, Y +-14.2 (to Z 4), ears to Y +-20.2 above Z 5; **9 holes dia 2.0 at X = 2.0, Y = 0, +-2.54, +-5.08, +-7.62, +-10.16**; **BNC bore dia 15.0 centred at (12.0, 0)**; screw holes dia 3 at (8.0, +-15.75). |
| 2 lever | 6 ... 23 | Ring around the BNC bore (outer dia about 19.5) and a handle bar reaching X = 33.3 (hole dia 3.6 at (31.5, 0)). |
| 3 rear cover | 14 ... 43.5 | Outer X -1.5...23.5, Y +-20.2 including ears; **cavity X 0...22, Y +-13.5, Z 14...40.5**, open towards the front; top wall Z 40.5...43.5 with dia 10.5 hole at (13.5, -8.5) and a rectangular window X 7...15, Y -2...8. |

The 2.54 mm pitch and 20.32 mm span of the nine holes equal the J1 pad row on the AutoProbe PCB.

## Measured AutoProbe PCB geometry (2026-12-18, [V] from `..\autoprobe.kicad_pcb`)

- Outline 40.23 x 23.90 mm, key-hole shape: wide part 23.9 mm (J1, J2, U1, H1) and a narrower 17.5 mm tail (J3).
- J1: 1x09 horizontal pin header on F.Cu, pads in one row at x = 140.705, y = 79.335...99.655, pitch 2.54 mm; its 6 mm pins lie
  along the board towards the left edge (pin tips at x = 130.6, board edge at x = 130.16).
- J2: 1x05 vertical pin header on B.Cu at x = 145.28, y = 89.495...99.655 (4.575 mm from J1).
- J3: Molex CLIK-Mate 4-pin, SMD, rotated 90 degrees, at the narrow end (x about 162-167).
- H1: M3 mounting hole at (151.58, 82.54). The BNC is not on this PCB.

## Open questions before placing the PCB in the model

Answered by the user on 2026-12-18 (corrected the same day): J1 on the AutoProbe PCB must be an angled (right-angle) connector,
or angled soldered spring-loaded test needles, so the nine contacts lie parallel to the board; they protrude 3 mm beyond the
front face of the body (tip at Z = -7). The F.Cu side (J1) faces the BNC; J2 is soldered from the bottom (B.Cu) so a debug
cable can be plugged in from below, i.e. towards the flat D wall. The space above the PCB (F.Cu side) is reserved for the BNC
plug with its cable; the BNC has no connection to this PCB. Part 0 is only a stand-in for the scope socket (fit test), not
part of the plug.

Open: the exact solder height of the needle axis above F.Cu (about 0.7 mm is derived below; the fit check below still used the
KiCad header model with 1.27 mm [?], so its X values are about 0.55 mm conservative towards the flat D wall).

## PCB fit check against the STL (2026-12-18, [O] sampling check, `analysis\fit_check.py`) - SUPERSEDED by v0.2 (needles end at the J1 row, PCB behind the body)

Mapping used: STL Z = Z0 + (x_b - 140.705), STL Y = y_b - 89.495, contact axis at STL X = 2.0, F.Cu surface at X = 0.73
and B.Cu surface at X = -0.87 (PCB 1.6 mm). Two J1 positions were tested: Z0 = 3.1 (pogo tip -7 with a 10.1 mm pad-to-tip
length, as in the J1 footprint; board front edge at Z = -7.45, i.e. 3.4 mm in front of the body face) and Z0 = 6.545
(board front edge flush with the body face at Z = -4, which needs a pogo pad-to-tip length of 13.5 mm).

- Width: board 23.9 mm (Y -11.97...11.64) fits the rear-cover cavity (Y +-13.5) with about 1.5 mm per side.
- Thickness direction: the board (X -0.87...0.73) sits inside the existing wall (X -1.5...0) of both the body and the rear
  cover (about 0.4-0.6 cm3 overlap each), so the original walls cannot be reused; the plate side of the housing must move
  outwards (-X) or the PCB must be shifted towards the BNC.
- The front part of the body (Z -4...about 4) is a solid block with only the nine dia 2 holes and the dia 15 BNC bore, so the
  board's 10.5 mm front section cannot lie inside it without a machined pocket. Keep the front face (Z = -4) untouched.
- J2 pins reach X = -9.4 (8.5 mm below B.Cu), about 7.9 mm beyond the existing flat wall (X = -1.5): the new housing needs a
  bulge on the flat side over Z about 6.4...12.3 and Y 0...11.1 (J2 pads are at Y +0...+10.16) and a removable plug there.
- J3, U1 and the other F.Cu parts clear the housing; J3 height (3.5 mm) is an unverified estimate [?]. F.Cu parts reach
  X = 3.1...3.9, which is 0.6-1.4 mm from the BNC bore wall (X = 4.5) in the region where the bore exists (Z up to about 6).

## Test needles (user choice 2026-12-18, [V] from the TME product pages and the Tekon TK0045N datasheet)

Source pages: <https://www.tme.eu/pl/details/tk0045n.e150s200a/igly-testowe/tekon/tk-0045n-e-1-50-s-200-a/> (the user's link),
<https://www.tme.eu/html/PL/igla-testowa-ict-fct-tekon/ramka_23907_PL_pelny.html> and the datasheet
<https://www.tme.eu/Document/5368329dd097095919647e1513f81954/TK0045N.pdf> (series 0045N, 2.54 mm / 100 mil pitch).
Stock and prices were read on 2026-12-18 and must be rechecked before ordering.

- The user's link TK0045N.E150S200A has head type **E: a 90-degree cone tip (a spike)**, which conflicts with the requirement
  for a rounded tip. Rounded options of the same series: **TK0045N.D127C200A** (head D, round, tip dia 1.27 mm, CuBe, 200 cN;
  40 pcs in TME stock, 5.21 / 4.63 / 4.05 PLN net for 1 / 5 / 25 pcs) and TK0045N.J104C200A (head J, round, dia 1.04 mm).
- Probe dimensions (mm): overall length 33.18 (extended); head length 2.03; plunger dia 1.04; barrel dia 1.36; 16.3 from the tip
  to the receptacle reference line; mating receptacle S 0045N 36.5 long with a 6.9 mm tail, outer dia 1.7 (WW) / 1.84 (collar),
  VW/VSC flange dia 2.0, probe seated depth 24.8, tail 0.64 square (WW) or dia 1.1 (VW).
- Mechanics: working stroke 5.1, maximum travel 6.35, standard spring force 200 cN (about 2 N per needle at working stroke, so
  about 18 N for nine; 120 cN and 260 cN variants exist for some heads), 3 A, 10 mohm average resistance.
- Design consequences: the housing has to guide each needle over most of its 33 mm length (dia 2.0 holes in the STL leave
  about 0.3 mm radial clearance to the dia 1.36 barrel) and keep at least 6.35 mm of free plunger travel behind each tip;
  the tip is to protrude 3 mm beyond the front face (Z = -4), i.e. extended tip at Z = -7, and may be pushed back by the scope
  contact plane. The needles are soldered directly to the J1 pads (decision of 2026-12-18, see below), which sets the J1 position
  along Z to Z0 = 6.545 when the PCB front edge is flush with the body face.

Decided on 2026-12-18 (first round): the needles are **soldered directly to the J1 pads** (no receptacles) and the BNC is the Amphenol RF 31-6925
plug (see below). Geometry that follows from the datasheet [O, derived]: the barrel (dia 1.36) starts about 8.4 mm behind the tip
(head 2.03 + plunger travel 6.35) and ends 33.18 mm behind the tip. **Corrected in the second round (user drawing of the PCB):** the needles lie flat
on the long F.Cu pads in front of the J1 row and **end at the J1 row** (they must not run over the component area). With the tip at Z = -7 the J1 row is
at **Z0 = 26.18**, the PCB front edge at Z = 15.6 and the whole PCB lies behind the body (the earlier Z0 = 6.545 / 7.5 values are superseded). The needle axis lies about
0.7 mm above F.Cu (barrel radius plus solder; F.Cu at X = 1.3, B.Cu at X = -0.3). The rounded head D can retract to Z = -0.65 at full travel, so each guide hole must stay clear down to Z = 1.4.
The axial push (about 2 N per needle, 18 N for nine) must end in a stop at the barrel's rear end in the housing, not in the
solder joints; a pad is only about 1.7 x 1.7 mm. Direct soldering is not covered by the datasheet [?]: solder only the barrel,
briefly, and test one needle for free travel. Soldering from the top (F.Cu) was chosen; from below is possible but moves the board to X = 2.7..4.3.

## BNC plug and cable (user choice 2026-12-18)

Amphenol RF 31-6925 (TME `031-6925`), straight male cable plug, 50 ohm, DC-6 GHz, IP67. Datasheet and data in
`D:\Ansys_proj\Mechanical_Hardware_Database\RF_Connectors\` (nut dia 14.48, length 27.56, heat-shrink sleeve 25.4, ferrule dia 3.2,
VSWR 1.25 max to 3 GHz and 1.35 max 3-6 GHz). It fits the dia 15.0 mm BNC bore of the STL with 0.26 mm radial clearance. TME: 98 in stock, 54.74 PLN net
(a first read at 0 / no price was too early; TME loads stock late). Cable: Technokabel `YWL50-0.45/1.3-BK` (RG174 class, 50 ohm, centre conductor 0.45, dielectric 1.3,
**outer dia 2.7 mm**, TME 5031 m in stock, 2.48 PLN/m from 5 m); it fits the plug entry (centre 0.61, dielectric 1.6, ferrule 3.2); the drawing's strip lengths are for RG-316, so
trim one sample first. In v0.2 the cable runs straight along the BNC axis through the rear boot (no offset exit).

## Enclosure design (2026-12-18)

v0.1 to v0.3 (`enclosure_v01\` to `enclosure_v03\`) are superseded. **Current: v0.4** (`enclosure_v04\`, [README](enclosure_v04/README.md), BOM `enclosure_v04\BOM.csv`): the author's body and lever reused (body: hex pockets replaced by round counterbores; lever: oval handle post and fillets),
a new rounded D-shaped rear shell with a dome (printed rear end down, no support per screening), **heat-set inserts Bossard BN 1936 + M3x10 DIN 912 screws from the scope side** (heads recessed 0.3 mm), nine Tekon TK0045N.D127C200A needles soldered flat on the J1 pads,
PCB held by card guides, an end-stop wedge and a push-rivet pin in the H1 hole (the needle comb and stops were removed: the PCB parts hit them during insertion), an opening over the J2 pads (no socket), a rear wall with the bend relief
FIX-3.0X23-PRO for the RF cable (YWL50-0.45/1.3) and a hole for the LiYY 4x0.14, a label recess for Brother DK-22214 tape, a **one-part soldering fixture** (no lid; needles uncompressed against a tip wall) that keeps the needle pitch, and an **M2.5 x 3 set screw** in the lever's existing radial hole (dia 2.0 = M2.5 tap drill) that locks the lever to the BNC nut.
Nothing has been printed. **Cable decision (user, 2026-12-18):** the ready-made lead Amphenol RF 095-850-249-018 (BNC plug to SMA plug, RG-174, 18 in; the series has no 16 in version) carries the scope signal; its BNC plug sits inside the enclosure and the SMA end goes to the diff-probe. The rear wall has a dia 10 hole (the SMA plug, 9.24 across corners, is pulled through it from inside) and a printed snap-in cable bush (AP-M-107-A); the 031-6925 plug, YWL50 coax and FIX-3.0X23-PRO relief are dropped. Plug dimensions come from the customer drawing only [?]: measure the real lead. **Other decisions 2026-12-18:** material white PETG, label Brother DK-22214 (cut to 32 mm), the user buys the M2.5 x 3 set screws (TME `B2.5X3/BN24`, pack of 100 = 25.41 PLN net); PETG fit values are still to be measured on test pieces (README v0.4, top).
Collision checks: all seated overlaps 0, assembly sweeps A1 to A7 and fixture sweeps F1, F2 PASS, lever free -45..+45 degrees, hex-key access to the set screw for lever angles -10..+45 degrees.
The original-plug analysis is in [REFERENCE_1152A_ANALYSIS.md](REFERENCE_1152A_ANALYSIS.md). The assumptions marked [?] in the v0.4 README remain open.

## Requirements for the mechanical agent (user request 2026-12-18; general version in `D:\Ansys_proj\Mechanical_Hardware_Database\MECHANICAL_DESIGN_RULES.md` section 9)

1. **Prove the assembly sequence, not only the seated pose.** For every assembly step write the direction and travel and sweep the moving part through the fixed parts (`scripts\assembly_sweep.py`; builder `assembly_steps()`); a pose with zero overlap does not prove that the part can be put there. Record the order in the README.
   Lesson: the planned flat-printed comb/needle-stop insert looked fine seated, but U1 and J3 on the PCB hit the comb teeth while sliding in and the stops stood in the needle path; the sweep showed it before printing.
2. **Check printability in the planned print orientation** (`scripts\printability_check.py`): overhangs over 45 degrees, bridges over 6 mm, thin features; choose the orientation per part (here: shell rear end down so the dome and ears need no support) and split parts when a feature cannot be printed. State the thresholds as [?] until calibrated with the support coupon.
3. **Parts that soldering, gluing or aligning depend on get a fixture**: design the fixture with the same builder, sweep its steps (PCB in, parts in, lid on) and give the user a short procedure (here `AP-M-201-A/202-A`).
4. **Look for features already in a reused part** (holes, pockets) before adding new ones, and match them to a standard: the lever's dia 2.0 radial hole is the M2.5 tap drill, not M2. Measure with a script (`analysis\lever_ring_holes.py`), not by eye.
5. **Access for tools**: check the key path of every screw over the full range of movable parts (hex-key sweep over lever angles).
6. **A rigid sweep cannot model flex**: sweep snap barbs in the flexed state and report the relaxed state separately as a seated overlap (pin barb).
7. **Supplier data**: TME stock and price load about 10 s after the page; a first "0 in stock" is not a result (BNC plug 031-6925 showed 0, real 98). Record date, stock, order multiple and lead time in `HARDWARE_CATALOG.csv`.
8. **Deliver**: generator with 5a header, STL per part in print orientation, `checks.txt`, BOM, README with the assembly order, risks (where) and a "not verified" list, renders that were actually viewed, and the copy in `KnowledgeBase_sim_tools\scripts\library\geometry\`.

## User remarks of 2026-12-18 for the mechanical agent and future projects (all applied to v0.4)

1. **Screws with a hex socket (DIN 912): round counterbores, never hex (nut) pockets.** A reused STL that still has nut pockets must be converted: fill the hex, cut a round counterbore (dia 6.2 x 3.3 for M3 in PLA; PETG fit to be measured), head top below the surface. Check the wall around the counterbore (here 1.4 mm). Also see AGENTS.md section 8.
2. **Handles, levers and anything a hand turns: check the strength against the real torque** (here the BNC coupling nut: 0.07 to 0.25 N.m in catalogues [?], design limit 0.5 N.m, ultimate 1.0 N.m, because the user reports a considerable force and a catch to overcome). Write the hand calculation as a script (`analysis\lever_strength.py`): force at the handle, section modulus of the post and arm, bearing stress of the locking screw, printed-material allowables (across the layers about half of along the layers). A thin pin handle (dia 3.6) failed by a factor of 4.5 at the design torque; my enlarged oval post (7 x 9) on a paddle was rejected by the user as too big, so the original size was kept with light fillets only: **present the numbers and options, do not enlarge a reused part without asking** (options: print on its side, steel core pin, round post 5 to 6 mm). Round convex edges lightly (R1 to R1.5) and fillet inner corners; a rounded edge on the bed side starts as a 45 degree overhang in the first layers, so keep it small.
3. **Press-in or snap-in parts (bushes, grommets): design the snap, do not rely on friction.** Lead-in chamfer (undercut) at the entry, a groove on the circumference that takes the housing wall, barbs behind the wall with a catch face perpendicular to the axis, and a long soft spring (tongues 1.6 mm x 7.6 mm; a short stiff finger of 2.5 mm cannot flex 0.4 mm). **Walls of anything a hand can pull are >= 1.6 mm (4 perimeters) and there is no free-standing rib: the first version had 0.9 mm walls and a 1.7 x 0.9 mm rib and the user rejected it as too thin to print and sure to tear off. Check every slender feature twice: `thin_feature_check.py` (geometry) and a load-path calculation (pull, sideways pull, bending).** Compute: deflection, force, maximum strain (limit 2 % across the layers [?]), insertion and pull-out force (`analysis\bush_snap_check.py`). Give the housing a matching countersink so that the collar seats; the sweep must model the flexed state. Check that nothing blocks the flex (the cable must not occupy the space the tongue moves into).
4. **Soldering fixtures: as simple as possible.** One part, no lid. The part lies free and **uncompressed** over its whole length; a wall stops its functional end (here the needle tips, which fix the protrusion from the body) so that all parts of a set have the same reference. State what does not hold the part (here nothing pushes the needle forward: tweezers) instead of promising a clamp.
5. **Slice every printed part in the real Bambu Studio** (`bambu_slice_stl.py`), compare orientations when support is needed (body front up: no support in the counterbores) and read the support, bridge and floating-shell counts.
6. **Cable parts bought ready-made** (here the BNC-SMA lead): size the openings for the largest connector on the cable (SMA 9.24 mm across corners), not for the bare cable, and thread the cable through the housing in the assembly sweep.
7. **Thin and slender features, checked twice (user remark 2026-12-18)**: any wall, rib, tongue or relief that a hand can pull or bend must be >= 1.2 mm (1.6 mm when it carries load) and must not be a free-standing rib; slits >= 0.8 mm. Run `thin_feature_check.py` (geometry; it is in the builder as a gate) AND a load-path calculation, and look at a zoomed render. Report the findings on reused parts without changing them unasked (v0.5: done, pictures in `enclosure_v05\renders\thin_review_*.png`).
8. **Cable passages (user, 2026-12-18): the cable bush is a reference design** (`Mechanical_Hardware_Database\reference_designs\CABLE_BUSH_SNAP_IN.md`, generator `cable_bush.py`). v0.5 routes BOTH the RF lead and the 4-wire power cable through it and the lower hole is blind. Route the cables as real bent paths first (the J3 plug forced the rear exit behind it: shell +8.6 mm), then size the bush.
9. **Re-slice every changed part** and fix what the slicer adds (v0.5: guide-ledge taper); the own overhang screening is not enough.
10. **Consolidation of the v0.4 and v0.5 findings** is in `D:\Ansys_proj\Mechanical_Hardware_Database\case_studies\AUTOPROBE_ENCLOSURE_V04_LESSONS.md` and `AUTOPROBE_ENCLOSURE_V05_LESSONS.md` and in `MECHANICAL_DESIGN_RULES.md` section 9 items 10 to 23.

## Verification status

No print files or physical tests have been completed. The geometry checks are listed above and in the v0.4 README.
The KiCad 3D models assigned to D3 have different part names from its schematic value; do not assume their
dimensions or emission direction are accurate without verification.

The existing `..\..\cad\autoprobe_shell.FCStd` contains the reference STL and a PCB model, but they are not
positioned together: their saved global coordinates are separate. It is not evidence of an assembled fit.

## Lever-to-BNC locking (user idea 2026-12-18) - RESOLVED in v0.4

The lever ring already has one radial hole, dia 2.0, at Z 8.5 and 319 degrees about the BNC axis (the only void in the ring; `analysis\lever_ring_holes.py`). Dia 2.0 is the **M2.5 tap drill (2.05)**, so the socket is for an
**M2.5 x 3 DIN 913 set screw, hex 1.3 mm, cone point (TME `B2.5X3/BN24`, catalog `SET-M2.5-3-BN24`)**: the 2.25 mm wall (r 7.5..9.75) makes the tip end 0.49 mm inside the plug nut (r 7.24, datasheet nut dia 14.48). M2 (Conrad 888110 M2x5, TME `B2X3/BN24`) would not have thread engagement in dia 2.0, and M2x5 would be too long.
Self-tapping into the printed hole [?]. Tighten with the lever turned to about +20 degrees (key path free for -10..+45 degrees); the body pocket blocks the key at -15 degrees and beyond.

## Cable clip (added 2026-12-23)

The two cables (RF lead dia 2.7, LiYY dia 3.9) are bundled outside the enclosure by the printed two-cable clip. The user marked up DP-M-104-A (`diff-probe\cad\Probe_clip_update.png`: shorter, diagonally cut arms for a more compact clip) -> revision DP-M-104-B, **print 20 pieces**; the clip is the standard part for all AutoProbe-interface projects. **UPDATE 2026-12-23 21:30: superseded by DP-M-104-C** (user's red proposal `diff-probe\cad\Cable_clip-conception.png`: compact rounded two-curl clip 11.47 x 7.10 x 8 mm, snap class once = applied at most twice; the 20-clip plate is ready). Master files: `Autoprobe\autoprobe\cad\cable_clip\` (complete: README, MANIFEST, STL, drawing, print card, 3MF), reference design `Mechanical_Hardware_Database\reference_designs\CABLE_CLIP_TWO_CABLE_AUTOPROBE.md`. Index: `KnowledgeBase_sim_tools\catalog\AUTOPROBE_HARDWARE.md`.
