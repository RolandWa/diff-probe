"""cable_clip.py - DP-M-104-C: compact CURL clip for the TWO cables of the AutoProbe interface (RF lead dia 2.7 + LiYY 4x0.14 dia 3.9). MASTER generator, checks and calculations (revision C).

PURPOSE
    Standard printed cable clip for every project that uses the AutoProbe interface (AutoProbe interface plug enclosure v05, diff-probe enclosure, future probes). Revision C (user proposal 2026-12-23, picture
    cad\\Cable_clip-conception.png drawn in red on the STL of revision B): the long straight arms of revisions A / B are REMOVED; each of the two rings becomes a compact, rounded, hook-like C-curl that wraps
    its cable by more than 180 degrees (here about 250 degrees) with a narrow entry slit between the rounded hook lips; the rings stay joined side by side by a shared wall; the entry slits face
    opposite diagonals (RF ring: lower left, LiYY ring: upper right) so that the pair looks like two interlocking curls (an "S" pair). The clip is put on the cables at most TWICE (user), so the snap class is
    `once` (max 3 assemblies, strain limit 2.0 % across / in the layer plane as in MECHANICAL_DESIGN_RULES and snapfit_sim.py), which allows a stiffer curl with a larger interference and better retention.
    Result: 11.8 x 7.3 x 8.0 mm (revision B 14.8 x 11.8 x 8, revision A 22.7 x 11.8 x 8).

USAGE
    cd ...\\diff-probe\\Autoprobe\\autoprobe\\cad\\cable_clip
    python -B cable_clip.py [--out out] [--no-thin]
    Environment: Python 3.12, numpy, trimesh, shapely, manifold3d; D:\\Ansys_proj\\Mechanical_Hardware_Database\\scripts (mech_cad_lib, assembly_sweep, thin_feature_check) and snapfit\\snapfit_sim.py (sys.path set below).
    Outputs in <out>: DP-M-104-C_cable_clip.stl (print orientation: lying flat on its plan profile), DP-M-104-C_cable_clip_flexed.stl (curls opened for the rigid sweeps), DP-M-104-B_cable_clip_legacy.stl and
    DP-M-104-A_cable_clip_legacy.stl (before / after), profile_C.json, checks.txt (RESULT: PASS / FAIL), calcs.txt, force_curve.csv (insertion / release force over the cable position). Exit 0 when every hard check passes, else 1.
    Example: python -B cable_clip.py --out out  -> last line "RESULT: PASS" (about 1 min with the thin-feature gate).
    Import: `import cable_clip as cc; prof, units = cc.clip_profile(); mesh = cc.build_clip_mesh()`; `cc.clip_profile(flexed=True)` for rigid insertion sweeps; `cc.calcs(print)` for the hand calculation.

COORDINATES (mm)  plan profile (x, y); z = along the cables (clip width CLIP_H). Ring 1 (RF lead) centre x 0, ring 2 (LiYY) centre x = rb1 + wall + rb2. Gap direction angle PHI_RF = 225 deg (entry towards the lower left),
    PHI_LIY = 45 deg (entry towards the upper right). The cable moves along the gap axis (from outside towards the ring centre).

CONSTANTS - see the block below (each with unit, origin and effect).

ALGORITHMS
    Geometry: annulus (bore rb, outer rb + wall) minus a radial V wedge whose chord at the bore circle is the entry slit g = d - INTERFERENCE (the narrowest point; the V widens outwards as a lead-in funnel);
    convex corners (lip noses, outer lip corners) rounded with radius R_LIP by a morphological opening (buffer(-r).buffer(+r)); both rings are unioned over the shared wall.
    Flexed model (rigid sweep): each curl is cut into its two arms at the junction zone and the arms are rotated about the centre-line point at their roots until the cable (dia d + 2 FLEX_EXTRA) passes along the gap axis
    without overlap (angle solved numerically; the bore wall of the bent-open arms moves outwards like a real cantilever).
    Calculation (calcs): the two arms of a curl are curved cantilevers fixed at the shared wall; compliance by the unit-load method (bending + axial + shear, Castigliano, integrated numerically along the arc),
    stress by Winkler curved-beam theory (rectangular section, inner fibre), forces from the kinematic opening profile delta(s) of the cable moving along the gap axis (required lip shift as a function of the cable
    position, from the real polygon) with F = P (|d Delta/ds| + 2 mu) (energy method + Coulomb friction), peak insertion and peak release forces.

STATUS
    2026-12-23 revision C: build, sweeps, thin gate and calculation verified; NOT printed: all PETG numbers (E 1400 MPa, strain limit 2.0 %, mu 0.35) are assumptions [?] until a batch has been printed and tried.
    Changes state: writes only into --out.
"""
import argparse
import json
import math
import os
import sys

import numpy as np
import trimesh
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box as sbox
from shapely.ops import unary_union

