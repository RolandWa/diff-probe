"""diffprobe_enclosure_builder.py - diff-probe enclosure v0.1 (rear-exit revision, 2026-12-18 22:00): low, flat, snap-together housing (tray + cap), snap-in cable bush in the REAR wall, printed stem, cable clip, check models, sweeps and gates.

PURPOSE
    Parametric generator (manifold3d / trimesh / shapely) of the printable parts of the enclosure of the active differential probe PCB (kicad\\diff-probe.kicad_pcb), following the
    AutoProbe v0.5 workflow (D:\\Ansys_proj\\Mechanical_Hardware_Database\\MECHANICAL_DESIGN_RULES.md sections 6, 8, 9):
      * TRAY (back half, prints floor down): floor, end walls, side walls with PCB ledges, front port for the card-edge nose + one wide LED window below it (floor skewed, roof horizontal),
        rear U-notch for the SMA neck, +y rear cable bay with the bush hole + 60 degree countersink in the REAR wall, eight hook grooves, and the PRINTED STEM (dia 8, lying along +x behind the rear wall).
      * CAP (label half, prints label face down): 1.6 mm plate with the sticker recess, 4 PCB hold-down pillars, skirts that slide over the tray side walls; eight snap tongues
        (hook 0.4 mm, 45 degree flanks) click into the tray grooves. Snap-fits only: no screws, no inserts.
      * BUSH: one-cable snap-in cable bush derived from the reference design (reference_designs\\cable_bush\\cable_bush.py, Params) for the HELU LiYY 4x0.14 power cable (dia 3.9).
      * CLIP: snap-around cable clip for the RF cable (dia 2.7 assumed) and the 4-wire cable (dia 3.9).
      * Fit / snap / bush / stem coupons (plate 1) and check models (PCB, parts keep-outs, J3 header and plug, SMA mesh and plug + nut, LED, cables, 8 mm wrench).
    Then: seated overlaps, assembly-sequence sweeps (assembly_sweep.py), LED line-of-sight rays, overhang screening, thin-feature gate (thin_feature_check.py) -> out\\checks.txt / checks.json.

USAGE
    cd ...\\diff-probe\\cad\\enclosure_v01 ; python -B extract_pcb.py ; python -B diffprobe_enclosure_builder.py [--out out] [--no-thin] [--skip-sweeps]
    Environment: Python 3.12, numpy, scipy, trimesh, shapely, manifold3d, gmsh (STEP -> STL of the SMA model via step_to_stl.py); mech_cad_lib, assembly_sweep, printability_check, thin_feature_check
    and the cable_bush reference generator from D:\\Ansys_proj\\Mechanical_Hardware_Database (sys.path is set below).
    Inputs: out\\pcb_extract.json (extract_pcb.py), out\\models\\sma.stl (step_to_stl.py on the KiCad SMA_Amphenol_901-10511-3.stp). Outputs in <out>: <part>.stl (assembly pose), ref_*.stl (check models),
    print\\*.stl (print orientation), checks.txt, checks.json. Exit 0 when all hard checks pass, else 1. Runtime about 10 min with the thin-feature gate (--no-thin: about 3 min).

COORDINATES (mm)
    x = KiCad X, y = 98 - KiCad Y (Y up when the F.Cu side is viewed from the top, so Y and Z form a right-handed frame with Z up), z = height above the F.Cu surface (PCB occupies z -1.6 .. 0).
    "Top"/"label side" = F.Cu side (+z); "back" = B.Cu side (-z). The LED (B.Cu) and the nose pads (F.Cu) face -x ("front"); the SMA is at +x ("rear").
    Source tags: PCB = diff-probe.kicad_pcb; MODEL = KiCad 3D model / datasheet; DS = datasheet / vendor page; USER = requirement file; ASSUME = [?] to be confirmed.

STATUS
    2026-12-18 v0.1: NOT printed. Every fit value is an assumption until the coupons are printed. Changes state: writes only into --out.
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
sys.path.insert(0, r"D:\Ansys_proj\Mechanical_Hardware_Database\reference_designs\cable_bush")
import assembly_sweep as asw  # noqa: E402
import cable_bush as cb  # noqa: E402
import mech_cad_lib as mc  # noqa: E402
import printability_check as pc  # noqa: E402
import thin_feature_check as tf  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# ======================================================================================================================
# CONSTANTS
# ======================================================================================================================
Y0 = 98.0                 # PCB: KiCad Y of the board centre line (outline Y 87.75..108.25; SMA, J3, nose and LED are all on it); my y = Y0 - Y_kicad
PCB_T = 1.6               # PCB: board thickness (kicad_pcb setup)
Z_PCB_TOP, Z_PCB_BOT = 0.0, -1.6   # my frame: F.Cu surface = 0

# ---- heights of the components above their board surface (mm): MODEL = KiCad 3D models measured with gmsh (step_to_stl / scratch_step_bbox), DS = vendor ----
H_SOT23_6 = 1.55          # MODEL SOT-23-6.step
H_SMB = 2.15              # MODEL D_SMB.step (D1, D2)
H_L0805 = 1.25            # MODEL L_0805_2012Metric.step (L1, L2)
H_TANT = 2.10             # MODEL CP_EIA-3528-21_Kemet-B.step (C3, C4)
H_0402C = 0.50            # MODEL C_0402_1005Metric.step
H_0402R = 0.50            # MODEL R_0402 is 0.35; 0.5 used for the keep-out (assume the cap value for both)
H_0306 = 0.60             # ASSUME [?]: C_0306 has no model in the KiCad install; 0.6 mm typical
H_LED = 1.40              # DS OptoSupply OSXX4008C1F 4.0 x 0.8 x 1.4 mm (L x W x T): height above the board 1.4 (emitting face towards -x per the footprint)
H_J3 = 6.8                # MODEL Molex CLIK-Mate 0470 header, board-normal extent from the pad plane (stp 0370 file in kicad\packages3D, 4-circuit shape, offset/rotate of the footprint) [?]
J3_BODY = (160.2, 167.15, -6.0, 6.0)   # PCB footprint J3 fab outline X 160.2..167.15, Y 92..104 -> y -6..6 (x0, x1, y0, y1)
PLUG_L_OUT, PLUG_W, PLUG_H = 3.65, 12.0, 6.6   # DS 502439-0400 (RS/Arrow): 12.0 x 6.6, length 9.65 [?]; about 6.0 mm of it sits in the header, so 3.65 mm protrude (ASSUME)
PLUG_Z_C = -(1.6 + 0.2 + H_J3 / 2.0 - 0.1)      # plug centre height: middle of the header body
LED_BOX = (136.6, 138.2, -2.0, 2.0)    # PCB footprint D3: pad X 136.61..138.21; 4.0 mm along y (DS)
LED_AXIS_Z = Z_PCB_BOT - H_LED / 2.0   # LED emitting-face centre height: -2.3
LED_FACE_X = 136.6                     # emitting face (lens bump on the -x side of the footprint, X 135.9..136.6)

# ---- SMA J4 Amphenol 901-10511-3 (MODEL stp: axis along x, thread dia 6.35, flange dia 6.27) ----
SMA_AXIS_X = 173.7106     # PCB J4 position X; model x = 9.5 sits here (KiCad offset -9.5, rot 180 about z, rotate x 90)
SMA_FLANGE_X = 175.3      # flange front face (x of the model 7.9..9.5 after the transform: 173.71 + 1.6)
SMA_NECK_D = 5.3          # MODEL neck dia between flange and thread
SMA_THREAD_X0 = 178.2     # MODEL thread starts 5.0 mm before the front face (183.2): the plug nut must start here or beyond
SMA_NUT_AF = 8.0          # DS SMA plug nut 8 mm hex (5/16 in): corners 9.24 -> r 4.62 [?]

# ---- housing ----
GAP = 0.2                 # fit gap between sliding parts (PETG; PLA value + 0.05..0.1 per side [?], to be measured with the coupons)
CLEAR = 0.15              # clearance between a printed pocket and a part inside it (nominal, not a fit)
W_IN = 21.1               # cavity inner width: PCB 20.5 + 0.3 per side
T_TRAY_WALL = 2.0         # tray side wall (holds the hook groove, the PCB ledge and the bush hole)
T_SKIRT = 1.6             # cap skirt = snap tongue thickness (4 perimeters)
T_PLATE = 1.6             # cap plate (label side)
T_FLOOR = 2.0             # tray floor (stem boss root, bush rim notch)
T_END = 1.6               # front end wall
T_END_REAR = 2.5          # rear end wall: neck length 2.9 (flange face 175.3 .. thread 178.2) minus 0.4
NOSE_X0 = 124.68          # PCB nose tip
NOSE_GAP = 0.4            # nose tip to front wall inner face
X_FI = NOSE_X0 - NOSE_GAP                 # front wall inner face 124.28
X_FO = X_FI - T_END                       # front wall outer face 122.68
X_RI = SMA_FLANGE_X + 0.1                 # rear wall inner face (flange bears 0.1 away) 175.4
X_RO = X_RI + T_END_REAR                  # rear wall outer face 177.9 (< SMA_THREAD_X0 = 178.2: nut face stays free)
HW_IN = W_IN / 2.0                        # 10.55
HW_WALL = HW_IN + T_TRAY_WALL             # 12.55 tray side wall outer face
HW_SKIRT_IN = HW_WALL + GAP               # 12.75 skirt inner face
HW = HW_SKIRT_IN + T_SKIRT                # 14.35 housing half width (outer)
# rear cable bay on the +y side (user answers 2026-12-18 ~22:00: both cables leave at the rear): the cavity is wider on +y from x X_BAY0 so that the bush tube (dia 7.5, 9.2 long, axis along x at y BUSH_Y) fits beside the J3 plug
BAY_Y_IN = 15.0           # bay inner half width on +y (tube y 7.25..14.75 + 0.25)
X_STEP = 160.5            # x where the bay outline starts (step wall x X_STEP .. X_BAY0)
X_BAY0 = 162.5            # bay cavity starts here (step wall 2.0 thick; the +y skirt A ends at 160.3)
HW_BAY_WALL = BAY_Y_IN + T_TRAY_WALL      # 17.0 bay tray wall outer face
HW_BAY_SKIRT_IN = HW_BAY_WALL + GAP       # 17.2
HW_BAY = HW_BAY_SKIRT_IN + T_SKIRT        # 18.8 outer half width on +y in the bay
Z_CEIL = 3.4              # cavity ceiling: SMA flange top 3.14 + 0.26
Z_TOP = Z_CEIL + T_PLATE  # 5.0 label face
Z_WT = Z_CEIL - GAP       # tray wall top 3.2
CAV_B = 8.0               # B-side cavity depth: J3 header 6.8 + 1.2 and the 7.5 mm bush tube + 0.5
Z_FT = Z_PCB_BOT - CAV_B  # floor top -9.6
Z_BOT = Z_FT - T_FLOOR    # back face -11.6
RAIL_Y = (8.95, HW_IN)    # PCB ledge on each side wall: y 8.95..10.55, top at z = -1.6
RAIL_X = (126.0, 172.0)   # -y ledge x range; the +y ledge ends at the step wall (x X_STEP)
# snap tongues: (side, centre x, width): +y side A segment (x 126.7 .. 162.8), +y bay segment B (x 165.2 .. 173.9), -y side full length; corner radius 4 leaves x 126.7 .. 173.9 for the skirts
TONGUES = ((+1, 131.0, 9.0), (+1, 143.0, 9.0), (+1, 155.0, 9.0), (+1, 167.0, 9.0), (-1, 131.0, 9.0), (-1, 143.0, 9.0), (-1, 155.0, 9.0), (-1, 167.0, 9.0))
TONGUE_W = 9.0            # standard tongue width (the bay tongue is 6.5)
SLIT_W = 0.8              # slit between tongues (rule: >= 0.8)
HOOK_D = 0.4              # hook depth (snap deflection y)
HOOK_PTS = [(0.0, -9.3), (-HOOK_D, -8.9), (-HOOK_D, -8.6), (0.0, -8.2)]   # hook polygon (dy from skirt inner face, z): 45 degree lead-in (down) and 45 degree return (up), crest 0.3
GROOVE_CLEAR = 0.15       # groove = hook polygon offset by this (mitre)
LABEL_W, LABEL_L, LABEL_DEPTH, LABEL_R, LABEL_X0 = 12.6, 32.0, 0.2, 1.5, 134.0   # as AutoProbe v0.5: Brother DK-22214 12 mm tape cut to 32 mm, recess 12.6 x 32.0 x 0.2, corner R1.5 (depth [?])
R_CORNER = 4.0            # plan-view corner radius of the housing (AutoProbe v0.5 style: large corner radii)
PILLAR_D = 2.4            # cap hold-down pillar dia
PORT_PTS = [(-5.0, -3.3), (5.0, -3.3), (5.0, -0.8), (2.5, 1.7), (-2.5, 1.7), (-5.0, -0.8)]   # front port (y, z): 10 wide, 5 tall, 45 degree top corners (no 10 mm bridge)
LED_HALF_ANGLE = 60.0     # deg: viewing angle 120 degrees [DS, OptoSupply OSXX4008C1F series as listed by TME]; half-angle used for the window check and the beam drawing
LED_WIN_HW, LED_WIN_Z = 8.5, (-8.4, -4.8)   # one wide LED window in the front wall BELOW the card-edge port: y +-8.5, z -8.4..-4.8 (webs: 1.5 to the port, 1.2 to the floor); skewed towards the LED
NOTCH_W, NOTCH_ZC = 5.8, -1.0   # rear U-notch for the SMA neck (neck 5.3 + 0.25 per side; round bottom centre z -1.0 covers axis heights 0 .. -0.8)

# ---- cable bush (one cable, derived from cable_bush.Params): REAR wall, axis along x ----
BUSH_Y, BUSH_Z = 11.0, Z_PCB_BOT - CAV_B / 2.0     # bush axis in the rear wall: y +11.0 (tube y 7.25..14.75, 1.25 mm beside the J3 plug side y 6.0; relief edge 7.25 clears a 3 mm wrench arm at y 7.0), z -5.6
CABLE_D = 3.9             # HELU LiYY 4x0.14 jacket (AutoProbe BOM: dia 3.9)
RF_D = 2.7                # ASSUME [?]: the external SMA cable is RG-174 class (AutoProbe BOM: Amphenol 095-850-249-018, RG-174 dia 2.7); a thicker cable only changes the clip
WIRES_D = 2.2             # bundle of the 4 loose cores (ASSUME [?]: 4 x 0.14 mm2 cores, about 1.0 mm each, twisted)

# ---- printed stem at the REAR (user answers 2026-12-18 ~22:00): dia 8 mm round stem lying along +x, integral with the tray, below / beside the SMA nut ----
STEM_D = 8.0              # tunable stem dia (dial-indicator stems are dia 8 h6); fit coupon DP-M-109-A prints 7.8 / 7.9 / 8.0 / 8.1 [?]
STEM_Y = -10.0            # stem axis y: opposite side of the bush; distance to the SMA axis sqrt(10^2 + 8.77^2) = 13.3, minus r 4.0 = 9.3 > wrench radius 8.0
STEM_L = 26.0             # stem length behind the rear wall (>= 20 required)
STEM_ROOT_R, STEM_ROOT_L = 4.8, 7.0   # conical root: r 4.8 at the wall blends to r 4.0 over 7 mm
STEM_FLAT_ANGLE = 45.0    # the lower arc of the stem (within this angle of the bottom) is cut off flat at the back face: no overhang > 45 degrees, no support (print lying along x)
STEM_Z = Z_BOT + STEM_D / 2.0 * math.cos(math.radians(STEM_FLAT_ANGLE))   # stem axis height: flat at z = Z_BOT (-11.6) -> axis z -8.77
STEM_OUT_MIN = 20.0       # USER: stem length outside the housing >= 20

# ---- nut / wrench / clip ----
NUT_R = SMA_NUT_AF / math.sqrt(3.0)   # across-corners radius 4.62
NUT_X = (SMA_THREAD_X0, SMA_THREAD_X0 + 8.0)   # nut x range (ASSUME [?]: 8 mm long)
WRENCH_R = 8.0            # radius of the free zone round the SMA axis for an 8 mm open-end wrench head (ASSUME [?]); nothing printed may enter it behind x 177.9
WRENCH_ARM_T, WRENCH_THICK = 2.9, 3.5   # wrench arm thickness (y, 4.05 .. 6.9) and head thickness (x): ASSUME [?]
WRENCH_ZONE_X1 = 190.0    # free zone ends here (nut 178.2 .. 186.2 + plug body)
CLIP_H = 8.0              # cable clip width along the cables
CLIP_WALL = 1.6           # cable clip wall (4 perimeters)
CLIP_ARM = 8.0            # clip arm length (snap tongue a): strain 0.56 % vs 1.0 % (frequent, in the layer plane)
CLIP_SLOT_LESS = 0.3      # slot width = cable dia - 0.3 (interference 0.15 per arm to be passed)
CLIP_BORE_PLUS = 0.2      # clip bore = cable dia + 0.2

# ======================================================================================================================
# helpers
# ======================================================================================================================
def bx(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def prism_x(pts_yz, x0, x1):
    """Polygon given as (y, z) points extruded along x from x0 to x1."""
    return mc.extrude_x(Polygon(pts_yz), x0, x1)


def cyl_y(x, z, y0, y1, r, n=64):
    """Cylinder with its axis along y between y0 and y1 at (x, z)."""
    return Manifold.cylinder(y1 - y0, r, r, n).rotate([-90, 0, 0]).translate([x, y0, z])


def cyl_x(y, z, x0, x1, r, n=48):
    return Manifold.cylinder(x1 - x0, r, r, n).rotate([0, 90, 0]).translate([x0, y, z])


def tm(m):
    return mc.to_trimesh(m)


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
    r["j1"] = bx(126.2, 127.2, Y0 - 100.77, Y0 - 95.23, Z_PCB_TOP, Z_PCB_TOP + 0.1)       # card-edge pads (plating thickness ~0.1)
    sma = trimesh.load(os.path.join(HERE, "out", "models", "sma.stl"))
    v = np.asarray(sma.vertices)
    w = np.column_stack([SMA_AXIS_X - (v[:, 0] - 9.5), (Y0 - 97.9868) + v[:, 2], v[:, 1]])   # model (x, y, z) -> my (x, y, z): offset -9.5, rotate x 90, footprint rot 180
    sm = trimesh.Trimesh(w, sma.faces, process=True)
    sm.fix_normals()
    r["sma"] = mc.to_manifold(sm)
    hexp = [(4.0, 2.31), (0.0, 4.62), (-4.0, 2.31), (-4.0, -2.31), (0.0, -4.62), (4.0, -2.31)]   # 8 mm hex nut, flats at y = +-4.0 (corners up / down)
    r["nut"] = prism_x(hexp, NUT_X[0], NUT_X[1])                                                 # solid keep-out of the nut
    r["smaplug"] = prism_x(hexp, NUT_X[0], NUT_X[1]) - cyl_x(0.0, 0.0, NUT_X[0] - 0.1, NUT_X[1] + 0.1, 3.3)   # coupling nut (hollow, thread major dia 6.35 + clearance) ...
    r["smaplug"] += cyl_x(0.0, 0.0, NUT_X[1] - 0.5, NUT_X[1] + 7.0, 3.8) - cyl_x(0.0, 0.0, NUT_X[1] - 0.6, NUT_X[1] + 7.1, 3.3)   # ... plug body behind it (ASSUME [?]: dia 7.6)
    r["smaplug"] += cyl_x(0.0, 0.0, NUT_X[1] + 6.9, NUT_X[1] + 60.0, RF_D / 2, 24)               # the RF cable (dia RF_D) running back along x
    zone = Manifold.cylinder(WRENCH_ZONE_X1 - NUT_X[0], WRENCH_R, WRENCH_R, 64).rotate([0, 90, 0]).translate([NUT_X[0], 0, 0])
    r["wrench_zone"] = zone                                                                      # free zone r 8 round the SMA axis, x 178.2 .. WRENCH_ZONE_X1
    # open-end wrench seen from the SMA axis: round head r 7.3, 3.5 thick, jaw slot opening DOWNWARDS (towards the nut it is lowered onto, closed end up), handle up
    wx0 = NUT_X[0] + 2.0
    head = Polygon([(math.cos(a / 24 * 2 * math.pi) * 7.3, math.sin(a / 24 * 2 * math.pi) * 7.3) for a in range(24)]).union(sbox(-6.9, 0.0, 6.9, 100.0)).difference(sbox(-4.05, -8.0, 4.05, 4.8))
    r["wrench"] = mc.extrude_x(head, wx0, wx0 + WRENCH_THICK)
    return r


# ======================================================================================================================
# snap hook geometry
# ======================================================================================================================
def hook_poly(side, hw_skirt_in=HW_SKIRT_IN):
    """Hook polygon (y, z) of one skirt on the +y (side=+1) or -y side in the SEATED pose (inner face of the skirt at |y| = hw_skirt_in)."""
    return Polygon([(side * (hw_skirt_in + dy), z) for dy, z in HOOK_PTS])


def groove_poly(side, hw_skirt_in=HW_SKIRT_IN, hw_wall=HW_WALL):
    """Groove (y, z) in the tray outer wall = hook polygon offset by GROOVE_CLEAR (mitre), clipped to the tray wall (|y| <= hw_wall + 0.05)."""
    g = hook_poly(side, hw_skirt_in).buffer(GROOVE_CLEAR, join_style=2, mitre_limit=3.0)
    clip = sbox(0.0, -30, hw_wall + 0.05, 30) if side > 0 else sbox(-hw_wall - 0.05, -30, 0.0, 30)
    return g.intersection(clip)

# ======================================================================================================================
# parts
# ======================================================================================================================
def free_pillar_spots(pcb, comps):
    """Hold-down pillar positions: grid search for 4 spots (dia PILLAR_D) on the F.Cu side that are >= 0.6 mm from every top-side pad box, J1, J4 and 0.8 mm inside the board outline,
    nearest to the targets (141, +-7.5) and (164, +-7.5) (the front 15 mm of the board carries parts everywhere; the nose is held by the ledges and the front wall). Returns [(x, y)]."""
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


def bush_params():
    """One-cable bush derived from cable_bush.Params: wall of the housing 2.0, bore 4.3 (3.9 + 0.4), tube wall 1.6, no slit, 3 tongues + 3 posts with 22 degree slits (axial slit >= 0.8 at the bore)."""
    p = cb.Params(wall_t=T_END_REAR, hole_d=7.6, wall=1.6, bore_d=4.3, tube_l=9.2, lobe_d=4.3, lobe_dx=0.0, cable_x=(0.0,), cable_d=(CABLE_D,), slit_x=0.0, slit_w=0.0,
                  layout=(("T", 43.0), ("P", 33.0), ("T", 43.0), ("P", 33.0), ("T", 43.0), ("P", 33.0)), gap_deg=22.0, relief_l=12.0)
    return p


def build_bush_local(p, flexed=False):
    """cable_bush.build_bush with the slit guarded (slit_w = 0: no slit). Local frame: axis z, z = 0 at the outer wall face, tube towards -z, relief towards +z."""
    r_tube, r_hole = p.shaft_d / 2, p.hole_d / 2
    r_barb = r_tube if flexed else p.crest_d / 2
    r_fb = p.bore_d / 2
    z_catch = -p.groove_w
    z_free = z_catch - p.tube_l
    z_c0 = p.collar_t
    z_top = z_c0 + p.relief_l
    csk_r = p.collar_d / 2 - r_tube
    csk_z = csk_r * math.tan(math.radians(60))
    pts = [(r_fb, z_free), (r_tube - p.lead, z_free), (r_tube, z_free + p.lead), (r_tube, z_catch - p.barb_rise), (r_barb, z_catch), (r_tube, z_catch),
           (r_tube, -csk_z), (p.collar_d / 2, 0.0), (p.collar_d / 2, z_c0), (r_fb, z_c0)]
    bush = Manifold.revolve(CrossSection([pts]), 64)
    r_lobe = p.lobe_d / 2
    relief = cb._relief(z_c0 - 0.001, z_top, 0.0, p.collar_d / 2, p.lobe_dx, r_lobe + p.wall, 28)
    relief -= cb._relief(z_c0 - 0.01, z_top + 0.1, 0.0, r_fb, p.lobe_dx, r_lobe, 28)
    bush += relief
    z_root = z_free + p.wall
    roof = Manifold.revolve(CrossSection([[(r_fb - 0.05, z_catch), (r_tube + 0.05, z_catch), (r_tube + 0.05, -csk_z - 0.05), (r_tube, -csk_z),
                                           (r_fb - 0.05, -csk_z + (r_tube - r_fb + 0.05) * math.tan(math.radians(p.roof_deg)))]]), 64)
    a, tongues, posts, slits = 0.0, [], [], []
    for kind, w in p.layout:
        (tongues if kind == "T" else posts).append((a, a + w))
        slits.append((a + w, a + w + p.gap_deg))
        a += w + p.gap_deg
    for s0, s1 in slits:
        bush -= cb._wedge(s0, s1, z_root, z_catch + 0.01, r_fb - 0.05, r_hole + 1.0)
    for t0, t1 in tongues:
        bush -= cb._wedge(t0 - p.gap_deg, t1 + p.gap_deg, z_catch, p.window_cap, r_fb - 0.05, r_tube + 0.05) ^ roof
    if not flexed:
        for p0, p1 in posts:
            bush -= cb._wedge(p0, p1, z_catch - p.barb_rise - 0.01, z_catch + 0.01, r_tube + 0.005, r_hole + 1.0)
    return bush


def bush_to_world(m_local):
    """Local bush (axis z) -> world: local z -> +x (outwards through the REAR wall), local x -> +y, local y -> +z; origin at the outer face x = X_RO at (y BUSH_Y, z BUSH_Z). Cyclic permutation, det +1."""
    return m_local.transform([[0, 0, 1, X_RO], [1, 0, 0, BUSH_Y], [0, 1, 0, BUSH_Z]])


def outline_poly():
    """Plan outline: main rectangle x X_FO..X_RO, y +-HW, plus the +y rear cable bay (x X_STEP.., y to HW_BAY); convex corners R_CORNER (AutoProbe v0.5 style)."""
    u = unary_union([sbox(X_FO, -HW, X_RO, HW), sbox(X_STEP, 0.0, X_RO, HW_BAY)])
    return u.buffer(-R_CORNER, join_style=1).buffer(R_CORNER, join_style=1, quad_segs=16)


def tongue_side(side, cx):
    """(hw_skirt_in, hw_wall) of the tongue at x = cx on the given side (the +y bay has its own wall)."""
    if side > 0 and cx >= X_BAY0:
        return HW_BAY_SKIRT_IN, HW_BAY_WALL
    return HW_SKIRT_IN, HW_WALL


def stem_solid():
    """Printed stem: dia STEM_D lying along +x behind the rear wall at (y STEM_Y, z STEM_Z), conical root r STEM_ROOT_R -> STEM_D/2 over STEM_ROOT_L, lower arc cut flat at the back face (z = Z_BOT): prints lying, no support."""
    r1 = STEM_D / 2.0
    root = Manifold.cylinder(STEM_ROOT_L, STEM_ROOT_R, r1, 64).rotate([0, 90, 0]).translate([X_RO - 1.0, STEM_Y, STEM_Z])
    shaft = cyl_x(STEM_Y, STEM_Z, X_RO - 1.0 + STEM_ROOT_L - 0.01, X_RO + STEM_L, r1, 64)
    return (root + shaft) ^ bx(X_RO - 2.0, X_RO + STEM_L + 1.0, STEM_Y - 10.0, STEM_Y + 10.0, Z_BOT, Z_BOT + 30.0)


def build_tray(pillar_spots, bush_p):
    t = mc.extrude(outline_poly(), Z_BOT, Z_WT)
    t -= bx(X_FI, X_RI, -HW_IN, HW_IN, Z_FT, Z_WT + 1)                                  # main cavity
    t -= bx(X_BAY0, X_RI, HW_IN - 0.01, BAY_Y_IN, Z_FT, Z_WT + 1)                       # +y rear bay cavity (bush tube beside the J3 plug)
    # skirt recesses outside the walls (end walls and floor rim stay full width); the step wall (x X_STEP .. X_BAY0) stays solid
    t -= bx(X_FI, X_RI, -HW - 1, -HW_WALL, Z_FT, Z_WT + 1)
    t -= bx(X_FI, X_STEP, HW_WALL, HW + 1, Z_FT, Z_WT + 1)
    t -= bx(X_STEP, X_RI, HW_BAY_WALL, HW_BAY + 1, Z_FT, Z_WT + 1)
    # wall top outer chamfer (lead-in for the cap): 0.6 x 0.6, 45 degrees
    for s, x0, x1, hw in ((-1, X_FI, X_RI, HW_WALL), (1, X_FI, X_STEP, HW_WALL), (1, X_STEP, X_RI, HW_BAY_WALL)):
        ch = Polygon([(s * (hw + 0.01), Z_WT - 0.6), (s * (hw + 0.01), Z_WT + 0.01), (s * (hw - 0.61), Z_WT + 0.01)])
        t -= prism_x(ch, x0, x1)
    # PCB ledges (top at z = -1.6); the +y ledge ends at the step wall
    t += bx(RAIL_X[0], RAIL_X[1], -RAIL_Y[1], -RAIL_Y[0], Z_FT - 0.01, Z_PCB_BOT)
    t += bx(RAIL_X[0], X_STEP + 0.5, RAIL_Y[0], RAIL_Y[1], Z_FT - 0.01, Z_PCB_BOT)
    # hook grooves
    for s, cx, w in TONGUES:
        hs, hwl = tongue_side(s, cx)
        t -= prism_x(groove_poly(s, hs, hwl), cx - (w - 0.6) / 2 - 0.2, cx + (w - 0.6) / 2 + 0.2)   # groove 0.2 wider than the hook (x play +-0.2)
    # front port and LED window
    t -= prism_x(PORT_PTS, X_FO - 0.1, X_FI + 0.01)
    k = (-6.6 - LED_AXIS_Z) / (LED_FACE_X - X_FI)       # slope of the sight line from the LED axis to the window centre (z per x); the window is skewed along it
    dz = k * (X_FI - (X_FO - 0.1))
    pts = []
    for (x, dzz) in ((X_FI + 0.01, 0.0), (X_FO - 0.1, dz)):          # window = hull of two faces; the top corners are chamfered 3.0 x 3.0 (45 degrees: no 17 mm flat roof to bridge)
        for sy in (-1, 1):
            # only the FLOOR follows the skew; the roof stays horizontal (a 1.6 mm bridge): a skewed roof is a 71 degree overhang and the slicer added tree support in front of the wall (2026-12-18 slice)
            pts += [[x, sy * LED_WIN_HW, LED_WIN_Z[0] + dzz], [x, sy * LED_WIN_HW, LED_WIN_Z[1] - 3.0], [x, sy * (LED_WIN_HW - 3.0), LED_WIN_Z[1]]]
    t -= mc.hull_solid(np.array(pts))
    # rear U-notch for the SMA neck (open to the top of the wall)
    notch = bx(X_RI - 0.01, X_RO + 0.1, -NOTCH_W / 2, NOTCH_W / 2, NOTCH_ZC, Z_WT + 1) + cyl_x(0.0, NOTCH_ZC, X_RI - 0.01, X_RO + 0.1, NOTCH_W / 2, 48)
    t -= notch
    # bush hole + 60 degree countersink in the rear wall (axis along x)
    r_hole, r_tube = bush_p.hole_d / 2, bush_p.shaft_d / 2
    csk_z = (bush_p.collar_d / 2 - r_tube) * math.tan(math.radians(60))
    t -= cyl_x(BUSH_Y, BUSH_Z, X_RI - 1.0, X_RO + 1.0, r_hole)
    csk = Manifold.cylinder(csk_z + 0.1, r_hole, r_hole + (csk_z + 0.1) * (bush_p.collar_d / 2 - r_tube) / csk_z, 64).rotate([0, 90, 0]).translate([X_RO - csk_z, BUSH_Y, BUSH_Z])
    t -= csk
    t += stem_solid()                                                                   # printed stem, integral with the tray
    return t


def build_cap(pillar_spots, flexed=False):
    c = mc.extrude(outline_poly(), Z_CEIL, Z_TOP)
    xa, xb = X_FO + R_CORNER + 0.02, X_RO - R_CORNER - 0.02
    for s, x0, x1, hsi, hso in ((-1, xa, xb, HW_SKIRT_IN, HW), (1, xa, X_STEP - GAP, HW_SKIRT_IN, HW), (1, X_BAY0 + GAP, xb, HW_BAY_SKIRT_IN, HW_BAY)):
        y0, y1 = (hsi, hso) if s > 0 else (-hso, -hsi)
        c += bx(x0, x1, y0, y1, Z_FT, Z_CEIL + 0.01)
    for s, cx, w in TONGUES:
        hsi, hso = tongue_side(s, cx)[0], tongue_side(s, cx)[0] + T_SKIRT
        y0, y1 = (hsi, hso) if s > 0 else (-hso, -hsi)
        for sx in (-1, 1):                                                              # slits through the skirt up to z = 3.6 (a 1.4 mm band into the plate remains)
            xa_ = cx + sx * w / 2
            c -= bx(min(xa_, xa_ + sx * SLIT_W), max(xa_, xa_ + sx * SLIT_W), y0 - 0.1, y1 + 0.1, Z_FT - 0.1, 3.6)
        if not flexed:
            c += prism_x(hook_poly(s, hsi), cx - (w - 0.6) / 2, cx + (w - 0.6) / 2)
    for (x, y) in pillar_spots:
        c += mc.cyl(x, y, Z_PCB_TOP, Z_CEIL + 0.01, PILLAR_D / 2, 40)
    lab = Polygon(sbox(LABEL_X0 + LABEL_R, -LABEL_W / 2 + LABEL_R, LABEL_X0 + LABEL_L - LABEL_R, LABEL_W / 2 - LABEL_R).buffer(LABEL_R, quad_segs=12))
    c -= mc.extrude(lab, Z_TOP - LABEL_DEPTH, Z_TOP + 0.5)
    return c


def build_cable(bush_p):
    """Jacket from the outside to the inner end (mouth) of the bush tube (axis along x), then the 4 loose cores as a bundle: mouth -> +y corridor -> round the front of the header -> -y corridor -> J3 plug rear."""
    x_mouth = X_RO - bush_p.groove_w - bush_p.tube_l
    jacket = cyl_x(BUSH_Y, BUSH_Z, x_mouth + 0.15, X_RO + 40.0, CABLE_D / 2, 32)
    zp = PLUG_Z_C
    pts = [(x_mouth + 0.05, BUSH_Y, BUSH_Z), (164.0, 9.2, BUSH_Z), (161.5, 7.0, BUSH_Z), (158.0, 7.0, BUSH_Z), (158.0, -7.6, zp), (172.0, -7.6, zp), (172.0, -0.6, zp), (J3_BODY[1] + PLUG_L_OUT + WIRES_D / 2 + 0.1, 0.0, zp)]
    wires = Manifold()
    r = WIRES_D / 2
    for a, b in zip(pts[:-1], pts[1:]):
        seg = trimesh.creation.cylinder(radius=r, segment=[np.array(a), np.array(b)], sections=24)
        wires += mc.to_manifold(seg)
        wires += Manifold.sphere(r, 24).translate(list(b))
    return jacket, wires

# ======================================================================================================================
# coupons (plate 1): bush fit, snap, dowel
# ======================================================================================================================
def build_coupon_bush(bush_p):
    """Wall patch 2.0 thick with the bush hole and countersink (same as the tray); lies flat."""
    r_hole, r_tube = bush_p.hole_d / 2, bush_p.shaft_d / 2
    csk_z = (bush_p.collar_d / 2 - r_tube) * math.tan(math.radians(60))
    plate = bx(-12, 12, -8, 8, 0, T_TRAY_WALL)
    plate -= mc.cyl(0, 0, -0.1, T_TRAY_WALL + 0.1, r_hole, 64)
    plate -= Manifold.cylinder(csk_z + 0.1, r_hole, r_hole + (csk_z + 0.1) * (bush_p.collar_d / 2 - r_tube) / csk_z, 64).translate([0, 0, T_TRAY_WALL - csk_z])
    return plate


def build_coupon_stem():
    """Stem fit coupon: four pegs lying along +x (dia 7.8 / 7.9 / 8.0 / 8.1, 20 mm long, lower arc cut flat like the real stem) on a 3 mm spine; test them in the user's magnetic stand clamp, then set STEM_D."""
    blk = bx(-3.0, 0.0, -26.0, 26.0, 0.0, 9.0)
    for i, d in enumerate((7.8, 7.9, 8.0, 8.1)):
        y = -19.5 + i * 13
        peg = cyl_x(y, d / 2.0 * math.cos(math.radians(STEM_FLAT_ANGLE)), -0.01, 20.0, d / 2.0, 64) ^ bx(-1.0, 21.0, y - 6.0, y + 6.0, 0.0, 12.0)
        blk += peg
    return blk


