"""cable_clip.py - DP-M-104-B: compact snap-around clip for the TWO cables of the AutoProbe interface (RF lead dia 2.7 + LiYY 4x0.14 dia 3.9). MASTER generator, checks and calculations.

PURPOSE
    Standard printed cable clip for every project that uses the AutoProbe interface (AutoProbe interface plug enclosure v05, diff-probe enclosure, future probes): two C-rings side by side hold the RF lead (bore 2.9)
    and the LiYY (bore 4.1); each cable is pressed in through its slot. Revision B (user mark-up 2026-12-23, picture cad\\Probe_clip_update.png of the diff-probe project): the long straight arms of revision A
    (DP-M-104-A, 22.7 x 11.8) are cut short with a DIAGONAL end: per ring ONE long arm (the arm on the side facing the other ring) and ONE short stub (outer side); the end face is a slanted line.
    The long arm is the only spring (the stub is rigid), so its length is a compromise: the shortest tip that keeps the strain inside the `frequent` limit (snapfit_sim, PETG, layers in the bending plane).
    Result: 14.8 x 11.8 mm (revision A 22.7 x 11.8).

USAGE
    cd ...\\diff-probe\\Autoprobe\\autoprobe\\cad\\cable_clip
    python -B cable_clip.py [--out out] [--no-thin]
    Environment: Python 3.12, numpy, trimesh, shapely, manifold3d; D:\\Ansys_proj\\Mechanical_Hardware_Database\\scripts (mech_cad_lib, assembly_sweep, thin_feature_check) and
    D:\\Ansys_proj\\Mechanical_Hardware_Database\\snapfit\\snapfit_sim.py (sys.path is set below).
    Outputs in <out>: DP-M-104-B_cable_clip.stl (print orientation: standing on the plan profile), DP-M-104-B_cable_clip_flexed.stl (long arms flexed, for the sweeps), DP-M-104-A_cable_clip_legacy.stl (revision A, before / after),
    profile_B.json, checks.txt (RESULT: PASS / FAIL), calcs.txt. Exit 0 when every hard check passes, else 1. Runtime about 1 min (thin gate 30 s).
    Example: python -B cable_clip.py --out out   -> last line "RESULT: PASS".
    Import: `import cable_clip as cc; prof, units = cc.clip_profile(); mesh = cc.build_clip_mesh()`.

COORDINATES (mm)  plan profile (x, y); z = along the cables (clip width CLIP_H). Ring 1 = RF lead at x 0, arms point +y; ring 2 = LiYY at x = 5.1, arms point -y. The RF cable snaps in from +y, the LiYY from -y.

CONSTANTS - see the block below (every value has unit, origin and effect).

STATUS
    2026-12-23: build, sweeps, thin gate and hand calculation verified; NOT printed: all PETG numbers are assumptions [?] until a 20-clip batch has been printed and tried on the real cables.
    Changes state: writes only into --out.
"""
import argparse
import json
import math
import os
import sys

import numpy as np
import trimesh
from shapely.geometry import Point, Polygon, box as sbox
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
RF_D = 2.7                # mm: RF lead RG-174 outer dia (Amphenol RF 095-850-249-018 in the AutoProbe BOM); ring 1 bore = RF_D + BORE_PLUS
CABLE_D = 3.9             # mm: HELU LiYY 4x0.14 outer dia (AutoProbe BOM); ring 2 bore = CABLE_D + BORE_PLUS
CLIP_H = 8.0              # mm: clip width ALONG the cables (print height when standing on the plan profile); unchanged from revision A (user did not mark it)
CLIP_WALL = 1.6           # mm: ring wall and arm thickness = 4 perimeters of a 0.4 mm nozzle (rule: load-carrying walls 1.6, never below 1.2)
BORE_PLUS = 0.2           # mm: bore = cable dia + 0.2 (0.1 clearance per side; PETG prints bores small [?]); range 0.1 .. 0.4
LIP = 0.10                # mm: snap interference = how far the lip of the ONE long arm reaches into the cable path (revision A: 0.15 per arm, two long arms). 0.10 keeps the shorter arm inside the `frequent` strain limit;
                          #     range 0.05 .. 0.2 (0.2 gives strain ~1.3 % at the chosen arm = fails `frequent`); retention of the soft PVC jacket relies on its compression [?]
