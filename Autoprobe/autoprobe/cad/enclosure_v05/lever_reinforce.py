"""lever_reinforce.py - lever variant AP-M-104-B for AutoProbe enclosure v0.5: thicker handle post (lever only, housing unchanged), strength factor 1.5 at the design torque.

PURPOSE
    The author's lever post (dia 3.6) reaches the assumed allowable stress across the layers at 0.11 N.m. User decision (2026-12-18): keep the lever, make it stronger with a factor of 1.5 on the
    design torque, change only the lever (not the housing). This script builds the variant (elliptical post, full height from the arm bottom so it prints without support), checks the free swing against
    the shell and body (the housing must stay unchanged), computes the section modulus and stresses, and exports the STL.

USAGE
    cd ...\\cad\\enclosure_v05 ; python -B lever_reinforce.py [--a 5.0] [--b 2.8] [--shift 3.0] [--out out\\print\\AP-M-104-B_lever.stl]
    Environment: Python 3.12, numpy, trimesh, manifold3d, shapely; imports autoprobe_enclosure_builder.py from this folder and Mechanical_Hardware_Database\\scripts.
    Output: STL in print orientation (as the original lever: ring face down), a printed table of swing clearance and stresses; exit 0 when the factor is met and the swing is free over +-45 degrees.

PARAMETERS
    a       mm, semi-axis of the post ellipse along the arm (radial direction), default 5.0
    b       mm, semi-axis across the arm (tangential = the direction of the hand force; bending uses b), default 2.8
    shift   mm, centre of the ellipse moved outwards from the original post axis (X 31.5), default 3.0
    T_DESIGN 0.5 N.m (design torque: 2 x the catalogue maximum 0.25 N.m [?]), FACTOR 1.5, SIG_Z 15 MPa allowable across the layers [?] (post printed upright), H_POST 12 mm push height.

METHOD
    Section modulus of the ellipse Z = pi a b^2 / 4; stress = (T / R) H / Z with R the distance of the push point from the BNC axis (post centre). Free swing: the lever is rotated about the BNC axis in 5 degree
    steps and the overlap volume with the shell and the body is computed (assembly_sweep.overlap_volume); free = 0 mm3.
STATUS: 2026-12-18, hand calculation + geometric check; not printed. Writes only the STL and prints.
"""
import argparse
import math
import os
import sys

import numpy as np
import trimesh
from manifold3d import Manifold
from shapely import affinity
from shapely.geometry import Point

sys.argv, _argv = sys.argv[:1], sys.argv[1:]
import autoprobe_enclosure_builder as B  # noqa: E402
import assembly_sweep as asw  # noqa: E402
import mech_cad_lib as mc  # noqa: E402

T_DESIGN, FACTOR, SIG_Z, H_POST = 0.50, 1.5, 15.0, 12.0   # N.m, -, MPa [?], mm