def clip_profile(flexed=False):
    """2D profile (x, y) of the cable clip: two C-rings side by side (RF cable ring with its slot towards +y, 4-wire ring with its slot towards -y); each ring has two straight arms CLIP_ARM long
    (snap tongues, thickness CLIP_WALL, bending in the layer plane); slot = cable dia - CLIP_SLOT_LESS (flexed variant for the sweep: cable dia + 0.05); 45 degree lead-in at every mouth."""
    t = CLIP_WALL
    units = []
    cx = 0.0
    for d, up in ((RF_D, +1), (CABLE_D, -1)):
        rb = d / 2.0 + CLIP_BORE_PLUS / 2.0
        if units:
            cx = units[-1][0] + units[-1][1] + t + rb
        units.append((cx, rb, d, up))
    body, cuts = [], []
    for cx, rb, d, up in units:
        ro = rb + t
        slot = d + 0.05 if flexed else d - CLIP_SLOT_LESS
        hw = slot / 2.0 + t
        y_end = up * (ro + CLIP_ARM)
        body.append(Point(cx, 0).buffer(ro, 64).union(sbox(cx - hw, min(0.0, y_end), cx + hw, max(0.0, y_end))))
        cut = Point(cx, 0).buffer(rb, 64).union(sbox(cx - slot / 2.0, min(0.0, y_end + up), cx + slot / 2.0, max(0.0, y_end + up)))
        for sx in (-1, 1):                                      # 45 degree lead-in chamfer at the mouth (1.0 x 1.0)
            cut = cut.union(Polygon([(cx + sx * slot / 2.0, y_end - up * 1.0), (cx + sx * (slot / 2.0 + 1.0), y_end + up * 0.01), (cx + sx * slot / 2.0, y_end + up * 0.01)]))
    # (cuts are applied per unit below)
        cuts.append(cut)
    prof = unary_union(body)
    for c in cuts:
        prof = prof.difference(c)
    return prof, units


