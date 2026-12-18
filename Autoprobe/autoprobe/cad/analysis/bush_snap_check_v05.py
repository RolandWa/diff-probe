"""bush_snap_check_v05.py - hand calculation of the TWO-CABLE snap-in cable bush AP-M-107-B (AutoProbe enclosure v0.5): snap, pull-out, strain relief under axial and sideways pull.

PURPOSE
    v0.5 of the AutoProbe plug enclosure routes two cables through one printed bush: the RF lead (RG-174, dia 2.7) and the 4-wire power cable (HELU LiYY, dia 3.9).
    The bush has a collar outside, a panel groove that takes the 2.4 mm rear wall, three barbed tongues + three posts (wall 1.6 mm) inside, and a strain relief that blends from
    the round collar into a stadium section (two lobes dia 4.4, centres +-1.7 about the axis) with a cable slit on the RF axis. This script computes (1) the flex of the tongues,
    their strain and the insertion force, (2) the pull-out force along the load path collar - posts - inner ring - tongues - barb, and (3) the stress in the strain relief under an axial
    pull and a sideways pull (section properties of the real C-shaped section by polygon moments, three sections along the relief). It is the second, load-path check next to
    thin_feature_check.py (geometric): both must pass (MECHANICAL_DESIGN_RULES.md section 9, item 17). Supersedes bush_snap_check.py (v0.4 single-cable version, kept for history).

USAGE
    python -B bush_snap_check_v05.py            (Python 3.12, numpy, shapely; prints the numbers; exit 0 when every margin is met, 1 otherwise)
    Example output (2026-12-18): see the end of this header after the first run; the script is read-only.

CONSTANTS (mm, MPa, N; every value is copied from autoprobe_enclosure_builder.py, the meaning is given here)
    R_HOLE = 5.75          rear hole radius (hole dia 11.5)
    R_BARB = 6.15          barb crest radius (dia 12.3): radial interference 0.4 = tongue deflection y
    R_OUT, R_IN = 5.7, 4.1 tube outer radius (shaft dia 11.4) and bore radius (dia 8.2): wall t = 1.6 (4 perimeters of a 0.4 mm nozzle)
    L_TONGUE = 7.6         tongue length from its root (above the 1.6 mm inner end ring) to the barb (BUSH_FING_L 9.2 - BUSH_TONGUE_ROOT 1.6)
    LAYOUT                 sector widths (deg) from tongue T1: T 90 (two halves), T 32, P 53 (faces the flat housing wall), T 36, P 32.5, P 32.5 (+ 6 axial slits of 14 deg)
    SLIT_W = 2.9           printed slit width on the RF axis (RF lead 2.7 passes freely)
    E = 1200               flexural modulus of printed PETG [?] (typical 1100 to 1500)
    EPS_ALLOW = 0.02       allowable bending strain across the layers [?] (tongues printed upright bend across the layers; PETG breaks at 4 to 8 %, 2 % is a conservative one-time limit)
    SIG_Z = 15             allowable tensile / bending stress across the layers [?] (as in lever_strength.py)
    MU = 0.3               friction coefficient PETG on PETG [?]
    RAMP_DEG = 45          lead-in ramp of the barb (from the axis)
    F_PULL_MIN = 50        required axial pull on the cables: 50 N is far above what a hand puts on a lead (the BNC plug is held by the bayonet)
    F_SIDE = 20            sideways pull at the tip of the relief (a hand tugging the cable at an angle) [?]
    RELIEF_L = 14          relief length from the collar top to the tip (BUSH_CONE_L)

METHOD
    End-loaded cantilever tongues: F = 3 E I y / L^3, I = b t^3 / 12, b = total arc width at the mean radius; strain eps = 3 t y / (2 L^2).
    Insertion force on a 45 degree ramp: F_ins = F_tongues (mu + tan a) / (1 - mu tan a). Pull-out: catch face perpendicular to the axis, so the limit is the tension in the weaker of tongues and posts.
    Relief: section = outer stadium (lobe radius r_out, centres +-1.7) minus bore (stadium r 2.2 at the tip, circle r 3.9 at the collar) minus the slit box; linear blend along the length.
    Area, centroid and second moments by the shoelace polygon formulas; sideways pull F_SIDE at the tip gives M = F_SIDE (RELIEF_L - z) at a section z mm above the collar; stress = M c / I about
    the centroid, for a pull along Y and along X, worst fibre. Axial pull: sigma = F / A at the tip section.

LIMITS / STATUS
    Hand calculation 2026-12-18, nothing printed. Allowables are assumptions [?]; the slit makes the section open (C-shaped): the formulas treat it as a beam, torsion is not checked.
    To be calibrated by pressing in and pulling out the first printed bush (AP-M-106-A coupon, two bushes). State change: none (read-only).
"""
import math
import sys

import numpy as np
from shapely.geometry import Point, box
from shapely.ops import unary_union

R_HOLE, R_BARB, R_OUT, R_IN = 5.75, 6.15, 5.7, 4.1
L_TONGUE = 7.6
LAYOUT = (("T", 90.0), ("T", 32.0), ("P", 53.0), ("T", 36.0), ("P", 32.5), ("P", 32.5))
SLIT_W = 2.9
E, EPS_ALLOW, SIG_Z, MU, RAMP_DEG, F_PULL_MIN = 1200.0, 0.02, 15.0, 0.3, 45.0, 50.0
F_SIDE, RELIEF_L = 20.0, 14.0
COLLAR_R, LOBE_R, LOBE_DX, WALL = 6.3, 2.2, 1.7, 1.6
AX, SLIT_X = 4.9, 7.35          # bush axis and slit axis (X)


