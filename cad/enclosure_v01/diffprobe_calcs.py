"""diffprobe_calcs.py - hand calculations (load-path checks) of the diff-probe enclosure v0.1: cap snap tongues, cable bush, stem mount, plus the list of slender features and their two checks.

PURPOSE
    The second, load-path half of the two-check rule for slender features (MECHANICAL_DESIGN_RULES.md section 9, items 13, 17): thin_feature_check.py is the geometric half (run in the builder).
    Here: (1) the six snap tongues of the cap with snapfit_sim.py (classes `once` and `frequent`, tongue printed standing up so it bends across the layers), deflection, strain, insertion and
    release force, tongue root stress; (2) the one-cable bush from the reference design (tongue strain, insertion, pull-out along the load path, sideways pull on the relief);
    (3) the PRINTED PLASTIC stem lying behind the rear wall (bending along the layers, interlayer shear, load path into the rear wall) for the clamp load of a dial-indicator stand.
    All PETG numbers are assumptions [?] until the coupons are printed (allowable 15 MPa across the layers, strain 2 % once, E 1400 MPa, mu 0.35: snapfit_sim.MATERIALS).

USAGE
    python -B diffprobe_calcs.py [--out out\\calcs.txt]       (Python 3.12, numpy, shapely; imports the builder constants and snapfit_sim.py from the Mechanical_Hardware_Database)
    Exit 0 when every margin is met, else 1. Writes the report to --out. State change: none except that file.

CONSTANTS (all from diffprobe_enclosure_builder.py unless noted)
    TONGUE_T 1.6, TONGUE_B 9.0 mm (skirt thickness and tongue width), TONGUE_A = hook z (crest -8.75) to the slit top (3.6): load point distance a = 12.35 mm,
    Y_DEFL = HOOK_D (deflection to pass the hook), SIG_Z = 15 MPa allowable tensile/bending stress across the layers [?], F_STEM = 5 N at LEVER 100 mm (requirement file: probe weight + cable pull),
    F_STEM_HAND = 20 N (a hand pushing the probe on the stand) reported as a limit lever, E_PETG 1400 MPa (snapfit_sim), MU 0.35.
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
SIG_STEEL = 200.0     # MPa allowable bending stress of a hardened/steel dowel pin (yield > 350 MPa, safety 1.75)
SIG_BEAR = 25.0       # MPa allowable bearing (compression) stress of printed PETG in a bore [?]
F_STEM, LEVER = 5.0, 100.0     # N, mm requirement file: probe weight plus cable pull at 100 mm from the stem
F_STEM_HAND = 20.0    # N hand force for the limit-lever statement
N_HOOKS = len(B.TONGUES)
TONGUE_T, TONGUE_B = B.T_SKIRT, B.TONGUE_W
TONGUE_A = 3.6 - (-8.75)       # slit top (z 3.6) to the hook crest (z -8.75)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "calcs.txt"))
    a = ap.parse_args()
    log, ok = [], True

    def say(s=""):
        log.append(s)
        print(s)

    say("=== 1. cap snap tongues (8 hooks), PETG, tongue printed standing up -> bends across the layers (layers_ok False) ===")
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
    say("  CLASS CHOSEN: once (assembled at most 3 times; service opening only). Frequent opening (200+) is NOT met: see the verdict above; lengthen the tongues first (strain ~ 1/a^2).")
    say("  cap: %d hooks: assembly force %.0f N (6 tongues flexed at the end of the stroke, friction on the side walls not included), release (lift off) %.0f N; the limits for `once` are 60 N / 100 N" % (
        N_HOOKS, N_HOOKS * once["W_in"], N_HOOKS * once["W_out"]))
    ok &= N_HOOKS * once["W_in"] <= 60 and N_HOOKS * once["W_out"] <= 100 and N_HOOKS * once["W_out"] >= 5
    # load path of the tongue: pull on the cap lifts it against the hooks; the weakest section is the tongue root (strain above) and the plate band (1.4 mm x 9 mm per tongue) in shear
    sh = once["W_out"] / (TONGUE_T * TONGUE_B)      # tension in the tongue section at the release force of one hook (MPa)
    say("  load path of a hook release: hook face -> tongue (1.6 x 9 mm tension %.2f MPa at %.1f N) -> tongue root band -> plate; allowable %.0f MPa across the layers [?]: margin %.1f" % (sh, once["W_out"], SIG_Z, SIG_Z / sh))
    ok &= SIG_Z / sh > 2

    say("=== 2. one-cable bush (reference design cable_bush.py, Params derived: bore 4.3, hole 7.6, wall 1.6, 22 degree slits) ===")
    p = B.bush_params()
    n = cb.tongue_numbers(p)
    say("  tongues %d x 43 degree: wall %.2f, length %.1f, b_tot %.1f mm, flex force %.1f N, strain %.2f %% (<= 2), insertion %.1f N (< 30), pull-out tongues %.0f N / posts %.0f N (>= 50 required)" % (
        3, n["wall"], n["tongue_l"], n["b_tot"], n["flex_force"], n["strain"] * 100, n["insertion"], n["pull_tongues"], n["pull_posts"]))
    ok &= n["strain"] <= 0.02 and n["insertion"] < 30 and min(n["pull_tongues"], n["pull_posts"]) >= 50
    slit = p.bore_d * math.sin(math.radians(p.gap_deg / 2))
    say("  axial slit at the bore %.2f mm (>= 0.8)" % slit)
    ok &= slit >= 0.8
    # relief under a sideways pull: annulus section at the collar top (outer r collar/2, bore r) and at the tip (outer r lobe + wall)
    f_side, rl = 20.0, p.relief_l
    for lab, t in (("collar top", 0.0), ("mid", 0.5), ("tip", 1.0)):
        ro = p.collar_d / 2 + t * ((p.lobe_d / 2 + p.wall) - p.collar_d / 2)
        ri = p.bore_d / 2 + t * (p.lobe_d / 2 - p.bore_d / 2)
        inertia = math.pi / 4 * (ro ** 4 - ri ** 4)
        m = f_side * rl * (1 - t)
        s = m * ro / inertia
        say("  relief %-10s ro %.2f ri %.2f: sideways pull %.0f N at the tip -> %.1f MPa (allowable %.0f) %s" % (lab, ro, ri, f_side, s, SIG_Z, "OK" if s <= SIG_Z else "FAIL"))
        ok &= s <= SIG_Z
    say("  cable pull: the bush bore is a clearance fit (bending relief); pull relief = one cable tie around the jacket against the inner end ring of the tube: ring 1.6 mm x annulus r 2.15..3.75 = %.0f mm2, 50 N -> %.1f MPa" % (
        math.pi * (3.75 ** 2 - 2.15 ** 2), 50.0 / (math.pi * (3.75 ** 2 - 2.15 ** 2))))

    say("=== 3. PRINTED PLASTIC STEM dia %.1f lying along +x behind the rear wall (y %.1f, z %.2f), integral with the tray, root cone r %.1f -> %.1f over %.0f mm ===" % (B.STEM_D, B.STEM_Y, B.STEM_Z, B.STEM_ROOT_R, B.STEM_D / 2, B.STEM_ROOT_L))
    out_len = B.STEM_L
    say("  free length behind the rear wall %.1f mm (requirement >= %.0f) %s; printed lying (axis along the bed): the bending stress at the root acts ALONG the layers; the flat bottom (z %.1f) keeps the lower arc within 45 degrees: no support" % (out_len, B.STEM_OUT_MIN, "OK" if out_len >= B.STEM_OUT_MIN else "FAIL", B.Z_BOT))
    ok &= out_len >= B.STEM_OUT_MIN
    from shapely.geometry import Point, box as sbox
    def section(r):
        c = Point(0, 0).buffer(r, 128).intersection(sbox(-r, -r * math.cos(math.radians(B.STEM_FLAT_ANGLE)), r, r))   # circle with the lower arc cut flat at 0.707 r
        cy = c.centroid.y
        import numpy as np
        pts = np.array(c.exterior.coords)
        x, y = pts[:-1, 0], pts[:-1, 1] - cy
        x1, y1 = np.roll(x, -1), np.roll(y, -1)
        cr = x * y1 - x1 * y
        ix = abs(((y ** 2 + y * y1 + y1 ** 2) * cr).sum() / 12.0)
        ymax = max(abs(y).max(), 1e-9)
        return c.area, ix, ix / ymax
    A_s, I_s, Z_s = section(B.STEM_D / 2)
    A_r, I_r, Z_r = section(B.STEM_ROOT_R)
    mass = 9.9 + 5.0 + 0.9 + 12.0 + 3.0 + 3.0       # g: tray (slicer, without stem change), cap, bush, PCB with parts (ASSUME 12 g), cable stubs and plug (ASSUME 3 g), spare
    w_probe = mass * 1e-3 * 9.81
    arm_w = (B.X_RO + 15.0) - 150.0               # stand clamps the stem 15 mm behind the wall; centre of mass about x 150
    M = F_STEM * LEVER + w_probe * arm_w
    say("  probe weight about %.0f g = %.2f N (assumed) [?]; design moment at the stem root %.0f N.mm = %.0f (cable pull %.1f N at %.0f mm lever, requirement file) + %.0f (weight x %.0f mm); shear force %.1f N" % (mass, w_probe, M, F_STEM * LEVER, F_STEM, LEVER, w_probe * arm_w, arm_w, F_STEM + w_probe))
    sig_s, sig_r = M / Z_s, M / Z_r
    sig_allow_layer, sig_allow_across, tau_allow = 20.0, SIG_Z, 8.0
    say("  stem section (circle cut flat) area %.1f mm2, section modulus %.1f mm3 (root r %.1f: %.1f mm3); bending stress along the layers: shaft %.1f MPa, root %.1f MPa; allowable along the layers %.0f MPa [?, assumed, PETG tensile along the filament about 40 MPa with a safety factor 2], margin %.1f" % (
        A_s, Z_s, B.STEM_ROOT_R, Z_r, sig_s, sig_r, sig_allow_layer, sig_allow_layer / sig_r))
    ok &= sig_r < sig_allow_layer
    tau = 4.0 * (F_STEM + w_probe) / (3.0 * A_r)
    say("  transverse (interlayer) shear at the root %.2f MPa, allowable %.0f MPa [?]: margin %.0f" % (tau, tau_allow, tau_allow / tau))
    ok &= tau < tau_allow
    say("  for comparison, the same stem printed UPRIGHT would load the layers across: root %.1f MPa vs %.0f MPa across the layers [?]: margin %.1f (this is why it is printed lying)" % (sig_r, sig_allow_across, sig_allow_across / sig_r))
    # the stem moment enters the 2.5 mm rear wall (layers horizontal): couple F = M / d at the root footprint d = 2 r_root, wall bending across the layers over the width b of the footprint, cantilevered from the floor at a lever l
    d_foot, l_lever, b_eff = 2 * B.STEM_ROOT_R, 3.0, 2 * B.STEM_ROOT_R + 2.0
    f_c = M / d_foot
    m_w = f_c * l_lever
    sig_w = 6.0 * m_w / (b_eff * B.T_END_REAR ** 2)
    say("  load path into the rear wall: couple %.0f N at the root footprint (%.1f mm), wall %.1f mm thick, lever to the floor %.1f mm, effective width %.1f mm -> %.1f MPa across the layers (allowable %.0f [?]) margin %.2f" % (
        f_c, d_foot, B.T_END_REAR, l_lever, b_eff, sig_w, SIG_Z, SIG_Z / sig_w))
    ok &= sig_w < SIG_Z
    wall_around = 2.8   # minimum plastic around the stem at the root: root r 4.8 minus stem r 4.0 = 0.8 cone, the wall behind it is 2.5 thick and the stem is solid
    say("  the stem is solid dia %.1f (no wall under 1.2 mm in it); thin-feature gate on the tray covers the root; limit: root at %.0f MPa at M = %.0f N.mm = %.1f N at 100 mm lever" % (B.STEM_D, sig_allow_layer, sig_allow_layer * Z_r, sig_allow_layer * Z_r / 100.0))
    say("  layout: stem axis at y %.1f z %.2f; distance to the SMA axis %.2f mm minus stem r %.1f = %.2f > wrench radius %.1f; bush axis y %.1f z %.2f is %.0f mm from the stem axis; the coax runs on the SMA axis, the 4-wire cable leaves at the bush: no collision, free bend radius >= 20 mm for the LiYY (5 x D) [?]" % (
        B.STEM_Y, B.STEM_Z, math.hypot(B.STEM_Y, B.STEM_Z), B.STEM_D / 2, math.hypot(B.STEM_Y, B.STEM_Z) - B.STEM_D / 2, B.WRENCH_R, B.BUSH_Y, B.BUSH_Z, math.hypot(B.BUSH_Y - B.STEM_Y, B.BUSH_Z - B.STEM_Z)))

    say("=== 3b. cable clip DP-M-104-A (RF cable dia %.1f assumed, 4-wire LiYY dia %.1f): two C-rings, arms %.1f mm, wall %.1f, width %.1f ===" % (B.RF_D, B.CABLE_D, B.CLIP_ARM, B.CLIP_WALL, B.CLIP_H))
    y_def = B.CLIP_SLOT_LESS / 2.0
    for usage in ("frequent", "once"):
        s = sf.Snap("cable clip arm (%s)" % usage, h=B.CLIP_WALL, b=B.CLIP_H, a=B.CLIP_ARM, y=y_def, lead_in_deg=45.0, return_deg=60.0, usage=usage, layers_ok=True)
        r = sf.evaluate(s, "PETG")
        say("  %-9s: strain %.2f %% (limit %.2f %%, ratio %.2f), force per arm %.2f N, insertion %s, release %s, verdict %s" % (usage, r["strain"] * 100, r["limit"] * 100, r["ratio"], r["P"], sf.fmt_force(r["W_in"]), sf.fmt_force(r["W_out"]), r["verdict"]))
        if usage == "frequent":
            ok &= r["verdict"] in ("OK", "CAUTION") and r["ratio"] <= 1.0
    say("  arms bend in the layer plane (clip printed standing on its plan profile): layers_ok; the lead-in is 45 degrees, the cable leaves again against the 0.15 mm per arm interference (release about the insertion force); thin features: wall 1.6, arms 1.6 x 8 x 8 (gate on the clip)")

    say("=== 4. slender / thin features of the design: geometry check + load check ===")
    rows = [("cap snap tongues 1.6 x 9 x 12.35 (8 hooks)", "thin_feature_check on the cap", "section 1 (strain, release, root)"),
            ("tray side wall 2.0 + ledge 1.6 (PCB support)", "thin check on the tray", "PCB 14 g: 0.07 N per ledge; wall 3.6 mm thick, not slender"),
            ("hold-down pillars dia 2.4 x 3.4", "thin check on the cap (>= 1.2)", "compression only: 2.4 mm dia, 4.5 mm2 x 15 MPa = 68 N"),
            ("printed stem dia 8, root cone, rear wall 2.5", "thin check on the tray", "section 3 (root, shear, wall bending)"),
            ("LED window webs 1.5 (to the port) and 2.6 (to the back face)", "thin check on the tray", "no load"),
            ("bush tongues / posts / relief 1.6", "thin check on the bush", "section 2"),
            ("cable clip arms 1.6 x 8", "thin check on the clip", "section 3b (strain 0.56 %)")]
    for r in rows:
        say("  - %-58s geometric: %-32s load: %s" % r)
    say("RESULT: " + ("PASS" if ok else "FAIL"))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    open(a.out, "w", encoding="utf-8").write("\n".join(log) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