sys.path.insert(0, r"D:\Ansys_proj\Mechanical_Hardware_Database\scripts")
sys.path.insert(0, r"D:\Ansys_proj\Mechanical_Hardware_Database\snapfit")
import assembly_sweep as asw  # noqa: E402
import mech_cad_lib as mc  # noqa: E402
import snapfit_sim as sf  # noqa: E402
import thin_feature_check as tf  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# CONSTANTS
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------
RF_D = 2.7                # mm: RF lead RG-174 outer dia (Amphenol RF 095-850-249-018, AutoProbe BOM); ring 1 bore = RF_D + BORE_PLUS
CABLE_D = 3.9             # mm: HELU LiYY 4x0.14 outer dia (AutoProbe BOM); ring 2 bore = CABLE_D + BORE_PLUS
CLIP_H = 8.0              # mm: clip width ALONG the cables = print height when lying flat on the plan profile; unchanged from revisions A / B
CLIP_WALL = 1.6           # mm: ring wall thickness = 4 perimeters of a 0.4 mm nozzle (rule: load-carrying wall 1.6, never below 1.2)
BORE_PLUS = 0.2           # mm: bore = cable dia + 0.2 (0.1 clearance per side; PETG prints bores small [?]); range 0.1 .. 0.4
INTERFERENCE_BY_D = {RF_D: 0.13, CABLE_D: 0.20}   # mm per cable dia: entry slit g = cable dia - interference (the lips reach this far into the cable path). Largest value with strain x DESIGN_FACTOR <= 2.0 % (class `once`) in the
                          #     calcs.txt table (RF 0.13, LiYY 0.20); revision A 0.30 (two arms), revision B 0.10 (one arm, class frequent); range 0.1 .. 0.3 (the soft PVC jackets compress about 0.1 more [?])
R_LIP = 0.6               # mm: rounding radius of the lip noses and outer lip corners (no sharp / thin curl tips; rule: wall tips >= 1.2 thick, rounded)
PHI_RF = 225.0            # deg: direction of the entry slit of ring 1 (global angle, 225 = lower left), user picture: lip at the lower left
PHI_LIY = 45.0            # deg: direction of the entry slit of ring 2 (45 = upper right), user picture: lip at the upper right
THETA_J = 225.0            # deg: local angle (gap axis = 90 deg) of the junction with the other ring: the other ring lies at global 0 deg (ring 1) / 180 deg (ring 2), the gap axis at 225 / 45 deg -> 225 deg local for both
JUNCTION_HALF = 40.0      # deg: half angular width of the shared-wall zone treated as rigid (fixed): the outer circles of the two rings intersect at +-45 deg of ring 1 (computed from R 3.05 / 3.65, centre distance 5.1)
FLEX_EXTRA = 0.08         # mm: clearance of the cable in the rigid sweep model (slit opened to cable dia + FLEX_EXTRA)
MU = 0.35                 # -: Coulomb friction PETG on PVC jacket (assumption [?]; snapfit_sim PETG value)
E_PETG = 1400.0           # MPa: printed PETG modulus in the layer plane (snapfit_sim.MATERIALS, assumption [?])
G_PETG = E_PETG / (2.0 * 1.4)   # MPa: shear modulus from nu = 0.4
EPS_ONCE = 0.020          # -: strain limit class `once` (max 3 assemblies), bending in the layer plane (snapfit_sim single = 2.0 %, MECHANICAL_DESIGN_RULES); the clip is applied at most twice (user)
SIG_ALLOW = 20.0          # MPa: allowable stress along the layers of printed PETG (assumption [?]) for the bearing / pull info lines
SWEEP_STEP = 0.5          # mm: sampling step of the cable insertion sweep
SWEEP_TOL = 0.05          # mm3: overlap treated as zero in the sweeps (assembly_sweep default 0.3 is too coarse for a 0.13 mm interference: the lens of overlap is only about 0.2 mm3)
TOL_SEATED = 0.05         # mm3: allowed overlap of the cable at rest with the relaxed clip (numerical dust)
F_ASSEMBLE_MAX = 30.0     # N: design limit of the peak insertion force (snapfit_sim `once` limit is 60 N; a hand-pressed clip should stay below 30 N)
F_RELEASE_MIN = 5.0       # N: required peak release (retention) force: the cable (weight < 0.1 N) must not fall out of the curl by handling / cable routing tension [?]; the 2 % strain limit of class `once` caps it
DESIGN_FACTOR = 1.5       # -: margin applied to the strain result (curved-beam model is an estimate)

# revisions kept for the before / after drawing
A_ARM, A_LIP = 8.0, 0.30  # revision A: straight arms 8 mm beyond the ring, slot = cable - 0.30 (both arms flex)
B_LONG_TIP, B_SHORT_TIP, B_LIP, B_STUB_CLEAR, B_LEAD_IN = 7.4, 2.8, 0.10, 0.05, 1.0   # revision B: diagonal short arms (tips above the ring centre line, lip into the cable path, stub clearance, chamfer)


