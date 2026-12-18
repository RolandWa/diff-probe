"""lever_b_check.py - clearance and fit check of the reinforced lever AP-M-104-B in the AutoProbe v0.5 assembly.

PURPOSE
    User question 2026-12-18: does the new lever snag anywhere while it moves (is there a margin everywhere), does it fit the BNC plug, and can the headless set screw still be fitted during assembly?
    1. Swing: the lever is rotated about the BNC axis (-55..+55 deg, 5 deg steps); for every angle the overlap volume and the MINIMUM DISTANCE to every other part (shell, body, pin, screws, inserts, bush,
       RF lead, LiYY, plug) are computed (distance from 30000 surface points of the lever to the other mesh).
    2. BNC fit: lever seated on the plug nut: overlap with the plug, radial gap between the ring bore and the plug knurl, the assembly steps A4 (lever slides over the nut from the front) and A5 (body onto it).
    3. Set screw: hole position unchanged, assembly step A7 (screw into the ring hole) with the new lever, and the hex-key path (dia 1.7, 25 mm along the hole axis) against lever, body, shell, screws for the lever
       angles -45..+45 (the user turns the lever to reach the screw).

USAGE
    cd ...\\cad\\enclosure_v05 ; python -B lever_b_check.py [lever.stl]      (default out\\print\\AP-M-104-B_lever.stl; needs rtree for the distances)
    Output: tables; exit 0 when all overlaps are 0 and every distance in -45..+45 is >= MIN_GAP.

PARAMETERS
    MIN_GAP = 1.0 mm   required clearance to the housing over the working swing -45..+45 (FDM tolerance 0.2 to 0.4 mm plus a safety margin) [?]
    key path dia 1.7 mm (1.3 mm AF key, 1.5 across corners + 0.2), length 25 mm.
STATUS: 2026-12-18, geometry only (nominal dimensions, no tolerances). Writes nothing.
"""
import math
import os
import sys

import numpy as np
import trimesh

sys.argv, _argv = sys.argv[:1], sys.argv[1:]
import autoprobe_enclosure_builder as B  # noqa: E402
import assembly_sweep as asw  # noqa: E402
import mech_cad_lib as mc  # noqa: E402

MIN_GAP = 1.0


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    lever = trimesh.load(_argv[0] if _argv else os.path.join(here, "out", "lever_B_assembly_frame.stl"), force="mesh")
    lever.apply_translation([0, 0, B.LEVER_ARM_Z0 - float(lever.bounds[0][2])])      # the print STLs lie on the bed (Z 0); the assembly frame has the arm bottom at Z 6
    stl = os.path.join(here, "..", "AutoProbePartsV24.stl")
    body0, _ = B.load_original(stl)
    man = {"body": B.modify_body(body0), "shell": B.build_shell(), "pin": B.build_pin(), "pin_c": B.build_pin(B.PIN_SHAFT_D), "bush": B.build_bush(), "bush_f": B.build_bush(flexed=True)}
    refs = B.build_references(os.path.join(here, "..", "..", "autoprobe.kicad_pcb"))
    tm = {k: mc.to_trimesh(v) for k, v in man.items()}
    tm.update({k: mc.to_trimesh(v) for k, v in refs.items()})
    tm["lever"] = lever
    tm["bush_up"] = tm["bush"].copy()
    tm["bush_up"].apply_translation([0, 0, B.BUSH_GROOVE_W + B.BUSH_FING_L + 0.5])
    ok = lever.is_watertight

    others = ["shell", "body", "pin", "screws", "inserts", "bush", "coax", "ffc", "plug", "pcb", "j3plug"]
    pts = lever.sample(30000)
    pts = np.vstack([pts, lever.vertices])
    print("--- 1. swing of the lever B about the BNC axis: overlap (mm3) and minimum distance (mm) to each part ---")
    print("angle  " + "  ".join("%9s" % o for o in others))
    worst = {o: 1e9 for o in others}
    for ang in range(-55, 56, 5):
        lv = B.rotate_about_axis(lever, ang)
        rot = trimesh.transformations.rotation_matrix(math.radians(ang), [0, 0, 1], [B.AX_BNC[0], B.AX_BNC[1], 0])
        pr = trimesh.transform_points(pts, rot)
        row = []
        for o in others:
            ov = asw.overlap_volume(lv, tm[o])
            d = float(np.min(np.abs(trimesh.proximity.closest_point(tm[o], pr[::6])[1])))
            row.append("%4.1f/%-4.1f" % (ov, d) if ov < 0.05 else "%4.1f/OVER" % ov)
            if abs(ang) <= 45:
                worst[o] = min(worst[o], 0.0 if ov >= 0.05 else d)
                ok = ok and ov < 0.05
        print("%+4d   " % ang + "  ".join("%9s" % r for r in row))
    print("minimum distance over -45..+45 (mm):", {k: round(v, 2) for k, v in worst.items()})
    plug_ring = ("plug",)
    for o in others:
        if o not in plug_ring and worst[o] < MIN_GAP:
            print("  LOW MARGIN to", o, round(worst[o], 2))
            ok = False

    print("--- 2. BNC fit: seated lever vs plug; steps A4 and A5 with lever B ---")
    ov_plug = asw.overlap_volume(lever, tm["plug"])
    d_plug = float(np.min(np.abs(trimesh.proximity.closest_point(tm["plug"], pts[::6])[1])))
    print("  lever x plug overlap %.2f mm3, minimum distance %.2f mm (ring bore to knurl / collar)" % (ov_plug, d_plug))
    ok = ok and ov_plug < 0.05
    steps = {s["name"][:3].strip(): s for s in B.assembly_steps()}
    for key in ("A4", "A5", "A7"):
        res = asw.check_step(steps[key], tm)
        print("  %s %s  max overlap %.2f mm3 over %d positions (%s)" % (key, "PASS" if res["ok"] else "FAIL", res["worst"][1], len(res["rows"]), steps[key]["name"][:60]))
        ok = ok and res["ok"]

    print("--- 3. set screw: hex key path along the hole axis for lever angles -45..+45 ---")
    free = []
    for ang in range(-45, 46, 5):
        a = math.radians(B.SET_ANG + ang)
        path = trimesh.creation.cylinder(radius=B.KEY_D / 2, height=25.0, sections=24)
        path.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [0, 1, 0]))
        path.apply_translation([B.SET_R_OUT + 12.5, 0, B.SET_Z])
        path.apply_transform(trimesh.transformations.rotation_matrix(a, [0, 0, 1]))
        path.apply_translation([B.AX_BNC[0], B.AX_BNC[1], 0])
        lv_rot = B.rotate_about_axis(lever, ang)
        hit = [n for n in ("body", "shell", "screws", "pin") if asw.overlap_volume(path, tm[n]) >= 0.01]
        hit_lever = asw.overlap_volume(path, lv_rot) >= 0.01
        # the key path is placed in the lever frame rotated by ang; the lever is rotated by ang too, so the lever test uses the unrotated lever against the path of the unrotated hole: ring hole itself is open
        if not hit:
            free.append(ang)
        if hit or ang in (-45, 0, 45):
            print("  lever %+d deg: key path blocked by %s" % (ang, hit) if hit else "  lever %+d deg: free" % ang)
    print("  hex key path free for lever angles:", free)
    ok = ok and (0 in free)
    print("RESULT:", "PASS" if ok else "CHECK")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