def build_clip(flexed=False):
    prof, _ = clip_profile(flexed)
    return mc.extrude(prof, 0.0, CLIP_H)


def clip_cables():
    """Cable models for the clip sweep: along z through the rings (final pose) and their start poses outside the mouths are made in the checks."""
    _, units = clip_profile()
    return units

def snap_slabs(tray, cap_f, cap):
    """Snap coupon = real tray and cap cut by the slab x 134.0..148.0 (the tongue at x = 141) and y >= 7.0 (side wall, rim, skirt, plate edge)."""
    sl = bx(136.0, 150.0, 7.0, HW + 1, Z_BOT - 1, Z_TOP + 1)
    return tray ^ sl, cap_f ^ sl, cap ^ sl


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
    spots = free_pillar_spots(pcb, comps)
    d3 = [f for f in pcb["footprints"] if f["ref"] == "D3"][0]
    led = dict(ref="D3", part="OSM44008C1F (OptoSupply OSXX4008C1F series, white side-view LED, 4.0 x 0.8 x 1.4 mm [DS])", side=d3["side"], kicad_at=d3["at"], kicad_rot_deg=d3["rot"],
               my_frame_position=[d3["at"][0], Y0 - d3["at"][1], Z_PCB_BOT - H_LED / 2.0], pads=[[round(p["cx"], 3), round(Y0 - p["cy"], 3)] for p in d3["pads"]], fab_bbox_kicad=d3["fab"],
               emission="footprint: lens bump on the local +y side, which maps to board -x (towards J1 and the front wall); beam axis (-1, 0, 0) in my frame",
               viewing_angle_deg=2 * LED_HALF_ANGLE, half_angle_used_deg=LED_HALF_ANGLE)
    json.dump(led, open(os.path.join(args.out, "led_beam.json"), "w"), indent=1)
    say("LED D3 from the PCB: KiCad position (%.3f, %.3f), rotation %.0f deg, %s side; my frame x %.3f y %.3f z %.2f; beam axis -x, half angle %.0f deg" % (
        d3["at"][0], d3["at"][1], d3["rot"], d3["side"], led["my_frame_position"][0], led["my_frame_position"][1], led["my_frame_position"][2], LED_HALF_ANGLE))
    say("hold-down pillar spots (x, y): %s" % spots)
    bp = bush_params()
    man = {"tray": build_tray(spots, bp), "cap": build_cap(spots), "cap_f": build_cap(spots, flexed=True)}
    bl = build_bush_local(bp)
    man["bush"] = bush_to_world(bl)
    man["bush_f"] = bush_to_world(build_bush_local(bp, flexed=True))
    jacket, wires = build_cable(bp)
    man["jacket"], man["wires"] = jacket, wires
    man["coupon_bush"] = build_coupon_bush(bp)
    man["coupon_stem"] = build_coupon_stem()
    man["clip"], man["clip_f"] = build_clip(), build_clip(flexed=True)
    return pcb, comps, refs, spots, bp, man, bl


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
    pcb, comps, refs, spots, bp, man, bl = build_all(args, say)
    T = {k: tm(v) for k, v in man.items()}
    R = {k: tm(v) for k, v in refs.items()}
    for k in ("tray", "cap", "bush", "coupon_bush", "coupon_stem", "clip"):
        ok &= solid_report(k, T[k], say)
        T[k].export(os.path.join(args.out, k + ".stl"))
    for k in ("cap_f", "bush_f", "clip_f", "jacket", "wires"):
        T[k].export(os.path.join(args.out, k + ".stl"))
    for k, v in R.items():
        v.export(os.path.join(args.out, "ref_" + k + ".stl"))
    say("overall housing: X %.2f..%.2f (%.1f), Y %.2f..%.2f (%.1f), Z %.1f..%.1f (%.1f mm total height); with the stem x to %.1f (%.1f long)" % (X_FO, X_RO, X_RO - X_FO, -HW, HW_BAY, HW + HW_BAY, Z_BOT, Z_TOP, Z_TOP - Z_BOT, X_RO + STEM_L, X_RO + STEM_L - X_FO))
    P = {**T, **{"ref_" + k: v for k, v in R.items()}}

    import diffprobe_checks as dc    # sweeps, overlaps, rays, print screening, thin gate (separate file, same constants)
    ok &= dc.run_checks(sys.modules[__name__], args, say, P, bp, spots)
    say("RESULT: " + ("PASS" if ok else "FAIL"))
    open(os.path.join(args.out, "checks.txt"), "w", encoding="utf-8").write("\n".join(log) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