def _units():
    """[(cx, rb, d, phi_deg)] for the two curls: cx = ring centre x, rb = bore radius, d = cable dia, phi = direction of the entry slit (deg)."""
    t = CLIP_WALL
    rb1, rb2 = RF_D / 2 + BORE_PLUS / 2, CABLE_D / 2 + BORE_PLUS / 2
    return [(0.0, rb1, RF_D, PHI_RF), (rb1 + t + rb2, rb2, CABLE_D, PHI_LIY)]


_ALPHA_CACHE = {}


def _wedge_ring(rb, alpha):
    """Rounded curl in the local frame (gap axis +y) for a given half angle alpha (deg) of the radial V gap."""
    ro = rb + CLIP_WALL
    ann = Point(0, 0).buffer(ro, 96).difference(Point(0, 0).buffer(rb, 96))
    wedge = Polygon([(0, 0)] + [(4 * ro * math.cos(math.radians(90 + k)), 4 * ro * math.sin(math.radians(90 + k))) for k in np.linspace(-alpha, alpha, 25)])
    return ann.difference(wedge).buffer(-R_LIP, quad_segs=16).buffer(R_LIP, quad_segs=16)


def _narrowest(poly, rb):
    """Narrowest width of the entry slit of a local curl (min over y >= 0 of twice the distance of the nearest material to the gap axis)."""
    best = 1e9
    for y in np.arange(0.0, rb + CLIP_WALL, 0.02):
        line = LineString([(0.0, y), (rb + CLIP_WALL + 3.0, y)]).intersection(poly)
        if line.is_empty:
            continue
        geoms = list(line.geoms) if hasattr(line, "geoms") else [line]
        xs = [g.bounds[0] for g in geoms if g.length > 0]
        if xs:
            best = min(best, 2.0 * min(xs))
    return best


def _interf(d, interference=None):
    """Interference (mm) of the curl for cable dia d (INTERFERENCE_BY_D unless overridden)."""
    return INTERFERENCE_BY_D[d] if interference is None else interference


def half_gap_deg(rb, d, interference=None):
    """Half angle alpha (deg) of the radial V gap such that the NARROWEST width of the entry slit of the ROUNDED curl equals g = d - interference (the rounded lip noses lie further out than the sharp bore corners,
    so the angle is solved by bisection on the real polygon)."""
    I = _interf(d, interference)
    key = (round(rb, 4), round(d, 4), round(I, 4), R_LIP, CLIP_WALL)
    if key in _ALPHA_CACHE:
        return _ALPHA_CACHE[key]
    g = d - I
    lo, hi = 10.0, 88.0                         # width increases with alpha
    for _ in range(18):
        mid = 0.5 * (lo + hi)
        w = _narrowest(_wedge_ring(rb, mid), rb)
        if w < g:
            lo = mid
        else:
            hi = mid
    _ALPHA_CACHE[key] = 0.5 * (lo + hi)
    return _ALPHA_CACHE[key]

def _ring_local(rb, d, flex_dtheta=0.0, interference=None):
    """Single curl in its local frame: centre at the origin, gap axis = +y. flex_dtheta (deg): the two arms rotated apart about their roots (rigid sweep model of the bent-open cantilevers). Returns the shapely polygon (before rounding)."""
    ro = rb + CLIP_WALL
    a = half_gap_deg(rb, d, interference)
    ann = Point(0, 0).buffer(ro, 96).difference(Point(0, 0).buffer(rb, 96))
    if flex_dtheta == 0.0:
        wedge = Polygon([(0, 0)] + [(4 * ro * math.cos(math.radians(90 + k)), 4 * ro * math.sin(math.radians(90 + k))) for k in np.linspace(-a, a, 25)])
        return ann.difference(wedge)
    # arms: the junction (shared wall zone, rigid) is at local angle THETA_J +- JUNCTION_HALF; right arm = local angles THETA_J - 360 + JUNCTION_HALF .. 90 - a, left arm = 90 + a .. THETA_J - JUNCTION_HALF
    def sector(a0, a1):
        pts = [(0, 0)] + [(4 * ro * math.cos(math.radians(k)), 4 * ro * math.sin(math.radians(k))) for k in np.linspace(a0, a1, 90)]
        return Polygon(pts)
    right = ann.intersection(sector(THETA_J - 360.0 + JUNCTION_HALF, 90.0 - a))
    left = ann.intersection(sector(90.0 + a, THETA_J - JUNCTION_HALF))
    junction = ann.intersection(sector(THETA_J - JUNCTION_HALF, THETA_J + JUNCTION_HALF))
    Rm = rb + CLIP_WALL / 2.0                                         # each arm is rotated about the centre-line point at its ROOT (like a cantilever that bends open): the whole bore wall of the arm moves outwards
    pr = (Rm * math.cos(math.radians(THETA_J - 360.0 + JUNCTION_HALF)), Rm * math.sin(math.radians(THETA_J - 360.0 + JUNCTION_HALF)))
    pl = (Rm * math.cos(math.radians(THETA_J - JUNCTION_HALF)), Rm * math.sin(math.radians(THETA_J - JUNCTION_HALF)))
    right = affinity.rotate(right, -flex_dtheta, origin=pr)           # clockwise about the root: the right lip moves away from the axis
    left = affinity.rotate(left, +flex_dtheta, origin=pl)
    return unary_union([right, left, junction])

