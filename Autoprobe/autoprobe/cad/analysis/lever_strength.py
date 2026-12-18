"""Strength check of the AutoProbe lever (handle post, arm, set-screw bearing) against the BNC coupling torque.

PURPOSE
    The user asked (2026-12-18) whether the lever handle survives the torque needed to turn the BNC bayonet nut and to pull it over the bayonet catch. This script gives
    hand-calculation stresses for the author's thin post and for the new elliptical post, for a limit load and an ultimate load, and compares them with printed-PETG allowables.

USAGE
    python -B lever_strength.py            (no arguments, standard library only, Python 3.9+)
    Prints a table and exits 0 when the NEW design meets the margins, 1 otherwise.

CONSTANTS (all lengths mm, forces N, torques N.m, stresses MPa)
    T_MIL_MAX = 0.25       maximum BNC coupling nut torque 0.07 .. 0.25 N.m (MIL-C-39012 values quoted in BNC series catalogues, e.g. VidaRF) [?]
    T_LIMIT   = 0.50       design limit torque: 2 x the catalogue maximum (dirt, cold, a stiff catch, the user's "quite large force")
    T_ULT     = 1.00       ultimate torque: 4 x the catalogue maximum; no failure allowed (design margin 1.0)
    R_HANDLE  = 19.5       distance of the handle axis from the BNC axis (31.5 - 12.0) [STL]
    H_POST    = 12.0       lever arm of the push force on the post: the force acts at the post tip (worst case; post height Z 11..23) [STL]
    ARM       = section of the arm at X = 24 (width 4.5 in Y, thickness 5.0 in Z) and its distance 7.5 from the handle axis [STL, lever_sections.py]
    SIG_Z, SIG_XY = 15, 30  allowable bending stress of printed PETG across the layers (post, printed vertically) and along the layers (arm in the XY plane) [?]
                           conservative values from typical datasheets (tensile 30 to 45 MPa along, about 50 % across the layers); calibrate with a break test of the first print.
    SAFETY_LIMIT = 1.5     required factor on the allowable at the limit load.
    SIGMA_BEAR = 30        allowable bearing stress of PETG in the set-screw hole [?]; R_NUT = 7.24 radius of the plug nut (screw tip) [DS 14.48/2].
    SCREW: M2.5 x 3 in a 2.25 mm wall, bearing area = 2.5 x 2.25 mm2 (the tangential load acts across the screw axis).

METHOD
    Handle force F = T / R_HANDLE. Post root bending: sigma = F * H_POST / Z with Z = pi d^3/32 (round) or pi a b^2/4 (ellipse, b = semi-axis along the push direction).
    Arm: sigma = F * L / (t w^2 / 6). Set screw: F_t = T / R_NUT, bearing stress F_t / (d * L).
    Hand calculation, no stress concentration (the root fillet and the paddle lower it); fatigue not considered (a few hundred turns of the lever).
STATUS: written 2026-12-18, hand calculation only (no FEM, no break test). Read-only; changes nothing.
"""
import math
import sys

T_MIL_MAX = 0.25
T_LIMIT, T_ULT = 0.50, 1.00
R_HANDLE, H_POST = 19.5, 12.0
ARM_W, ARM_T, ARM_L = 4.5, 5.0, 7.5
SIG_Z, SIG_XY = 15.0, 30.0
SAFETY_LIMIT = 1.5
SIGMA_BEAR, R_NUT = 30.0, 7.24
SCREW_D, SCREW_ENGAGE = 2.5, 2.25


def post_round(d):
    return math.pi * d ** 3 / 32.0


def post_ellipse(a, b):
    return math.pi * a * b ** 2 / 4.0


def main():
    rows = []
    designs = {"ORIGINAL post dia 3.6 (kept, user 2026-12-18)": post_round(3.6), "option oval post 3.5 x 4.5 (7 x 9; rejected: too big)": post_ellipse(3.5, 4.5)}
    print("handle force at the post: F = T / %.1f mm" % R_HANDLE)
    ok_new = True
    for T, label, need in ((T_LIMIT, "limit 0.50 N.m", SAFETY_LIMIT), (T_ULT, "ultimate 1.00 N.m", 1.0)):
        F = T / (R_HANDLE / 1000.0)
        print("\n%s: F = %.1f N, arm bending moment at the post root = %.0f N.mm" % (label, F, F * H_POST))
        for name, z in designs.items():
            s = F * H_POST / z
            margin = SIG_Z / s
            flag = "OK" if margin >= need else "FAIL"
            print("  post %-36s section modulus %5.1f mm3  sigma %5.1f MPa  allowable %.0f  margin %.2f (need %.1f)  %s" % (name, z, s, SIG_Z, margin, need, flag))
            if name.startswith("ORIGINAL") and margin < need:
                ok_new = False
        z_arm = ARM_T * ARM_W ** 2 / 6.0
        s_arm = F * ARM_L / z_arm
        m_arm = SIG_XY / s_arm
        print("  arm at X=24 (%.1f x %.1f, %.1f mm from the post)  sigma %.1f MPa  margin %.1f  %s" % (ARM_W, ARM_T, ARM_L, s_arm, m_arm, "OK" if m_arm >= need else "FAIL"))
        ok_new = ok_new and m_arm >= need
        ft = T / (R_NUT / 1000.0)
        bear = ft / (SCREW_D * SCREW_ENGAGE)
        mb = SIGMA_BEAR / bear
        print("  set screw: tangential load %.0f N, bearing stress %.1f MPa, margin %.1f  %s" % (ft, bear, mb, "OK" if mb >= need else "FAIL"))
        ok_new = ok_new and mb >= need
    print("\nmax catalogue coupling torque %.2f N.m corresponds to %.1f N at the handle." % (T_MIL_MAX, T_MIL_MAX / (R_HANDLE / 1000.0)))
    z0 = post_round(3.6)
    f_max = SIG_Z * z0 / H_POST
    print("the ORIGINAL dia 3.6 post reaches the allowable stress (%.0f MPa across the layers) at F = %.1f N = %.2f N.m at the lever axis (catalogue range 0.07 to 0.25 N.m)." % (SIG_Z, f_max, f_max * R_HANDLE / 1000.0))
    print("exit code 1 = the ORIGINAL post does not meet the margins at the design torques (hand calculation; allowables assumed [?]).")
    return 0 if ok_new else 1


if __name__ == "__main__":
    sys.exit(main())
