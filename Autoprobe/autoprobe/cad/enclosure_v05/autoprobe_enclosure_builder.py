"""autoprobe_enclosure_builder.py - AutoProbe plug enclosure v0.5 (v0.4 + two-cable bush, blind LiYY hole, thin-feature fixes): rounded D-shaped shell with dome, heat-set inserts, soldering fixture, assembly and print checks.

PURPOSE
    Generates the printable parts of a plug housing in the style of the original Keysight/HP 1152A AutoProbe plug for the user's manufactured AutoProbe PCB
    (autoprobe.kicad_pcb): 9 Tekon TK0045N.D127C200A test needles soldered flat on the J1 pads, the BNC plug end of the ready-made lead Amphenol RF 095-850-249-018
    (BNC plug to SMA plug, RG-174, 18 in; user decision 2026-12-18), a printed C-shaped cable bush in a dia 10 rear hole, a HELU LiYY 4x0.14 cable to J3. The author's body (AutoProbePartsV24.stl part 1) and lever (part 2) are
    reused; the only change to the body is that the two hex pockets of the ears are 0.8 mm deeper so an M3 DIN 912 head sits 0.3 mm below the surface.

    Changes against v0.3 (user decisions 2026-12-18, fourth round):
      * Rounder shape: D-shaped section with large corner radii, parabolic taper and a dome-like rear end (sketches on the section renders).
      * Printed REAR END DOWN: no support under the dome, the cavity ceiling becomes the floor, ears are blind holes opening upwards.
      * Heat-set threaded inserts (Bossard BN 1936 M3, user proposal) in the shell ears instead of nuts: no nut pocket, no slot, no bridge.
      * The needle comb and the needle stop were REMOVED: PCB components (U1, J3) would hit a comb during insertion and the stops stand in the needle path;
        the 2 N per needle go into 10 mm solder pads, the 13 mm body holes guide the needles; the PCB is located by an end stop plus a push-rivet pin in hole H1.
      * New parts: PCB retaining pin, cable bush + bush fit coupon, soldering fixture (base + lid) that fixes the needle pitch on the pads.
      * Every assembly step is swept for collisions (assembly_sweep.py) and every part is screened for overhangs (printability_check.py).
      * Ready-made lead (2026-12-18): the SMA end is pulled out through a dia 10 rear hole; a printed C-shaped bush (AP-M-107-A) closes the hole and relieves the cable
        (assembly steps A3, A3a, A3b); the self-made plug, the YWL50 coax and the FIX-3.0X23-PRO relief are no longer used.
      * Final round (2026-12-18): the lever's existing dia 2.0 radial hole is the socket of an M2.5 x 3 DIN 913 set screw (TME B2.5X3/BN24) that locks the lever to the plug
        nut (step A7 and a hex-key access check); the retaining pin is swept with the barb flexed (pin_c); the J2 debug opening is a hexagon (steep ends, no support).

USAGE
    cd <this folder>; python -B autoprobe_enclosure_builder.py [--out <dir>] [--stl <AutoProbePartsV24.stl>] [--pcb <autoprobe.kicad_pcb>]
    Environment: Python 3.12, numpy, scipy, trimesh, shapely, manifold3d; mech_cad_lib.py, assembly_sweep.py, printability_check.py from
    D:\\Ansys_proj\\Mechanical_Hardware_Database\\scripts (added to sys.path automatically).
    Outputs (in <out>): body.stl, shell.stl, lever.stl, pin.stl, coupon.stl, fx_base.stl, fx_lid.stl (assembly pose), ref_*.stl (check models),
    print\\*.stl (print orientation), checks.txt, checks.json. Exit code 0 when all hard checks pass, else 1.

COORDINATES (STL frame, mm): Z = plug axis, +Z towards the cable; scope face of the body Z = -4; contact row X = 2.0, Y = 0, +-2.54 ... +-10.16; BNC axis (12.0, 0).
    PCB plane parallel to YZ: F.Cu faces +X, B.Cu (J2 pads) faces -X (flat wall). Board (x_b, y_b) -> STL: Z = Z0 + (x_b - 140.705), Y = y_b - 89.495.

STATUS
    v0.4 (2026-12-18): geometry, assembly sweeps, overhang screening. NOT printed, NOT slice-tested. Assumptions are marked [?]. Changes state: writes files in --out only.
"""
import argparse
import json
import math
import os
import re
import sys

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import polygonize, unary_union

sys.path.insert(0, r"D:\Ansys_proj\Mechanical_Hardware_Database\scripts")
import assembly_sweep as asw  # noqa: E402
import mech_cad_lib as mc  # noqa: E402
import printability_check as pc  # noqa: E402
import thin_feature_check as tf  # noqa: E402

# ----------------------------------------------------------------------------------------------------------------------
# CONSTANTS (mm unless stated). Tags: STL = measured from AutoProbePartsV24.stl; PCB = autoprobe.kicad_pcb; DS = datasheet; USER = user decision; ASSUME = [?].
# ----------------------------------------------------------------------------------------------------------------------
Z_FACE = -4.0          # STL: scope-side face of the body
Z_BODY_TOP = 9.0       # STL: rear face of the ring boss; the shell rests on it (the body ears end at 8.9)
AX_BNC = (12.0, 0.0)   # STL: BNC bore axis
X_PIN = 2.0            # STL: X of the nine contact axes
Y_PINS = [round(k * 2.54, 2) for k in range(-4, 5)]
EAR_XY = [(8.0, 15.75), (8.0, -15.75)]  # STL: ear centres
EAR_R = 4.5            # STL: ear boss radius
POCKET_HEX_R, POCKET_Z0 = 3.5, 6.5   # STL: original body hex (nut) pocket circumradius (corners along X) and its ceiling (measured: Z 4.0 .. 6.5)
EAR_FACE_Z = 4.0       # STL: front face of the body ears (measured from the mesh vertices)

# Screw M3x10 DIN 912 (USER rule: base screw M3x10, head recessed in a ROUND counterbore, not a hex pocket) and heat-set insert Bossard BN 1936 M3 (USER proposal 2026-12-18; datasheet BN1936.pdf)
SCREW_HEAD_R, SCREW_HEAD_H, SCREW_SHANK_R, SCREW_L = 2.75, 3.0, 1.45, 10.0   # DIN 912 M3: head dia 5.5 x 3.0
CB_D = 6.2             # round counterbore dia for the DIN 912 head (08-FIT-D1: dia 6.2 x 3.3 for PLA; PETG fit to be measured)
SEAT_Z = 7.4           # head seat (counterbore floor): head top 0.4 below the ear front face (Z 4.0)
INS_OD, INS_L, INS_HOLE_D, INS_EDGE = 4.5, 4.8, 4.0, 2.0   # DS BN 1936 M3: d2, L, d4 (hole in the plastic), min edge distance
INS_Z0 = Z_BODY_TOP + 0.3                # insert front face 0.3 below the shell front face (the screw presses the insert, not the body)
INS_HOLE_DEPTH = INS_L + 0.8             # blind hole depth for the insert: L + 0.5 melt room + 0.3 recess
SCREW_HOLE_D, SCREW_HOLE_END = 3.4, Z_BODY_TOP + 9.0   # clearance hole beyond the insert for the screw tip (tip at SEAT_Z + 10 = 17.4)
EAR_COL_TOP = 19.5     # top of the full-diameter ear column; a 45 degree gusset to the wall follows

# Needle: Tekon TK0045N.D127C200A (DS)
NEEDLE_L, NEEDLE_HEAD_L, NEEDLE_TRAVEL = 33.18, 2.03, 6.35
NEEDLE_BARREL_D, NEEDLE_PLUNGER_D, NEEDLE_HEAD_D = 1.36, 1.04, 1.27
NEEDLE_PROTRUSION = 3.0
Z_TIP = Z_FACE - NEEDLE_PROTRUSION
Z_BARREL_FRONT = Z_TIP + NEEDLE_HEAD_L + NEEDLE_TRAVEL
Z_BARREL_TAIL = Z_TIP + NEEDLE_L       # 26.18 = J1 pad row (USER drawing)
NEEDLE_AXIS_H = 0.72                   # ASSUME [?]: barrel radius 0.68 + 0.04 solder

# PCB
PCB_T = 1.6
XB_J1, YB_ROW = 140.705, 89.495
Z0 = Z_BARREL_TAIL
X_F = X_PIN - NEEDLE_AXIS_H
X_B = X_F - PCB_T
PCB_FRONT_XB, PCB_END_XB = 130.16, 170.38
PCB_H1 = (151.58, 82.54)               # mounting hole dia 3.2
J2_XB, J2_YB = 145.28, (89.495, 99.655)
J3_H, J3_PLUG_LEN = 3.5, 8.0           # ASSUME [?]