def _place(poly_local, cx, phi_deg):
    """Local curl (gap axis +y) -> global: rotate so that the gap axis points to phi_deg, translate to the ring centre x = cx."""
    g = affinity.rotate(poly_local, phi_deg - 90.0, origin=(0, 0))
    return affinity.translate(g, cx, 0.0)


def profile_C(flexed=False, flex_dtheta=None, interference=None):
    """DP-M-104-C: two rounded curls joined over the shared wall. flexed: arms rotated apart by flex_dtheta deg (default FLEX_DTHETA solved by `solve_flex`)."""
    parts = []
    for cx, rb, d, phi in _units():
        dth = (flex_dtheta.get(d, 0.0) if isinstance(flex_dtheta, dict) else (flex_dtheta or 0.0)) if flexed else 0.0
        if flexed and flex_dtheta is None:
            dth = FLEX_DTHETA.get(d, 0.0)
        parts.append(_place(_ring_local(rb, d, dth, interference), cx, phi))
    body = unary_union(parts)
    return body.buffer(-R_LIP, quad_segs=16).buffer(R_LIP, quad_segs=16), _units()


def profile_A():
    """Revision A (DP-M-104-A) for the before / after drawing: two straight arms 8 mm beyond each ring."""
    t = CLIP_WALL
    parts = []
    rb1, rb2 = RF_D / 2 + 0.1, CABLE_D / 2 + 0.1
    for cx, rb, d, s in ((0.0, rb1, RF_D, +1), (rb1 + t + rb2, rb2, CABLE_D, -1)):
        ro = rb + t
        slot = d - A_LIP
        hw = slot / 2 + t
        y_end = s * (ro + A_ARM)
        body = Point(cx, 0).buffer(ro, 64).union(sbox(cx - hw, min(0.0, y_end), cx + hw, max(0.0, y_end)))
        cut = Point(cx, 0).buffer(rb, 64).union(sbox(cx - slot / 2, min(0.0, y_end + s), cx + slot / 2, max(0.0, y_end + s)))
        for sx in (-1, 1):
            xs = cx + sx * slot / 2
            cut = cut.union(Polygon([(xs, y_end - s * 1.0), (xs + sx * 1.0, y_end + s * 0.01), (xs, y_end + s * 0.01)]))
        parts.append(body.difference(cut))
    return unary_union(parts)


def profile_B():
    """Revision B (DP-M-104-B) for the before / after drawing: per ring one long arm and one short stub with a diagonal end face."""
    t = CLIP_WALL
    parts = []
    rb1, rb2 = RF_D / 2 + 0.1, CABLE_D / 2 + 0.1
    for cx, rb, d, s, m in ((0.0, rb1, RF_D, +1, +1), (rb1 + t + rb2, rb2, CABLE_D, -1, -1)):
        ro = rb + t
        x_s_in = cx - m * (d / 2 + B_STUB_CLEAR)
        x_s_out = x_s_in - m * t
        x_l_in = cx + m * (d / 2 - B_LIP)
        x_l_out = x_l_in + m * t
        slope = (B_LONG_TIP - B_SHORT_TIP) / (d + B_STUB_CLEAR - B_LIP + 2 * t)

        def y_end(x, s=s, m=m, x_s_out=x_s_out, slope=slope):
            return s * (B_SHORT_TIP + slope * m * (x - x_s_out))
        arm = Polygon([(x_s_out, 0.0), (x_l_out, 0.0), (x_l_out, y_end(x_l_out)), (x_s_out, y_end(x_s_out))])
        body = Point(cx, 0).buffer(ro, 64).union(arm)
        cut = Point(cx, 0).buffer(rb, 64).union(sbox(min(x_s_in, x_l_in), min(0.0, s * (B_LONG_TIP + 2)), max(x_s_in, x_l_in), max(0.0, s * (B_LONG_TIP + 2))))
        yi = y_end(x_s_in)
        yc = yi - s * B_LEAD_IN
        k = slope * m * (-m)
        u = B_LEAD_IN / (1.0 - k) + 0.2
        xp, yp = x_s_in - m * u, yc + s * u
        cut = cut.union(Polygon([(x_s_in, yc), (xp, yp), (xp, y_end(xp) + s * 1.0), (x_s_in, yi + s * 1.0)]))
        parts.append(body.difference(cut))
    return unary_union(parts)


