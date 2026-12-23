"""diffprobe_calcs.py - hand calculations (load-path checks) of the diff-probe enclosure v0.2: cap snap tongues, AutoProbe bush AP-M-107-B, printed stem, PCB retention at the front (wings) and rear
(stop blocks), cable clip, plus the list of slender features and their two checks.

PURPOSE
    The second, load-path half of the two-check rule for slender features (MECHANICAL_DESIGN_RULES.md section 9, items 13, 17): thin_feature_check.py is the geometric half (run in the builder).
    Here: (1) the ten snap tongues of the cap with snapfit_sim.py (classes `once` and `frequent`, tongue printed standing up so it bends across the layers); (2) the AutoProbe bush AP-M-107-B
    (preset autoprobe_v05 of cable_bush.py, unchanged): tongue strain, insertion, pull-out, sideways pull on the relief; (3) the PRINTED PLASTIC stem lying behind the rear wall (bending along the
    layers, interlayer shear, load path into the 2.4 mm rear wall + buttress); (4) PCB retention: the wing stops in front of the board shoulders (pull-out) and the +x stop blocks (insertion force);
    (5) the cable clip. All PETG numbers are assumptions [?] until the coupons are printed (allowable 15 MPa across the layers, strain 2 % once, E 1400 MPa, mu 0.35: snapfit_sim.MATERIALS).

USAGE
    python -B diffprobe_calcs.py [--out out\\calcs.txt]       (Python 3.12, numpy, shapely; imports the builder constants and snapfit_sim.py from the Mechanical_Hardware_Database)
    Exit 0 when every margin is met, else 1. Writes the report to --out. State change: none except that file.

CONSTANTS (all from diffprobe_enclosure_builder.py unless noted)
    TONGUE_T 1.6, TONGUE_B 9.0 mm (skirt thickness and tongue width), TONGUE_A = hook crest (-8.75) to the slit top (Z_CEIL + 0.2): load point distance a (13.85 mm),
    Y_DEFL = HOOK_D (deflection to pass the hook), SIG_Z = 15 MPa allowable tensile/bending stress across the layers [?], SIG_L = 20 MPa along the layers [?],
    F_STEM = 5 N at LEVER 100 mm (requirement file: probe weight + cable pull), E_PETG 1400 MPa (snapfit_sim), MU 0.35,
    F_PULL = 10 N pull on the nose out of a card-edge adapter (ASSUME [?], 5 N per wing), F_PUSH = 20 N insertion force into the adapter (ASSUME [?], 10 N per stop block).
"""
import argparse
import math
import os
import sys

sys.path.insert(0, r"D:\Ansys_proj\Mechanical_Hardware_Database\snapfit")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import snapfit_sim as sf  # noqa: E402
import diffprobe_enclosure_builder as B  # noqa: E402
import cable_bush as cb  # noqa: E402