def stadium(dx, r):
    """Shapely polygon: convex hull of two circles radius r centred at -+dx on X (a circle when dx = 0)."""
    return unary_union([Point(-dx, 0).buffer(r, 64), Point(dx, 0).buffer(r, 64)]).convex_hull


def relief_section(t):
    """C-shaped section of the relief at the fraction t (0 = collar top, 1 = tip), centred on the bush axis (X relative to AX)."""
    d = LOBE_DX * t
    r_out = COLLAR_R + t * (LOBE_R + WALL - COLLAR_R)
    r_in = R_IN + t * (LOBE_R - R_IN)
    sec = stadium(d, r_out).difference(stadium(d, r_in))
    slit = box(SLIT_X - AX - SLIT_W / 2, 0.0, SLIT_X - AX + SLIT_W / 2, 10.0)
    return sec.difference(slit)


def props(poly):
    """Area, centroid (cx, cy), second moments about the centroid (Ixx, Iyy) of a shapely polygon (holes and multi-part handled by summing)."""
    parts = list(poly.geoms) if hasattr(poly, "geoms") else [poly]
    area = ax_ = ay_ = ixx = iyy = 0.0
    for p in parts:
        for ring, sign in [(p.exterior, 1.0)] + [(h, -1.0) for h in p.interiors]:
            c = np.array(ring.coords)
            x, y = c[:-1, 0], c[:-1, 1]
            x1, y1 = np.roll(x, -1), np.roll(y, -1)
            cr = x * y1 - x1 * y
            a = sign * abs(cr.sum()) / 2.0
            s = 1.0 if cr.sum() > 0 else -1.0
            area += a
            ax_ += sign * s * ((x + x1) * cr).sum() / 6.0
            ay_ += sign * s * ((y + y1) * cr).sum() / 6.0
            ixx += sign * s * ((y ** 2 + y * y1 + y1 ** 2) * cr).sum() / 12.0
            iyy += sign * s * ((x ** 2 + x * x1 + x1 ** 2) * cr).sum() / 12.0
    cx, cy = ax_ / area, ay_ / area
    return area, cx, cy, ixx - area * cy ** 2, iyy - area * cx ** 2


def main():
    t = R_OUT - R_IN
    y = R_BARB - R_HOLE
    r_mean = (R_OUT + R_IN) / 2
    t_deg = sum(w for k, w in LAYOUT if k == "T")
    p_deg = sum(w for k, w in LAYOUT if k == "P")
    widths = [r_mean * math.radians(t_deg) - SLIT_W]
    b_tot = sum(widths)
    inertia = b_tot * t ** 3 / 12.0
    f_total = 3 * E * inertia * y / L_TONGUE ** 3
    eps = 3 * t * y / (2 * L_TONGUE ** 2)
    ta = math.tan(math.radians(RAMP_DEG))
    f_ins = f_total * (MU + ta) / (1 - MU * ta)
    f_tongues = SIG_Z * t * b_tot
    f_posts = SIG_Z * t * r_mean * math.radians(p_deg)
    f_pull = min(f_tongues, f_posts)
    ok = eps <= EPS_ALLOW and f_ins < 30 and f_pull >= F_PULL_MIN
    print("tongues: wall %.2f mm, arc widths %s mm (T1 = two halves), length %.1f mm, deflection %.2f mm" % (t, [round(w, 2) for w in widths], L_TONGUE, y))
    print("force to flex all tongues %.1f N; maximum strain %.2f %% (allowed %.1f %%)  %s" % (f_total, eps * 100, EPS_ALLOW * 100, "OK" if eps <= EPS_ALLOW else "FAIL"))
    print("insertion force (45 degree ramp, mu %.1f): %.1f N  %s" % (MU, f_ins, "OK (thumb push)" if f_ins < 30 else "high"))
    print("pull-out (tension): tongues %.0f N, posts %.0f N, required %.0f N  %s" % (f_tongues, f_posts, F_PULL_MIN, "OK" if f_pull >= F_PULL_MIN else "FAIL"))
    for label, tt in (("collar top", 0.0), ("mid relief", 0.5), ("tip", 1.0)):
        sec = relief_section(tt)
        a, cx, cy, ixx, iyy = props(sec)
        xs = np.array(sec.exterior.coords if hasattr(sec, "exterior") else np.vstack([np.array(g.exterior.coords) for g in sec.geoms]))
        c_y = max(abs(xs[:, 1] - cy))      # worst fibre distance for a pull along Y (bending about X)
        c_x = max(abs(xs[:, 0] - cx))      # worst fibre distance for a pull along X (bending about Y)
        m = F_SIDE * RELIEF_L * (1.0 - tt)
        s_y, s_x = m * c_y / ixx, m * c_x / iyy
        line = "relief %-10s area %.1f mm2, Ixx %.0f, Iyy %.0f mm4; sideways %.0f N: stress %.1f MPa (pull along Y), %.1f MPa (along X)" % (label, a, ixx, iyy, F_SIDE, s_y, s_x)
        print(line + ("  OK" if max(s_y, s_x) <= SIG_Z else "  FAIL"))
        ok = ok and max(s_y, s_x) <= SIG_Z
        if tt == 1.0:
            f_axial = SIG_Z * a
            print("relief tip: axial tension limit %.0f N (required %.0f N)  %s" % (f_axial, F_PULL_MIN, "OK" if f_axial >= F_PULL_MIN else "FAIL"))
            ok = ok and f_axial >= F_PULL_MIN
    print("after the snap the tongues spring back (strain below yield); a bush is removed only by squeezing the barbs in with a tool. RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