FLEX_DTHETA = {}          # deg per cable dia: arm rotation of the flexed (sweep) model, filled by solve_flex()


def clip_profile(flexed=False):
    """Public API (also used by the diff-probe enclosure builder): (shapely profile of revision C, units [(cx, rb, d, phi_deg)])."""
    if flexed and not FLEX_DTHETA:
        solve_flex()
    return profile_C(flexed=flexed)


def build_clip_mesh(flexed=False, which="C"):
    if which == "C":
        prof = clip_profile(flexed)[0]
    elif which == "B":
        prof = profile_B()
    else:
        prof = profile_A()
    return mc.to_trimesh(mc.extrude(prof, 0.0, CLIP_H))


def _cable_mesh(cx, d, shift_axis_deg=None):
    cab = trimesh.creation.cylinder(radius=d / 2, height=CLIP_H + 6.0, sections=48)
    cab.apply_translation([cx, 0.0, CLIP_H / 2])
    return cab


def solve_flex():
    """Find, for each curl, the smallest arm rotation FLEX_DTHETA (deg) for which the cable (dia d + 0 mm, rigid circle) passes the slit along the gap axis without any overlap; the result opens the lips by about
    the required shift + FLEX_EXTRA. Writes FLEX_DTHETA."""
    for cx, rb, d, phi in _units():
        a = half_gap_deg(rb, d)
        for dth in np.arange(0.25, 40.0, 0.25):
            prof = _place(_ring_local(rb, d, dth), cx, phi)
            ring = prof.buffer(-R_LIP, quad_segs=16).buffer(R_LIP, quad_segs=16)
            ax = np.array([math.cos(math.radians(phi)), math.sin(math.radians(phi))])
            ok = True
            for s in np.arange(0.0, rb + CLIP_WALL + 2.5, 0.25):
                c = Point(cx + ax[0] * s, ax[1] * s).buffer(d / 2 + FLEX_EXTRA)
                if ring.intersection(c).area > 1e-6:
                    ok = False
                    break
            if ok:
                FLEX_DTHETA[d] = float(dth)
                break
        else:
            FLEX_DTHETA[d] = 40.0
    return FLEX_DTHETA


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# calculation
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def arm_data(rb, d, interference=None):
    """Two arms of one curl (local frame: gap axis +y, rigid junction zone at local angle THETA_J +- JUNCTION_HALF). Returns dict of arm compliance C (mm/N, tip displacement along x' per unit force), max moment lever (mm), arc angle (deg)."""
    a = half_gap_deg(rb, d, interference)
    Rm = rb + CLIP_WALL / 2.0
    A = CLIP_H * CLIP_WALL
    I = CLIP_H * CLIP_WALL ** 3 / 12.0
    out = {}
    for name, th_tip, th_root, sign in (("right", 90.0 - a, THETA_J - 360.0 + JUNCTION_HALF, +1.0), ("left", 90.0 + a, THETA_J - JUNCTION_HALF, -1.0)):
        th = np.radians(np.linspace(th_root, th_tip, 721))
        pts = np.column_stack([Rm * np.cos(th), Rm * np.sin(th)])
        tip = pts[-1]
        f = np.array([sign, 0.0])                                    # unit force at the tip along +x' (right tip) / -x' (left tip): opens the slit
        ds = np.abs(np.diff(th)) * Rm
        mid = 0.5 * (pts[1:] + pts[:-1])
        tmid = 0.5 * (th[1:] + th[:-1])
        tang = np.column_stack([-np.sin(tmid), np.cos(tmid)])         # tangent direction of increasing angle
        nrm = np.column_stack([np.cos(tmid), np.sin(tmid)])
        r = tip[None, :] - mid                                       # lever from the section to the tip
        M = r[:, 0] * f[1] - r[:, 1] * f[0]                          # z moment of the unit force about the section (N.mm per N)
        N = tang @ f
        V = nrm @ f
        delta = np.sum(M ** 2 / (E_PETG * I) * ds) + np.sum(N ** 2 / (E_PETG * A) * ds) + np.sum((6.0 / 5.0) * V ** 2 / (G_PETG * A) * ds)
        # displacement of the tip along the force direction by the unit-load method (Castigliano): delta_f = integral(M^2/EI + N^2/EA + kappa V^2/GA) ds
        out[name] = dict(C=delta, Mmax=float(np.max(np.abs(M))), arc_deg=abs(th_tip - th_root), Nmax=float(np.max(np.abs(N))))
    return out


