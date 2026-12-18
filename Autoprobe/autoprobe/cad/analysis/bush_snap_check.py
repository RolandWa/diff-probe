"""Snap-fit check of the AutoProbe cable bush AP-M-107-A: tongue stiffness, strain, insertion force and pull-out force (hand calculation).

PURPOSE
    The user asked (2026-12-18) for a bush with an undercut at the entry and a circumferential groove that sits in the housing wall, elastic enough to be pressed in and
    not jumping out afterwards; forces and plasticity ("strain") to be checked. The bush has three tongues rooted at the inner end ring, pointing outwards; each carries a
    barb (45 degree lead-in ramp, catch face perpendicular to the axis) directly behind the 2.4 mm wall. Three posts (full wall) tie the inner ring to the collar.
    REVISION the same day after the user's remark that the 0.9 mm ribs were far too thin to print and would break at the first pull: wall 1.6 mm (4 perimeters), no free-standing
    rib, relief tip wall 1.6 mm, and this script now also checks the PULL load path (second, independent check next to thin_feature_check.py). It computes the numbers
    from the same dimensions as autoprobe_enclosure_builder.py (copied below with their meaning).

USAGE
    python -B bush_snap_check.py        (standard library only; exit 0 when all margins are met, 1 otherwise)

CONSTANTS (mm, MPa, N)
    R_HOLE = 5.0          rear hole radius (dia 10.0)
    R_BARB = 5.4          barb crest radius (dia 10.8): radial interference with the hole = R_BARB - R_HOLE = 0.4 = the tongue deflection y
    R_OUT, R_IN = 4.95, 3.35   tube outer radius (dia 9.9) and bore radius (dia 6.7): tongue thickness t = 1.6
    L_TONGUE = 7.6        tongue length from its root (above the 1.6 mm inner end ring) to the barb (BUSH_FING_L 9.2 - BUSH_TONGUE_ROOT 1.6)
    T1_DEG, T23_DEG       tongue angular widths: T1 = 80 deg minus the 2.2 mm cable slit (two half tongues), T2 = T3 = 36 deg; POST_DEG = 41.3 deg (3 posts)
    E = 1200              flexural modulus of printed PETG [?] (typical 1100 to 1500)
    EPS_ALLOW = 0.02      allowable bending strain of the tongue across the layers (the bush is printed upright, the tongue bends along the build direction) [?];
                          PETG breaks at 4 to 8 % along the layers; 2 % is a conservative one-time-assembly limit
    SIG_Z = 15            allowable tensile stress across the layers [?] (as in lever_strength.py)
    MU = 0.3              friction coefficient PETG on PETG [?]
    RAMP_DEG = 45         lead-in ramp angle of the barb (from the axis)
    F_PULL_MIN = 50       required pull-out force of the bush: a cable pull of 50 N is far above what the lead sees (the BNC plug is held by the bayonet)
    F_SIDE = 20           sideways pull on the lead at the tip of the strain relief (a hand tugging the cable at an angle) [?]
    CONE_* values         strain relief: length 14, end dia 6.0, base dia 11.0, cable bore 2.8, cable slit 2.2

METHOD
    End-loaded cantilever: F = 3 E I y / L^3, I = b t^3 / 12, b = r_mean * span (arc length); maximum strain eps = 3 t y / (2 L^2).
    Insertion force on a ramp: F_ins = n F (mu + tan a) / (1 - mu tan a). Pull-out: the catch face is perpendicular to the axis, so it cannot push the tongue inward;
    the limit is the tension in the tongues and in the posts (load path collar - posts - inner ring - tongues - barb): F_pull = sigma_allow t b_total of the weaker group.
    Strain relief: axial tension at the tip section (ring area minus the slit) and bending of the cone at the tip and at the collar under the sideways pull (sigma = M c / I of the ring
    section, doubled for the open cable slit).
STATUS: hand calculation 2026-12-18; to be calibrated by pressing in and pulling out the first printed bush (AP-M-106-A coupon). Read-only.
"""
import math
import sys