STUB_CLEAR = 0.05         # mm: clearance between the cable surface and the inner face of the rigid short stub (the stub does not flex, so the cable must pass it freely); slot width = cable dia + STUB_CLEAR - LIP
LONG_TIP = 7.4            # mm: height of the OUTER corner of the long arm end above the ring centre line (arm direction); sets the clip height 2 x 7.4 = 14.8. Shorter -> stiffer arm (strain ~ 1/a^2); see calcs.txt table
SHORT_TIP = 2.8           # mm: height of the OUTER corner of the short stub above the ring centre line (user's red line: the stub is almost flush with the ring); the end face is the straight line between the two outer corners
LEAD_IN = 1.0             # mm: 45 degree lead-in chamfer on the inner corner of the short stub (the long arm end face is itself a 38 degree funnel)
FLEX_EXTRA = 0.08         # mm: in the flexed (sweep) variant the lip of the long arm is moved out to FLEX_EXTRA beyond the cable surface (clearance for the rigid sweep, covers the polygonal cable)
ROOT_Y = 0.81             # mm: where the arm leaves the bore: the slot walls (x = +-1.2 for the RF ring) meet the bore circle (r 1.45) at y = sqrt(1.45^2 - 1.2^2) = 0.81; used as the root of the cantilever
SIG_ALLOW = 20.0          # MPa: allowable stress along the layers of printed PETG (assumption [?], MECHANICAL_DESIGN_RULES) - only for the info line, the strain limit of snapfit_sim decides
SWEEP_STEP = 0.5          # mm: sampling step of the cable insertion sweep
TOL_SEATED = 0.05         # mm3: allowed overlap of the cable at rest with the relaxed clip (numerical dust)

# revision A (DP-M-104-A, kept for the before / after drawing): straight arms 8 mm long beyond the ring, both arms flex
A_ARM = 8.0               # mm: revision A arm length beyond the ring outline
A_LIP = 0.30        # mm: revision A slot = cable dia - 0.3


def _units():
    """[(cx, rb, d, s, m_long)] for the two rings: cx = ring centre x, rb = bore radius, d = cable dia, s = arm direction (+1 = +y, -1 = -y), m_long = x direction of the LONG arm (towards the other ring)."""
    t = CLIP_WALL
    rb1, rb2 = RF_D / 2 + BORE_PLUS / 2, CABLE_D / 2 + BORE_PLUS / 2
    cx2 = rb1 + t + rb2
    return [(0.0, rb1, RF_D, +1, +1), (cx2, rb2, CABLE_D, -1, -1)]


def clip_profile(flexed=False, legacy=False):
    """2D profile (x, y) of the clip and the unit list. flexed: the long arm of each ring moved out until the slot is d + FLEX_EXTRA (rigid sweep of the cable insertion); legacy: revision A geometry.
    Algorithm: per ring union(ring disc, arm region under the diagonal end line) minus bore minus slot minus lead-in cuts; the end line passes through the two OUTER arm corners
    (heights SHORT_TIP / LONG_TIP). Returns (shapely geometry, units)."""
    t = CLIP_WALL
    parts = []
    for cx, rb, d, s, m in _units():
        ro = rb + t
        if legacy:
            slot = d - A_LIP
            hw = slot / 2 + t
            y_end = s * (ro + A_ARM)
            body = Point(cx, 0).buffer(ro, 64).union(sbox(cx - hw, min(0.0, y_end), cx + hw, max(0.0, y_end)))
            cut = Point(cx, 0).buffer(rb, 64).union(sbox(cx - slot / 2, min(0.0, y_end + s), cx + slot / 2, max(0.0, y_end + s)))
            for sx in (-1, 1):
                xs = cx + sx * slot / 2
                cut = cut.union(Polygon([(xs, y_end - s * 1.0), (xs + sx * 1.0, y_end + s * 0.01), (xs, y_end + s * 0.01)]))
            parts.append(body.difference(cut))
            continue
        x_s_in = cx - m * (d / 2 + STUB_CLEAR)                              # short stub inner face: clear of the cable surface
        x_s_out = x_s_in - m * t
        x_l_in = cx + m * ((d / 2 + FLEX_EXTRA) if flexed else (d / 2 - LIP))   # long arm inner face (lip): LIP into the cable path, or FLEX_EXTRA clear when flexed
        x_l_out = x_l_in + m * t
        slot_w0 = d + STUB_CLEAR - LIP                                       # unflexed slot width
        slope = (LONG_TIP - SHORT_TIP) / (slot_w0 + 2 * t)                  # rise of the end line per mm towards the long side (line fixed in space)

        def y_end(x):
            return s * (SHORT_TIP + slope * m * (x - x_s_out))

        arm = Polygon([(x_s_out, 0.0), (x_l_out, 0.0), (x_l_out, y_end(x_l_out)), (x_s_out, y_end(x_s_out))])
        body = Point(cx, 0).buffer(ro, 64).union(arm)
        slot_cut = sbox(min(x_s_in, x_l_in), min(0.0, s * (LONG_TIP + 2)), max(x_s_in, x_l_in), max(0.0, s * (LONG_TIP + 2)))
        cut = Point(cx, 0).buffer(rb, 64).union(slot_cut)
        # lead-in: the end face of the LONG arm already rises away from the slot (a funnel of 38 deg), so only the inner corner of the SHORT stub (whose end face falls away from the slot) gets a 45 degree chamfer of size LEAD_IN
        yi = y_end(x_s_in)
        yc = yi - s * LEAD_IN                                               # start of the chamfer on the slot wall
        k = slope * m * (-m)                                                # slope of the end line along the outward direction of the stub (negative: falling)
        u = LEAD_IN / (1.0 - k) + 0.2                                       # outward distance where the 45 degree line meets the end line (+0.2 overshoot)
        xp, yp = x_s_in - m * u, yc + s * u
        cut = cut.union(Polygon([(x_s_in, yc), (xp, yp), (xp, y_end(xp) + s * 1.0), (x_s_in, yi + s * 1.0)]))
        parts.append(body.difference(cut))
    prof = unary_union(parts)
    return prof, _units()