def winkler(M, rb, N=0.0):
    """Max bending stress (MPa) of the curved rectangular section (inner radius rb, outer rb + wall, width CLIP_H) under the moment M (N.mm): Winkler / Bach curved-beam formula, inner fibre. Returns (sigma_inner, sigma_outer)."""
    ri, ro = rb, rb + CLIP_WALL
    A = CLIP_H * CLIP_WALL
    rn = CLIP_WALL / math.log(ro / ri)
    Rc = (ri + ro) / 2.0
    e = Rc - rn
    s_in = M * (rn - ri) / (A * e * ri)
    s_out = M * (ro - rn) / (A * e * ro)
    return s_in + N / A, s_out - N / A


def opening_profile(rb, d, cx, phi, interference=None, ds=0.05):
    """Kinematic opening profile of one rigid curl: for a cable of dia d moving along the gap axis (position s = distance of the cable centre from the ring centre, positive towards the outside), the required
    shift delta(s) of EACH lip away from the axis (mm). Taken from the real rounded polygon in the local frame (gap axis +y): delta(s) = max over y of [ sqrt(rc^2 - (y - s)^2) - x_in(y) ]+, x_in(y) = distance of the nearest material
    on the right-hand side of the axis. Returns (s array, delta array)."""
    a = half_gap_deg(rb, d, interference)
    loc = _ring_local(rb, d, 0.0, interference).buffer(-R_LIP, quad_segs=16).buffer(R_LIP, quad_segs=16)
    rc = d / 2.0
    ys = np.arange(-rb - 1.0, rb + CLIP_WALL + 2.0, 0.02)
    xin = np.full(len(ys), np.inf)
    for i, y in enumerate(ys):
        line = LineString([(0.0, y), (rb + CLIP_WALL + 3.0, y)]).intersection(loc)
        if line.is_empty:
            continue
        geoms = list(line.geoms) if hasattr(line, "geoms") else [line]
        xs = [g.bounds[0] for g in geoms if g.length > 0]
        if xs:
            xin[i] = min(xs)
    svals = np.arange(0.0, rb + CLIP_WALL + 3.0, ds)                 # cable centre from the seated position (s = 0, bore centre) outwards; s < 0 would run into the far wall of the ring
    dl = np.zeros(len(svals))
    for k, s in enumerate(svals):
        m = np.abs(ys - s) < rc
        w = np.sqrt(np.maximum(rc ** 2 - (ys[m] - s) ** 2, 0.0))
        need = w - xin[m]
        need = need[np.isfinite(xin[m])]
        dl[k] = max(0.0, need.max()) if len(need) else 0.0
    return svals, dl


def force_analysis(rb, d, cx, phi, interference=None):
    """Compliance, strain and force curves of one curl. Returns dict(...)."""
    ad = arm_data(rb, d, interference)
    Ctot = ad["right"]["C"] + ad["left"]["C"]                       # mm/N: slit opening (both lips) per unit force on the lips
    svals, dl = opening_profile(rb, d, cx, phi, interference)
    Delta = 2.0 * dl                                                  # total opening of the slit (both lips)
    P = Delta / Ctot                                                  # N: force on each lip (action = reaction)
    dD = np.gradient(Delta, svals)
    f_in = P * (-dD + 2.0 * MU)                                       # axial force resisting the cable moving INTO the curl (s decreasing): net force resisting
    f_out = P * (dD + 2.0 * MU)                                       # axial force resisting the cable moving OUT (s increasing)
    mask = Delta > 1e-6
    Fin = float(max(f_in[mask].max(), 0.0)) if mask.any() else 0.0
    Fout = float(max(f_out[mask].max(), 0.0)) if mask.any() else 0.0
    Pmax = float(P.max())
    kmax = max(ad["right"]["Mmax"], ad["left"]["Mmax"])
    # the larger of the two arms' moments for equal tip force P (right arm lever different from left arm)
    res = {}
    for nm in ("right", "left"):
        M = Pmax * ad[nm]["Mmax"]
        s_in, s_out = winkler(M, rb)
        res[nm] = dict(M=M, sigma_in=s_in, eps=abs(s_in) / E_PETG, arc=ad[nm]["arc_deg"], C=ad[nm]["C"])
    return dict(a=half_gap_deg(rb, d, interference), g=d - _interf(d, interference), Ctot=Ctot, Delta_max=float(Delta.max()), Pmax=Pmax, Fin=Fin, Fout=Fout, arms=res,
                s=svals, delta=dl, f_in=f_in, f_out=f_out)