# BNC plug end of the ready-made lead (Amphenol RF 095-850-249-018, BNC plug to SMA plug, RG-174, 18 in): dimensions read from the customer outline drawing at 12 px/mm
# (nut dia 14.5 = same class as the 031-6925 datasheet value 14.48) [?]; the plug front Z is a design choice.
PLUG_Z_FRONT = -3.5    # ASSUME [?]
PLUG_FRONT_D, PLUG_KNURL_D, PLUG_COLLAR_D = 13.9, 14.48, 8.8
PLUG_KNURL_Z, PLUG_BODY_END = (8.3, 14.9), 17.0   # nut Z range and rear end of the plug body from the plug front (drawing); heat shrink starts there
SLEEVE_D, SLEEVE_LEN = 5.6, 25.4       # heat shrink dia (drawing) and length (drawing 25.40 REF, both ends)
SLEEVE_END = PLUG_Z_FRONT + PLUG_BODY_END + SLEEVE_LEN   # 38.9
CABLE_L = 457.2        # DS: cable assembly length 'L' (18 in) from the BNC front to the SMA front
SMA_HEX_D, SMA_L = 9.24, 12.0          # SMA plug: 8.00 mm wrench (drawing) = 9.24 across corners; length of the hex part [?]
COAX_D, FFC_D = 2.7, 3.9               # RG-174 and HELU 18003 (LiYY) outer diameters
REAR_HOLE_D = 11.5     # rear wall hole (v0.5: was 10.0): the SMA plug (9.24 across corners) is pulled through it from inside, the printed snap-in bush closes it afterwards; 0.05 per side over the bush shaft
# Printed snap-in cable bush, TWO CABLES (v0.5, user request 2026-12-18): the RF lead (RG-174, 2.7) AND the 4-wire power cable (HELU LiYY, 3.9) leave through it; the old LiYY hole in the rear wall is blind.
# Earlier remarks kept: undercut/lead-in at the entry, groove on the circumference that sits in the housing wall, elastic snap that does not jump out, wall >= 1.6 mm (4 perimeters), no free rib.
# Layout: the LiYY leaves the J3 plug straight along Z (X_F + 1.7); the RF lead (flexible) is led in an S-bend from the BNC axis (X 12) to RF_FINAL_X and passes the J3 plug (right face X 5.78) with 0.27 mm clearance;
# both run straight through the bush. The tube must start behind the J3 plug end (Z 63.85): hence the longer shell (DZ_REAR).
RF_X = AX_BNC[0]                       # RF lead axis at the BNC plug: the lead leaves the BNC plug straight along Z
LIYY_X = X_F + 1.7                     # LiYY axis: straight from the J3 plug (2.98)
RF_FINAL_X = 7.35                      # RF lead axis in the bush: 1.35 jacket radius + 0.27 clearance right of the J3 plug face (X 5.78) [?]
RF_BEND_Z = (42.0, 62.0)               # Z range of the RF S-bend (BNC heat shrink ends at 38.9): 4.65 mm shift over 20 mm = two arcs of about 21 mm radius (RG-174 min bend radius about 15 mm [?])
BUSH_LOBE_D, BUSH_LOBE_DX = 4.4, 1.7   # bore of the relief = stadium: two lobes dia 4.4 (cable + 0.5 clearance) with centres +-1.7 about the bush axis: inscribed in the tube bore dia 8.2
BUSH_AX = (4.9, 0.0)                   # bush axis (= rear hole axis): middle of the two cables (LiYY 2.98, RF 7.35); lobe centres at 3.2 and 6.6
BUSH_SHAFT_D, BUSH_COLLAR_D, BUSH_COLLAR_T = 11.4, 12.6, 1.5   # panel zone dia (0.05 per side below the hole), collar dia and thickness
BUSH_GROOVE_W = 2.5                    # panel groove between collar and barb catch face: wall 2.4 + 0.1 (the wall sits in this groove)
BUSH_FING_L, BUSH_FING_BORE_D = 9.2, 8.2   # tube length from the catch face to the inner end; tube bore: wall 1.6 = 4 perimeters
BUSH_WALL = 1.6                        # wall of tube, tongues, posts and strain relief (4 perimeters of a 0.4 mm nozzle)
BUSH_TONGUE_ROOT = 1.6                 # inner end ring height (mm, = wall)
BUSH_SLIT_DEG = 14.0                   # each axial slit between a tongue and a post (14 deg = 0.8 mm at the bore, 1.4 mm at the outside)
BUSH_LAYOUT = (("T", 90.0), ("T", 32.0), ("P", 53.0), ("T", 36.0), ("P", 32.5), ("P", 32.5))   # sectors from the start of T1 (T1 cut by the slit into two halves), widths in deg; 90+32+53+36+65 + 6 x 14 = 360
#                                        tongues centred about 60, 135 and 250 deg (gaps 75, 115, 170 < 180: the barbs enclose the axis); the wide post Pb (165..218 deg) faces the flat housing wall
BUSH_BARB_D, BUSH_BARB_RISE = 12.3, 0.5   # barb crest dia (0.4 beyond the hole radius) and the length of its 45 degree lead-in ramp
BUSH_LEAD = 0.5                        # lead-in chamfer of the inner end (45 degrees): the "undercut at the entry"
BUSH_CSK, BUSH_CSK_Z = 0.6, 1.04       # the collar underside is a 60 degree cone rising outwards (radial 0.6 from tube dia 11.4 to collar dia 12.6, axial 1.04); it seats in a matching countersink of the housing hole: no flat shelf
BUSH_CONE_L = 14.0                     # strain relief length; it blends from the round collar into a stadium (11.0 x 7.6 at the tip)
BUSH_SLIT_W = 2.9                      # printed width of the slit at the RF axis (RF 2.7 passes freely); the slit lets the bush be pressed sideways onto the RF lead; the LiYY is threaded endwise [?]
BUSH_SLIT_X = RF_FINAL_X               # the slit is centred on the RF axis in the bush
BUSH_ROOF_DEG = 50.0                   # window roof angle from the horizontal (> 45: prints without support; 60 would leave a flat 1 mm shelf at the end-face plane)

# Lever (STL part 2)
LEVER_TOP_Z, LEVER_RING_R, LEVER_ARM_REACH = 11.0, 9.75, 36.0
LEVER_SWEEP, LEVER_CLEAR = 55.0, 0.8   # window half-angle (deg) and clearance
LEVER_FAN_CLEAR = 2.2                  # the swing window above the arm is higher (Z top = 11 + 2.2) because the root fillet reaches Z 13
WIN_CLIP_X = 17.0                      # mm: X from which the shell wall is removed over the whole width in the swing window height; the straight top and bottom walls end here (the corner arcs start at about X 18)
# Lever handle (user, 2026-12-18: round the arm slightly; the enlarged paddle/oval-post version was too big, so the author's lever stays at its original size).
# Measured with cad\analysis\lever_sections.py; strength numbers in cad\analysis\lever_strength.py (the original dia 3.6 post is weak: see README).
LEVER_POST_XY, LEVER_POST_OLD_R = (31.5, 0.0), 1.8   # STL: axis and radius of the author's post
LEVER_ARM_Z0, LEVER_ARM_Z1, LEVER_POST_TOP = 6.0, 11.0, 23.0   # STL: arm bottom and top faces, top of the post
LEVER_ROOT_R, LEVER_ROOT_W = 2.0, 1.6  # concave root fillet on the ring side of the post: radius and half width (arm half width there is 1.65 to 1.85)
LEVER_EDGE_R = 1.5                     # convex round of the arm-end bottom edge (the red corner in the user's sketch)
# Set screw that locks the lever to the BNC plug nut. The original lever already has a radial dia 2.0 hole in the ring at Z 8.5 (found with cad\analysis\lever_ring_holes.py).
# Dia 2.0 is the tap drill of M2.5 (2.05); an M2 screw (major dia 2.0) would have no thread engagement in it. Screw: M2.5 x 3 DIN 913 hex socket 1.3, cone point,
# self-tapping into the printed hole (TME B2.5X3/BN24 Bossard 1025120). The wall is 2.25 thick (r 7.5 .. 9.75).
SET_ANG, SET_Z = 319.0, 8.5            # STL: hole axis angle about the BNC axis (deg, 0 = +X) and Z; resolution of the measurement 2 deg / 0.1 mm
SET_HOLE_D, SET_CORE_D, SET_L = 2.0, 1.85, 3.0  # STL hole dia (= M2.5 tap drill, faceted in the STL: inscribed about 1.9); check-model core dia 1.85 (M2.5 minor 1.93 cuts its thread into the plastic); screw length
SET_R_OUT = LEVER_RING_R               # seated: screw head end flush with the ring outer face (r 9.75); tip at 9.75 - 3.0 = 6.75, 0.49 inside the nut (r 7.24)
KEY_D = 1.7                            # hex key path dia for the check: 1.3 mm AF key (1.5 across corners) + 0.2 clearance

# Shell shape (outer); inner = outer offset by the wall values. Parabolic dome: size(z) = end + (mid - end) * (1 - t^DOME_P)
DZ_REAR = 8.6          # v0.5: the shell is 8.6 mm longer (Z_END 67.9 -> 76.5): the J3 plug (Z to 63.85) blocks the rear, the two-cable bush tube (9.2 mm + 2.5 groove) must start behind it; the dome keeps its shape (starts shifted by DZ_REAR)
FLAT_X_OUT, WALL, WALL_FLAT = -2.4, 1.6, 1.7
Z_END, Z_CAV_END = 67.9 + DZ_REAR, 65.5 + DZ_REAR   # outer end face and cavity ceiling (rear wall 2.4)
YH_FRONT, YH_MID, YH_END, Y_DOME0 = 15.0, 14.0, 8.6, 36.0 + DZ_REAR       # half width: front, mid, apex; dome start
XR_FRONT, XR_MID, XR_END, X_DOME0 = 24.0, 20.6, 19.2, 52.0 + DZ_REAR      # round-side X: ring housing, label plane, apex; dome start
XF_END, XF_DOME0 = FLAT_X_OUT, 56.0 + DZ_REAR                    # flat side apex X (v0.5: no taper, the flat side stays straight: the bush hole lies close to it) and dome start
DOME_P = 2.5           # dome exponent: end-face slope 0.43 (23 deg from vertical) so the dome prints without support when the rear end is down
R_ROUND, R_FLAT, R_FLAT_IN = 6.0, 3.0, 0.6   # outer corner radii (round side, flat side) and inner flat-side radius (PCB corner clearance)
LABEL_W, LABEL_L, LABEL_DEPTH, LABEL_Z0, LABEL_R = 12.6, 32.0, 0.2, 20.0, 1.5   # Brother DK-22214 12 mm tape cut to 32 mm (depth [?])
DEBUG_HALF_H, DEBUG_MARGIN_Y = 1.6, 1.4

