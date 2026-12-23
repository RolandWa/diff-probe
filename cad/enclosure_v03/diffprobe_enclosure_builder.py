"""diffprobe_enclosure_builder.py - diff-probe enclosure v0.3 rev D: SHORT, slim, rounded (oblate) snap-together housing (tray + cap) with a TILTED FLAT UNDERSIDE (the probe lies on the DUT PCB). The housing ends right behind the SMA jack flange; the screw-on SMA plug
of the RF lead and its nut are OUTSIDE; the front still ends at the input resistors R1 / R2 (J1 nose completely exposed); rear mount = printed dia 8 mm dial-indicator stem.

PURPOSE
    Parametric generator (manifold3d / trimesh / shapely) of the printable parts of the enclosure of the active differential probe PCB (kicad\\diff-probe.kicad_pcb), following the AutoProbe v0.5
    workflow (D:\\Ansys_proj\\Mechanical_Hardware_Database\\MECHANICAL_DESIGN_RULES.md sections 6, 8, 9). v0.3 = v0.2 + user requirements of 2026-12-23 (see ..\\DIFFPROBE_ENCLOSURE_REQUIREMENTS.md "v03"):
      * SHORT: rear wall (2.0 mm) between the SMA flange front face (x 175.5, mesh) and the plug nut front face (x 178.2): housing x 128.35 .. 177.75 (49.4 mm, v02 103 mm). The lead's SMA plug + nut are outside.
      * ROUNDED: cross-section = rounded rectangle (top corner radius RC_TOP, bottom RC_BOT) extruded along x, intersected with the plan outline (R4 corners): slim oblate "pill", 28.7 x 15.15 mm.
      * TRAY: floor, full-width lower body (below the seam), inset side walls + wings (the cap skirts overlap them), rear block with ONE top-open slot (SMA neck + LiYY cable drop in from above), PCB ledges,
        +x PCB stop blocks, front wing blocks + PCB slit, open front below the board, printed STEM (dia 8, lying, 16 mm).
      * CAP: plate with the sticker recess, curved shell tongues (6) with hooks, front wall behind the resistors, rear tab that closes the slot above the SMA neck, 4 PCB hold-down pillars.
      * REV D (2026-12-23 12:40): the underside is an inclined flat plane (DUT plane) anchored at the nose-tip bottom edge; its slope is computed from every B-side part (wedge_slope(): 0.334 = 18.45 deg, bound by C5 / C21 / the LED);\n        behind x 152.85 the flat rear bottom (z -11.0) stays above the plane; sloped floor 1.6 perpendicular; front block under the board removed; stem dia 8 x 10 mm (user answer); tongues 3 per side, width 7, from x 144.\n      * LiYY strain relief: NO bush. The 4-wire cable lies in the rear slot saddle (4.4 wide below the step), a cable tie around the jacket inside the wall is the anchor (tie ring is wider than the slot).
      * REV D + MARKS (2026-12-24 00:15): raised IN + / IN - letters (MARK_* constants, mark_geometry(), mark_polygons()) on the cap top in front of the sticker recess, over the Pad_P (y +1.27) / Pad_N (y -1.27) sides of J1; outward emboss only.
      * Cable clip DP-M-104-C (SHARED standard part, master in ...\\Autoprobe\\autoprobe\\cad\\cable_clip\\, compact rounded two-curl revision C of DP-M-104-A/B; snap class once): bundles RF lead + LiYY outside; imported, not redesigned here.
      * Coupons (plate 1): rear slot coupon, snap slabs, stem fit coupon; check models (PCB, keep-outs, J3 header and plug, SMA jack, the lead's SMA plug + sleeve, LED, cables, 8 mm wrench).
    Then: seated overlaps, assembly-sequence sweeps (assembly_sweep.py), LED line-of-sight rays, overhang screening, thin-feature gate (thin_feature_check.py) -> out\\checks.txt / checks.json.

USAGE
    cd ...\\diff-probe\\cad\\enclosure_v03 ; python -B diffprobe_enclosure_builder.py [--out out] [--no-thin] [--skip-sweeps]
    Environment: Python 3.12, numpy, scipy, trimesh, shapely, manifold3d; mech_cad_lib, assembly_sweep, printability_check, thin_feature_check from D:\\Ansys_proj\\Mechanical_Hardware_Database\\scripts
    (sys.path is set below). Inputs: out\\pcb_extract.json (extract_pcb.py), out\\models\\sma.stl (step_to_stl.py on the KiCad SMA_Amphenol_901-10511-3.stp). Outputs in <out>: <part>.stl (assembly
    pose), ref_*.stl (check models), print\\*.stl (print orientation), front_geometry.json, led_beam.json, checks.txt, checks.json. Exit 0 when all hard checks pass, else 1.
    Example: python -B diffprobe_enclosure_builder.py --no-thin   (about 2 min; expected last line "RESULT: PASS"; the full thin-feature gate takes about 20 min).

COORDINATES (mm)
    x = KiCad X, y = 98 - KiCad Y (Y up when the F.Cu side is viewed from the top, so Y and Z form a right-handed frame with Z up), z = height above the F.Cu surface (PCB occupies z -1.6 .. 0).
    "Top"/"label side" = F.Cu side (+z); "back" = B.Cu side (-z). The LED (B.Cu) and the nose pads (F.Cu) face -x ("front"); the SMA is at +x ("rear").
    Source tags: PCB = diff-probe.kicad_pcb; MODEL = KiCad 3D model / datasheet; DS = datasheet / vendor page; AP = AutoProbe project (v0.5); USER = requirement file; ASSUME = [?] to be confirmed.

STATUS
    2026-12-23 v0.3: NOT printed. Every fit value is an assumption until the coupons are printed. Changes state: writes only into --out.
"""
import argparse
import json
import math
import os
import sys

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold
from shapely.geometry import Point, Polygon, box as sbox
from shapely.ops import unary_union

sys.path.insert(0, r"D:\Ansys_proj\Mechanical_Hardware_Database\scripts")
import assembly_sweep as asw  # noqa: E402
import mech_cad_lib as mc  # noqa: E402
sys.path.insert(0, r"C:\Users\RWache\OneDrive - Rockwell Automation, Inc\Simulation tools\kicad_proj\diff-probe\Autoprobe\autoprobe\cad\cable_clip")   # shared master clip generator (DP-M-104-C)
import cable_clip as cclip  # noqa: E402
import printability_check as pc  # noqa: E402
import thin_feature_check as tf  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# ======================================================================================================================
# CONSTANTS
# ======================================================================================================================
Y0 = 98.0                 # PCB: KiCad Y of the board centre line (outline Y 87.75..108.25; SMA, J3, nose and LED are all on it); my y = Y0 - Y_kicad
PCB_T = 1.6               # PCB: board thickness (kicad_pcb setup)
Z_PCB_TOP, Z_PCB_BOT = 0.0, -1.6   # my frame: F.Cu surface = 0