R_HOLE, R_BARB, R_OUT, R_IN = 5.0, 5.4, 4.95, 3.35
L_TONGUE, N_TONGUES_DEG = 7.6, (80.0, 36.0, 36.0)
SLIT_W, POST_DEG = 2.2, 41.3
E, EPS_ALLOW, SIG_Z, MU, RAMP_DEG, F_PULL_MIN = 1200.0, 0.02, 15.0, 0.3, 45.0, 50.0
F_SIDE, CONE_L, CONE_D_END, CONE_D_BASE, BORE_D = 20.0, 14.0, 6.0, 11.0, 2.8


def main():
    t = R_OUT - R_IN
    y = R_BARB - R_HOLE
    r_mean = (R_OUT + R_IN) / 2
    widths = [r_mean * math.radians(d) for d in N_TONGUES_DEG]
    widths[0] -= SLIT_W                                  # the cable slit cuts tongue T1 in two
    b_tot = sum(widths)
    inertia = b_tot * t ** 3 / 12.0
    f_total = 3 * E * inertia * y / L_TONGUE ** 3
    eps = 3 * t * y / (2 * L_TONGUE ** 2)
    ta = math.tan(math.radians(RAMP_DEG))
    f_ins = f_total * (MU + ta) / (1 - MU * ta)
    f_tongues = SIG_Z * t * b_tot
    f_posts = SIG_Z * t * 3 * r_mean * math.radians(POST_DEG)
    f_pull = min(f_tongues, f_posts)
    a_tip = math.pi / 4 * (CONE_D_END ** 2 - BORE_D ** 2) - SLIT_W * (CONE_D_END - BORE_D) / 2
    f_relief = SIG_Z * a_tip
    def ring_sigma(d_out, m):
        i = math.pi / 64 * (d_out ** 4 - BORE_D ** 4)
        return 2.0 * m * (d_out / 2) / i                 # factor 2: the open cable slit weakens the ring
    s_base = ring_sigma(CONE_D_BASE, F_SIDE * CONE_L)
    s_mid = ring_sigma((CONE_D_END + CONE_D_BASE) / 2, F_SIDE * CONE_L / 2)
    print("tongues: thickness %.2f mm, widths %s mm (T1 = two halves), length %.1f mm, deflection %.2f mm" % (t, [round(w, 2) for w in widths], L_TONGUE, y))
    print("force to flex all tongues %.1f N; maximum strain %.2f %% (allowed %.1f %%)  %s" % (f_total, eps * 100, EPS_ALLOW * 100, "OK" if eps <= EPS_ALLOW else "FAIL"))
    print("insertion force (45 degree ramp, mu %.1f): %.1f N  %s" % (MU, f_ins, "OK (thumb push)" if f_ins < 30 else "high"))
    print("pull-out (tension): tongues %.0f N, posts %.0f N, required %.0f N  %s" % (f_tongues, f_posts, F_PULL_MIN, "OK" if f_pull >= F_PULL_MIN else "FAIL"))
    print("strain relief tip section %.1f mm2: axial tension limit %.0f N  %s" % (a_tip, f_relief, "OK" if f_relief >= F_PULL_MIN else "FAIL"))
    print("strain relief under a %.0f N sideways pull: stress at the collar %.1f MPa, at mid cone %.1f MPa (allowed %.0f)  %s" % (F_SIDE, s_base, s_mid, SIG_Z, "OK" if max(s_base, s_mid) <= SIG_Z else "FAIL"))
    print("after the snap the tongues spring back fully (strain below yield: no permanent set); a bush can be removed only by squeezing the barbs in with a tool.")
    ok = eps <= EPS_ALLOW and f_ins < 30 and f_pull >= F_PULL_MIN and f_relief >= F_PULL_MIN and max(s_base, s_mid) <= SIG_Z
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