# PCB end stop, retaining pin (push rivet through the H1 hole), card guides
STOP_GAP = 0.2         # PCB end to stop face
PIN_SHAFT_D, PIN_HEAD_D, PIN_HEAD_T, PIN_CREST_D = 3.1, 5.5, 1.2, 3.6   # shaft passes the dia 3.2 hole (0.05 per side); head 1.2 thick (v0.5: was 1.0, thin-feature check); barb crest dia 3.6 (0.25 snap per prong)
PIN_CB_DEPTH, PIN_SLOT = 0.7, 0.8      # head recess in the flat wall (v0.5: was 1.2, left a 0.5-0.84 mm floor; now the floor is 1.3 mm and the head stands 0.5 mm proud) and slot between the prongs (>= 0.8: narrower fuses shut)
GUIDE_GAP = 0.2        # card guide above F.Cu

# Soldering fixture (one part, no lid)
FX_BOTTOM, FX_POCKET_DEPTH, FX_CLEAR = -8.5, 1.0, 0.2     # base bottom X, PCB pocket depth, pocket clearance per side
FX_WALL_T, FX_WALL_H = 1.5, 2.0                            # tip wall thickness (Z) and height above the needle axis plane (X)
FX_WALL_Z = (Z_TIP - FX_WALL_T, Z_TIP)                     # tip wall: its rear face at Z_TIP = -7.0 is touched by the needle tips (needles uncompressed)
FX_BLOCK_Z = (Z_TIP, 15.4)                                 # needle block Z range (tip wall to the PCB pocket)
FX_GROOVE_R = 0.78                                         # half-round groove radius for the needle (barrel radius 0.68 + 0.1 clearance)
FX_HALF_Y, FX_BLOCK_HALF_Y = 18.5, 17.5


def lerp(a, b, t):
    return a + (b - a) * t


def ease(t):
    """Cosine ease 0..1."""
    t = min(max(t, 0.0), 1.0)
    return 0.5 - 0.5 * math.cos(math.pi * t)


def dims(z):
    """Outer dimensions of the shell at height z: (xf, xr, yh, rr, rf)."""
    if z <= 20.0:
        yh = lerp(YH_FRONT, YH_MID, ease((z - Z_BODY_TOP) / 11.0))
    elif z <= Y_DOME0:
        yh = YH_MID
    else:
        yh = YH_END + (YH_MID - YH_END) * (1 - ((z - Y_DOME0) / (Z_END - Y_DOME0)) ** DOME_P)
    if z <= 12.0:
        xr = XR_FRONT
    elif z <= 19.0:
        xr = lerp(XR_FRONT, XR_MID, ease((z - 12.0) / 7.0))
    elif z <= X_DOME0:
        xr = XR_MID
    else:
        xr = XR_END + (XR_MID - XR_END) * (1 - ((z - X_DOME0) / (Z_END - X_DOME0)) ** DOME_P)
    xf = FLAT_X_OUT if z <= XF_DOME0 else XF_END + (FLAT_X_OUT - XF_END) * (1 - ((z - XF_DOME0) / (Z_END - XF_DOME0)) ** DOME_P)
    return xf, xr, yh, R_ROUND, R_FLAT


def rounded_d(xf, xr, yh, rr, rf):
    """D-shaped polygon: large radius rr on the round (+X) side, small radius rf on the flat (-X) side."""
    rr = min(rr, yh * 0.95, (xr - xf) * 0.45)
    rf = min(rf, yh * 0.95, (xr - xf) * 0.45)
    big = box(xf, -yh, xr, yh).buffer(-rr, join_style=1, quad_segs=16).buffer(rr, join_style=1, quad_segs=16)
    half = box(xf, -yh, 0.5 * (xf + xr), yh).buffer(-rf, join_style=1, quad_segs=16).buffer(rf, join_style=1, quad_segs=16)
    return unary_union([big, half]).buffer(0)


def outer_poly(z):
    return rounded_d(*dims(z))


def inner_poly(z):
    xf, xr, yh, rr, rf = dims(z)
    return rounded_d(xf + WALL_FLAT, xr - WALL, yh - WALL, max(rr - WALL, 0.8), R_FLAT_IN)


def inner_yh(z):
    return dims(z)[2] - WALL


def loft(poly_fn, z0, z1, step=1.0):
    """Union of convex hulls between consecutive cross-sections (every 'step' mm and at the section knots)."""
    knots = sorted(set([z0, z1] + [float(k) for k in np.arange(z0, z1, step)] + [20.0, 12.0, 19.0, Y_DOME0, X_DOME0, XF_DOME0]))
    knots = [k for k in knots if z0 <= k <= z1]
    out = Manifold()
    for a, b in zip(knots[:-1], knots[1:]):
        pa = np.asarray(poly_fn(a).exterior.coords)[:-1]
        pb = np.asarray(poly_fn(b).exterior.coords)[:-1]
        out += mc.hull_solid(np.vstack([np.column_stack([pa, np.full(len(pa), a)]), np.column_stack([pb, np.full(len(pb), b)])]))
    return out