def build_clip_mesh(flexed=False, legacy=False):
    prof, _ = clip_profile(flexed, legacy)
    return mc.to_trimesh(mc.extrude(prof, 0.0, CLIP_H))


def tip_geometry():
    """Per ring: dict(slope_deg, a_long = cantilever length of the long arm (mean tip along its mid line - ROOT_Y), tip_mid, stub_above_ring, slot, bore, ro)."""
    out = []
    for cx, rb, d, s, m in _units():
        slot = d + STUB_CLEAR - LIP
        slope = (LONG_TIP - SHORT_TIP) / (slot + 2 * CLIP_WALL)
        x_mid = CLIP_WALL + slot + CLIP_WALL / 2                            # mid line of the long arm, measured from the outer face of the stub
        tip_mid = SHORT_TIP + slope * x_mid
        ro = rb + CLIP_WALL
        x_out = d / 2 + STUB_CLEAR + CLIP_WALL                              # stub outer face distance from the ring centre
        stub_vis = SHORT_TIP - math.sqrt(max(ro ** 2 - x_out ** 2, 0.0))   # height of the stub tip above the ring circle at its outer face
        out.append(dict(ring="RF" if s > 0 else "LiYY", d=d, slope_deg=math.degrees(math.atan(slope)), a_long=tip_mid - ROOT_Y, tip_mid=tip_mid, stub_above_ring=stub_vis, slot=slot, bore=2 * rb, ro=ro))
    return out


def calcs(say):
    """Hand calculation: the long arm is the spring (stub rigid), loaded by the full interference LIP; snapfit_sim classes `frequent` and `once`; table of the tip height trade-off."""
    ok = True
    say("=== cable clip DP-M-104-B: arm calculation (PETG, arms printed standing on the plan profile: bending in the layer plane, layers_ok True) ===")
    say("  constants: wall %.1f, width %.1f, lip %.2f into the cable path (all interference on the ONE long arm), long tip %.1f, short tip %.1f, lead-in %.1f, root y %.2f" % (CLIP_WALL, CLIP_H, LIP, LONG_TIP, SHORT_TIP, LEAD_IN, ROOT_Y))
    for g in tip_geometry():
        for usage in ("frequent", "once"):
            sn = sf.Snap("clip long arm %s (%s)" % (g["ring"], usage), h=CLIP_WALL, b=CLIP_H, a=g["a_long"], y=LIP, lead_in_deg=45.0, return_deg=60.0, usage=usage, layers_ok=True)
            r = sf.evaluate(sn, "PETG")
            say("  ring %-4s cable %.1f: end line %.1f deg, stub %.1f above the ring, arm a = %.2f mm: %-8s strain %.2f %% (limit %.2f %%, ratio %.2f), force %.1f N, insertion %s, release %s, verdict %s" % (
                g["ring"], g["d"], g["slope_deg"], g["stub_above_ring"], g["a_long"], usage, r["strain"] * 100, r["limit"] * 100, r["ratio"], r["P"], sf.fmt_force(r["W_in"]), sf.fmt_force(r["W_out"]), r["verdict"]))
            for p in r["problems"]:
                say("      problem: " + p)
            if usage == "frequent":
                ok &= r["verdict"] in ("OK", "CAUTION") and r["ratio"] <= 1.0 and r["W_in"] <= 20.0
    say("  CLASS: frequent (about 200+ cycles). Revision A for comparison: two straight arms a = 7.2 mm each sharing 0.30 -> 0.56 % strain; this revision shortens the arm and halves the interference.")
    say("  tip height trade-off (ring 1, wall 1.6, interference %.2f): outer tip / arm a / strain / insertion force" % LIP)
    g0 = tip_geometry()[0]
    for tip in (5.0, 6.0, 7.0, 7.4, 8.0, 9.0):
        a = g0["a_long"] + (tip - LONG_TIP)
        r = sf.evaluate(sf.Snap("t", h=CLIP_WALL, b=CLIP_H, a=a, y=LIP, lead_in_deg=45.0, return_deg=60.0, usage="frequent", layers_ok=True), "PETG")
        say("    tip %.1f: a %.2f  strain %.2f %%  insertion %s  verdict %s%s" % (tip, a, r["strain"] * 100, sf.fmt_force(r["W_in"]), r["verdict"], "   <-- chosen" if abs(tip - LONG_TIP) < 1e-9 else ""))
    hoop = 20.0 / 2.0 / (CLIP_WALL * CLIP_H)
    say("  strength of the rings: wall 1.6 x width 8; a 20 N pull on a cable loads the ring wall in tension: %.1f MPa (allowable %.0f [?])" % (hoop, SIG_ALLOW))
    ok &= hoop < SIG_ALLOW
    return ok