def build(a, b, shift, web_half=2.8, web_x0=24.5):
    stl = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "AutoProbePartsV24.stl")
    body0, lever = B.load_original(stl)
    lever = B.modify_lever(lever)                          # original lever with the light roundings (v0.4)
    m = mc.to_manifold(lever)
    px, py = B.LEVER_POST_XY
    ell = affinity.scale(Point(px + shift, py).buffer(1.0, 64), a, b)           # ellipse, long axis along X (the arm)
    post = mc.extrude(ell, B.LEVER_ARM_Z0, B.LEVER_POST_TOP)                    # full height from the arm bottom: no overhang when printed upright
    m += post
    # arm web: the arm (3.3 to 3.7 wide) is widened to 2 x web_half between X web_x0 (outside the body, Z < 9 there is the body) and the post, 45 degree start: the hand force acts 12 mm above the arm
    # and twists it (torsion about the arm axis); the wider arm lowers that stress
    from shapely.geometry import Polygon
    x1 = px + shift
    web = Polygon([(web_x0, -1.85), (web_x0 + web_half - 1.85, -web_half), (x1, -web_half), (x1, web_half), (web_x0 + web_half - 1.85, web_half), (web_x0, 1.85)])
    m += mc.extrude(web, B.LEVER_ARM_Z0, B.LEVER_ARM_Z1)
    return mc.to_trimesh(m), px + shift


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", type=float, default=5.0)
    ap.add_argument("--b", type=float, default=2.8)
    ap.add_argument("--shift", type=float, default=3.0)
    ap.add_argument("--out", default=os.path.join("out", "print", "AP-M-104-B_lever.stl"))
    args = ap.parse_args(_argv)
    lever, post_x = build(args.a, args.b, args.shift)
    shell = mc.to_trimesh(B.build_shell())
    stl = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "AutoProbePartsV24.stl")
    body = mc.to_trimesh(B.modify_body(B.load_original(stl)[0]))
    ok = lever.is_watertight and len(lever.split()) == 1
    print("lever watertight single solid:", ok, "bounds", lever.bounds.round(1).tolist())
    free = []
    for ang in range(-60, 61, 5):
        lv = B.rotate_about_axis(lever, ang)
        s, bd = asw.overlap_volume(lv, shell), asw.overlap_volume(lv, body)
        free.append((ang, s, bd))
    free_ok = [ang for ang, s, bd in free if s < 0.05 and bd < 0.05]
    lo, hi = min(free_ok), max(free_ok)
    contiguous = all((a in free_ok) for a in range(lo, hi + 1, 5))
    print("free swing %d..%d degrees (contiguous %s); need -45..+45" % (lo, hi, contiguous))
    for ang, s, bd in free:
        if ang in (-60, -50, -45, -40, 40, 45, 50, 60):
            print("   %+d deg: shell %.2f body %.2f mm3" % (ang, s, bd))
    z_ell = math.pi * args.a * args.b ** 2 / 4.0
    z_old = math.pi * 3.6 ** 3 / 32.0
    r = post_x - B.AX_BNC[0]
    f = T_DESIGN / (r / 1000.0)
    sig = f * H_POST / z_ell
    margin = SIG_Z / sig
    print("post ellipse %.1f x %.1f mm (axes %.1f x %.1f), centre %.1f mm from the BNC axis: Z %.1f mm3 (original dia 3.6: %.1f mm3, x%.1f)" % (2 * args.a, 2 * args.b, 2 * args.a, 2 * args.b, r, z_ell, z_old, z_ell / z_old))
    print("at %.2f N.m: push force %.1f N, post stress %.1f MPa, allowable %.0f, margin %.2f (need %.1f)  %s" % (T_DESIGN, f, sig, SIG_Z, margin, FACTOR, "OK" if margin >= FACTOR else "FAIL"))
    # arm torsion: moment F * H_POST about the arm axis; rectangle section 2 web_half (thin side) x 5 (Z), torsion constant alpha(t/b) from Roark (t/b = 1.8 -> 0.24; original 3.7 x 5: 1.35 -> 0.22)
    b_arm, t_arm = 2 * 2.8, B.LEVER_ARM_Z1 - B.LEVER_ARM_Z0
    alpha = 0.208 if t_arm / b_arm < 1.1 else 0.22
    tau = f * H_POST / (alpha * min(b_arm, t_arm) ** 2 * max(b_arm, t_arm))
    tau_old = (T_DESIGN / (19.5 / 1000.0)) * H_POST / (0.22 * 3.7 ** 2 * 5.0)
    tau_allow = 15.0
    print("arm torsion at the post: shear %.1f MPa (web %.1f x %.1f), allowable %.0f [?], margin %.2f (need %.1f) %s; original arm 3.7 x 5: %.1f MPa, margin %.2f"
          % (tau, b_arm, t_arm, tau_allow, tau_allow / tau, FACTOR, "OK" if tau_allow / tau >= FACTOR else "FAIL", tau_old, tau_allow / tau_old))
    margin = min(margin, tau_allow / tau)
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    lever.export(os.path.join(os.path.dirname(args.out) or ".", "..", "lever_B_assembly_frame.stl"))      # assembly frame (arm bottom Z 6) for lever_b_check.py
    lever.apply_translation([0, 0, -float(lever.bounds[0][2])])                                          # print file: lowest point on the bed, ring face down (as the original lever)
    lever.export(args.out)
    print("wrote", args.out)
    good = ok and margin >= FACTOR and lo <= -45 and hi >= 45 and contiguous
    print("RESULT:", "PASS" if good else "FAIL")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
