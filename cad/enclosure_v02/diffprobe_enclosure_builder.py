"""diffprobe_enclosure_builder.py - diff-probe enclosure v0.2: low, flat, snap-together housing (tray + cap) whose FRONT ends at the input resistors R1 / R2 (J1 card-edge nose completely exposed)
and whose REAR carries the AutoProbe two-cable strain relief AP-M-107-B unchanged; printed stem, check models, sweeps and gates.

PURPOSE
    Parametric generator (manifold3d / trimesh / shapely) of the printable parts of the enclosure of the active differential probe PCB (kicad\\diff-probe.kicad_pcb), following the
    AutoProbe v0.5 workflow (D:\\Ansys_proj\\Mechanical_Hardware_Database\\MECHANICAL_DESIGN_RULES.md sections 6, 8, 9). v0.2 = v0.1 + user corrections of 2026-12-18 22:57:
      * FRONT: the housing ends at the R1 / R2 line (wings x 128.55 in front of the board shoulders, centre notch face x 130.37 = R pad rear edge + 0.30). The PCB passes through a slit
        (z -1.75 .. +0.15) in the wall; below the slit the front is open (LED beam leaves through it); the shoulders of the board are stopped by the wings (retention against pulling out).
      * REAR: the lead's SMA plug (hex 12 + heat-shrink sleeve) is screwed on J4 INSIDE the housing; the RF lead and the LiYY leave through ONE bush AP-M-107-B (preset autoprobe_v05 of
        cable_bush.py, identical to the AutoProbe part): hole 11.5 + 60 degree countersink in a 2.4 mm rear wall, axis y 0, z -2.45 (the RF lobe lies on the SMA axis).
      * TRAY (back half, prints floor down): floor, side walls with PCB ledges, front wings + slit, +x PCB stop blocks, full-height rear wall with the bush hole, printed STEM (dia 8, lying along +x).
      * CAP (label half, prints label face down): 1.6 mm plate with the sticker recess, front wall above the slit, 4 PCB hold-down pillars, skirts with 10 snap tongues. Snap-fits only.
      * Optional accessory: snap-around cable clip DP-M-104-A (RF 2.7 + LiYY 3.9) to bundle the two cables outside the bush.
      * Coupons (plate 1): bush seat coupon, snap slabs, stem fit coupon; check models (PCB, keep-outs, J3 header and plug, SMA jack and the lead's plug + sleeve, LED, cables, 8 mm wrench).
    Then: seated overlaps, assembly-sequence sweeps (assembly_sweep.py), LED line-of-sight rays, overhang screening, thin-feature gate (thin_feature_check.py) -> out\\checks.txt / checks.json.

USAGE
    cd ...\\diff-probe\\cad\\enclosure_v02 ; python -B diffprobe_enclosure_builder.py [--out out] [--no-thin] [--skip-sweeps]
    Environment: Python 3.12, numpy, scipy, trimesh, shapely, manifold3d; mech_cad_lib, assembly_sweep, printability_check, thin_feature_check and the cable_bush reference generator from
    D:\\Ansys_proj\\Mechanical_Hardware_Database (sys.path is set below).
    Inputs: out\\pcb_extract.json (extract_pcb.py), out\\models\\sma.stl (step_to_stl.py on the KiCad SMA_Amphenol_901-10511-3.stp). Outputs in <out>: <part>.stl (assembly pose), ref_*.stl (check models),
    print\\*.stl (print orientation), front_geometry.json, led_beam.json, checks.txt, checks.json. Exit 0 when all hard checks pass, else 1. Runtime about 25 min with the thin-feature gate (--no-thin: about 6 min).

COORDINATES (mm)
    x = KiCad X, y = 98 - KiCad Y (Y up when the F.Cu side is viewed from the top, so Y and Z form a right-handed frame with Z up), z = height above the F.Cu surface (PCB occupies z -1.6 .. 0).
    "Top"/"label side" = F.Cu side (+z); "back" = B.Cu side (-z). The LED (B.Cu) and the nose pads (F.Cu) face -x ("front"); the SMA is at +x ("rear").
    Source tags: PCB = diff-probe.kicad_pcb; MODEL = KiCad 3D model / datasheet; DS = datasheet / vendor page; AP = AutoProbe project (v0.5); USER = requirement file; ASSUME = [?] to be confirmed.

STATUS
    2026-12-18 v0.2: NOT printed. Every fit value is an assumption until the coupons are printed. Changes state: writes only into --out.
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
BUSH_P = cb.PRESETS["autoprobe_v05"]     # AP-M-107-B, identical to the AutoProbe part (user 2026-12-18 22:57: "nothing to be clever about")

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
PLUG_Z_C = -(1.6 + 0.2 + H_J3 / 2.0 - 0.1)      # plug centre height: middle of the header body
LED_BOX = (136.6, 138.2, -2.0, 2.0)    # PCB footprint D3: pad X 136.61..138.21; 4.0 mm along y (DS)
LED_AXIS_Z = Z_PCB_BOT - H_LED / 2.0   # LED emitting-face centre height: -2.3
LED_FACE_X = 136.6                     # emitting face (lens bump on the -x side of the footprint, X 135.9..136.6)
LED_HALF_ANGLE = 60.0     # deg: viewing angle 120 degrees [DS, OptoSupply OSXX4008C1F series as listed by TME]; half-angle for the beam drawing / check

# ---- SMA J4 Amphenol 901-10511-3 (MODEL stp: axis along x, thread dia 6.35, flange dia 6.27) ----
SMA_AXIS_X = 173.7106     # PCB J4 position X; model x = 9.5 sits here (KiCad offset -9.5, rot 180 about z, rotate x 90)
SMA_FLANGE_X = 175.3      # flange front face
SMA_THREAD_X0 = 178.2     # MODEL thread starts 5.0 mm before the front face (183.2): the plug nut starts here
SMA_NUT_AF = 8.0          # DS SMA plug nut 8 mm hex (5/16 in): corners 9.24 -> r 4.62 (AP: "8.00 mm wrench (drawing) = 9.24 across corners")
NUT_R = SMA_NUT_AF / math.sqrt(3.0)   # across-corners radius 4.62
SMA_PLUG_L = 12.0         # AP: SMA_L, length of the hex part of the lead's SMA plug [?] (Amphenol 095-850-249-018 outline drawing)
SLEEVE_D = 5.6            # AP: heat-shrink sleeve dia on the lead behind the SMA plug (drawing)
SLEEVE_LEN_DRAWING = 25.4 # AP: sleeve length (drawing 25.40 REF); the user may trim it (each mm trimmed shortens the housing by 1 mm)
SLEEVE_KEEP = SLEEVE_LEN_DRAWING   # sleeve length assumed in the housing; set smaller if the sleeve is trimmed
RF_D = 2.7                # AP: RG-174 lead dia (BOM: Amphenol RF 095-850-249-018, RG-174)
CABLE_D = 3.9             # AP: HELU LiYY 4x0.14 (18003) dia
WIRES_D = 2.2             # bundle of the 4 loose cores (ASSUME [?])

# ---- housing ----
GAP = 0.2                 # fit gap between sliding parts (PETG; to be measured with the coupons)
W_IN = 21.1               # cavity inner width: PCB 20.5 + 0.3 per side
T_TRAY_WALL = 2.0         # tray side wall (holds the hook groove and the PCB ledge)
T_SKIRT = 1.6             # cap skirt = snap tongue thickness (4 perimeters)
T_PLATE = 1.6             # cap plate (label side)
T_FLOOR = 2.0             # tray floor
T_END_REAR = BUSH_P.wall_t            # AP: rear wall 2.4 = bush seat of the AutoProbe shell
HW_IN = W_IN / 2.0                        # 10.55
HW_WALL = HW_IN + T_TRAY_WALL             # 12.55 tray side wall outer face
HW_SKIRT_IN = HW_WALL + GAP               # 12.75 skirt inner face
HW = HW_SKIRT_IN + T_SKIRT                # 14.35 housing half width (outer)
R_CORNER = 4.0            # plan-view corner radius of the housing (AutoProbe v0.5 style)
Z_CEIL = NUT_R + 0.28     # cavity ceiling 4.90: the SMA plug nut (corners up, r 4.62) now sits INSIDE the housing
Z_TOP = Z_CEIL + T_PLATE  # 6.5 label face
Z_WT = Z_CEIL - GAP       # tray wall top 4.7
CAV_B = 8.0               # B-side cavity depth: J3 header 6.8 + 1.2
Z_FT = Z_PCB_BOT - CAV_B  # floor top -9.6
Z_BOT = Z_FT - T_FLOOR    # back face -11.6
RAIL_Y = (8.95, HW_IN)    # PCB ledge on each side wall: y 8.95..10.55, top at z = -1.6

# ---- FRONT (user 2026-12-18 22:57: the housing ends at the input resistors R1 / R2, J1 pads completely exposed) ----
R_PAD_X = (128.506, 130.066)    # PCB: R1 / R2 pad extent in x (R_0402 at X 129.286, pads 0.54 wide at 128.776 / 129.796)
SHOULDER_X = 129.85             # PCB outline: the board shoulder (first width step, |y| 3.8 .. 8.55) is at X = 129.85
NOSE_X0 = 124.68                # PCB nose tip
YC = -0.03                      # nose centre line: KiCad Y 98.03 -> y -0.03
FRONT_CLEAR = 0.30              # clearance between the R pad rear edge and the centre wall face
X_FC = round(R_PAD_X[1] + FRONT_CLEAR, 2)   # 130.37: centre front face (behind the resistors)
X_FW = 128.35                   # wing front face: 0.16 in front of the R pad front edge 128.506 (the wings stand at |y - YC| > 4.1, far from R1 / R2 at |y| < 1.7); wing block thickness X_FW .. WING_BACK = 1.4 (thin-feature gate: 1.2 failed at the 0.16 mm voxel pitch); wings stand in front of the board shoulders (-x stop of the PCB)
WING_BACK = SHOULDER_X - 0.10   # 129.75: rear face of the tray wing blocks (0.10 in front of the shoulder)
NOTCH_HW = 4.1                  # half width of the centre notch (nose + fillet of the shoulder 3.8 + 0.3 clearance)
X_FI = 131.70                   # cavity front face: U1 / U2 pads start at X 131.80 (0.10 clearance); centre wall thickness X_FC .. X_FI = 1.33
SLIT_Z = (-1.75, 0.15)          # slit for the PCB (z -1.6 .. 0): 0.15 clearance above and below
CAPW_WING0 = WING_BACK + GAP    # cap front wall in the wings starts 0.2 behind the tray wing block

# ---- REAR: lead's SMA plug on J4 inside the housing, AutoProbe two-cable bush AP-M-107-B in the rear wall ----
TUBE_CLEAR = 4.0                # sleeve end to the bush tube mouth: the LiYY steps up by 0.45 mm there (mouth bore bottom) and beside the sleeve it stays below its bottom
X_SLEEVE_END = SMA_THREAD_X0 + SMA_PLUG_L + SLEEVE_KEEP    # 215.6
X_TUBE_END = X_SLEEVE_END + TUBE_CLEAR                      # 219.6: inner end of the bush tube
X_RO = round(X_TUBE_END + BUSH_P.groove_w + BUSH_P.tube_l, 2)   # rear wall outer face 231.3 (tube = groove 2.5 + 9.2 behind the outer face)
X_RI = round(X_RO - T_END_REAR, 2)                          # rear wall inner face
BUSH_Y = 0.0                    # bush axis y: RF lobe on the SMA axis (y 0)
BUSH_Z = -BUSH_P.slit_x         # bush axis z -2.45: the RF cable axis (local x +2.45) is the SMA axis z 0 -> straight RF lead; LiYY lobe 4.35 below
NUT_X = (SMA_THREAD_X0, SMA_THREAD_X0 + SMA_PLUG_L)         # nut / hex part x range of the lead's plug
PARK_DX = X_RI - 0.3 - X_SLEEVE_END                         # parking shift of the lead's plug inside the cavity (sleeve end 0.3 before the rear wall)
PARK_Y, PARK_Z = 5.9, Z_FT + NUT_R + 0.2                    # parked plug axis (lying on the floor beside the LiYY path, 0.2 above the floor)
STOP_X = (174.0, 178.0)         # +x PCB stop blocks behind the board rear edge (173.85, 0.15 gap), 4.0 thick (calc section 5: 20 N insertion force)
STOP_Y = (5.6, HW_IN)           # stop block y range on each side (SMA flange / plug zone |y| < 4.7 stays free)
BUTTRESS = (X_RI - 1.2, X_RI, -HW_IN, -6.5, Z_FT - 0.01, -2.0)   # thickening of the rear wall inside, behind the stem root (wall 3.6 there): load path of the stem

# ---- printed stem at the REAR (user answers 2026-12-18 ~22:00, kept in v0.2): dia 8 mm round stem lying along +x, integral with the tray ----
STEM_D = 8.0              # tunable stem dia; fit coupon DP-M-109-A prints 7.8 / 7.9 / 8.0 / 8.1 [?]
STEM_Y = -10.0            # stem axis y
STEM_L = 26.0             # stem length behind the rear wall (USER: 26 is enough)
STEM_ROOT_R, STEM_ROOT_L = 4.8, 7.0   # conical root: r 4.8 at the wall blends to r 4.0 over 7 mm
STEM_FLAT_ANGLE = 45.0    # lower arc cut flat at the back face: print lying, no support
STEM_Z = Z_BOT + STEM_D / 2.0 * math.cos(math.radians(STEM_FLAT_ANGLE))   # axis z -8.77
STEM_OUT_MIN = 20.0       # USER: stem length outside the housing >= 20

# ---- wrench / clip / snaps / label ----
WRENCH_R, WRENCH_ARM_T, WRENCH_THICK = 7.3, 2.9, 3.5   # 8 mm open-end wrench: head r 7.3, arm 2.9, thickness 3.5 (ASSUME [?])
CLIP_H = 8.0              # cable clip width along the cables
CLIP_WALL = 1.6           # cable clip wall (4 perimeters)
CLIP_ARM = 8.0            # clip arm length: strain 0.56 % vs 1.0 % (frequent, in the layer plane)
CLIP_SLOT_LESS = 0.3      # slot width = cable dia - 0.3 (interference 0.15 per arm)
CLIP_BORE_PLUS = 0.2      # clip bore = cable dia + 0.2
TONGUES = tuple((s, cx, 9.0) for s in (+1, -1) for cx in (141.0, 160.0, 179.0, 198.0, 217.0))   # snap tongues (side, centre x, width): 5 per side
SLIT_W = 0.8              # slit between tongues (rule: >= 0.8)
HOOK_D = 0.4              # hook depth (snap deflection y)
HOOK_PTS = [(0.0, -9.3), (-HOOK_D, -8.9), (-HOOK_D, -8.6), (0.0, -8.2)]   # hook polygon (dy from skirt inner face, z): 45 degree lead-in and return, crest 0.3
GROOVE_CLEAR = 0.15       # groove = hook polygon offset by this (mitre)
LABEL_W, LABEL_L, LABEL_DEPTH, LABEL_R, LABEL_X0 = 12.6, 32.0, 0.2, 1.5, 140.0   # AutoProbe v0.5: Brother DK-22214 12 mm tape cut to 32 mm, recess 12.6 x 32.0 x 0.2, R1.5
PILLAR_D = 2.4            # cap hold-down pillar dia
XSK0 = X_FW + R_CORNER + 0.02    # skirt start x (behind the R4 front corner)
XSK1 = X_RO - R_CORNER - 0.02    # skirt end x


# ======================================================================================================================
# helpers
# ======================================================================================================================
def bx(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def prism_x(pts_yz, x0, x1):
    """Polygon given as (y, z) points extruded along x from x0 to x1."""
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
    # board shoulder x from the outline: smallest x of the outline points with |y| > 3.7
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
    r["smaplug_body"] = plug                                                                     # plug + sleeve without the cable (moved in the sweeps)
    rf = tube_path([(X_SLEEVE_END - 1.0, 0, 0), (X_RO + 40.0, 0, 0)], RF_D / 2)   # RF lead: straight along the SMA axis (AutoProbe bush: RF cable axis = local x +2.45 = SMA axis, the lobe is 0.75 off it)
    r["rf_lead"] = rf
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


def bush_to_world(m_local):
    """Local bush (axis z, z = 0 outer wall face, tube towards -z, RF lobe at local +x, slit towards local +y) -> world: local z -> +x (outwards through the REAR wall), local x -> +z,
    local y -> -y; origin at the outer face x = X_RO at (y BUSH_Y, z BUSH_Z). Rows x = [0 0 1], y = [0 -1 0], z = [1 0 0]: determinant +1. The slit mouth faces -y."""
    return m_local.transform([[0, 0, 1, X_RO], [0, -1, 0, BUSH_Y], [1, 0, 0, BUSH_Z]])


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
    root = Manifold.cylinder(STEM_ROOT_L, STEM_ROOT_R, r1, 64).rotate([0, 90, 0]).translate([X_RO - 1.0, STEM_Y, STEM_Z])
    shaft = cyl_x(STEM_Y, STEM_Z, X_RO - 1.0 + STEM_ROOT_L - 0.01, X_RO + STEM_L, r1, 64)
    return (root + shaft) ^ bx(X_RO - 2.0, X_RO + STEM_L + 1.0, STEM_Y - 10.0, STEM_Y + 10.0, Z_BOT, Z_BOT + 30.0)


def build_tray():
    t = mc.extrude(outline_tray(), Z_BOT, Z_WT)
    ol_rear = outline_body().intersection(sbox(X_RI, -HW - 1, X_RO + 1, HW + 1))
    t += mc.extrude(ol_rear, Z_WT - 0.01, Z_TOP)                                                    # full-height rear wall (the bush hole straddles the old split plane)
    t -= bx(X_FI, X_RI, -HW_IN, HW_IN, Z_FT, Z_TOP + 1)                                             # main cavity
    t -= bx(WING_BACK, X_FI + 0.01, -HW_IN, HW_IN, SLIT_Z[0], Z_TOP + 1)                            # slit for the PCB + room for the cap front wall: tray wall above z -1.75 removed behind the wing blocks
    t -= bx(X_FC - 1.0, X_FI + 0.01, YC - NOTCH_HW, YC + NOTCH_HW, Z_FT, SLIT_Z[0] + 0.01)         # open front below the board (LED beam, no plastic below the nose)
    # skirt recesses outside the side walls (end walls and floor rim stay full width)
    for s in (-1, 1):
        y0, y1 = (HW_WALL, HW + 1) if s > 0 else (-HW - 1, -HW_WALL)
        t -= bx(XSK0 - 0.2, X_RI, y0, y1, Z_FT, Z_WT + 1)
        ch = Polygon([(s * (HW_WALL + 0.01), Z_WT - 0.6), (s * (HW_WALL + 0.01), Z_WT + 0.01), (s * (HW_WALL - 0.61), Z_WT + 0.01)])   # lead-in chamfer 0.6 x 0.6
        t -= prism_x(ch, XSK0 - 0.2, X_RI)
    # PCB ledges (top at z = -1.6)
    t += bx(WING_BACK, 172.0, -RAIL_Y[1], -RAIL_Y[0], Z_FT - 0.01, Z_PCB_BOT)
    t += bx(WING_BACK, 172.0, RAIL_Y[0], RAIL_Y[1], Z_FT - 0.01, Z_PCB_BOT)
    # +x stop blocks behind the PCB rear edge (insertion force into the card-edge adapter pushes the board towards +x)
    for sgn in (-1, 1):
        y0, y1 = (STOP_Y[0], STOP_Y[1]) if sgn > 0 else (-STOP_Y[1], -STOP_Y[0])
        t += bx(STOP_X[0], STOP_X[1], y0, y1, Z_FT - 0.01, -0.2)
    # hook grooves
    for s, cx, w in TONGUES:
        t -= prism_x(groove_poly(s), cx - (w - 0.6) / 2 - 0.2, cx + (w - 0.6) / 2 + 0.2)           # groove 0.2 wider than the hook (x play +-0.2)
    # bush hole + 60 degree countersink in the rear wall (axis along x): same seat as the AutoProbe shell
    r_hole, r_tube = BUSH_P.hole_d / 2, BUSH_P.shaft_d / 2
    csk_z = (BUSH_P.collar_d / 2 - r_tube) * math.tan(math.radians(60))
    t -= cyl_x(BUSH_Y, BUSH_Z, X_RI - 1.0, X_RO + 1.0, r_hole, 64)
    t -= Manifold.cylinder(csk_z + 0.1, r_hole, r_hole + (csk_z + 0.1) * (BUSH_P.collar_d / 2 - r_tube) / csk_z, 64).rotate([0, 90, 0]).translate([X_RO - csk_z, BUSH_Y, BUSH_Z])
    t += bx(*BUTTRESS[:2], *BUTTRESS[2:4], *BUTTRESS[4:6])                                           # wall pad behind the stem root
    t += stem_solid()                                                                                 # printed stem, integral with the tray
    return t


def build_cap(pillar_spots, flexed=False):
    c = mc.extrude(outline_tray().intersection(sbox(X_FW - 1, -HW - 1, X_RI - GAP, HW + 1)), Z_CEIL, Z_TOP)
    z0, z1 = SLIT_Z[1], Z_CEIL + 0.01
    c += bx(CAPW_WING0, X_FI, -HW_IN, YC - NOTCH_HW, z0, z1)                       # front wall above the slit: wings
    c += bx(CAPW_WING0, X_FI, YC + NOTCH_HW, HW_IN, z0, z1)
    c += bx(X_FC, X_FI, YC - NOTCH_HW, YC + NOTCH_HW, z0, z1)                      # front wall above the slit: centre (behind the resistors)
    for s in (-1, 1):
        y0, y1 = (HW_SKIRT_IN, HW) if s > 0 else (-HW, -HW_SKIRT_IN)
        c += bx(XSK0, XSK1, y0, y1, Z_FT, Z_CEIL + 0.01)
    for s, cx, w in TONGUES:
        y0, y1 = (HW_SKIRT_IN, HW_SKIRT_IN + T_SKIRT) if s > 0 else (-HW_SKIRT_IN - T_SKIRT, -HW_SKIRT_IN)
        for sx in (-1, 1):                                                              # slits through the skirt up to z = Z_CEIL + 0.2 (a 1.4 mm band into the plate remains)
            xa_ = cx + sx * w / 2
            c -= bx(min(xa_, xa_ + sx * SLIT_W), max(xa_, xa_ + sx * SLIT_W), y0 - 0.1, y1 + 0.1, Z_FT - 0.1, Z_CEIL + 0.2)
        if not flexed:
            c += prism_x(hook_poly(s), cx - (w - 0.6) / 2, cx + (w - 0.6) / 2)
    for (x, y) in pillar_spots:
        c += mc.cyl(x, y, Z_PCB_TOP, Z_CEIL + 0.01, PILLAR_D / 2, 40)
    lab = Polygon(sbox(LABEL_X0 + LABEL_R, -LABEL_W / 2 + LABEL_R, LABEL_X0 + LABEL_L - LABEL_R, LABEL_W / 2 - LABEL_R).buffer(LABEL_R, quad_segs=12))
    c -= mc.extrude(lab, Z_TOP - LABEL_DEPTH, Z_TOP + 0.5)
    return c


def build_cables():
    """LiYY jacket (3.9) from the J3 plug rear to the outside, routed BELOW the nut (hex corners down, r 4.62) and the sleeve, rising into the LiYY lobe; short cores stub at the plug."""
    zl = BUSH_Z + BUSH_P.cable_x[0]            # LiYY axis through the bush (cable_x -1.9): z -4.35
    x_p = J3_BODY[1] + PLUG_L_OUT
    wires = tube_path([(x_p + 0.1, 0.0, PLUG_Z_C), (x_p + 3.1, 0.0, PLUG_Z_C - 0.4)], WIRES_D / 2)
    pts = [(x_p + 3.1, 0.0, PLUG_Z_C - 0.4), (NUT_X[0] + 0.5, 0.0, -6.95), (NUT_X[1] + 2.0, 0.0, -6.95), (X_SLEEVE_END, 0.0, -4.95), (X_TUBE_END + 0.5, 0.0, zl - 0.15), (X_RO + 1.0, 0.0, zl),
           (X_RO + 40.0, 0.0, zl)]
    return tube_path(pts, CABLE_D / 2, 32), wires


# ======================================================================================================================
# coupons (plate 1): bush seat, snap slabs, stem fit
# ======================================================================================================================
def build_coupon_bush():
    """Wall patch 2.4 thick with the bush hole and countersink of the rear wall (AutoProbe AP-M-106-B equivalent); lies flat."""
    r_hole, r_tube = BUSH_P.hole_d / 2, BUSH_P.shaft_d / 2
    csk_z = (BUSH_P.collar_d / 2 - r_tube) * math.tan(math.radians(60))
    plate = bx(-12, 12, -9, 9, 0, T_END_REAR)
    plate -= mc.cyl(0, 0, -0.1, T_END_REAR + 0.1, r_hole, 64)
    plate -= Manifold.cylinder(csk_z + 0.1, r_hole, r_hole + (csk_z + 0.1) * (BUSH_P.collar_d / 2 - r_tube) / csk_z, 64).translate([0, 0, T_END_REAR - csk_z])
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
        cuts.append(cut)
    prof = unary_union(body)
    for c in cuts:
        prof = prof.difference(c)
    return prof, units


def build_clip(flexed=False):
    prof, _ = clip_profile(flexed)
    return mc.extrude(prof, 0.0, CLIP_H)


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
    bl = cb.build_bush(BUSH_P)
    man["bush"] = bush_to_world(bl)
    man["bush_f"] = bush_to_world(cb.build_bush(BUSH_P, flexed=True))
    man["jacket"], man["wires"] = build_cables()
    man["coupon_bush"] = build_coupon_bush()
    man["coupon_stem"] = build_coupon_stem()
    man["clip"], man["clip_f"] = build_clip(), build_clip(flexed=True)
    return pcb, comps, refs, spots, man, bl, fg, exposed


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
    pcb, comps, refs, spots, man, bl, fg, exposed = build_all(args, say)
    T = {k: tm(v) for k, v in man.items()}
    R = {k: tm(v) for k, v in refs.items()}
    for k in ("tray", "cap", "bush", "coupon_bush", "coupon_stem", "clip"):
        ok &= solid_report(k, T[k], say)
        T[k].export(os.path.join(args.out, k + ".stl"))
    for k in ("cap_f", "bush_f", "clip_f", "jacket", "wires"):
        T[k].export(os.path.join(args.out, k + ".stl"))
    for k, v in R.items():
        v.export(os.path.join(args.out, "ref_" + k + ".stl"))
    say("overall housing: X %.2f..%.2f (%.1f long), Y %.2f..%.2f (%.2f wide), Z %.1f..%.1f (%.1f mm total height); with the stem x to %.1f (%.1f long)" % (
        X_FW, X_RO, X_RO - X_FW, -HW, HW, 2 * HW, Z_BOT, Z_TOP, Z_TOP - Z_BOT, X_RO + STEM_L, X_RO + STEM_L - X_FW))
    P = {**T, **{"ref_" + k: v for k, v in R.items()}}

    import diffprobe_checks as dc    # sweeps, overlaps, rays, print screening, thin gate (separate file, same constants)
    ok &= dc.run_checks(sys.modules[__name__], args, say, P, BUSH_P, spots)
    say("RESULT: " + ("PASS" if ok else "FAIL"))
    open(os.path.join(args.out, "checks.txt"), "w", encoding="utf-8").write("\n".join(log) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