def checks(out, say, do_thin=True):
    ok = True
    prof, units = clip_profile()
    b = prof.bounds
    L, W = b[3] - b[1], b[2] - b[0]
    pa = clip_profile(legacy=True)[0].bounds
    say("profile B: %.2f (long, y) x %.2f (wide, x) mm, y %.2f .. %.2f, x %.2f .. %.2f; revision A %.2f x %.2f" % (L, W, b[1], b[3], b[0], b[2], pa[3] - pa[1], pa[2] - pa[0]))
    json.dump(dict(length=L, width=W, height=CLIP_H, bounds=list(b), long_tip=LONG_TIP, short_tip=SHORT_TIP, slot_less=LIP, wall=CLIP_WALL), open(os.path.join(out, "profile_B.json"), "w"), indent=1)
    m = build_clip_mesh()
    mf = build_clip_mesh(flexed=True)
    ma = build_clip_mesh(legacy=True)
    for nm, mm in (("DP-M-104-B_cable_clip", m), ("DP-M-104-B_cable_clip_flexed", mf), ("DP-M-104-A_cable_clip_legacy", ma)):
        mm.export(os.path.join(out, nm + ".stl"))
    watertight = m.is_watertight and len(m.split()) == 1
    say("mesh: watertight %s, single solid %s, volume %.0f mm3, extents %s" % (m.is_watertight, len(m.split()) == 1, m.volume, np.round(m.extents, 2).tolist()))
    ok &= watertight
    for i, (cx, rb, d, s, mlong) in enumerate(units):
        cab = trimesh.creation.cylinder(radius=d / 2, height=CLIP_H + 6.0, sections=48)
        cab.apply_translation([cx, 0.0, CLIP_H / 2])
        v = asw.overlap_volume(m, cab)
        say("cable %.1f at rest in the relaxed clip: overlap %.3f mm3 (bore %.2f, clearance %.2f per side)" % (d, v, 2 * rb, rb - d / 2))
        ok &= v < TOL_SEATED
        P = {"clip_f": mf, "cable": cab}
        Lsw = LONG_TIP + d / 2 + 3.0
        step = dict(name="cable dia %.1f pushed through the slot of the flexed clip (%s)" % (d, "from +y" if s > 0 else "from -y"), moving=["cable"], fixed=["clip_f"], direction=[0, -s, 0], offsets=asw.offsets(-Lsw, 0, SWEEP_STEP))
        ok &= asw.run_sequence([step], P, say=lambda x: say("  " + x))
    cab = trimesh.creation.cylinder(radius=RF_D / 2, height=CLIP_H + 6.0, sections=48)
    cab.apply_translation([0.0, 0.0, CLIP_H / 2])
    Pn = {"clip": m, "cable": cab}
    neg = dict(name="NEG relaxed clip, RF cable", moving=["cable"], fixed=["clip"], direction=[0, -1, 0], offsets=asw.offsets(-(LONG_TIP + RF_D / 2 + 3.0), 0, SWEEP_STEP))
    blocked = not asw.check_step(neg, Pn)["ok"]
    say("negative control (relaxed clip must block the cable): %s" % ("FAILS as it must" if blocked else "PASSES - SWEEP NOT SENSITIVE"))
    ok &= blocked
    if do_thin:
        r = tf.check(m, "DP-M-104-B_cable_clip", say=say)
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

    ok = checks(a.out, say, not a.no_thin)

    def say_c(s):
        clog.append(s)
        print(s, flush=True)
    okc = calcs(say_c)
    open(os.path.join(a.out, "calcs.txt"), "w", encoding="utf-8").write("\n".join(clog) + "\nRESULT: " + ("PASS" if okc else "FAIL") + "\n")
    ok &= okc
    say("RESULT: " + ("PASS" if ok else "FAIL"))
    open(os.path.join(a.out, "checks.txt"), "w", encoding="utf-8").write("\n".join(log) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