def calcs(say, write_csv=None):
    """Hand calculation for class `once`. Writes the result lines through say(); returns True when the design limits are met."""
    ok = True
    say("=== cable clip DP-M-104-C: curl calculation, class `once` (applied at most twice; max 3 assemblies), PETG, bending in the layer plane (clip lies flat on the bed) ===")
    say("  constants: wall %.1f, width %.1f, interference RF %.2f / LiYY %.2f (slit = cable - interference), lip radius %.1f, E %.0f MPa, G %.0f MPa, mu %.2f, strain limit %.1f %% (once, in-plane), design factor %.1f, assembly <= %.0f N, retention >= %.0f N" % (
        CLIP_WALL, CLIP_H, INTERFERENCE_BY_D[RF_D], INTERFERENCE_BY_D[CABLE_D], R_LIP, E_PETG, G_PETG, MU, EPS_ONCE * 100, DESIGN_FACTOR, F_ASSEMBLE_MAX, F_RELEASE_MIN))
    rows = []
    for cx, rb, d, phi in _units():
        r = force_analysis(rb, d, cx, phi)
        ring = "RF" if d < 3 else "LiYY"
        wrap = 360.0 - 2 * r["a"]
        say("  curl %-4s cable %.1f: bore %.2f, slit at the bore %.2f (half angle %.1f deg, wrap %.0f deg), opening needed %.2f (both lips), compliance %.4f mm/N (arms %.1f / %.1f deg), force per lip %.1f N" % (
            ring, d, 2 * rb, r["g"], r["a"], wrap, r["Delta_max"], r["Ctot"], r["arms"]["right"]["arc"], r["arms"]["left"]["arc"], r["Pmax"]))
        for nm in ("right", "left"):
            a_ = r["arms"][nm]
            eps = a_["eps"] * DESIGN_FACTOR
            say("      %-5s arm: moment %.1f N.mm, inner-fibre stress %.1f MPa, strain %.2f %% x %.1f = %.2f %% (limit %.1f %%): %s" % (nm, a_["M"], abs(a_["sigma_in"]), a_["eps"] * 100, DESIGN_FACTOR, eps * 100, EPS_ONCE * 100, "OK" if eps <= EPS_ONCE else "FAIL"))
            ok &= eps <= EPS_ONCE
        say("      peak INSERTION force %.1f N (limit %.0f N, snapfit_sim once limit 60 N): %s;  peak RELEASE (retention, cable pulled out through the slit) %.1f N (>= %.0f N required, once limit 100 N): %s" % (
            r["Fin"], F_ASSEMBLE_MAX, "OK" if r["Fin"] <= F_ASSEMBLE_MAX else "FAIL", r["Fout"], F_RELEASE_MIN, "OK" if F_RELEASE_MIN <= r["Fout"] <= 100.0 else "FAIL"))
        ok &= r["Fin"] <= F_ASSEMBLE_MAX and F_RELEASE_MIN <= r["Fout"] <= 100.0
        rows.append((ring, r))
        hoop = 20.0 / 2.0 / (CLIP_WALL * CLIP_H)
        say("      pull load: a 20 N radial pull on the cable loads the wall in tension: %.1f MPa (allowable %.0f MPa along the layers [?]); axial pull of the cable along its length: friction only, NOT calculable [?]" % (hoop, SIG_ALLOW))
    say("  interference trade-off (ring RF / LiYY: strain x factor, insertion, release):")
    for I in (0.10, 0.14, 0.20, 0.30, 0.40):
        t = []
        for cx, rb, d, phi in _units():
            r = force_analysis(rb, d, cx, phi, interference=I)
            e = max(a_["eps"] for a_ in r["arms"].values()) * DESIGN_FACTOR
            t.append("%.2f %% %.0f N %.0f N" % (e * 100, r["Fin"], r["Fout"]))
        say("    interference %.2f: RF %s | LiYY %s%s" % (I, t[0], t[1], "   <-- (RF chosen 0.13: 1.9 %)" if abs(I - 0.14) < 1e-9 else ("   <-- LiYY chosen" if abs(I - 0.20) < 1e-9 else "")))
    say("  comparison: revision A two straight arms (a 7.2) 0.30 interference 0.56 % strain class frequent; revision B one long arm (a 6.0) 0.10 interference 0.68 %, insertion 11 N, release 28 N class frequent (retention then lower by the small lip).")
    if write_csv:
        with open(write_csv, "w", encoding="utf-8") as fh:
            fh.write("curl,s_mm,delta_lip_mm,F_insertion_N,F_release_N\n")
            for ring, r in rows:
                for s, dl, fi, fo in zip(r["s"][::4], r["delta"][::4], r["f_in"][::4], r["f_out"][::4]):
                    fh.write("%s,%.2f,%.3f,%.2f,%.2f\n" % (ring, s, dl, fi, fo))
    return ok