SIG_Z = 15.0          # MPa allowable stress across the layers [?] (AutoProbe v0.5 value)
SIG_L = 20.0          # MPa allowable stress along the layers [?]: PETG tensile along the filament about 40 MPa with a safety factor 2
F_STEM, LEVER = 5.0, 100.0     # N, mm requirement file: probe weight plus cable pull at 100 mm from the stem
F_PULL, F_PUSH = 10.0, 20.0    # N pull-out / insertion force at the card-edge nose (ASSUME [?])
N_HOOKS = len(B.TONGUES)
TONGUE_T, TONGUE_B = B.T_SKIRT, B.TONGUES[0][2]
TONGUE_A = (B.Z_CEIL + 0.2) - (-8.75)       # slit top to the hook crest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "calcs.txt"))
    a = ap.parse_args()
    log, ok = [], True

    def say(s=""):
        log.append(s)
        print(s)

    say("=== 1. cap snap tongues (%d hooks, a = %.2f mm), PETG, tongue printed standing up -> bends across the layers (layers_ok False) ===" % (N_HOOKS, TONGUE_A))
    for usage in ("once", "frequent"):
        s = sf.Snap("cap tongue (%s)" % usage, h=TONGUE_T, b=TONGUE_B, a=TONGUE_A, y=B.HOOK_D, lead_in_deg=45.0, return_deg=45.0, usage=usage, layers_ok=False)
        r = sf.evaluate(s, "PETG")
        say("  %-9s: strain %.2f %% (limit %.2f %%, ratio %.2f), force to flex one tongue %.2f N, insertion %s, release %s, verdict %s" % (
            usage, r["strain"] * 100, r["limit"] * 100, r["ratio"], r["P"], sf.fmt_force(r["W_in"]), sf.fmt_force(r["W_out"]), r["verdict"]))
        for p in r["problems"]:
            say("      problem: " + p)
        if usage == "once":
            once = r
            ok &= r["verdict"] == "OK"
    say("  CLASS CHOSEN: once (assembled at most 3 times; service opening only). Frequent opening (200+) is NOT met unless the verdict above says OK; lengthen the tongues first (strain ~ 1/a^2).")
    say("  cap: %d hooks: assembly force %.0f N (all tongues flexed together, friction on the side walls not included), release (lift off) %.0f N; the limits for `once` are 60 N / 100 N" % (
        N_HOOKS, N_HOOKS * once["W_in"], N_HOOKS * once["W_out"]))
    ok &= N_HOOKS * once["W_in"] <= 60 and N_HOOKS * once["W_out"] <= 100 and N_HOOKS * once["W_out"] >= 5
    sh = once["W_out"] / (TONGUE_T * TONGUE_B)      # tension in the tongue section at the release force of one hook (MPa)
    say("  load path of a hook release: hook face -> tongue (1.6 x 9 mm tension %.2f MPa at %.1f N) -> tongue root band -> plate; allowable %.0f MPa across the layers [?]: margin %.1f" % (sh, once["W_out"], SIG_Z, SIG_Z / sh))
    ok &= SIG_Z / sh > 2

    p = B.BUSH_P
    say("=== 2. cable bush AP-M-107-B = AutoProbe part (preset autoprobe_v05: hole %.1f, wall_t %.1f, bore %.1f, tube %.1f, 3 tongues + 3 posts, slit %.1f), UNCHANGED ===" % (p.hole_d, p.wall_t, p.bore_d, p.tube_l, p.slit_w))
    n = cb.tongue_numbers(p)
    say("  tongue wall %.2f, length %.1f, b_tot %.1f mm, flex force %.1f N, strain %.2f %% (<= 2), insertion %.1f N (< 30), pull-out tongues %.0f N / posts %.0f N (>= 50 required)" % (
        n["wall"], n["tongue_l"], n["b_tot"], n["flex_force"], n["strain"] * 100, n["insertion"], n["pull_tongues"], n["pull_posts"]))
    ok &= n["strain"] <= 0.02 and n["insertion"] < 30 and min(n["pull_tongues"], n["pull_posts"]) >= 50
    slit = p.bore_d * math.sin(math.radians(p.gap_deg / 2))
    say("  axial slit at the bore %.2f mm (>= 0.8)" % slit)
    ok &= slit >= 0.8
    f_side, rl = 20.0, p.relief_l
    for lab, t in (("collar top", 0.0), ("mid", 0.5), ("tip", 1.0)):
        ro = p.collar_d / 2 + t * ((p.lobe_d / 2 + p.wall) - p.collar_d / 2)
        ri = p.bore_d / 2 + t * (p.lobe_d / 2 - p.bore_d / 2)
        inertia = math.pi / 4 * (ro ** 4 - ri ** 4)
        m = f_side * rl * (1 - t)
        s = m * ro / inertia
        say("  relief %-10s ro %.2f ri %.2f: sideways pull %.0f N at the tip -> %.1f MPa (allowable %.0f) %s" % (lab, ro, ri, f_side, s, SIG_Z, "OK" if s <= SIG_Z else "FAIL"))
        ok &= s <= SIG_Z
    say("  seat in the housing: rear wall %.1f thick (= bush wall_t), hole %.1f, countersink 60 degrees, groove %.1f: identical to the AutoProbe shell; same part, printed twice (once per probe). Cable pull relief: as in AutoProbe (cable tie on the LiYY inside the housing, optional)." % (B.T_END_REAR, p.hole_d, p.groove_w))
    say("  cables in the bush: RF %.1f at local x %.2f (SMA axis z 0), LiYY %.1f at local x %.2f (z %.2f): the preset check said they fit (cable_bush.checks)." % (B.RF_D, p.cable_x[1], B.CABLE_D, p.cable_x[0], B.BUSH_Z + p.cable_x[0]))
    ok &= cb.checks(p, None, say=lambda s: None)

    say("=== 3. PRINTED PLASTIC STEM dia %.1f lying along +x behind the rear wall (y %.1f, z %.2f), integral with the tray, root cone r %.1f -> %.1f over %.0f mm ===" % (B.STEM_D, B.STEM_Y, B.STEM_Z, B.STEM_ROOT_R, B.STEM_D / 2, B.STEM_ROOT_L))
    out_len = B.STEM_L
    say("  free length behind the rear wall %.1f mm (user: 26 is enough; requirement >= %.0f) %s; printed lying (axis along the bed): the bending stress at the root acts ALONG the layers; the flat bottom (z %.1f) keeps the lower arc within 45 degrees: no support" % (out_len, B.STEM_OUT_MIN, "OK" if out_len >= B.STEM_OUT_MIN else "FAIL", B.Z_BOT))
    ok &= out_len >= B.STEM_OUT_MIN
    from shapely.geometry import Point, box as sbox

    def section(r):
        c = Point(0, 0).buffer(r, 128).intersection(sbox(-r, -r * math.cos(math.radians(B.STEM_FLAT_ANGLE)), r, r))   # circle with the lower arc cut flat at 0.707 r
        cy = c.centroid.y
        pts = np.array(c.exterior.coords)
        x, y = pts[:-1, 0], pts[:-1, 1] - cy
        x1, y1 = np.roll(x, -1), np.roll(y, -1)
        cr = x * y1 - x1 * y
        ix = abs(((y ** 2 + y * y1 + y1 ** 2) * cr).sum() / 12.0)
        ymax = max(abs(y).max(), 1e-9)
        return c.area, ix, ix / ymax
    A_s, I_s, Z_s = section(B.STEM_D / 2)
    A_r, I_r, Z_r = section(B.STEM_ROOT_R)
    mass = 17.3 + 10.4 + 1.7 + 12.0 + 8.0        # g: tray, cap (slicer 2026-12-18), bush (AutoProbe slice), PCB with parts (ASSUME 12 g), lead plug + LiYY stub + cables near the probe (ASSUME 8 g)
    w_probe = mass * 1e-3 * 9.81
    arm_w = (B.X_RO + 15.0) - 180.0               # stand clamps the stem 15 mm behind the wall; centre of mass about x 180
    M = F_STEM * LEVER + w_probe * arm_w
    say("  probe weight about %.0f g = %.2f N (assumed) [?]; design moment at the stem root %.0f N.mm = %.0f (cable pull %.1f N at %.0f mm lever, requirement file) + %.0f (weight x %.0f mm); shear force %.1f N" % (mass, w_probe, M, F_STEM * LEVER, F_STEM, LEVER, w_probe * arm_w, arm_w, F_STEM + w_probe))
    sig_s, sig_r = M / Z_s, M / Z_r
    tau_allow = 8.0
    say("  stem section (circle cut flat) area %.1f mm2, section modulus %.1f mm3 (root r %.1f: %.1f mm3); bending stress along the layers: shaft %.1f MPa, root %.1f MPa; allowable along the layers %.0f MPa [?], margin %.1f" % (
        A_s, Z_s, B.STEM_ROOT_R, Z_r, sig_s, sig_r, SIG_L, SIG_L / sig_r))
    ok &= sig_r < SIG_L
    tau = 4.0 * (F_STEM + w_probe) / (3.0 * A_r)
    say("  transverse (interlayer) shear at the root %.2f MPa, allowable %.0f MPa [?]: margin %.0f" % (tau, tau_allow, tau_allow / tau))
    ok &= tau < tau_allow
    say("  for comparison, the same stem printed UPRIGHT would load the layers across: root %.1f MPa vs %.0f MPa across the layers [?]: margin %.1f (this is why it is printed lying)" % (sig_r, SIG_Z, SIG_Z / sig_r))
    t_pad = B.BUTTRESS[1] - B.BUTTRESS[0]
    d_foot, l_lever, b_eff = 2 * B.STEM_ROOT_R, 3.0, 2 * B.STEM_ROOT_R + 2.0
    f_c = M / d_foot
    m_w = f_c * l_lever
    for lab, t_w in (("rear wall 2.4 only", B.T_END_REAR), ("rear wall 2.4 + inner buttress pad %.1f = %.1f" % (t_pad, B.T_END_REAR + t_pad), B.T_END_REAR + t_pad)):
        sig_w = 6.0 * m_w / (b_eff * t_w ** 2)
        say("  load path into the wall (%s): couple %.0f N at the root footprint (%.1f mm), lever to the floor %.1f mm, effective width %.1f mm -> %.1f MPa across the layers (allowable %.0f [?]) margin %.2f" % (
            lab, f_c, d_foot, l_lever, b_eff, sig_w, SIG_Z, SIG_Z / sig_w))
    sig_w = 6.0 * m_w / (b_eff * (B.T_END_REAR + t_pad) ** 2)
    say("  -> with the buttress pad (user: keep margin >= 1.1, thicken if cheap) the wall margin is %.2f" % (SIG_Z / sig_w))
    ok &= SIG_Z / sig_w >= 1.1
    say("  limit: root at %.0f MPa at M = %.0f N.mm = %.1f N at 100 mm lever; the stem is solid dia %.1f (no wall under 1.2 mm in it)" % (SIG_L, SIG_L * Z_r, SIG_L * Z_r / 100.0, B.STEM_D))
    say("  layout: stem axis y %.1f z %.2f; bush collar (r %.1f at y 0, z %.2f) to the stem root (r %.1f): distance of the axes %.1f mm, gap %.2f mm; the cables leave at y 0 above the stem (RF z 0, LiYY z %.2f): no collision, bend free" % (
        B.STEM_Y, B.STEM_Z, p.collar_d / 2, B.BUSH_Z, B.STEM_ROOT_R, math.hypot(B.BUSH_Y - B.STEM_Y, B.BUSH_Z - B.STEM_Z), math.hypot(B.BUSH_Y - B.STEM_Y, B.BUSH_Z - B.STEM_Z) - p.collar_d / 2 - B.STEM_ROOT_R, B.BUSH_Z + p.cable_x[0]))

    say("=== 4. PCB retention (front wings and rear stop blocks) ===")
    t_wing = B.WING_BACK - B.X_FW
    h_slit = B.SLIT_Z[1] - B.SLIT_Z[0]
    b_wing = 6.4                                   # wing block width in y (4.1 .. 10.55)
    f_w = F_PULL / 2.0
    lever = 1.0                                     # load height above the thick lower wall (z -1.75): board mid plane -0.8 -> about 1.0 mm
    sig_b = 6.0 * f_w * lever / (b_wing * t_wing ** 2)
    say("  front wing stop (-x, pulling the nose out of an adapter): block %.2f mm thick (x %.2f..%.2f) x %.1f wide, %.2f mm gap to the shoulder; F %.0f N total = %.0f N per wing; wing web z %.2f..%.2f stands on the 3.2 mm thick lower wall:" % (
        t_wing, B.X_FW, B.WING_BACK, b_wing, B.SHOULDER_X - B.WING_BACK, F_PULL, f_w, B.SLIT_Z[0], B.SLIT_Z[1]))
    say("    bending of the web as a cantilever from the lower wall (lever %.1f mm): %.1f MPa across the layers (allowable %.0f [?]) margin %.1f; bearing on the shoulder %.2f MPa; limit force %.0f N total" % (
        lever, sig_b, SIG_Z, SIG_Z / sig_b, f_w / (1.6 * 4.75), 2 * SIG_Z * b_wing * t_wing ** 2 / (6.0 * lever)))
    ok &= SIG_Z / sig_b >= 1.5
    t_stop = B.STOP_X[1] - B.STOP_X[0]
    b_stop = B.STOP_Y[1] - B.STOP_Y[0]
    h_stop = (-0.2) - B.Z_FT
    f_s = F_PUSH / 2.0
    lev = h_stop - 0.8
    sig_s2 = 6.0 * f_s * lev / (b_stop * t_stop ** 2)
    say("  rear stop blocks (+x, insertion into the adapter): %d blocks %.1f thick x %.2f wide x %.1f high, F %.0f N total = %.0f N per block at the board edge (lever %.1f mm above the floor): bending %.1f MPa across the layers (allowable %.0f [?]) margin %.1f; a 1.6 mm thick block would see %.0f MPa" % (
        2, t_stop, b_stop, h_stop, F_PUSH, f_s, lev, sig_s2, SIG_Z, SIG_Z / sig_s2, 6.0 * f_s * lev / (b_stop * 1.6 ** 2)))
    ok &= SIG_Z / sig_s2 >= 1.5
    say("  holding down / sideways: 4 cap pillars dia %.1f press the board on the two ledges (1.6 mm wide, both sides); the slit (0.15 above and below the board) and the side gaps (0.30) limit play; no screw, no glue." % B.PILLAR_D)

    say("=== 5. cable clip DP-M-104-A (optional accessory; RF lead dia %.1f, LiYY dia %.1f from the AutoProbe BOM): two C-rings, arms %.1f mm, wall %.1f, width %.1f ===" % (B.RF_D, B.CABLE_D, B.CLIP_ARM, B.CLIP_WALL, B.CLIP_H))
    y_def = B.CLIP_SLOT_LESS / 2.0
    for usage in ("frequent", "once"):
        s = sf.Snap("cable clip arm (%s)" % usage, h=B.CLIP_WALL, b=B.CLIP_H, a=B.CLIP_ARM, y=y_def, lead_in_deg=45.0, return_deg=60.0, usage=usage, layers_ok=True)
        r = sf.evaluate(s, "PETG")
        say("  %-9s: strain %.2f %% (limit %.2f %%, ratio %.2f), force per arm %.2f N, insertion %s, release %s, verdict %s" % (usage, r["strain"] * 100, r["limit"] * 100, r["ratio"], r["P"], sf.fmt_force(r["W_in"]), sf.fmt_force(r["W_out"]), r["verdict"]))
        if usage == "frequent":
            ok &= r["verdict"] in ("OK", "CAUTION") and r["ratio"] <= 1.0
    say("  arms bend in the layer plane (clip printed standing on its plan profile): layers_ok; thin features: wall 1.6, arms 1.6 x 8 x 8 (gate on the clip)")

    say("=== 6. slender / thin features of the design: geometry check + load check ===")
    rows = [("cap snap tongues 1.6 x 9 x %.2f (%d hooks)" % (TONGUE_A, N_HOOKS), "thin_feature_check on the cap", "section 1 (strain, release, root)"),
            ("tray side wall 2.0 + ledge 1.6 (PCB support)", "thin check on the tray", "PCB 14 g: 0.07 N per ledge; wall 3.6 mm thick, not slender"),
            ("hold-down pillars dia 2.4 x 4.9", "thin check on the cap (>= 1.2)", "compression only: 2.4 mm dia, 4.5 mm2 x 15 MPa = 68 N"),
            ("front wing stops %.1f thick (x %.2f..%.2f)" % (B.WING_BACK - B.X_FW, B.X_FW, B.WING_BACK), "thin check on the tray (>= 1.2)", "section 4 (pull-out, bending of the web)"),
            ("centre front wall 1.33 thick (cap above the slit, tray below)", "thin check on tray and cap (>= 1.2)", "no load (PCB guide only)"),
            ("rear stop blocks 4.0 x 4.95", "thin check on the tray", "section 4 (insertion force)"),
            ("printed stem dia 8, root cone, rear wall 2.4 + buttress", "thin check on the tray", "section 3 (root, shear, wall bending with the pad)"),
            ("bush tongues / posts / relief 1.6 (AP-M-107-B)", "thin check on the bush", "section 2 (AutoProbe numbers)"),
            ("cable clip arms 1.6 x 8", "thin check on the clip", "section 5 (strain)")]
    for r in rows:
        say("  - %-62s geometric: %-36s load: %s" % r)
    say("RESULT: " + ("PASS" if ok else "FAIL"))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    open(a.out, "w", encoding="utf-8").write("\n".join(log) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