# ---- heights of the components above their board surface (mm): MODEL = KiCad 3D models measured with gmsh, DS = vendor ----
H_SOT23_6 = 1.55          # MODEL SOT-23-6.step
H_SMB = 2.15              # MODEL D_SMB.step (D1, D2)
H_L0805 = 1.25            # MODEL L_0805_2012Metric.step (L1, L2)
H_TANT = 2.10             # MODEL CP_EIA-3528-21_Kemet-B.step (C3, C4)
H_0402C = 0.50            # MODEL C_0402_1005Metric.step
H_0402R = 0.50            # MODEL R_0402 is 0.35; 0.5 used for the keep-out
H_0306 = 0.60             # ASSUME [?]: C_0306 has no model in the KiCad install; 0.6 mm typical
H_LED = 1.40              # DS OptoSupply OSXX4008C1F 4.0 x 0.8 x 1.4 mm: height above the board 1.4 (emitting face towards -x per the footprint)
H_J3 = 6.8                # MODEL Molex CLIK-Mate 0470 header, board-normal extent from the pad plane (stp 0370 file, 4-circuit shape) [?]
J3_BODY = (160.2, 167.15, -6.0, 6.0)   # PCB footprint J3 fab outline X 160.2..167.15, Y 92..104 -> y -6..6 (x0, x1, y0, y1)
PLUG_L_OUT, PLUG_W, PLUG_H = 3.65, 12.0, 6.6   # DS 502439-0400 (RS/Arrow): 12.0 x 6.6, length 9.65 [?]; about 6.0 mm of it sits in the header, so 3.65 mm protrude (ASSUME)
PLUG_LEN = 9.65           # plug housing length (RS/Arrow) [?]
PLUG_Z_C = -(1.6 + 0.2 + H_J3 / 2.0 - 0.1)      # plug centre height: middle of the header body (-5.1)
LED_BOX = (136.6, 138.2, -2.0, 2.0)    # PCB footprint D3: pad X 136.61..138.21; 4.0 mm along y (DS)
LED_AXIS_Z = Z_PCB_BOT - H_LED / 2.0   # LED emitting-face centre height: -2.3
LED_FACE_X = 136.6                     # emitting face (lens bump on the -x side of the footprint, X 135.9..136.6)
LED_HALF_ANGLE = 60.0     # deg: viewing angle 120 degrees [DS, OptoSupply OSXX4008C1F series as listed by TME]; half-angle for the beam drawing / check

# ---- SMA J4 Amphenol 901-10511-3 (MODEL stp, read from out\models\sma.stl 2026-12-23: flange block y +-3.12 z +-2.78 to x 175.5; neck dia 5.35 x 175.5..178.0; thread dia 6.2 x 178.0..182.5; front face 183.2) ----
SMA_AXIS_X = 173.7106     # PCB J4 position X; model x = 9.5 sits here (KiCad offset -9.5, rot 180 about z, rotate x 90)
SMA_FLANGE_X = 175.5      # MODEL flange block front face (v02 used 175.3; the mesh says 175.5)
SMA_NECK_R = 2.68         # MODEL neck radius between the flange and the thread (x 175.5 .. 178.0)
SMA_FLANGE_HW, SMA_FLANGE_HZ = 3.12, 2.78   # MODEL flange block half width (y) and half height (z)
SMA_THREAD_X0 = 178.2     # MODEL thread region starts at x 178.0: the plug nut front face when fully screwed on (v02 value, kept)
SMA_NUT_AF = 8.0          # DS SMA plug nut 8 mm hex (5/16 in): corners 9.24 -> r 4.62 (AP: "8.00 mm wrench (drawing) = 9.24 across corners")
NUT_R = SMA_NUT_AF / math.sqrt(3.0)   # across-corners radius 4.62
SMA_PLUG_L = 12.0         # AP: SMA_L, length of the hex part of the lead's SMA plug [?] (Amphenol 095-850-249-018 outline drawing)
SLEEVE_D = 5.6            # AP: heat-shrink sleeve dia on the lead behind the SMA plug (drawing)
SLEEVE_LEN_DRAWING = 25.4 # AP: sleeve length (drawing 25.40 REF); outside the housing now: no effect on the housing length
RF_D = 2.7                # AP: RG-174 lead dia (BOM: Amphenol RF 095-850-249-018, RG-174)
CABLE_D = 3.9             # AP: HELU LiYY 4x0.14 (18003) dia
WIRES_D = 2.2             # bundle of the 4 loose cores (ASSUME [?])

# ---- housing ----
GAP = 0.2                 # fit gap between sliding parts (PETG; to be measured with the coupons)
W_IN = 21.1               # cavity inner width: PCB 20.5 + 0.3 per side
T_TRAY_WALL = 2.0         # tray side wall (holds the hook groove and the PCB ledge)
T_SKIRT = 1.6             # cap skirt / shell thickness = snap tongue thickness (4 perimeters)
T_PLATE = 1.6             # cap plate (label side)
T_FLOOR = 2.0             # tray floor: 2.0 so that the tie pocket under the LiYY (0.5 deep) leaves 1.5 (>= 1.2 thin-feature rule)
T_END_REAR = 2.0          # rear wall thickness (x): sits between the flange (175.5 + FLANGE_GAP) and the plug nut front face (178.2)
FLANGE_GAP = 0.25         # cavity rear face (rear wall inner face) behind the SMA flange front face
HW_IN = W_IN / 2.0                        # 10.55
HW_WALL = HW_IN + T_TRAY_WALL             # 12.55 tray side wall outer face (lap zone)
HW_SKIRT_IN = HW_WALL + GAP               # 12.75 skirt inner face
HW = HW_SKIRT_IN + T_SKIRT                # 14.35 housing half width (outer)
R_CORNER = 4.0            # plan-view corner radius of the housing (AutoProbe v0.5 style)
Z_CEIL = 2.95             # cavity ceiling: SMA neck top 2.68 + 0.27; SMB diodes 2.15 + 0.8 spare (v02 4.90 because the nut was inside)
Z_TOP = Z_CEIL + T_PLATE  # 4.55 label face
Z_WT_TOP = Z_CEIL - GAP   # 2.75 top of the tray wings / rear recess under the cap plate
CAB_Z = -6.9              # LiYY axis in the rear slot: its top (-4.95) clears the nut corners (r 4.62) + 0.33 so the cable can leave straight (nut turned any way)
Z_FT = CAB_Z - 2.1        # floor top -9.0 (cable bottom -8.85 + 0.15; J3 header bottom -8.4)
Z_BOT = Z_FT - T_FLOOR    # back face -10.6
RC_TOP = 5.0              # section corner radius at the label side (cap shell: inner radius RC_TOP - T_SKIRT)
RC_BOT = 4.0              # section corner radius at the back (tray)
Z_SEAM_C = Z_BOT + RC_BOT # 6.6 below: cap skirt lower edge -6.6 (= start of the straight side band)
Z_SEAM_T = Z_SEAM_C - GAP # -6.8: top of the full-width tray lower body
Z_SIDE_TOP = 1.0          # tray side wall top (above it the inset wall would be < 1.2 mm thick under the cap arc)
RAIL_Y = (8.95, HW_IN)    # PCB ledge on each side wall: y 8.95..10.55, top at z = -1.6

# ---- FRONT (user 2026-12-18 22:57, kept in v03: the housing ends at the input resistors R1 / R2, J1 pads completely exposed) ----
R_PAD_X = (128.506, 130.066)    # PCB: R1 / R2 pad extent in x (R_0402 at X 129.286, pads 0.54 wide at 128.776 / 129.796)
SHOULDER_X = 129.85             # PCB outline: the board shoulder (first width step, |y| 3.8 .. 8.55) is at X = 129.85
NOSE_X0 = 124.68                # PCB nose tip
YC = -0.03                      # nose centre line: KiCad Y 98.03 -> y -0.03
FRONT_CLEAR = 0.30              # clearance between the R pad rear edge and the centre wall face
X_FC = round(R_PAD_X[1] + FRONT_CLEAR, 2)   # 130.37: centre front face (behind the resistors)
X_FW = 128.35                   # wing front face: 0.16 in front of the R pad front edge 128.506; wing block thickness 1.4 (thin-feature gate at 0.16 mm pitch failed with 1.2)
WING_BACK = SHOULDER_X - 0.10   # 129.75: rear face of the tray wing blocks (0.10 in front of the shoulder)
NOTCH_HW = 4.1                  # half width of the centre notch (nose + fillet of the shoulder 3.8 + 0.3 clearance)
X_FI = 131.70                   # cavity front face: U1 / U2 pads start at X 131.80 (0.10 clearance); centre wall thickness X_FC .. X_FI = 1.33
SLIT_Z = (-1.75, 0.15)          # slit for the PCB (z -1.6 .. 0): 0.15 clearance above and below
CAPW_WING0 = WING_BACK + GAP    # cap front wall in the wings starts 0.2 behind the tray wing block