def bx(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def cyl_x(y, z, x0, x1, r, n=48):
    """Cylinder with its axis along X from x0 to x1 at (y, z)."""
    return Manifold.cylinder(x1 - x0, r, r, n).rotate([0, 90, 0]).translate([x0, y, z])


def cyl_z(x, y, z0, z1, r, n=40):
    """Cylinder with its axis along Z at (x, y)."""
    return mc.cyl(x, y, z0, z1, r, n)


def hex_prism(cx, cy, z0, z1, af, corners_on="x"):
    r = af / math.sqrt(3.0)
    off = 0.0 if corners_on == "x" else math.pi / 6
    return mc.extrude(Polygon([(cx + r * math.cos(off + k * math.pi / 3), cy + r * math.sin(off + k * math.pi / 3)) for k in range(6)]), z0, z1)


# ------------------------------------------------------------------ KiCad PCB readout
def _blocks(text, head):
    out, i = [], 0
    while True:
        i = text.find("(" + head, i)
        if i < 0:
            return out
        d, j = 0, i
        while True:
            d += text[j] == "("
            d -= text[j] == ")"
            if d == 0:
                break
            j += 1
        out.append(text[i:j + 1])
        i = j + 1


def pcb_outline(pcb_path):
    """Polygon of Edge.Cuts (lines and 3-point arcs, sampled) in KiCad board coordinates; end points rounded to 1 um before polygonize."""
    text = open(pcb_path, encoding="utf-8", errors="ignore").read()
    num = r"(-?\d+(?:\.\d+)?)"
    lines = []
    for b in _blocks(text, "gr_line"):
        if "Edge.Cuts" in b:
            s = re.search(r"\(start\s+" + num + r"\s+" + num, b)
            e = re.search(r"\(end\s+" + num + r"\s+" + num, b)
            lines.append(LineString([(float(s.group(1)), float(s.group(2))), (float(e.group(1)), float(e.group(2)))]))
    for b in _blocks(text, "gr_arc"):
        if "Edge.Cuts" in b:
            s, m, e = (re.search(r"\(%s\s+" % k + num + r"\s+" + num, b) for k in ("start", "mid", "end"))
            p0, pm, p1 = [(float(q.group(1)), float(q.group(2))) for q in (s, m, e)]
            ax, ay = p0
            bx_, by_ = pm
            cx, cy = p1
            d = 2 * (ax * (by_ - cy) + bx_ * (cy - ay) + cx * (ay - by_))
            ux = ((ax ** 2 + ay ** 2) * (by_ - cy) + (bx_ ** 2 + by_ ** 2) * (cy - ay) + (cx ** 2 + cy ** 2) * (ay - by_)) / d
            uy = ((ax ** 2 + ay ** 2) * (cx - bx_) + (bx_ ** 2 + by_ ** 2) * (ax - cx) + (cx ** 2 + cy ** 2) * (bx_ - ax)) / d
            r = math.hypot(ax - ux, ay - uy)
            a0, am, a1 = (math.atan2(q[1] - uy, q[0] - ux) for q in (p0, pm, p1))

            def nrm(a):
                return (a + 2 * math.pi) % (2 * math.pi)

            span = nrm(a1 - a0) if nrm(am - a0) < nrm(a1 - a0) else -nrm(a0 - a1)
            lines.append(LineString([(ux + r * math.cos(a0 + span * k / 24), uy + r * math.sin(a0 + span * k / 24)) for k in range(25)]))
    lines = [LineString([(round(x, 3), round(y, 3)) for x, y in ln.coords]) for ln in lines]
    return max(polygonize(unary_union(lines)), key=lambda p: p.area)


def b2s(xb, yb):
    """KiCad board (x_b, y_b) -> STL (Y, Z)."""
    return yb - YB_ROW, Z0 + (xb - XB_J1)


def board_box(xb0, xb1, yb0, yb1, xs0, xs1):
    ya, za = b2s(xb0, yb0)
    yb_, zb = b2s(xb1, yb1)
    return bx(xs0, xs1, min(ya, yb_), max(ya, yb_), min(za, zb), max(za, zb))


Z_PCB_END = b2s(PCB_END_XB, 0)[1]       # 55.86
Z_PCB_FRONT = b2s(PCB_FRONT_XB, 0)[1]   # 15.6


# ------------------------------------------------------------------ reference (check) models
def build_references(pcb_path):
    """Check models in the STL frame: PCB, J3 and mating plug, U1, needles, BNC plug, bend relief, cables, screws, inserts."""
    outline = pcb_outline(pcb_path)
    refs = {"pcb": mc.extrude_x(Polygon([b2s(x, y) for x, y in outline.exterior.coords]).buffer(0), X_B, X_F)}
    hy, hz = b2s(*PCB_H1)
    refs["pcb"] -= cyl_x(hy, hz, X_B - 0.1, X_F + 0.1, 1.6, 48)
    refs["j3"] = board_box(161.5, 168.0, 82.0, 97.0, X_F, X_F + J3_H)
    refs["j3plug"] = board_box(168.0, PCB_END_XB + J3_PLUG_LEN, 83.0, 96.0, X_F, X_F + J3_H + 1.0)
    refs["u1"] = board_box(150.45, 156.25, 91.2, 97.3, X_F, X_F + 1.75)
    needles = Manifold()
    for y in Y_PINS:
        needles += mc.cyl(X_PIN, y, Z_TIP, Z_TIP + NEEDLE_HEAD_L, NEEDLE_HEAD_D / 2, 24)
        needles += mc.cyl(X_PIN, y, Z_TIP + NEEDLE_HEAD_L - 0.01, Z_BARREL_FRONT + 0.01, NEEDLE_PLUNGER_D / 2, 24)
        needles += mc.cyl(X_PIN, y, Z_BARREL_FRONT, Z_BARREL_TAIL, NEEDLE_BARREL_D / 2, 24)
    refs["needles"] = needles
    ax, ay = AX_BNC
    zf = PLUG_Z_FRONT
    plug = mc.cyl(ax, ay, zf, zf + PLUG_KNURL_Z[0], PLUG_FRONT_D / 2, 64)
    plug += mc.cyl(ax, ay, zf + PLUG_KNURL_Z[0], zf + PLUG_KNURL_Z[1], PLUG_KNURL_D / 2, 64)
    plug += mc.cyl(ax, ay, zf + PLUG_KNURL_Z[1], zf + PLUG_BODY_END, PLUG_COLLAR_D / 2, 48)
    plug += mc.cyl(ax, ay, zf + PLUG_BODY_END, SLEEVE_END, SLEEVE_D / 2, 32)
    refs["plug"] = plug
    # ready-made lead (flexible): bare RG-174 from the BNC heat shrink, straight along the BNC axis to RF_BEND_Z[0], S-bend (modelled as a straight slanted segment) to RF_FINAL_X at RF_BEND_Z[1],
    # then straight through the rear hole and the bush to the SMA end (heat shrink and SMA hex nut at the far end, Z = PLUG_Z_FRONT + CABLE_L = SMA front)
    z_sma = PLUG_Z_FRONT + CABLE_L
    r_c = COAX_D / 2
    z_b0, z_b1 = RF_BEND_Z

    def slanted(x0, z0, x1, z1, r):
        """Cylinder of radius r (perpendicular section) whose axis runs from (x0, 0, z0) to (x1, 0, z1): hull of two horizontal ellipses (semi-axis r / cos(tilt) in X)."""
        tilt = math.atan2(x1 - x0, z1 - z0)
        pts = []
        for (xx, zz) in ((x0, z0), (x1, z1)):
            for a in np.linspace(0, 2 * math.pi, 24, endpoint=False):
                pts.append([xx + r / math.cos(tilt) * math.cos(a), r * math.sin(a), zz])
        return mc.hull_solid(np.array(pts))

    s_bend = slanted(ax, z_b0, RF_FINAL_X, z_b1, r_c)
    cable = mc.cyl(ax, ay, SLEEVE_END - 0.5, z_b0, r_c, 24) + s_bend + mc.cyl(RF_FINAL_X, 0.0, z_b1 - 0.01, z_sma - SMA_L - SLEEVE_LEN + 0.5, r_c, 24)
    cable += mc.cyl(RF_FINAL_X, 0.0, z_sma - SMA_L - SLEEVE_LEN, z_sma - SMA_L, SLEEVE_D / 2, 32)
    cable += mc.cyl(RF_FINAL_X, 0.0, z_sma - SMA_L, z_sma, SMA_HEX_D / 2, 48)     # SMA plug modelled as its across-corners cylinder (worst case)
    refs["coax"] = cable
    # cable only (no plug, no SMA end) in its final route, extended forward out of the shell: the lead is in place while the PCB slides in (step A1); the BNC plug hangs outside in front then
    refs["coax_cable"] = mc.cyl(ax, ay, -60.0, z_b0, r_c, 24) + s_bend + mc.cyl(RF_FINAL_X, 0.0, z_b1 - 0.01, Z_END + 60.0, r_c, 24)
    # SMA end alone (hex + heat shrink + 30 mm of cable), on the rear hole axis, in its outside pose (hex front 30 mm behind the end face): pulled out through the hole before the PCB goes in (step A0)
    z_h = Z_END + 30.0
    refs["sma_end"] = (mc.cyl(BUSH_AX[0], BUSH_AX[1], z_h, z_h + SMA_L, SMA_HEX_D / 2, 48) + mc.cyl(BUSH_AX[0], BUSH_AX[1], z_h - SLEEVE_LEN, z_h, SLEEVE_D / 2, 32)
                       + mc.cyl(BUSH_AX[0], BUSH_AX[1], z_h - SLEEVE_LEN - 30.0, z_h - SLEEVE_LEN + 0.01, r_c, 24))
    # LiYY (HELU 4 x 0.14, dia 3.9): straight from the J3 plug along Z through the rear hole and the bush (its end outside is free)
    refs["ffc"] = mc.cyl(X_F + 1.7, 0.0, b2s(176.0, 90)[1], Z_END + 40, FFC_D / 2, 24)
    screws, inserts = Manifold(), Manifold()
    for (ex, ey) in EAR_XY:
        screws += mc.cyl(ex, ey, SEAT_Z - SCREW_HEAD_H, SEAT_Z, SCREW_HEAD_R, 48)
        screws += mc.cyl(ex, ey, SEAT_Z, SEAT_Z + SCREW_L, SCREW_SHANK_R, 32)
        # check model of the insert at the hole diameter (the knurl displaces plastic in reality) with the bore at the screw major diameter
        inserts += mc.cyl(ex, ey, INS_Z0, INS_Z0 + INS_L, INS_HOLE_D / 2 - 0.02, 48) - mc.cyl(ex, ey, INS_Z0 - 0.1, INS_Z0 + INS_L + 0.1, 1.5, 24)
    refs["screws"], refs["inserts"] = screws, inserts
    # set screw M2.5 x 3 (check model at the minor diameter, cone tip): built along +Z with the tip at u = 0, then laid radially at the hole angle
    prof = CrossSection([[(0, 0), (0.45, 0), (SET_CORE_D / 2, 0.35), (SET_CORE_D / 2, SET_L), (0, SET_L)]])
    ss = Manifold.revolve(prof, 32).rotate([0, 90, 0]).translate([SET_R_OUT - SET_L, 0, SET_Z]).rotate([0, 0, SET_ANG]).translate([ax, ay, 0])
    refs["setscrew"] = ss
    return refs


# ------------------------------------------------------------------ printed parts
def load_original(stl_path):
    mesh = trimesh.load(stl_path, force="mesh")
    mesh.merge_vertices()
    parts = sorted(mesh.split(only_watertight=False), key=lambda p: p.bounds[0][2])
    return mc.to_manifold(parts[1]), parts[2]


def modify_lever(lever_tm):
    """Lever = the author's original lever, size unchanged (user, 2026-12-18: the larger paddle version was too big). Only light rounding as requested: (1) concave root fillet
    LEVER_ROOT_R on the ring side of the handle post (a gusset no wider than the arm), (2) convex round LEVER_EDGE_R of the arm-end bottom edge (the red corner in the sketch).
    The ring, the arm outline, the dia 3.6 post and the dia 2.0 set-screw hole are untouched."""
    px, py = LEVER_POST_XY
    m = mc.to_manifold(lever_tm)
    r = LEVER_ROOT_R
    rp, n = LEVER_POST_OLD_R, 12
    prof = [(rp - 0.1, LEVER_ARM_Z1 - 0.05), (rp + r, LEVER_ARM_Z1 - 0.05), (rp + r, LEVER_ARM_Z1)]                  # concave quarter circle between the post wall and the arm top,
    for k in range(1, n + 1):                                                                                          # centre (rp + r, Z1 + r), revolved around the post axis
        th = (math.pi / 2) * (1 - k / n)
        prof.append((rp + r - r * math.cos(th), LEVER_ARM_Z1 + r - r * math.sin(th)))
    prof.append((rp - 0.1, LEVER_ARM_Z1 + r))
    ring = Manifold.revolve(CrossSection([prof]), 48).translate([px, py, 0])
    window = Manifold.cube([rp + r + 0.2, 2 * LEVER_ROOT_W, r + 0.3]).translate([px - rp - r - 0.2, py - LEVER_ROOT_W, LEVER_ARM_Z1 - 0.1])   # ring side of the post, no wider than the arm
    m += ring ^ window
    e = LEVER_EDGE_R
    x1 = float(lever_tm.bounds[1][0])                                                          # arm end (X max of the original lever)
    cutter = Manifold.cube([e + 0.1, 40, e + 0.1]).translate([x1 - e, -20, LEVER_ARM_Z0 - 0.1]) - Manifold.cylinder(40, e, e, 48).rotate([90, 0, 0]).translate([x1 - e, 20, LEVER_ARM_Z0 + e])
    m -= cutter
    return mc.to_trimesh(m)


def modify_body(body):
    """Replace the author's hex (nut) pockets of the two ears by round counterbores for the DIN 912 heads (user request 2026-12-18): the hex pocket is first filled
    (hex prism of the original size from the ear front face to just above its ceiling), then a dia CB_D cylinder is cut from the front face to the seat Z = SEAT_Z.
    The dia 3.0 through hole above the seat (Z 7.4 .. 9.0) is the author's and stays."""
    for (ex, ey) in EAR_XY:
        body += hex_prism(ex, ey, EAR_FACE_Z, POCKET_Z0 + 0.1, 2 * (POCKET_HEX_R + 0.02) * math.sqrt(3) / 2, corners_on="x")
        body -= mc.cyl(ex, ey, EAR_FACE_Z - 0.1, SEAT_Z, CB_D / 2, 64)
    return body


def build_shell():
    """Rounded D-shaped shell with dome. Ears are added before the cavity cut (the cavity trims them); guides, end stop and boss are clipped to the outer solid."""
    outer = loft(outer_poly, Z_BODY_TOP, Z_END)
    ax, ay = AX_BNC
    ears = Manifold()
    for (ex, ey) in EAR_XY:   # column + 45 degree gusset to the wall (rear end down: no unsupported face steeper than 45 degrees)
        sgn = 1 if ey > 0 else -1
        ears += mc.cyl(ex, ey, Z_BODY_TOP, EAR_COL_TOP, EAR_R, 64)
        y_out, y_wall = abs(ey) + EAR_R, YH_MID - 0.5
        z_top = EAR_COL_TOP + (y_out - y_wall)             # 45 degrees: dZ = dY
        pts = [[ex + EAR_R * math.cos(a), sgn * (abs(ey) + EAR_R * math.sin(a)), EAR_COL_TOP] for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
        pts += [[ex + dx, sgn * yy, z_top] for dx in (-3.0, 3.0) for yy in (y_wall, y_wall - 1.0)]
        ears += mc.hull_solid(np.array(pts))
    inner = Manifold()
    for (z0, z1, y_in) in ((Z_PCB_FRONT + 0.6, 24.0, 11.05), (45.0, 54.0, 7.8)):    # card guides above the board edges, slices follow the wall
        ledge = inner_yh(z1) - y_in
        taper = ledge if ledge > 1.8 else 0.0     # v0.5: a rear end ledge wider than 1.8 mm gets a 45 degree underside (slicer needed 100+ support blocks under the 4.3 mm ledge once the dome moved back)
        for z in np.arange(z0, z1, 0.5):
            y_i = y_in + max(0.0, z + 0.5 - (z1 - taper))
            inner += bx(X_F + GUIDE_GAP, X_F + 1.8, y_i, inner_yh(z + 0.25) + 0.8, z, z + 0.5)
            inner += bx(X_F + GUIDE_GAP, X_F + 1.8, -(inner_yh(z + 0.25) + 0.8), -y_i, z, z + 0.5)
    z_stop = Z_PCB_END + STOP_GAP                                                     # PCB end stop: wedge beside the J3 plug, 45 degree underside
    wedge = Polygon([(7.0, z_stop), (14.0, z_stop), (14.0, z_stop + 9.0), (7.0, z_stop + 2.0)])
    inner += mc.extrude_x(wedge, X_B - 0.2, X_F)
    inner += mc.extrude_x(Polygon([(-y, z) for y, z in wedge.exterior.coords]).buffer(0), X_B - 0.2, X_F)
    hy, hz = b2s(*PCB_H1)
    inner += cyl_x(hy, hz, -1.2, X_B - 0.04, 3.0, 48)                                 # boss under the PCB around the pin hole
    cavity = loft(inner_poly, Z_BODY_TOP - 0.01, Z_CAV_END)
    cavity += mc.cyl(ax, ay, Z_BODY_TOP - 0.01, LEVER_TOP_Z + LEVER_CLEAR, LEVER_RING_R + LEVER_CLEAR, 96)
    fan = [(ax, ay)] + [(ax + LEVER_ARM_REACH * math.cos(math.radians(a)), ay + LEVER_ARM_REACH * math.sin(math.radians(a))) for a in np.linspace(-LEVER_SWEEP, LEVER_SWEEP, 41)]
    cavity += mc.extrude(Polygon(fan), Z_BODY_TOP - 0.01, LEVER_TOP_Z + LEVER_FAN_CLEAR)
    cavity += bx(WIN_CLIP_X, XR_FRONT + 2.0, -(YH_FRONT + 1.0), YH_FRONT + 1.0, Z_BODY_TOP - 0.01, LEVER_TOP_Z + LEVER_FAN_CLEAR)   # squares the window ends: the top and bottom walls end in a full-thickness cut face instead of the knife edge the oblique fan edge left on the curved corner (thin-feature check, user remark 2026-12-18)
    shell = (outer + ears) - cavity
    shell += inner ^ outer
    for (ex, ey) in EAR_XY:   # v0.5: wall pad around each insert hole inside the cavity: the hole used to come within 0.3 mm of the cavity wall (thin-feature check); now >= 1.5 mm of plastic all round, 45 degree top (no flat ceiling)
        r_pad = INS_HOLE_D / 2 + 1.5
        z_pad = Z_BODY_TOP + INS_HOLE_DEPTH + 1.0
        shell += mc.cyl(ex, ey, Z_BODY_TOP, z_pad, r_pad, 64)
        shell += Manifold.cylinder(1.2, r_pad, r_pad - 1.2, 64).translate([ex, ey, z_pad - 0.01])
    for (ex, ey) in EAR_XY:   # blind holes opening towards the front: heat-set insert hole, then screw clearance
        shell -= mc.cyl(ex, ey, Z_BODY_TOP - 0.01, Z_BODY_TOP + INS_HOLE_DEPTH, INS_HOLE_D / 2, 48)
        shell -= mc.cyl(ex, ey, Z_BODY_TOP - 0.01, SCREW_HOLE_END, SCREW_HOLE_D / 2, 32)
    bx_, by_ = BUSH_AX
    shell -= mc.cyl(bx_, by_, Z_CAV_END - 0.01, Z_END + 0.1, REAR_HOLE_D / 2, 64)   # rear hole for the SMA plug, the LiYY and the cable bush (the old LiYY hole is gone: blind since v0.5)
    # clearance of the bush tube (radius 5.7 about X 4.9 reaches X -0.8) in the flat wall (inner face X -0.7): a 0.2 mm deep relief, cylinder 0.1 mm larger than the tube, from just behind the J3 plug end to the cavity ceiling
    shell -= mc.cyl(bx_, by_, Z_END - BUSH_GROOVE_W - BUSH_FING_L - 0.4, Z_CAV_END + 0.01, BUSH_SHAFT_D / 2 + 0.1, 64)
    shell -= Manifold.cylinder(BUSH_CSK_Z + 0.1, REAR_HOLE_D / 2, REAR_HOLE_D / 2 + (BUSH_CSK_Z + 0.1) * BUSH_CSK / BUSH_CSK_Z, 64).translate([bx_, by_, Z_END - BUSH_CSK_Z])   # countersink seat of the bush collar (same 60 degree cone)
    y0, y1 = b2s(J2_XB, J2_YB[0])[0], b2s(J2_XB, J2_YB[1])[0]
    zc = b2s(J2_XB, 0)[1]
    # debug opening over J2: hexagonal (45 degree ends) so that, printed rear end down, the ends need no support; the flat roof is a short bridge
    h = DEBUG_HALF_H
    ek = 0.7 * h    # end run (Y) per half-height: 35 degrees from vertical, steeper than the 45 degree print limit
    ya, yb2 = y0 - DEBUG_MARGIN_Y, y1 + DEBUG_MARGIN_Y
    hexo = Polygon([(ya + ek, zc - h), (yb2 - ek, zc - h), (yb2, zc), (yb2 - ek, zc + h), (ya + ek, zc + h), (ya, zc)])
    shell -= mc.extrude_x(hexo, FLAT_X_OUT - 0.5, X_B + 0.05)      # v0.5: cut up to X_B + 0.05 (was X_B - 0.05): the cut now ends beyond the inner wall face, so no 0.4 mm lip is left around the opening
    lab = box(-LABEL_W / 2 + LABEL_R, LABEL_Z0 + LABEL_R, LABEL_W / 2 - LABEL_R, LABEL_Z0 + LABEL_L - LABEL_R).buffer(LABEL_R, quad_segs=12)
    shell -= mc.extrude_x(lab, XR_MID - LABEL_DEPTH, XR_MID + 0.6)                                                                     # label recess
    shell -= cyl_x(hy, hz, FLAT_X_OUT - 0.5, X_B, 1.6, 32)                                                                             # pin hole dia 3.2 (shaft 3.1)
    shell -= cyl_x(hy, hz, FLAT_X_OUT - 0.5, FLAT_X_OUT + PIN_CB_DEPTH, 2.9, 48)                                                       # pin head recess (head stands 0.5 mm proud)
    return shell


def build_pin(crest_d=PIN_CREST_D):
    """PCB retaining pin: push rivet from the flat-wall side through wall, boss and the H1 hole; the barb snaps over F.Cu. Axis X at the H1 position.
    crest_d = barb crest diameter: PIN_CREST_D for the relaxed (seated) pin, PIN_SHAFT_D for the flexed pin used in the insertion sweep (a rigid sweep cannot model the flex)."""
    hy, hz = b2s(*PCB_H1)
    x_h0 = FLAT_X_OUT - 0.5                                    # outer face of the head: 0.5 mm outside the flat face, inner face on the recess floor (FLAT_X_OUT + PIN_CB_DEPTH)
    pin = cyl_x(hy, hz, x_h0, x_h0 + PIN_HEAD_T, PIN_HEAD_D / 2, 48)
    pin += cyl_x(hy, hz, x_h0, X_F, PIN_SHAFT_D / 2, 40)
    barb = Manifold.revolve(CrossSection([[(0, 0), (PIN_SHAFT_D / 2, 0), (crest_d / 2, 0.3), (crest_d / 2, 0.7), (1.1, 1.5), (0, 1.5)]]), 40)
    pin += barb.rotate([0, 90, 0]).translate([X_F, hy, hz])
    pin -= bx(X_B - 0.6, X_F + 1.6, hy - 2.2, hy + 2.2, hz - PIN_SLOT / 2, hz + PIN_SLOT / 2)     # slot so the prongs flex
    return pin


def wedge_cut(ax, ay, a0, a1, z0, z1, r0=3.9, r1=6.2, n=12):
    """Annular wedge (angles a0..a1 in degrees about the BNC axis, radii r0..r1, Z z0..z1) as a Manifold: used for the slits between the bush tongues."""
    angs = np.radians(np.linspace(a0, a1, n))
    pts = [(ax + r1 * math.cos(a), ay + r1 * math.sin(a)) for a in angs] + [(ax + r0 * math.cos(a), ay + r0 * math.sin(a)) for a in angs[::-1]]
    return mc.extrude(Polygon(pts), z0, z1)


def stadium_pts(ax, z, dx, r, n=24):
    """Points (n per lobe) of the two circles dia 2 r centred at ax -+ dx at height z: their convex hull is a stadium (slot) section. Used with mc.hull_solid for the tapering relief."""
    out = []
    for cx in (ax - dx, ax + dx):
        for a in np.linspace(0, 2 * math.pi, n, endpoint=False):
            out.append([cx + r * math.cos(a), r * math.sin(a), z])
    return out


def relief_solid(ax, ay, z0, z1, d0, r0, d1, r1, steps):
    """Strain relief shape: union of convex hulls of consecutive slices, each slice a stadium (lobes -+d about the axis, radius r) that blends linearly from (d0, r0) at z0 to (d1, r1) at z1.
    d = 0 gives a round section of radius r. 0.5 mm slice pitch: the facets are finer than the print layer is thick."""
    solid = Manifold()
    for i in range(steps):
        ta, tb = i / steps, (i + 1) / steps
        pts = (stadium_pts(0.0, z0 + ta * (z1 - z0), d0 + ta * (d1 - d0), r0 + ta * (r1 - r0)) + stadium_pts(0.0, z0 + tb * (z1 - z0), d0 + tb * (d1 - d0), r0 + tb * (r1 - r0)))
        solid += mc.hull_solid(np.array(pts)).translate([ax, ay, 0])
    return solid


def build_bush(slit_w=None, flexed=False):
    """Printed snap-in cable bush for TWO cables (one part; reference design, see Mechanical_Hardware_Database\\reference_designs\\CABLE_BUSH_SNAP_IN.md). Axis = BUSH_AX, Z as in the shell.
    From outside to inside: strain relief (blends from the round collar into a stadium 11.0 x 7.6 with a stadium bore of two lobes dia 4.4), collar on the outer face Z_END,
    panel zone in the hole, panel groove (BUSH_GROOVE_W, the wall sits in it), then a tube BUSH_FING_L long reaching into the cavity (wall 1.6 mm, bore dia 7.8). Three TONGUES, rooted at the
    inner end ring and pointing outwards, carry the barbs (45 degree lead-in ramp, catch face perpendicular to the axis directly behind the wall); three POSTS (3.5 mm wide, full wall) connect the
    inner ring to the collar. In the tongue sectors the tube is cut away between the catch face and the collar (windows): the housing wall sits in these windows.
    The tongues are about 7.6 mm long and flex inwards when the barbs pass the hole. A cable slit (BUSH_SLIT_W, centred on the RF axis, through tongue T1 = two half tongues, the panel zone, the collar
    and the relief) lets the bush be pressed sideways onto the RF lead; the LiYY is threaded endwise. flexed=True: sweep model with the barbs pressed in to the tube diameter (a rigid sweep cannot flex);
    slit_w overrides the cable slit width. Printed as built: inner end ring down, collar and relief up."""
    slit_w = BUSH_SLIT_W if slit_w is None else slit_w
    ax, ay = BUSH_AX
    z_catch = Z_END - BUSH_GROOVE_W                       # barb catch face (behind the wall)
    z_free = z_catch - BUSH_FING_L                        # inner end of the tube
    r_tube, r_barb = BUSH_SHAFT_D / 2, (BUSH_SHAFT_D / 2 if flexed else BUSH_BARB_D / 2)
    r_fb = BUSH_FING_BORE_D / 2
    z_cone0 = Z_END + BUSH_COLLAR_T                       # top of the collar = start of the relief
    z_top = z_cone0 + BUSH_CONE_L
    pts = [(r_fb, z_free), (r_tube - BUSH_LEAD, z_free), (r_tube, z_free + BUSH_LEAD), (r_tube, z_catch - BUSH_BARB_RISE), (r_barb, z_catch), (r_tube, z_catch),
           (r_tube, Z_END - BUSH_CSK_Z), (BUSH_COLLAR_D / 2, Z_END), (BUSH_COLLAR_D / 2, z_cone0), (r_fb, z_cone0)]
    bush = Manifold.revolve(CrossSection([pts]), 64).translate([ax, ay, 0])
    r_lobe = BUSH_LOBE_D / 2
    relief = relief_solid(ax, ay, z_cone0 - 0.001, z_top, 0.0, BUSH_COLLAR_D / 2, BUSH_LOBE_DX, r_lobe + BUSH_WALL, 28)
    relief -= relief_solid(ax, ay, z_cone0 - 0.01, z_top + 0.1, 0.0, r_fb, BUSH_LOBE_DX, r_lobe, 28)      # bore: round dia 7.8 at the collar, stadium of two lobes at the tip
    bush += relief
    z_root = z_free + BUSH_TONGUE_ROOT                                                       # tongues start above the inner end ring
    z_csk = Z_END - BUSH_CSK_Z                                                               # where the collar cone leaves the tube (inside the housing countersink)
    s_cone = BUSH_CSK_Z / BUSH_CSK                                                           # cone slope dz/dr (60 degrees from the horizontal): collar underside
    s_roof = math.tan(math.radians(BUSH_ROOF_DEG))                                           # window roof slope: steeper than 45 degrees, reaches the bore below the collar top (no flat shelf)
    roof = Manifold.revolve(CrossSection([[(r_fb - 0.05, z_catch), (r_tube + 0.05, z_catch), (r_tube + 0.05, z_csk - 0.05), (r_tube, z_csk), (r_fb - 0.05, z_csk + (r_tube - r_fb + 0.05) * s_roof)]]), 64).translate([ax, ay, 0])   # window profile with a 50 degree roof rising inwards
    # Sector layout (degrees about the bush axis, counter-clockwise from +X, starting at the start of tongue T1): BUSH_LAYOUT = (kind, width) pairs, each followed by an axial slit.
    # T1 is centred on the direction of the slit: the slit x offset from the bush axis, seen at the tube mid radius. No barb may face the flat housing wall (angles 155 to 205 deg: the cavity ends at
    # X = -0.7 there): the layout puts the wide post Pb across 165..218 deg.
    t1_c = math.degrees(math.acos((BUSH_SLIT_X - ax) / ((r_tube + r_fb) / 2)))
    a, tongues, posts, slits = t1_c - BUSH_LAYOUT[0][1] / 2, [], [], []
    for kind, w in BUSH_LAYOUT:
        (tongues if kind == "T" else posts).append((a, a + w))
        slits.append((a + w, a + w + BUSH_SLIT_DEG))
        a += w + BUSH_SLIT_DEG
    for s0, s1 in slits:                                                                     # axial slits between tongues and posts, through the whole wall (from the bore outwards)
        bush -= wedge_cut(ax, ay, s0, s1, z_root, z_catch + 0.01, r0=r_fb - 0.05, r1=6.2)
    for t0, t1 in tongues:                                                                   # window: the housing wall sits here, 60 degree roof (no flat ceiling)
        bush -= wedge_cut(ax, ay, t0 - BUSH_SLIT_DEG, t1 + BUSH_SLIT_DEG, z_catch, Z_END + 2.5, r0=r_fb - 0.05, r1=r_tube + 0.05) ^ roof
    if not flexed:                                                                           # no barb on the posts (they cannot flex)
        for p0, p1 in posts:
            bush -= wedge_cut(ax, ay, p0, p1, z_catch - BUSH_BARB_RISE - 0.01, z_catch + 0.01, r0=r_tube + 0.005, r1=6.2)
    bush -= bx(BUSH_SLIT_X - slit_w / 2, BUSH_SLIT_X + slit_w / 2, ay, ay + 8.0, z_free - 0.1, z_top + 0.1)  # cable slit on the RF axis, full length, through the middle of tongue T1 (two half tongues)
    return bush


def build_coupon():
    """Fit test plate for the cable bush: 24 x 14 x 2.4 with the dia REAR_HOLE_D hole (same wall thickness as the shell rear wall), lies on the bed."""
    plate = bx(-12, 12, -7, 7, 0, 2.4)
    plate -= cyl_z(0, 0, -0.1, 2.5, REAR_HOLE_D / 2)
    return plate - Manifold.cylinder(BUSH_CSK_Z + 0.1, REAR_HOLE_D / 2, REAR_HOLE_D / 2 + (BUSH_CSK_Z + 0.1) * BUSH_CSK / BUSH_CSK_Z, 64).translate([0, 0, 2.4 - BUSH_CSK_Z])   # same countersink as the shell


def build_fixture(pcb_outline_poly):
    """Soldering fixture (one part, no lid; user request 2026-12-18) in the STL frame, X up: PCB pocket, a needle block with half-round grooves along the whole needle
    (the needles lie free and UNCOMPRESSED, plunger fully extended) and a tip wall: the rounded tips rest against the wall, so every needle tip - the functional end -
    is at the same distance from the PCB (Z_TIP = -7.0 from the wall face to the J1 row at 26.18)."""
    pocket_poly = Polygon([b2s(x, y) for x, y in pcb_outline_poly.exterior.coords]).buffer(FX_CLEAR, join_style=1)
    x_top = X_B + FX_POCKET_DEPTH
    z_wall0 = FX_WALL_Z[0]
    base = bx(FX_BOTTOM, x_top, -FX_HALF_Y, FX_HALF_Y, z_wall0, Z_PCB_END + 3.0)
    base += bx(x_top - 0.1, X_PIN, -FX_BLOCK_HALF_Y, FX_BLOCK_HALF_Y, FX_BLOCK_Z[0], FX_BLOCK_Z[1])
    base += bx(x_top - 0.1, X_PIN + FX_WALL_H, -FX_BLOCK_HALF_Y, FX_BLOCK_HALF_Y, FX_WALL_Z[0], FX_WALL_Z[1])
    base -= mc.extrude_x(pocket_poly, X_B, x_top + 3.0)
    for y in Y_PINS:
        base -= cyl_z(X_PIN, y, FX_BLOCK_Z[0], FX_BLOCK_Z[1] + 0.1, FX_GROOVE_R)              # half-round groove along the whole needle (block top = needle axis)
    base -= bx(FX_BOTTOM - 0.1, X_B + 0.01, -4.0, 4.0, 49.0, 53.0)    # finger window under the PCB tail to push the board out
    return base


PRINT_FILES = {   # name : (key, print orientation preset, note)
    "AP-M-101-B_body": ("body", "flip_z", "STL body with round counterbores for the DIN 912 heads; front (scope) face UP: counterbores open upwards, no support in the pockets"),
    "AP-M-102-E_shell": ("shell", "flip_z", "REAR END DOWN, opening up; dome, ears and cavity need no support; rear hole dia 11.1 for the two-cable bush, LiYY hole blind"),
    "AP-M-104-A_lever": ("lever", "as_is", "lever, original size with root fillet R2.0 and arm-end round R1.5; ring face down"),
    "AP-M-105-B_pcb_pin": ("pin", "x_up", "head down, shaft up (head 1.2 thick, shaft 3.1, slot 0.8)"),
    "AP-M-106-B_bush_fit_coupon": ("coupon", "as_is", "flat on the bed; dia 11.1 hole for the bush fit test"),
    "AP-M-107-B_cable_bush": ("bush", "as_is", "two-cable snap-in bush: tongue end down, collar and relief up (60 degree collar underside, no support)"),
    "AP-M-201-A_fixture_base": ("fx_base", "x_up", "needle soldering fixture (one part, no lid); bottom down"),
}


def rotate_about_axis(m_tm, deg):
    q = m_tm.copy()
    q.apply_transform(trimesh.transformations.rotation_matrix(math.radians(deg), [0, 0, 1], [AX_BNC[0], AX_BNC[1], 0]))
    return q


def assembly_steps():
    """The assembly sequence as sweep steps (direction, offsets). Moving parts travel d * direction; d = 0 is the seated pose."""
    S = asw
    return [
        dict(name="A0 SMA end of the lead pulled out through the dia 11.5 rear hole (+Z, on the hole axis, before anything else is inside)", moving=["sma_end"], fixed=["shell"],
             direction=[0, 0, 1], offsets=S.offsets(-75, 0, 1.5), note="SMA hex 9.24 across corners in the dia 11.5 hole; the lead is flexible: it is then bent into its S-bend (not swept)"),
        dict(name="A1 PCB + needles + J3 plug + LiYY into the shell (slide +Z from the front), the lead already in its route", moving=["pcb", "needles", "j3", "j3plug", "u1", "ffc"],
             fixed=["shell", "inserts", "coax_cable"], direction=[0, 0, 1], offsets=S.offsets(-58, 0, 1.5),
             note="PCB under the card guides, tail to the end stop; the RF lead in its S-bend passes the J3 plug (0.27 mm) and the LiYY leaves through the rear hole; the BNC plug hangs outside in front"),
        dict(name="A2 retaining pin from outside through wall, boss and H1 hole (+X)", moving=["pin_c"], fixed=["shell", "pcb"], direction=[1, 0, 0],
             offsets=S.offsets(-8, 0, 0.5), note="push-rivet barb flexed to the shaft diameter (rigid sweep); relaxed barb sits beyond F.Cu, see seated overlaps"),
        dict(name="A3 BNC plug of the lead slides into the shell from the front (+Z) to its seat", moving=["plug"],
             fixed=["shell", "pcb", "needles", "j3", "j3plug", "u1", "ffc", "pin", "inserts"], direction=[0, 0, 1], offsets=S.offsets(-60, 0, 1.5),
             note="the cable behind the plug is already in its route (threaded through the plug sleeve in the model: not part of this sweep)"),
        dict(name="A3a cable bush pressed sideways onto the RF lead outside the wall (+Y; the slit at the RF axis is 2.9 wide, the lead is 2.7)", moving=["bush_up"],
             fixed=["coax", "shell"], direction=[0, 1, 0], offsets=S.offsets(-14, 0, 1.0), note="bush held 11.7 mm outside the hole (tube ends clear of the wall); the LiYY is threaded endwise through its lobe (not swept)"),
        dict(name="A3b cable bush pressed into the rear hole (-Z): tongues flexed in, barbs snap behind the wall, collar seats in the countersink", moving=["bush_f"], fixed=["shell", "coax", "ffc"],
             direction=[0, 0, -1], offsets=S.offsets(-11.5, 0, 0.5), note="shaft dia 11.4 in the dia 11.5 hole; barb crest 12.3 flexed to 11.4 for the rigid sweep; both cables fixed in their final route; fit to be measured on the coupon [?]"),
        dict(name="A4 lever slides over the plug nut (+Z from the front)", moving=["lever"], fixed=["shell", "plug", "coax", "pcb", "needles", "pin", "bush", "inserts"],
             direction=[0, 0, 1], offsets=S.offsets(-30, 0, 1.5), note="ring over the knurl, arm outside the shell"),
        dict(name="A5 body onto the front (+Z): needle tips enter the dia 2.0 holes, plug enters the bore, ring enters the pocket", moving=["body"],
             fixed=["shell", "lever", "plug", "coax", "pcb", "needles", "j3", "j3plug", "u1", "ffc", "pin", "bush", "inserts"], direction=[0, 0, 1], offsets=S.offsets(-30, 0, 1.0),
             note="nominal alignment, no tolerance"),
        dict(name="A6 screws M3x10 through the body ears into the inserts (+Z from the front)", moving=["screws"], fixed=["body", "shell", "inserts", "lever", "plug", "needles"],
             direction=[0, 0, 1], offsets=S.offsets(-24, 0, 1.0), note="heads end 0.4 mm below the ear front face (round counterbore dia 6.2)"),
        dict(name="A7 set screw M2.5x3 radially into the lever ring hole (lever at 0 deg), stops 0.5 mm before the nut", moving=["setscrew"],
             fixed=["body", "shell", "lever", "plug", "screws"], direction=[-math.cos(math.radians(SET_ANG)), -math.sin(math.radians(SET_ANG)), 0],
             offsets=S.offsets(-25, -0.6, 0.6), note="screw tip reaches the nut at offset -0.49 (cone tip into the knurl, intended)"),
    ]


def fixture_steps():
    S = asw
    return [
        dict(name="F1 PCB lowered into the pocket (-X)", moving=["pcb", "j3", "u1"], fixed=["fx_base"], direction=[1, 0, 0], offsets=S.offsets(14, 0, 1.0), note="B.Cu on the pocket floor"),
        dict(name="F2 needles laid uncompressed into the grooves, tips against the tip wall (-X drop)", moving=["needles"], fixed=["fx_base", "pcb", "u1", "j3"], direction=[1, 0, 0], offsets=S.offsets(14, 0, 0.5),
             note="needle tips touch the tip wall; the needles lie free over their whole length"),
    ]


def run(args):
    os.makedirs(args.out, exist_ok=True)
    log, ok = [], True

    def say(s):
        log.append(s)
        print(s)

    body0, lever = load_original(args.stl)
    lever = modify_lever(lever)
    man = {"body": modify_body(body0), "shell": build_shell(), "pin": build_pin(), "pin_c": build_pin(PIN_SHAFT_D), "coupon": build_coupon(),
           "bush": build_bush(), "bush_f": build_bush(flexed=True)}
    refs = build_references(args.pcb)
    man["fx_base"] = build_fixture(pcb_outline(args.pcb))
    tm = {k: mc.to_trimesh(v) for k, v in man.items()}
    tm["lever"] = lever
    tm.update({k: mc.to_trimesh(v) for k, v in refs.items()})
    tm["bush_up"] = tm["bush"].copy()
    tm["bush_up"].apply_translation([0, 0, BUSH_GROOVE_W + BUSH_FING_L + 0.5])      # bush held outside the hole (finger ends clear of the wall) for the sideways step A3a
    for k in ("body", "shell", "pin", "coupon", "bush", "fx_base"):
        t = tm[k]
        t.export(os.path.join(args.out, f"{k}.stl"))
        say(mc.mesh_report(k, t) + f" volume={t.volume:.0f}mm3")
        if not (t.is_watertight and len(t.split()) == 1):
            ok = False
            say(f"  FAIL: {k} is not a single watertight solid")
    lever.export(os.path.join(args.out, "lever.stl"))
    for nm in refs:
        tm[nm].export(os.path.join(args.out, f"ref_{nm}.stl"))

    say("--- 1. seated overlaps in the final pose (mm3), must be 0 ---")
    final = {}
    for rn in ("pcb", "j3", "j3plug", "u1", "needles", "plug", "bush", "coax", "ffc", "screws", "inserts", "pin", "setscrew"):
        if rn == "bush":     # the bush also reaches into the cavity: check it against the PCB side parts, the lead and the cable too
            for other in ("pcb", "j3", "j3plug", "u1", "ffc", "pin", "coax", "inserts"):
                v = asw.overlap_volume(tm["bush"], tm[other])
                final[f"bush|{other}"] = v
                ok = ok and v < 0.5
                if v >= 0.05:
                    say(f"  bush x {other:8s} {v:9.2f}   <-- COLLISION")
        for pn in ("body", "shell"):
            if rn == "pin" and pn == "body":
                continue
            v = asw.overlap_volume(tm[rn], tm[pn])
            final[f"{rn}|{pn}"] = v
            ok = ok and v < 0.5
            if v >= 0.05:
                say(f"  {rn:8s} x {pn:6s} {v:9.2f}" + ("   <-- COLLISION" if v >= 0.5 else ""))
    v = asw.overlap_volume(tm["body"], tm["shell"])
    final["body|shell"] = v
    ok = ok and v < 0.5
    say(f"  all other pairs 0.00; body x shell {v:.2f}")
    v = asw.overlap_volume(tm["pin"], tm["pcb"])
    final["pin|pcb"] = v
    ok = ok and v < 0.5
    say(f"  relaxed pin x pcb {v:.2f} mm3 (barb crest dia {PIN_CREST_D} sits beyond F.Cu; shaft dia {PIN_SHAFT_D} in the dia 3.2 hole)")
    edge = outer_poly(Z_END).exterior.distance(Point(BUSH_AX))     # distance from the bush axis to the outline of the rear end face
    say(f"  rear end face: rim around the dia {REAR_HOLE_D} hole {edge - REAR_HOLE_D / 2:.2f} mm; bush collar dia {BUSH_COLLAR_D} margin to the face edge {edge - BUSH_COLLAR_D / 2:.2f} mm")
    ok = ok and (edge - REAR_HOLE_D / 2) >= 1.5 and (edge - BUSH_COLLAR_D / 2) >= 0.3
    say(f"  screw head top Z {SEAT_Z - SCREW_HEAD_H:.2f} vs ear front face Z {EAR_FACE_Z:.2f}: recessed {SEAT_Z - SCREW_HEAD_H - EAR_FACE_Z:.2f} mm; screw tip Z {SEAT_Z + SCREW_L:.2f} "
        f"(insert Z {INS_Z0:.1f}..{INS_Z0 + INS_L:.1f}, clearance hole to Z {SCREW_HOLE_END:.1f})")

    say("--- 2. lever rotation about the BNC axis (overlap with shell / body, mm3) ---")
    sw2 = []
    for ang in range(-60, 61, 10):
        lv = rotate_about_axis(lever, ang)
        sw2.append((ang, asw.overlap_volume(lv, tm["shell"]), asw.overlap_volume(lv, tm["body"])))
    free = [ang for ang, a, b in sw2 if a < 0.5 and b < 0.5]
    say(f"  free angles: {free}")
    ok = ok and (0 in free) and len(free) >= 9

    say("--- 2b. set screw hole in the lever ring (user question 2026-12-18) ---")
    v_ss_lever = asw.overlap_volume(tm["setscrew"], lever)
    v_ss_plug = asw.overlap_volume(tm["setscrew"], tm["plug"])
    say(f"  M2.5x3 check model (minor dia {SET_CORE_D}) x lever {v_ss_lever:.2f} mm3 (must be 0: hole dia {SET_HOLE_D} is the M2.5 tap drill), "
        f"x plug nut {v_ss_plug:.2f} mm3 (intended: cone tip {SET_R_OUT - SET_L:.2f} vs nut r {PLUG_KNURL_D / 2:.2f} = {PLUG_KNURL_D / 2 - (SET_R_OUT - SET_L):.2f} mm indentation)")
    ok = ok and v_ss_lever < 0.5
    key_free = []
    for ang in range(-45, 46, 5):   # hex key path along the hole axis for the lever turned by ang
        a = math.radians(SET_ANG + ang)
        path = trimesh.creation.cylinder(radius=KEY_D / 2, height=25.0, sections=24)
        path.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [0, 1, 0]))       # axis Z -> X
        path.apply_translation([SET_R_OUT + 12.5, 0, SET_Z])
        path.apply_transform(trimesh.transformations.rotation_matrix(a, [0, 0, 1]))
        path.apply_translation([AX_BNC[0], AX_BNC[1], 0])
        if asw.overlap_volume(path, tm["body"]) < 0.01 and asw.overlap_volume(path, tm["shell"]) < 0.01:
            key_free.append(ang)
    say(f"  hex key path (dia {KEY_D}, 25 mm) free for lever angles: {key_free}")
    ok = ok and (0 in key_free)

    say("--- 3. assembly sequence (rigid sweeps; d = 0 is the seated pose) ---")
    ok = asw.run_sequence(assembly_steps(), tm, say=say) and ok

    say("--- 4. soldering fixture (X up; PCB and uncompressed needles in the fixture frame) ---")
    fx_ok = asw.run_sequence(fixture_steps(), tm, say=say)
    for nm in ("pcb", "needles", "u1", "j3"):
        v = asw.overlap_volume(tm[nm], tm["fx_base"])
        say(f"  seated {nm} x fx_base {v:.2f} mm3")
        fx_ok = fx_ok and v < 0.5
    gap = Z_TIP - FX_WALL_Z[1]
    say(f"  needle tip Z {Z_TIP:.2f} vs tip wall face Z {FX_WALL_Z[1]:.2f}: contact (gap {gap:.2f} mm); tail on the J1 row Z {Z_BARREL_TAIL:.2f}")
    ok = ok and fx_ok

    say("--- 5. printability (print orientation; overhangs > 45 deg, bridges) ---")
    pdir = os.path.join(args.out, "print")
    os.makedirs(pdir, exist_ok=True)
    verdicts, thin = {}, {}
    for name, (key, how, note) in PRINT_FILES.items():
        m = pc.to_print_orientation(tm[key], how)
        m.export(os.path.join(pdir, name + ".stl"))
        say(f"  print/{name}.stl  [{note}]")
        verdicts[name] = pc.overhang_report(f"  {name}", m, say=say)["verdict"]
        thin[name] = tf.check(m, name, say=say)       # second, independent screen of thin ribs / walls (user remark 2026-12-18); the load check of slender members is in ..\analysis\
    # Gate (v0.5): every part designed here must pass (shell, pin, coupon, two-cable bush, fixture). The body and the lever are the author's geometry (third-party design): their thin features are
    # reported, never changed unasked (user rule), and are listed in the README "Thin-feature review" with pictures for the user's decision.
    gated = ("AP-M-102-E_shell", "AP-M-105-B_pcb_pin", "AP-M-106-B_bush_fit_coupon", "AP-M-107-B_cable_bush", "AP-M-201-A_fixture_base")
    thin_ok = all(thin[n]["ok"] for n in gated)
    say("  thin-feature gate (" + ", ".join(gated) + "): " + ("PASS" if thin_ok else "FAIL"))
    ok = ok and thin_ok
    json.dump({"final_overlaps": final, "lever": sw2, "ok": ok, "print": verdicts, "thin_ok": {n: thin[n]["ok"] for n in thin}}, open(os.path.join(args.out, "checks.json"), "w"), indent=1, default=str)
    say("RESULT: " + ("PASS" if ok else "FAIL"))
    open(os.path.join(args.out, "checks.txt"), "w", encoding="utf-8").write("\n".join(log) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(here, "out"))
    ap.add_argument("--stl", default=os.path.join(here, "..", "AutoProbePartsV24.stl"))
    ap.add_argument("--pcb", default=os.path.join(here, "..", "..", "autoprobe.kicad_pcb"))
    sys.exit(run(ap.parse_args()))