def tip_geometry():
    """Compatibility helper: per curl dict(ring, d, bore, ro, slit, half angle, wrap)."""
    out = []
    for cx, rb, d, phi in _units():
        a = half_gap_deg(rb, d)
        out.append(dict(ring="RF" if d < 3 else "LiYY", d=d, bore=2 * rb, ro=rb + CLIP_WALL, slit=d - _interf(d), half_angle=a, wrap=360 - 2 * a, phi=phi))
    return out


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# checks
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def checks(out, say, do_thin=True):
    ok = True
    prof, units = clip_profile()
    b = prof.bounds
    L, W = b[2] - b[0], b[3] - b[1]
    pa, pb = profile_A().bounds, profile_B().bounds
    say("profile C: %.2f (x, long) x %.2f (y, wide) x %.2f (z) mm, x %.2f .. %.2f, y %.2f .. %.2f; revision B %.2f x %.2f, revision A %.2f x %.2f" % (L, W, CLIP_H, b[0], b[2], b[1], b[3], pb[2] - pb[0], pb[3] - pb[1], pa[2] - pa[0], pa[3] - pa[1]))
    json.dump(dict(length=L, width=W, height=CLIP_H, bounds=list(b), interference=INTERFERENCE_BY_D, wall=CLIP_WALL, r_lip=R_LIP, flex_dtheta=FLEX_DTHETA or solve_flex()), open(os.path.join(out, "profile_C.json"), "w"), indent=1)
    m = build_clip_mesh()
    mf = build_clip_mesh(flexed=True)
    for nm, mm in (("DP-M-104-C_cable_clip", m), ("DP-M-104-C_cable_clip_flexed", mf), ("DP-M-104-B_cable_clip_legacy", build_clip_mesh(which="B")), ("DP-M-104-A_cable_clip_legacy", build_clip_mesh(which="A"))):
        mm.export(os.path.join(out, nm + ".stl"))
    watertight = m.is_watertight and len(m.split()) == 1
    say("mesh: watertight %s, single solid %s, volume %.0f mm3, extents %s; flexed model: slit opening rotation per arm %s deg" % (m.is_watertight, len(m.split()) == 1, m.volume, np.round(m.extents, 2).tolist(), {k: round(v, 1) for k, v in FLEX_DTHETA.items()}))
    ok &= watertight
    for cx, rb, d, phi in units:
        cab = _cable_mesh(cx, d)
        v = asw.overlap_volume(m, cab)
        say("cable %.1f seated in the relaxed curl: overlap %.3f mm3 (bore %.2f, clearance %.2f per side, wrap %.0f deg)" % (d, v, 2 * rb, rb - d / 2, 360 - 2 * half_gap_deg(rb, d)))
        ok &= v < TOL_SEATED
        ax = np.array([math.cos(math.radians(phi)), math.sin(math.radians(phi)), 0.0])
        Lsw = rb + CLIP_WALL + d / 2 + 2.0
        P = {"clip_f": mf, "cable": _cable_mesh(cx, d)}
        step = dict(name="cable dia %.1f pushed in along the slit axis (%.0f deg) into the flexed curl" % (d, phi), moving=["cable"], fixed=["clip_f"], direction=list(-ax), offsets=asw.offsets(-Lsw, 0, SWEEP_STEP))
        # the cable starts at the seated position; the sweep direction is the removal path: from the seated pose outwards (offsets negative = along direction -(-ax) = out)
        step["direction"] = list(ax)
        step["offsets"] = asw.offsets(0, Lsw, SWEEP_STEP)
        ok &= asw.run_sequence([step], P, say=lambda x: say("  " + x), tol=SWEEP_TOL)
        # negative control: the RELAXED curl must block the cable on its way out / in
        Pn = {"clip": m, "cable": _cable_mesh(cx, d)}
        neg = dict(name="NEG relaxed curl %s" % ("RF" if d < 3 else "LiYY"), moving=["cable"], fixed=["clip"], direction=list(ax), offsets=asw.offsets(0, Lsw, SWEEP_STEP))
        blocked = not asw.check_step(neg, Pn, tol=SWEEP_TOL)["ok"]
        say("negative control (the relaxed curl must block the %.1f cable): %s" % (d, "FAILS as it must" if blocked else "PASSES - SWEEP NOT SENSITIVE"))
        ok &= blocked
    if do_thin:
        r = tf.check(m, "DP-M-104-C_cable_clip", say=say)
        say("thin-feature gate: %s" % ("PASS" if r["ok"] else "FAIL"))
        ok &= r["ok"]
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "out"))
    ap.add_argument("--no-thin", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    log, clog = [], []

    def say(s):
        log.append(s)
        print(s, flush=True)

    def say_c(s):
        clog.append(s)
        print(s, flush=True)
    okc = calcs(say_c, write_csv=os.path.join(a.out, "force_curve.csv"))
    open(os.path.join(a.out, "calcs.txt"), "w", encoding="utf-8").write("\n".join(clog) + "\nRESULT: " + ("PASS" if okc else "FAIL") + "\n")
    ok = checks(a.out, say, not a.no_thin) and okc
    say("RESULT: " + ("PASS" if ok else "FAIL"))
    open(os.path.join(a.out, "checks.txt"), "w", encoding="utf-8").write("\n".join(log) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