# ---- REAR (v03): SMA plug OUTSIDE; rear wall behind the flange; one top-open slot for the SMA neck and the LiYY ----
X_RI = round(SMA_FLANGE_X + FLANGE_GAP, 2)        # 175.75 rear wall inner face
X_RO = round(X_RI + T_END_REAR, 2)                # 177.75 rear wall outer face = housing rear end
NUT_CLEAR = SMA_THREAD_X0 - X_RO                  # 0.45: plug nut front face to the rear face (fully screwed on, model value [?])
SLOT_W = 5.85                                     # upper slot width: neck dia 5.36 + 0.49 (drops over the neck); top open
CAB_SLOT_W = 4.4                                  # lower slot width (cable dia 3.9 + 0.5); the cable-tie ring (about 6 wide) cannot pass it
Z_SLOT_STEP = -4.7                                # height of the step between the wide and the narrow part of the slot (cable top -4.95)
TAB_HW = 4.6                                      # half width of the cap tab that closes the slot above the neck (slot half width 2.93 + 1.67)
X_SLEEVE_END = SMA_THREAD_X0 + SMA_PLUG_L + SLEEVE_LEN_DRAWING   # 215.6: end of the lead's plug sleeve (outside)
NUT_X = (SMA_THREAD_X0, SMA_THREAD_X0 + SMA_PLUG_L)           # nut / hex part x range of the lead's plug
STOP_X = (174.0, X_RI + 0.01)   # +x PCB stop blocks behind the board rear edge (173.85, 0.15 gap); they merge with the rear wall (3.75 thick): 20 N insertion force and the stem root load path
STOP_Y = (5.6, HW_IN)           # stop block y range on each side (SMA flange / plug zone |y| < 4.7 stays free)
# LiYY strain relief: mini cable tie (band <= 1.8 wide x 0.5 thick [?]) around the jacket inside the wall; ring OD 4.9 > slot 4.4, head bears on the pads; the ring needs a pocket in the floor
TIE_POCKET_X = (X_RI - 3.25, X_RI - 1.4)   # 172.5 .. 174.35: tie ring zone (1.85 long for a 1.8 mm band)
TIE_POCKET_HW = 2.6       # pocket half width: ring OD 4.9 -> 2.45 + 0.15
TIE_POCKET_Z = CAB_Z - CABLE_D / 2 - 0.5 - 0.15   # pocket floor z -9.5: jacket bottom -8.85 - band 0.5 - 0.15 clearance
PAD_X0 = X_RI - 1.35      # 174.4: wall pads beside the slot (below the SMA flange): the tie head bears on them (pull-out load path, calc section 2)
PAD_Y = (2.3, STOP_Y[0])  # pad y range on each side: from just outside the jacket (r 1.95 + 0.35) to the stop blocks
PAD_Z_TOP = -3.4          # pad top: below the flange block bottom (z -2.78) by 0.6

# ---- printed stem at the REAR (user decision 2026-12-23: dia 8 h6 stem only; dovetail recorded, not built) ----
STEM_D = 8.0              # tunable stem dia (ISO 463 / DIN 878 stem 8 h6 = 8.000 / -0.009); fit coupon DP-M-109-D prints 7.8 / 7.9 / 8.0 / 8.1 [?]
STEM_Y = -9.0             # stem axis y: wrench head (r 7.3 about the SMA axis) clears the stem by 0.6; beside the cables
STEM_L = 10.0             # length of the cylindrical dia 8 part behind the root cone (user 2026-12-23: the stand has ONE 8 mm hole, depth 10 mm is fully enough); ISO 463 min straight stem 8.5 (dial 30) .. 15.5 (dial 80)
STEM_ROOT_R, STEM_ROOT_L = 4.8, 5.0   # conical root (collar / stop shoulder): r 4.8 at x X_RO - 2 blends to r 4.0 over 5 mm (3 mm of it behind the rear face); the dia 8 cylinder starts where the cone ends
STEM_FLAT_ANGLE = 45.0    # lower arc cut flat at the back face: print lying, no support
STEM_Z = Z_BOT + STEM_D / 2.0 * math.cos(math.radians(STEM_FLAT_ANGLE))   # axis z -7.77
STEM_OUT_MIN = 10.0       # minimum length of the dia 8 cylinder (user: hole depth 10 mm)
STEM_TIP_X = X_RO - 2.0 + STEM_ROOT_L + STEM_L   # x of the stem tip (X_RO + 13.0)

# ---- wrench / clip / snaps / label ----
WRENCH_R, WRENCH_ARM_T, WRENCH_THICK = 7.3, 2.9, 3.5   # 8 mm open-end wrench: head r 7.3, arm 2.9, thickness 3.5 (ASSUME [?])
# cable clip DP-M-104-C: all clip constants live in the shared master generator cable_clip.py (imported as cclip)
TONGUES = tuple((s, cx, 7.0) for s in (+1, -1) for cx in (147.5, 158.0, 168.5))   # curved shell tongues (side, centre x, width): 3 per side; the first starts at x 144 where the sloped underside is below the skirt edge z -7.0
SLIT_W = 0.8              # slit between tongues (rule: >= 0.8)
SLIT_Y0 = HW - RC_TOP     # 9.35: the slits start where the top arc starts (the plate stays whole); the tongue = skirt + quarter arc, root at the plate
HOOK_D = 0.4              # hook depth: crest 0.2 inside the tray wall surface (side gap GAP 0.2); the tongue only has to deflect HOOK_D - GAP = 0.2 to clear the groove (calcs section 1)
HOOK_PTS = [(0.0, -6.5), (-HOOK_D, -6.1), (-HOOK_D, -5.8), (0.0, -5.4)]   # hook polygon (dy from skirt inner face, z): 45 degree lead-in and return, crest 0.3 long, 0.5 above the skirt edge z -7.0
HOOK_CREST_Z = -5.95      # centre of the hook crest (load point of the tongue calculation)
GROOVE_CLEAR = 0.15       # groove = hook polygon offset by this (mitre)
LABEL_W, LABEL_L, LABEL_DEPTH, LABEL_R, LABEL_X0 = 12.6, 32.0, 0.2, 1.5, 140.0   # AutoProbe v0.5: Brother DK-22214 12 mm tape cut to 32 mm, recess 12.6 x 32.0 x 0.2, R1.5
PILLAR_D = 2.4            # cap hold-down pillar dia

# ---- raised input markings on the cap top (user 2026-12-24 00:15): "IN +" over the Pad_P side, "IN -" over the Pad_N side of J1 ----
# J1 pad P$1 = net /Pad_P at KiCad Y 96.73 -> y +1.27; pad P$2 = net /Pad_N at KiCad Y 99.27 -> y -1.27 (PCB file, nets 10 / 2) [V]
PAD_P_Y, PAD_N_Y = Y0 - 96.73, Y0 - 99.27    # mm: y of the two J1 pads in the housing frame (+1.27 / -1.27)
MARK_H = 0.6              # mm: height of the raised letters above the cap top face z = Z_TOP (user range 0.4 .. 0.6; 0.6 = exactly 3 layers of 0.2 mm, best legibility; 0.4 would save only 0.4 g of support, slicer test 2026-12-24)
MARK_STROKE = 0.8         # mm: stroke width of the letters (= 2 perimeters of the 0.4 mm nozzle; rule >= 0.8)
MARK_TEXT_H = 3.0         # mm: letter height (y extent of the I and N; the + / - signs are MARK_SIGN_L long)
MARK_SIGN_L = 2.2         # mm: length of the + and - strokes (centre line, flat caps), fits between N and the sticker recess
MARK_X0 = 131.7           # mm: x of the first letter's left edge: 1.33 behind the cap front face X_FC 130.37; the text ends 1.2 in front of the sticker recess (x 140)
MARK_GAP = 0.6            # mm: gap between the letters I and N
MARK_SPACE = 0.7          # mm: gap between N and the sign
MARK_N_W = 2.0            # mm: centre-line distance of the two vertical strokes of the N (inner gap 1.2)
MARK_Y = 2.5              # mm: |y| of the text centre line: the mark of each pad is on its own side, nearest letter edge at |y| 1.0 (the pad itself is at +-1.27); the two marks are 2.0 mm apart
MARK_Z0 = Z_TOP - 0.05    # mm: the letters start 0.05 below the top face so that they fuse with the plate (outward emboss only: nothing is cut)


# ======================================================================================================================
# helpers
# ======================================================================================================================
def bx(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def prism_x(pts_yz, x0, x1):
    """Polygon (or list of (y, z) points) extruded along x from x0 to x1."""
    return mc.extrude_x(Polygon(pts_yz), x0, x1)


def cyl_x(y, z, x0, x1, r, n=48):
    return Manifold.cylinder(x1 - x0, r, r, n).rotate([0, 90, 0]).translate([x0, y, z])


def tube_path(pts, r, n=24):
    """Cable as a chain of cylinders + spheres along the polyline pts [(x, y, z)]."""
    m = Manifold()
    for a, b in zip(pts[:-1], pts[1:]):
        m += mc.to_manifold(trimesh.creation.cylinder(radius=r, segment=[np.array(a, float), np.array(b, float)], sections=n))
        m += Manifold.sphere(r, n).translate(list(b))
    return m


def tm(m):
    return mc.to_trimesh(m)


def rrect_yz(hw, z_top, z_bot, r_top, r_bot, n=28):
    """Rounded rectangle in the (y, z) plane (half width hw, corner radii r_top / r_bot) as a shapely polygon, counter-clockwise."""
    pts = []
    for cy, cz, r, a0 in ((hw - r_bot, z_bot + r_bot, r_bot, -90.0), (hw - r_top, z_top - r_top, r_top, 0.0), (-(hw - r_top), z_top - r_top, r_top, 90.0), (-(hw - r_bot), z_bot + r_bot, r_bot, 180.0)):
        for i in range(n + 1):
            a = math.radians(a0 + 90.0 * i / n)
            pts.append((cy + r * math.cos(a), cz + r * math.sin(a)))
    return Polygon(pts)


PROF_ENV = rrect_yz(HW, Z_TOP, Z_BOT, RC_TOP, RC_BOT)                                   # outer section of the housing
PROF_CAPIN = rrect_yz(HW - T_SKIRT, Z_CEIL, Z_BOT - 6.0, RC_TOP - T_SKIRT, 0.5)         # inner face of the cap shell (plate 1.6, skirt 1.6)
PROF_WALL = rrect_yz(HW - T_SKIRT - GAP, Z_CEIL - GAP, Z_BOT - 6.0, RC_TOP - T_SKIRT - GAP, 0.5)   # tray wall / wing envelope under the cap shell (0.2 gap)


def env_solid(plan):
    """Housing envelope = section profile extruded along x, intersected with the plan outline (rounded corners)."""
    return prism_x(PROF_ENV, X_FW - 1.0, X_RO + 1.0) ^ mc.extrude(plan, Z_BOT - 1.0, Z_TOP + 1.0)


def load_pcb():
    return json.load(open(os.path.join(HERE, "out", "pcb_extract.json")))


def fp_boxes(pcb):
    """Keep-out boxes of every component from the PCB pads (x0, x1, y0, y1 in my frame) and the heights above its own board surface. Returns dict ref -> (side, box, height)."""
    out = {}
    for f in pcb["footprints"]:
        if not f["pads"] or f["ref"] in ("J1", "J3", "J4", "D3"):
            continue
        n = f["name"]
        if "SOT-23-6" in n:
            h = H_SOT23_6
        elif "D_SMB" in n:
            h = H_SMB
        elif "L_0805" in n:
            h = H_L0805
        elif "CP_EIA" in n:
            h = H_TANT
        elif "C_0306" in n:
            h = H_0306
        elif "C_0402" in n:
            h = H_0402C
        elif "R_0402" in n:
            h = H_0402R
        else:
            raise SystemExit("no height for footprint " + n)
        xs0 = min(p["cx"] - p["w"] / 2 for p in f["pads"]); xs1 = max(p["cx"] + p["w"] / 2 for p in f["pads"])
        ys0 = min(p["cy"] - p["h"] / 2 for p in f["pads"]); ys1 = max(p["cy"] + p["h"] / 2 for p in f["pads"])
        out[f["ref"]] = (f["side"], (xs0, xs1, Y0 - ys1, Y0 - ys0), h)
    return out


# ======================================================================================================================
# TILTED UNDERSIDE (v03-D): the probe is placed on the DUT PCB; the flat inclined underside is the reference plane (user 2026-12-23 12:40)
# ======================================================================================================================
UNDER_T = 1.6             # floor thickness measured perpendicular to the underside plane (4 perimeters)
UNDER_CLR = 0.2           # clearance between a B-side part and the floor top (mm)
LED_X_ENV = 135.9         # D3 lens bump front edge (footprint X 135.9 .. 136.6, PCB file); the D3 body starts at x 136.6
NOSE_STANDOFF = 0.0       # distance of the PCB nose-tip bottom edge ABOVE the plane (0 = the tip edge lies in the DUT plane; > 0 lowers the plane at the front and reduces the angle)


def prism_y(pts_xz, y0, y1):
    """Polygon given as (x, z) points extruded along y from y0 to y1 (profile of a wedge / floor seen from the side)."""
    poly = Polygon([(z, x) for x, z in pts_xz])
    return mc.poly_cs(poly).extrude(y1 - y0).transform([[0, 1, 0, 0], [0, 0, 1, y0], [1, 0, 0, 0]])


def wedge_slope(pcb=None):
    """Slope m = tan(theta) of the underside plane z = Z_PCB_BOT - NOSE_STANDOFF - m (x - NOSE_X0). The plane is anchored at the nose tip and must stay below every B-side part by
    UNDER_CLR + the floor thickness UNDER_T / cos(theta) (the plane falls towards +x, so the binding point of a part is its smallest x). Returns (m, list of (m_required, name, x0, z_bottom)),
    sorted by the requirement; the largest requirement (the binding part) sets the angle."""
    pcb = pcb or load_pcb()
    comps = fp_boxes(pcb)
    items = [(LED_X_ENV, Z_PCB_BOT - H_LED, "D3 LED lens"), (J3_BODY[0], Z_PCB_BOT - H_J3, "J3 header"), (J3_BODY[1], PLUG_Z_C - PLUG_H / 2.0, "J3 plug")]
    for ref, (side, (x0, x1, y0, y1), h) in comps.items():
        if side == "B":
            items.append((x0, Z_PCB_BOT - h, ref))
    m = 0.25
    for _ in range(8):
        tv = UNDER_T * math.sqrt(1.0 + m * m)
        req = sorted(((Z_PCB_BOT - NOSE_STANDOFF - zb + UNDER_CLR + tv) / (x0 - NOSE_X0), name, x0, zb) for (x0, zb, name) in items)
        m = max(r[0] for r in req)
    return m, sorted(req, reverse=True)


M_SLOPE, M_REQ = wedge_slope()
THETA = math.atan(M_SLOPE)                          # wedge angle (rad)
THETA_DEG = math.degrees(THETA)
TV = UNDER_T * math.sqrt(1.0 + M_SLOPE ** 2)        # vertical floor thickness (mm) = UNDER_T / cos(theta)
X_BOT_FLAT = NOSE_X0 + (Z_PCB_BOT - NOSE_STANDOFF - Z_BOT) / M_SLOPE          # x where the plane reaches the flat rear bottom z Z_BOT
X_FLOOR_FLAT = NOSE_X0 + (Z_PCB_BOT - NOSE_STANDOFF + TV - Z_FT) / M_SLOPE    # x where the sloped floor top (plane + TV) reaches the flat floor top Z_FT
X_RAIL0 = NOSE_X0 + (TV - NOSE_STANDOFF) / M_SLOPE   # first x where a PCB ledge (top z -1.6) is TV thick (vertical) above the plane


def plane_z(x):
    """Height z of the DUT plane (underside plane) at x in the housing frame."""
    return Z_PCB_BOT - NOSE_STANDOFF - M_SLOPE * (x - NOSE_X0)


def floor_top(x):
    """Top face of the floor: parallel to the plane (plane + TV) on the slope, flat Z_FT behind X_FLOOR_FLAT."""
    return max(plane_z(x) + TV, Z_FT)


def wedge_cutter():
    """Solid below the plane (removed from tray and cap): convex prism over the whole housing."""
    pts = []
    for x in (100.0, 230.0):
        for y in (-40.0, 40.0):
            pts += [(x, y, plane_z(x)), (x, y, plane_z(x) - 80.0)]
    return mc.hull_solid(pts)


def dut_frame(x, z):
    """Housing (x, z) -> DUT frame (s along the DUT plane, h above it): rotation by the wedge angle about y, origin at the nose-tip plane point (NOSE_X0, plane_z(NOSE_X0))."""
    dx, dz = x - NOSE_X0, z - plane_z(NOSE_X0)
    return dx * math.cos(THETA) - dz * math.sin(THETA), dx * math.sin(THETA) + dz * math.cos(THETA)


def front_geometry(pcb, comps):
    """Positions of R1, R2, J1 and the board shoulders taken from the PCB file, and the exposed PCB region (PCB outline minus the housing outline). Asserts the front constants."""
    fp = {f["ref"]: f for f in pcb["footprints"]}
    out = {}
    for ref in ("R1", "R2", "J1"):
        f = fp[ref]
        xs0 = min(p["cx"] - p["w"] / 2 for p in f["pads"]); xs1 = max(p["cx"] + p["w"] / 2 for p in f["pads"])
        ys0 = min(p["cy"] - p["h"] / 2 for p in f["pads"]); ys1 = max(p["cy"] + p["h"] / 2 for p in f["pads"])
        out[ref] = dict(kicad_at=f["at"], rot=f["rot"], side=f["side"], pad_x=[round(xs0, 3), round(xs1, 3)], pad_kicad_y=[round(ys0, 3), round(ys1, 3)], pad_y_my_frame=[round(Y0 - ys1, 3), round(Y0 - ys0, 3)])
    r_min = min(out["R1"]["pad_x"][0], out["R2"]["pad_x"][0])
    r_max = max(out["R1"]["pad_x"][1], out["R2"]["pad_x"][1])
    assert abs(r_min - R_PAD_X[0]) < 0.01 and abs(r_max - R_PAD_X[1]) < 0.01, "R pad extent differs from the constant R_PAD_X"
    poly = Polygon([(x, Y0 - y) for x, y in pcb["outline"]]).buffer(0)
    housing = outline_tray()
    exposed = poly.difference(housing)
    exposed = exposed.intersection(sbox(100, -30, 140, 30))
    sh = min(x for x, y in [(p[0], Y0 - p[1]) for p in pcb["outline"]] if abs(y - YC) > 3.7)
    assert abs(sh - SHOULDER_X) < 0.01, "shoulder x differs from SHOULDER_X"
    out["front_faces"] = dict(wing_front_x=X_FW, centre_face_x=X_FC, tray_wing_back_x=WING_BACK, cavity_front_x=X_FI, notch_half_width=NOTCH_HW, notch_centre_y=YC,
                              clearance_R_pad_rear_to_centre_face=round(X_FC - r_max, 3), wing_front_vs_R_pad_front=round(X_FW - r_min, 3), shoulder_x=SHOULDER_X,
                              clearance_wing_back_to_shoulder=round(SHOULDER_X - WING_BACK, 3), slit_z=list(SLIT_Z))
    out["exposed_region"] = dict(area_mm2=round(exposed.area, 2), bounds_xy=[round(v, 2) for v in exposed.bounds], x_from=NOSE_X0, nose_exposed_length_wings=round(X_FW - NOSE_X0, 2),
                                 nose_exposed_length_centre=round(X_FC - NOSE_X0, 2))
    return out, exposed


def build_refs(pcb, comps):
    """Check models in the final pose."""
    r = {}
    poly = Polygon([(x, Y0 - y) for x, y in pcb["outline"]])
    r["pcb"] = mc.extrude(poly, Z_PCB_BOT, Z_PCB_TOP)
    top, bot = Manifold(), Manifold()
    for ref, (side, (x0, x1, y0, y1), h) in comps.items():
        if side == "F":
            top += bx(x0, x1, y0, y1, Z_PCB_TOP, Z_PCB_TOP + h)
        else:
            bot += bx(x0, x1, y0, y1, Z_PCB_BOT - h, Z_PCB_BOT)
    r["comp_top"], r["comp_bot"] = top, bot
    r["j3"] = bx(J3_BODY[0], J3_BODY[1], J3_BODY[2], J3_BODY[3], Z_PCB_BOT - H_J3, Z_PCB_BOT)
    r["plug"] = bx(J3_BODY[1], J3_BODY[1] + PLUG_L_OUT, -PLUG_W / 2, PLUG_W / 2, PLUG_Z_C - PLUG_H / 2, PLUG_Z_C + PLUG_H / 2)
    r["led"] = bx(LED_BOX[0], LED_BOX[1], LED_BOX[2], LED_BOX[3], Z_PCB_BOT - H_LED, Z_PCB_BOT)
    r["j1"] = bx(126.2, 127.2, Y0 - 100.77, Y0 - 95.23, Z_PCB_TOP, Z_PCB_TOP + 0.1)       # card-edge pads (plating ~0.1)
    sma = trimesh.load(os.path.join(HERE, "out", "models", "sma.stl"))
    v = np.asarray(sma.vertices)
    w = np.column_stack([SMA_AXIS_X - (v[:, 0] - 9.5), (Y0 - 97.9868) + v[:, 2], v[:, 1]])   # model (x, y, z) -> my (x, y, z): offset -9.5, rotate x 90, footprint rot 180
    sm = trimesh.Trimesh(w, sma.faces, process=True)
    sm.fix_normals()
    r["sma"] = mc.to_manifold(sm)
    hexp = [(4.0, 2.31), (0.0, 4.62), (-4.0, 2.31), (-4.0, -2.31), (0.0, -4.62), (4.0, -2.31)]   # 8 mm hex nut, flats at y = +-4.0 (corners up / down: worst case)
    r["nut"] = prism_x(hexp, NUT_X[0], NUT_X[1])                                                 # solid keep-out of the nut / hex part
    plug = prism_x(hexp, NUT_X[0], NUT_X[1]) - cyl_x(0.0, 0.0, NUT_X[0] - 0.1, NUT_X[0] + 8.0, 3.3)   # coupling nut: hollow over the thread (thread major dia 6.35 + clearance), hex part 12 long (AP)
    plug += cyl_x(0.0, 0.0, NUT_X[1] - 0.01, X_SLEEVE_END, SLEEVE_D / 2, 32)                     # heat-shrink sleeve dia 5.6 behind the hex part (AP drawing)
    r["smaplug_body"] = plug                                                                     # plug + sleeve without the cable
    rf = tube_path([(X_SLEEVE_END - 1.0, 0, 0), (X_SLEEVE_END + 40.0, 0, 0)], RF_D / 2)           # RF lead: straight along the SMA axis, outside
    r["rf_lead"] = rf
    tie = cyl_x(0.0, CAB_Z, 172.6, 174.3, CABLE_D / 2 + 0.5) - cyl_x(0.0, CAB_Z, 172.5, 174.4, CABLE_D / 2)      # mini cable tie ring around the jacket (band 0.5 thick, 1.7 wide)
    tie += bx(172.6, 174.3, CABLE_D / 2 + 0.2, CABLE_D / 2 + 0.5 + 2.0, CAB_Z - 1.15, CAB_Z + 1.15)           # tie head turned to the +y side: bears on the pad face (x 174.4)
    r["tie"] = tie
    r["smaplug"] = plug + rf
    # open-end wrench seen along x: round head r 7.3, 3.5 thick, jaw slot opening DOWNWARDS (it is lowered onto the nut), handle up
    wx0 = NUT_X[0] + 2.0
    head = Polygon([(math.cos(a / 24 * 2 * math.pi) * WRENCH_R, math.sin(a / 24 * 2 * math.pi) * WRENCH_R) for a in range(24)]).union(sbox(-6.9, 0.0, 6.9, 100.0)).difference(sbox(-4.05, -8.0, 4.05, 4.8))
    r["wrench"] = mc.extrude_x(head, wx0, wx0 + WRENCH_THICK)
    return r


# ======================================================================================================================
# snap hook geometry
# ======================================================================================================================
def hook_poly(side):
    """Hook polygon (y, z) of one skirt in the SEATED pose (inner face of the skirt at |y| = HW_SKIRT_IN)."""
    return Polygon([(side * (HW_SKIRT_IN + dy), z) for dy, z in HOOK_PTS])


def groove_poly(side):
    """Groove (y, z) in the tray outer wall = hook polygon offset by GROOVE_CLEAR (mitre), clipped to the tray wall."""
    g = hook_poly(side).buffer(GROOVE_CLEAR, join_style=2, mitre_limit=3.0)
    clip = sbox(0.0, -30, HW_WALL + 0.05, 30) if side > 0 else sbox(-HW_WALL - 0.05, -30, 0.0, 30)
    return g.intersection(clip)


# ======================================================================================================================
# parts
# ======================================================================================================================
def free_pillar_spots(pcb, comps):
    """Hold-down pillar positions: grid search for 4 spots (dia PILLAR_D) on the F.Cu side that are >= 0.6 mm from every top-side pad box, J1, J4 and 0.8 mm inside the board outline,
    nearest to the targets (141, +-7.5), (160, 7.5), (164, -7.5). Returns [(x, y)]."""
    poly = Polygon([(x, Y0 - y) for x, y in pcb["outline"]])
    keep = [sbox(b[0] - 0.6, b[2] - 0.6, b[1] + 0.6, b[3] + 0.6) for (s, b, h) in comps.values() if s == "F"]
    for f in pcb["footprints"]:
        if f["ref"] in ("J1", "J4") and f["pads"]:
            xs0 = min(p["cx"] - p["w"] / 2 for p in f["pads"]); xs1 = max(p["cx"] + p["w"] / 2 for p in f["pads"])
            ys0 = min(p["cy"] - p["h"] / 2 for p in f["pads"]); ys1 = max(p["cy"] + p["h"] / 2 for p in f["pads"])
            keep.append(sbox(xs0 - 0.8, Y0 - ys1 - 0.8, xs1 + 0.8, Y0 - ys0 + 0.8))
    keep.append(sbox(168.0, -6.0, 175.0, 6.0))        # SMA legs / flange zone
    ok_area = poly.buffer(-(0.8 + PILLAR_D / 2)).difference(unary_union(keep).buffer(PILLAR_D / 2))
    spots = []
    for tx, ty in ((141.0, 7.5), (141.0, -7.5), (160.0, 7.5), (164.0, -7.5)):
        best = None
        for gx in np.arange(tx - 10, tx + 10.01, 0.25):
            for gy in np.arange(ty - 6, ty + 6.01, 0.25):
                if ok_area.contains(Point(gx, gy)):
                    d = math.hypot(gx - tx, gy - ty)
                    if best is None or d < best[0]:
                        best = (d, gx, gy)
        if best is None:
            raise SystemExit("no free pillar spot near (%.1f, %.1f)" % (tx, ty))
        spots.append((round(float(best[1]), 2), round(float(best[2]), 2)))
    return spots


def outline_body():
    """Plan outline of the housing: rectangle X_FW .. X_RO, y +-HW with R_CORNER corners (AutoProbe style)."""
    return sbox(X_FW, -HW, X_RO, HW).buffer(-R_CORNER, join_style=1).buffer(R_CORNER, join_style=1, quad_segs=16)


def outline_tray():
    """Plan outline with the centre notch (nose + resistors) cut from the front: wings keep the front face X_FW, the centre face is X_FC."""
    notch = sbox(X_FW - 3.0, YC - NOTCH_HW + 0.8, X_FC - 0.8, YC + NOTCH_HW - 0.8).buffer(0.8, quad_segs=8)
    return outline_body().difference(notch)


def stem_solid():
    """Printed stem: dia STEM_D lying along +x behind the rear wall at (y STEM_Y, z STEM_Z), conical root, lower arc cut flat at the back face (z = Z_BOT): prints lying, no support."""
    r1 = STEM_D / 2.0
    root = Manifold.cylinder(STEM_ROOT_L, STEM_ROOT_R, r1, 64).rotate([0, 90, 0]).translate([X_RO - 2.0, STEM_Y, STEM_Z])
    shaft = cyl_x(STEM_Y, STEM_Z, X_RO - 2.0 + STEM_ROOT_L - 0.01, STEM_TIP_X, r1, 64)
    return (root + shaft) ^ bx(X_RO - 3.0, STEM_TIP_X + 1.0, STEM_Y - 10.0, STEM_Y + 10.0, Z_BOT, Z_BOT + 30.0)


def rear_slot_cut():
    """Cutter of the rear slot (top open): wide part (SLOT_W) from the step up, narrow part (CAB_SLOT_W) with a round saddle bottom below the step."""
    c = bx(X_RI - 0.5, X_RO + 1.0, -SLOT_W / 2, SLOT_W / 2, Z_SLOT_STEP, Z_TOP + 1.0)
    c += bx(X_RI - 0.5, X_RO + 1.0, -CAB_SLOT_W / 2, CAB_SLOT_W / 2, CAB_Z, Z_SLOT_STEP + 0.01)
    c += cyl_x(0.0, CAB_Z, X_RI - 0.5, X_RO + 1.0, CAB_SLOT_W / 2)
    return c


def build_tray(stem=True):
    plan = outline_tray()
    E = env_solid(plan)
    lo = E ^ bx(X_FW - 2.0, X_RO + 2.0, -HW - 2.0, HW + 2.0, Z_BOT - 2.0, Z_SEAM_T)                    # full-width lower body (rounded back)
    up = prism_x(PROF_WALL, X_FW - 1.0, X_RI + 0.01) ^ mc.extrude(plan, Z_BOT - 2.0, Z_WT_TOP + 1.0)    # walls + wings + front body under the cap shell (inset, curved top); the lower end is trimmed by the plane / Z_BOT below
    rear = E ^ bx(X_RI, X_RO + 2.0, -HW - 2.0, HW + 2.0, Z_SEAM_T - 0.01, Z_TOP + 1.0)                  # full-height rear block (envelope profile)
    t = lo + up + rear
    t -= bx(X_RI - 0.01, X_RO + 2.0, -(TAB_HW + GAP), TAB_HW + GAP, Z_WT_TOP, Z_TOP + 1.0)             # recess for the cap tab above the slot
    floor_region = prism_y([(X_FI - 0.01, -30.0), (X_FI - 0.01, floor_top(X_FI)), (X_FLOOR_FLAT, Z_FT), (X_RI + 0.5, Z_FT), (X_RI + 0.5, -30.0)], -HW_IN - 1.0, HW_IN + 1.0)   # solid below the floor top (sloped, parallel to the plane, then flat)
    t -= bx(X_FI, X_RI, -HW_IN, HW_IN, -30.0, Z_TOP + 1.0) - floor_region                              # main cavity above the sloped floor
    t -= bx(WING_BACK, X_FI + 0.01, -HW_IN, HW_IN, SLIT_Z[0], Z_TOP + 1.0)                             # slit for the PCB + room for the cap front wall
    t -= bx(WING_BACK, X_FI + 0.01, -HW_IN, HW_IN, -30.0, SLIT_Z[0] + 0.01)                            # open front below the board between the wings and the cavity (the floor would be < 1.6 thick here)
    for s in (-1, 1):                                                                                    # side walls end at Z_SIDE_TOP (thin wedge above it, cap arc inside)
        y0, y1 = (HW_IN, HW + 1.0) if s > 0 else (-HW - 1.0, -HW_IN)
        t -= bx(WING_BACK, X_RI, y0, y1, Z_SIDE_TOP, Z_TOP + 1.0)
    rail_pts = [(X_RAIL0, Z_PCB_BOT), (172.0, Z_PCB_BOT), (172.0, Z_FT - 0.01), (X_FLOOR_FLAT, Z_FT - 0.01), (X_FLOOR_FLAT, plane_z(X_FLOOR_FLAT) - 0.5), (X_RAIL0, plane_z(X_RAIL0) - 0.5)]
    t += prism_y(rail_pts, -RAIL_Y[1], -RAIL_Y[0])                                                      # PCB ledges (top at z = -1.6), start where they are TV thick above the plane
    t += prism_y(rail_pts, RAIL_Y[0], RAIL_Y[1])
    for sgn in (-1, 1):                                                                                  # +x stop blocks behind the PCB rear edge, merged with the rear wall
        y0, y1 = (STOP_Y[0], STOP_Y[1]) if sgn > 0 else (-STOP_Y[1], -STOP_Y[0])
        t += bx(STOP_X[0], STOP_X[1], y0, y1, Z_FT - 0.01, -0.2)
        t += bx(PAD_X0, X_RI + 0.01, sgn * PAD_Y[0] if sgn > 0 else -PAD_Y[1], PAD_Y[1] if sgn > 0 else -PAD_Y[0], Z_FT - 0.01, PAD_Z_TOP)   # pads beside the slot
    t -= bx(TIE_POCKET_X[0], TIE_POCKET_X[1], -TIE_POCKET_HW, TIE_POCKET_HW, TIE_POCKET_Z, Z_FT + 0.01)   # tie ring pocket in the floor under the LiYY
    for s, cx, w in TONGUES:                                                                             # hook grooves
        t -= prism_x(groove_poly(s), cx - (w - 0.6) / 2 - 0.2, cx + (w - 0.6) / 2 + 0.2)
    t -= rear_slot_cut()
    t = t ^ bx(X_FW - 5.0, X_RO + 5.0, -HW - 5.0, HW + 5.0, Z_BOT, Z_TOP + 5.0)                          # nothing below the flat rear bottom
    t -= wedge_cutter()                                                                                  # nothing below the inclined DUT plane: the underside is the plane
    if stem:
        t += stem_solid()
    return t


def mark_geometry(sign, yc):
    """Stroke font for the text "IN <sign>" (sign '+' or '-') as a shapely polygon in the plan (x, y), reading along +x with +y up when the cap is seen from the top.
    Method: each letter = union of centre-line segments buffered by MARK_STROKE / 2 with flat caps (stroke width MARK_STROKE exactly); N = two verticals + one diagonal; I = one vertical.
    Returns (polygon, boxes) with boxes = {'I': bbox, 'N': bbox, 'sign': bbox} (x0, y0, x1, y1) for the drawing / the checks."""
    h = MARK_TEXT_H / 2.0
    s = MARK_STROKE / 2.0
    flat = dict(cap_style=2, join_style=2)
    from shapely.geometry import LineString
    xi = MARK_X0 + s                                     # I centre line
    xn0 = xi + s + MARK_GAP + s                          # N left vertical centre line
    xn1 = xn0 + MARK_N_W                                 # N right vertical centre line
    xs = xn1 + s + MARK_SPACE + MARK_SIGN_L / 2.0        # sign centre
    seg = lambda a, b: LineString([a, b]).buffer(s, **flat)
    letter_i = seg((xi, yc - h), (xi, yc + h))
    letter_n = unary_union([seg((xn0, yc - h), (xn0, yc + h)), seg((xn1, yc - h), (xn1, yc + h)), seg((xn0, yc + h), (xn1, yc - h))]).intersection(sbox(xn0 - s, yc - h, xn1 + s, yc + h))   # clip: the diagonal's flat caps must not overshoot the letter height
    parts = [seg((xs - MARK_SIGN_L / 2.0, yc), (xs + MARK_SIGN_L / 2.0, yc))]
    if sign == "+":
        parts.append(seg((xs, yc - MARK_SIGN_L / 2.0), (xs, yc + MARK_SIGN_L / 2.0)))
    sg = unary_union(parts)
    poly = unary_union([letter_i, letter_n, sg])
    return poly, {"I": letter_i.bounds, "N": letter_n.bounds, "sign": sg.bounds}


def mark_polygons():
    """The two marks: 'IN +' over the Pad_P side (y +MARK_Y) and 'IN -' over the Pad_N side (y -MARK_Y). Returns {'IN+': (poly, boxes), 'IN-': (poly, boxes)}."""
    return {"IN+": mark_geometry("+", +MARK_Y), "IN-": mark_geometry("-", -MARK_Y)}


def build_cap(pillar_spots, flexed=False):
    plan = outline_tray()
    Ec = env_solid(plan) ^ bx(X_FW - 2.0, X_RI - GAP, -HW - 2.0, HW + 2.0, Z_SEAM_C, Z_TOP + 1.0)
    c = Ec - prism_x(PROF_CAPIN, X_FW - 3.0, X_RO + 3.0)                                                 # shell: plate + top arcs + skirts
    c += env_solid(plan) ^ bx(X_RI - GAP - 0.01, X_RO + 1.0, -TAB_HW, TAB_HW, Z_CEIL, Z_TOP + 1.0)       # rear tab closes the slot above the neck
    z0, z1 = SLIT_Z[1], Z_CEIL + 0.01
    c += bx(CAPW_WING0, X_FI, -HW_IN, YC - NOTCH_HW, z0, z1)                       # front wall above the slit: wings
    c += bx(CAPW_WING0, X_FI, YC + NOTCH_HW, HW_IN, z0, z1)
    c += bx(X_FC, X_FI, YC - NOTCH_HW, YC + NOTCH_HW, z0, z1)                      # front wall above the slit: centre (behind the resistors)
    for s, cx, w in TONGUES:
        for sx in (-1, 1):                                                          # slits through the shell from the arc start down to the skirt edge: the tongue = skirt + quarter arc
            xa_ = cx + sx * w / 2
            y0, y1 = (SLIT_Y0, HW + 1.0) if s > 0 else (-HW - 1.0, -SLIT_Y0)
            c -= bx(min(xa_, xa_ + sx * SLIT_W), max(xa_, xa_ + sx * SLIT_W), y0, y1, Z_SEAM_C - 0.1, Z_TOP + 1.0)
        if not flexed:
            c += prism_x(hook_poly(s), cx - (w - 0.6) / 2, cx + (w - 0.6) / 2)
    for (x, y) in pillar_spots:
        c += mc.cyl(x, y, Z_PCB_TOP, Z_CEIL + 0.01, PILLAR_D / 2, 40)
    c -= wedge_cutter()                                                                                  # skirts end on the DUT plane at the front
    lab = Polygon(sbox(LABEL_X0 + LABEL_R, -LABEL_W / 2 + LABEL_R, LABEL_X0 + LABEL_L - LABEL_R, LABEL_W / 2 - LABEL_R).buffer(LABEL_R, quad_segs=12))
    c -= mc.extrude(lab, Z_TOP - LABEL_DEPTH, Z_TOP + 0.5)
    for key, (poly, _) in mark_polygons().items():                                                       # raised IN + / IN - letters on the top face (outward only)
        c += mc.extrude(poly, MARK_Z0, Z_TOP + MARK_H)
    return c


def build_cables():
    """LiYY: 4 loose cores (bundle dia WIRES_D) from the J3 plug rear down to the jacket start, jacket (dia CABLE_D) straight on the slot axis z CAB_Z to the outside."""
    x_p = J3_BODY[1] + PLUG_L_OUT
    x_j = 172.8
    wires = tube_path([(x_p + WIRES_D / 2 + 0.05, 0.0, PLUG_Z_C), (x_j, 0.0, CAB_Z)], WIRES_D / 2)
    jacket = tube_path([(x_j, 0.0, CAB_Z), (X_RO + 40.0, 0.0, CAB_Z)], CABLE_D / 2, 32)
    return jacket, wires


# ======================================================================================================================
# coupons (plate 1): rear slot, snap slabs, stem fit
# ======================================================================================================================
def build_coupon_slot():
    """Rear slot coupon (DP-M-106-C): the real rear wall patch (2.0 thick, 24 wide, 16 high) with the real slot profile (wide part, step, narrow part with the round saddle); lies flat. Test with the
    real LiYY cable (dia 3.9) and a cable tie around it (ring must not pass the narrow part), and with the SMA jack neck dia 5.36 (wide part)."""
    h = 16.0
    plate = bx(-12.0, 12.0, 0.0, h, 0.0, T_END_REAR)
    wide = bx(-SLOT_W / 2, SLOT_W / 2, h - 9.0, h + 1.0, -0.1, T_END_REAR + 0.1)
    narrow = bx(-CAB_SLOT_W / 2, CAB_SLOT_W / 2, 3.8, h - 8.9, -0.1, T_END_REAR + 0.1)
    saddle = Manifold.cylinder(T_END_REAR + 0.2, CAB_SLOT_W / 2, CAB_SLOT_W / 2, 64).translate([0.0, 3.8, -0.1])
    return plate - wide - narrow - saddle


def build_coupon_stem():
    """Stem fit coupon: four pegs lying along +x (dia 7.8 / 7.9 / 8.0 / 8.1, STEM_L long, lower arc cut flat like the real stem) on a 3 mm spine; test them in the user's magnetic stand clamp, then set STEM_D."""
    blk = bx(-3.0, 0.0, -26.0, 26.0, 0.0, 9.0)
    for i, d in enumerate((7.8, 7.9, 8.0, 8.1)):
        y = -19.5 + i * 13
        peg = cyl_x(y, d / 2.0 * math.cos(math.radians(STEM_FLAT_ANGLE)), -0.01, STEM_L, d / 2.0, 64) ^ bx(-1.0, STEM_L + 1.0, y - 6.0, y + 6.0, 0.0, 12.0)
        blk += peg
    return blk


def clip_profile(flexed=False):
    """Cable clip DP-M-104-C: profile and units from the SHARED master generator cable_clip.py (Autoprobe\\autoprobe\\cad\\cable_clip); (shapely geometry, [(cx, rb, d, phi_deg)])."""
    return cclip.clip_profile(flexed)


def build_clip(flexed=False):
    return mc.extrude(clip_profile(flexed)[0], 0.0, cclip.CLIP_H)

# ======================================================================================================================
# checks
# ======================================================================================================================
def solid_report(name, m, say):
    ok = m.is_watertight and len(m.split()) == 1
    say(mc.mesh_report(name, m) + " volume=%.0fmm3" % m.volume + ("" if ok else "   <-- FAIL not a single watertight solid"))
    return ok


def build_all(args, say):
    pcb = load_pcb()
    comps = fp_boxes(pcb)
    refs = build_refs(pcb, comps)
    fg, exposed = front_geometry(pcb, comps)
    json.dump(fg, open(os.path.join(args.out, "front_geometry.json"), "w"), indent=1)
    spots = free_pillar_spots(pcb, comps)
    d3 = [f for f in pcb["footprints"] if f["ref"] == "D3"][0]
    led = dict(ref="D3", part="OSM44008C1F (OptoSupply OSXX4008C1F series, white side-view LED, 4.0 x 0.8 x 1.4 mm [DS])", side=d3["side"], kicad_at=d3["at"], kicad_rot_deg=d3["rot"],
               my_frame_position=[d3["at"][0], Y0 - d3["at"][1], Z_PCB_BOT - H_LED / 2.0], pads=[[round(p["cx"], 3), round(Y0 - p["cy"], 3)] for p in d3["pads"]], fab_bbox_kicad=d3["fab"],
               emission="footprint: lens bump on the local +y side, which maps to board -x (towards J1 and the front); beam axis (-1, 0, 0) in my frame (confirmed by the user 2026-12-18 22:00)",
               viewing_angle_deg=2 * LED_HALF_ANGLE, half_angle_used_deg=LED_HALF_ANGLE)
    json.dump(led, open(os.path.join(args.out, "led_beam.json"), "w"), indent=1)
    say("LED D3 from the PCB: KiCad position (%.3f, %.3f), rotation %.0f deg, %s side; my frame x %.3f y %.3f z %.2f; beam axis -x, half angle %.0f deg" % (
        d3["at"][0], d3["at"][1], d3["rot"], d3["side"], led["my_frame_position"][0], led["my_frame_position"][1], led["my_frame_position"][2], LED_HALF_ANGLE))
    say("FRONT: R1 pads x %.3f..%.3f (KiCad Y %.3f..%.3f), R2 pads x %.3f..%.3f (KiCad Y %.3f..%.3f), J1 pads x %.3f..%.3f (KiCad Y %.3f..%.3f); shoulder x %.2f" % (
        *fg["R1"]["pad_x"], *fg["R1"]["pad_kicad_y"], *fg["R2"]["pad_x"], *fg["R2"]["pad_kicad_y"], *fg["J1"]["pad_x"], *fg["J1"]["pad_kicad_y"], SHOULDER_X))
    say("FRONT faces: wings x %.2f (R pad front edge %.3f), centre face x %.2f (clearance %.2f to the R pad rear edge %.3f), cavity front x %.2f; exposed PCB area %.1f mm2, nose exposed %.2f mm (wings) / %.2f mm (centre)" % (
        X_FW, R_PAD_X[0], X_FC, X_FC - R_PAD_X[1], R_PAD_X[1], X_FI, fg["exposed_region"]["area_mm2"], fg["exposed_region"]["nose_exposed_length_wings"], fg["exposed_region"]["nose_exposed_length_centre"]))
    say("hold-down pillar spots (x, y): %s" % spots)
    man = {"tray": build_tray(), "cap": build_cap(spots), "cap_f": build_cap(spots, flexed=True)}
    man["jacket"], man["wires"] = build_cables()
    man["coupon_slot"] = build_coupon_slot()
    man["coupon_stem"] = build_coupon_stem()
    man["clip"], man["clip_f"] = build_clip(), build_clip(flexed=True)
    return pcb, comps, refs, spots, man, fg, exposed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "out"))
    ap.add_argument("--no-thin", action="store_true")
    ap.add_argument("--skip-sweeps", action="store_true")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    log = []

    def say(s):
        log.append(s)
        print(s, flush=True)

    ok = True
    pcb, comps, refs, spots, man, fg, exposed = build_all(args, say)
    T = {k: tm(v) for k, v in man.items()}
    R = {k: tm(v) for k, v in refs.items()}
    for k in ("tray", "cap", "coupon_slot", "coupon_stem", "clip"):
        ok &= solid_report(k, T[k], say)
        T[k].export(os.path.join(args.out, k + ".stl"))
    for k in ("cap_f", "clip_f", "jacket", "wires"):
        T[k].export(os.path.join(args.out, k + ".stl"))
    for k, v in R.items():
        v.export(os.path.join(args.out, "ref_" + k + ".stl"))
    say("overall housing: X %.2f..%.2f (%.1f long), Y %.2f..%.2f (%.2f wide), Z %.2f..%.2f (%.2f mm total height); with the stem x to %.2f (%.1f long)" % (
        X_FW, X_RO, X_RO - X_FW, -HW, HW, 2 * HW, Z_BOT, Z_TOP, Z_TOP - Z_BOT, STEM_TIP_X, STEM_TIP_X - X_FW))
    P = {**T, **{"ref_" + k: v for k, v in R.items()}}

    import diffprobe_checks as dc    # sweeps, overlaps, rays, print screening, thin gate (separate file, same constants)
    ok &= dc.run_checks(sys.modules[__name__], args, say, P, spots)
    say("RESULT: " + ("PASS" if ok else "FAIL"))
    open(os.path.join(args.out, "checks.txt"), "w", encoding="utf-8").write("\n".join(log) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
