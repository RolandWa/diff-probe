"""diffprobe_calcs.py - hand calculations (load-path checks) of the diff-probe enclosure v0.3: curved cap snap tongues, rear slot + LiYY tie anchor, printed stem dia 8, PCB retention (front wings,
rear stop blocks), cable clip, plus the list of slender features and their two checks.

PURPOSE
    The second, load-path half of the two-check rule for slender features (MECHANICAL_DESIGN_RULES.md section 9, items 13, 17): thin_feature_check.py is the geometric half (run in the builder).
    Here: (1) the six curved shell tongues of the cap (tongue = vertical skirt strip + quarter arc up to the plate; stiffness by the energy integral J = int dz^2 ds along the centre line, equivalent
    straight length a_eff = (3 J)^(1/3), snapfit_sim.py for the forces, class `once`, printed standing up so it bends ACROSS the layers); (2) the rear slot: LiYY pull 50 N through the tie anchor, bearing
    on the pad face, bending of the wall pads; (3) the PRINTED PLASTIC stem dia 8 lying behind the rear wall (bending along the layers, interlayer shear, load path into the rear wall + stop blocks);
    (4) PCB retention: the wing stops in front of the board shoulders (pull-out) and the +x stop blocks (insertion force); (5) the cable clip (unchanged v01/v02 part).
    All PETG numbers are assumptions [?] until the coupons are printed (allowable 15 MPa across the layers, strain 2 % once, E 1400 MPa, mu 0.35: snapfit_sim.MATERIALS).

USAGE
    python -B diffprobe_calcs.py [--out out\\calcs.txt]       (Python 3.12, numpy, shapely; imports the builder constants and snapfit_sim.py from the Mechanical_Hardware_Database)
    Exit 0 when every margin is met, else 1. Writes the report to --out. State change: none except that file. Example result: last line "RESULT: PASS".

CONSTANTS (all from diffprobe_enclosure_builder.py unless noted)
    TONGUE_T 1.6, TONGUE_B 9.0 mm (skirt thickness, tongue width), Y_DEFL = HOOK_D - GAP (deflection that clears the hook from the groove / passes the wall face; the full HOOK_D is reported as a worst case), R_MID = RC_TOP - T/2 (centre line radius of the quarter arc),
    SIG_Z = 15 MPa allowable stress across the layers [?], SIG_L = 20 MPa along the layers [?], SIG_BEAR = 30 MPa bearing / compression of PETG [?],
    F_STEM = 5 N at LEVER 100 mm (requirement file: cable pull + bump), COM_X = 150 mm (centre of mass of the probe, ASSUME [?]), MASS_G = 30 g (slicer masses + PCB 12 g + cables 8 g, ASSUME),
    F_PULL = 10 N pull-out / F_PUSH = 20 N insertion force at the card-edge nose (ASSUME [?]), F_CABLE = 50 N axial cable pull (rule 17: minimum hand load for cable parts).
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

SIG_Z = 15.0          # MPa allowable stress across the layers [?] (AutoProbe v0.5 value)
SIG_L = 20.0          # MPa allowable stress along the layers [?]: PETG tensile along the filament about 40 MPa with a safety factor 2
SIG_BEAR = 30.0       # MPa bearing / compressive allowable of printed PETG [?] (assumed about 0.75 of the 40 MPa yield)
E_PETG = sf.MATERIALS["PETG"]["E"]     # 1400 MPa printed PETG (snapfit_sim)
F_STEM, LEVER = 5.0, 100.0     # N, mm requirement file: probe weight plus cable pull at 100 mm from the stem
COM_X = 150.0         # mm: centre of mass x of the probe [?] (PCB middle, between nose and rear)
MASS_G = 30.0         # g: tray + cap (slicer 2026-12-23) + PCB with parts (ASSUME 12 g) + cable stubs (ASSUME 8 g) [?]
F_PULL, F_PUSH = 10.0, 20.0    # N pull-out / insertion force at the card-edge nose (ASSUME [?])
F_CABLE = 50.0        # N axial pull on the LiYY (rule 17: 50 N minimum for cable parts)
N_HOOKS = len(B.TONGUES)
TONGUE_T, TONGUE_B = B.T_SKIRT, B.TONGUES[0][2]
R_MID = B.RC_TOP - TONGUE_T / 2.0                 # 4.2 centre line radius of the quarter arc
Z_ARC0 = B.Z_TOP - B.RC_TOP                       # -0.45: straight skirt ends, arc starts
Z_HOOK = B.HOOK_CREST_Z                           # -5.95 hook crest (load point)


def curved_tongue():
    """Energy integral J = int dz^2 ds from the hook crest (tip, load point) along the skirt up to the arc start and around the quarter arc to the plate (root); returns (J, dz_root, L_path)."""
    l1 = Z_ARC0 - Z_HOOK
    th = np.linspace(0.0, math.pi / 2, 2001)
    dz_arc = l1 + R_MID * np.sin(th)
    j_arc = np.trapezoid(dz_arc ** 2 * R_MID, th)
    j = l1 ** 3 / 3.0 + j_arc
    return j, l1 + R_MID, l1 + R_MID * math.pi / 2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "calcs.txt"))
    a = ap.parse_args()
    log, ok = [], True

    def say(s=""):
        log.append(s)
        print(s)

    j, dz_root, l_path = curved_tongue()
    a_eff = (3.0 * j) ** (1.0 / 3.0)
    inertia = TONGUE_B * TONGUE_T ** 3 / 12.0
    y_defl = B.HOOK_D - B.GAP                 # hook depth minus the 0.2 side gap between the skirt and the tray wall: the hook only has to reach the wall face to clear the groove
    k = E_PETG * inertia / j
    f_def = k * y_defl
    eps_root = dz_root * TONGUE_T * y_defl / (2.0 * j)
    eps_worst = dz_root * TONGUE_T * B.HOOK_D / (2.0 * j)
    sig_root = eps_root * E_PETG
    say("=== 1. cap snap tongues (%d, curved shell strips: skirt %.2f mm + quarter arc R_mid %.1f, path %.1f mm, root at the plate), PETG, printed standing up -> bends ACROSS the layers ===" % (N_HOOKS, Z_ARC0 - Z_HOOK, R_MID, l_path))
    say("  energy integral J = %.0f mm3 -> equivalent straight beam a_eff = %.2f mm (v02 straight tongues: 13.85); stiffness k = E I / J = %.2f N/mm (I = %.2f mm4); force to flex one tongue by %.2f mm (hook depth %.2f - side gap %.2f): %.2f N" % (j, a_eff, k, inertia, y_defl, B.HOOK_D, B.GAP, f_def))
    say("  root bending (moment arm %.2f mm): strain %.2f %%, stress %.1f MPa (worst case with the full hook depth %.2f: %.2f %%); straight-beam formula 1.5 h y / a_eff^2: %.2f %%" % (dz_root, eps_root * 100, sig_root, B.HOOK_D, eps_worst * 100, 1.5 * TONGUE_T * y_defl / a_eff ** 2 * 100))
    once = None
    for usage in ("once", "frequent"):
        s = sf.Snap("cap tongue (%s)" % usage, h=TONGUE_T, b=TONGUE_B, a=a_eff, y=y_defl, lead_in_deg=45.0, return_deg=45.0, usage=usage, layers_ok=False)
        r = sf.evaluate(s, "PETG")
        say("  %-9s: straight-equivalent strain %.2f %% (limit across the layers %.2f %%, ratio %.2f), force %.2f N, insertion %s, release %s, verdict %s" % (
            usage, r["strain"] * 100, r["limit"] * 100, r["ratio"], r["P"], sf.fmt_force(r["W_in"]), sf.fmt_force(r["W_out"]), r["verdict"]))
        for p in r["problems"]:
            say("      problem: " + p)
        if usage == "once":
            once = r
            ok &= r["verdict"] in ("OK", "CAUTION") and eps_worst <= r["limit"]
    say("  CLASS CHOSEN: once (assembled at most 3 times; service opening only). The curved-beam root strain %.2f %% is below the `once` limit %.2f %% (x %.1f margin); `frequent` (0.40 %%) would %s." % (
        eps_root * 100, once["limit"] * 100, once["limit"] / eps_root, "also be met" if eps_root <= 0.004 else "NOT be met"))
    say("  cap: %d hooks: assembly force %.0f N (all tongues flexed together, friction on the side walls not included), release (lift off) %.0f N; the limits for `once` are 60 N / 100 N, release must exceed 5 N" % (
        N_HOOKS, N_HOOKS * once["W_in"], N_HOOKS * once["W_out"]))
    ok &= N_HOOKS * once["W_in"] <= 60 and N_HOOKS * once["W_out"] <= 100 and N_HOOKS * once["W_out"] >= 5
    sh = once["W_out"] / (TONGUE_T * TONGUE_B)
    say("  load path of a hook release: hook face -> tongue (1.6 x 9 mm tension %.2f MPa at %.1f N) -> quarter arc -> plate; allowable %.0f MPa across the layers [?]: margin %.1f" % (sh, once["W_out"], SIG_Z, SIG_Z / sh))
    ok &= SIG_Z / sh > 2

    say("=== 2. rear slot: SMA neck (wide part %.2f) + LiYY (narrow part %.2f, saddle r %.2f) and the cable tie anchor ===" % (B.SLOT_W, B.CAB_SLOT_W, B.CAB_SLOT_W / 2))
    ring_od = B.CABLE_D + 1.0
    say("  anchor: mini cable tie (band <= 1.8 x 0.5 [?]) around the jacket inside the wall: ring OD %.1f > narrow slot %.1f (the ring cannot pass), head turned to the side bears on the pad face x %.2f; floor pocket x %.2f..%.2f, floor left %.2f mm" % (
        ring_od, B.CAB_SLOT_W, B.PAD_X0, B.TIE_POCKET_X[0], B.TIE_POCKET_X[1], B.TIE_POCKET_Z - B.Z_BOT))
    ok &= ring_od > B.CAB_SLOT_W and (B.TIE_POCKET_Z - B.Z_BOT) >= 1.2
    a_head = 1.7 * 2.0
    s_bear = F_CABLE / a_head
    say("  load path: cable %.0f N pull -> tie (friction on the jacket: NOT calculable, test with a spring scale [?]) -> tie head -> pad face (bearing %.1f mm2: %.1f MPa vs %.0f [?], margin %.1f) -> pads (3.35 thick) -> floor / side walls" % (
        F_CABLE, a_head, s_bear, SIG_BEAR, SIG_BEAR / s_bear))
    ok &= SIG_BEAR / s_bear >= 1.5
    b_pad = B.PAD_Y[1] - B.PAD_Y[0]
    t_pad = B.T_END_REAR + (B.X_RI - B.PAD_X0)
    lev = B.CAB_Z - B.Z_FT
    sig_pad = 6.0 * (F_CABLE / 2.0) * lev / (b_pad * t_pad ** 2)
    say("  pad bending (cantilever from the floor top, conservative: no lateral support): %d pads %.1f wide x %.2f thick, load %.0f N each at %.1f mm above the floor top: %.1f MPa across the layers (allowable %.0f [?]), margin %.2f" % (
        2, b_pad, t_pad, F_CABLE / 2.0, lev, sig_pad, SIG_Z, SIG_Z / sig_pad))
    ok &= SIG_Z / sig_pad >= 1.5
    say("  without the pads (wall 2.0 only, strips beside the slot %.1f wide): %.0f MPa -> the pads are needed" % (b_pad, 6.0 * (F_CABLE / 2.0) * lev / (b_pad * B.T_END_REAR ** 2)))
    say("  NOT calculable [?]: slip of the tie on the PVC jacket (typical hold of a cinched tie on a cable 30 .. 100 N [?]); the J3 plug latch (not rated here) is the second link. Test: pull 50 N with a spring scale before use.")
    say("  window: between the SMA neck (bottom z %.2f) and the LiYY (top z %.2f) the slot is open 5.85 x %.2f mm (light / dust opening, no RF shield claimed); the cap tab covers the slot above the neck (gap %.2f)." % (
        -B.SMA_NECK_R, B.CAB_Z + B.CABLE_D / 2, (-B.SMA_NECK_R) - (B.CAB_Z + B.CABLE_D / 2), B.Z_CEIL - B.SMA_NECK_R))

    say("=== 3. PRINTED PLASTIC STEM dia %.1f x %.0f mm lying along +x behind the rear wall (y %.1f, z %.2f; tip x %.1f), integral with the tray, root cone r %.1f -> %.1f over %.0f mm (shoulder) ===" % (B.STEM_D, B.STEM_L, B.STEM_Y, B.STEM_Z, B.STEM_TIP_X, B.STEM_ROOT_R, B.STEM_D / 2, B.STEM_ROOT_L))
    out_len = B.STEM_L
    say("  free length behind the rear wall %.1f mm (user answer 2026-12-23: the stand has ONE 8 mm hole, depth 10 mm = fully enough; ISO 463 minimum straight stem 8.5 .. 15.5 [V, STAND_REFERENCE.md]) %s; printed lying: bending along the layers" % (
        out_len, "OK" if out_len >= B.STEM_OUT_MIN else "FAIL"))
    ok &= out_len >= B.STEM_OUT_MIN
    from shapely.geometry import Point, box as sbox

    def section(r):
        c = Point(0, 0).buffer(r, 128).intersection(sbox(-r, -r * math.cos(math.radians(B.STEM_FLAT_ANGLE)), r, r))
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
    w_probe = MASS_G * 1e-3 * 9.81
    arm_w = B.X_RO - COM_X
    M = F_STEM * LEVER + w_probe * arm_w
    say("  probe weight about %.0f g = %.2f N (assumed) [?]; design moment at the stem root %.0f N.mm = %.0f (cable pull %.1f N at %.0f mm lever, requirement file) + %.0f (weight x %.1f mm to the centre of mass x %.0f); shear force %.1f N" % (
        MASS_G, w_probe, M, F_STEM * LEVER, F_STEM, LEVER, w_probe * arm_w, arm_w, COM_X, F_STEM + w_probe))
    sig_s, sig_r = M / Z_s, M / Z_r
    tau_allow = 8.0
    say("  stem section (circle cut flat) area %.1f mm2, section modulus %.1f mm3 (root r %.1f: %.1f mm3); bending stress along the layers: shaft %.1f MPa, root %.1f MPa; allowable along the layers %.0f MPa [?], margin %.1f" % (
        A_s, Z_s, B.STEM_ROOT_R, Z_r, sig_s, sig_r, SIG_L, SIG_L / sig_r))
    ok &= sig_r < SIG_L
    tau = 4.0 * (F_STEM + w_probe) / (3.0 * A_r)
    say("  transverse (interlayer) shear at the root %.2f MPa, allowable %.0f MPa [?]: margin %.0f" % (tau, tau_allow, tau_allow / tau))
    ok &= tau < tau_allow
    say("  the same stem printed UPRIGHT would load the layers across: root %.1f MPa vs %.0f MPa across the layers [?]: margin %.1f (this is why it is printed lying)" % (sig_r, SIG_Z, SIG_Z / sig_r))
    t_w = B.X_RO - B.STOP_X[0]
    d_foot, l_lever, b_eff = 2 * B.STEM_ROOT_R, 3.0, 2 * B.STEM_ROOT_R + 2.0
    f_c = M / d_foot
    m_w = f_c * l_lever
    sig_w = 6.0 * m_w / (b_eff * t_w ** 2)
    say("  load path into the wall: couple %.0f N at the root footprint (%.1f mm), lever to the floor %.1f mm, effective width %.1f mm, wall + stop block %.2f thick (x %.1f..%.2f) -> %.1f MPa across the layers (allowable %.0f [?]) margin %.2f; the bare 2.0 mm wall would give %.1f MPa" % (
        f_c, d_foot, l_lever, b_eff, t_w, B.STOP_X[0], B.X_RO, sig_w, SIG_Z, SIG_Z / sig_w, 6.0 * m_w / (b_eff * B.T_END_REAR ** 2)))
    ok &= SIG_Z / sig_w >= 1.5
    say("  limit: root at %.0f MPa at M = %.0f N.mm = %.1f N at 100 mm lever; the stem is solid dia %.1f (no wall under 1.2 mm in it)" % (SIG_L, SIG_L * Z_r, SIG_L * Z_r / 100.0, B.STEM_D))
    d_nut = math.hypot(B.STEM_Y, B.STEM_Z)
    say("  layout: stem axis y %.1f z %.2f; distance to the SMA axis %.2f mm, minus the stem radius %.1f = %.2f vs the 8 mm wrench head r %.1f (clear by %.2f); LiYY at y 0 z %.2f: no collision, cables leave beside the stem" % (
        B.STEM_Y, B.STEM_Z, d_nut, B.STEM_D / 2, d_nut - B.STEM_D / 2, B.WRENCH_R, d_nut - B.STEM_D / 2 - B.WRENCH_R, B.CAB_Z))
    ok &= d_nut - B.STEM_D / 2 - B.WRENCH_R > 0.2

    say("=== 4. PCB retention (front wings and rear stop blocks) ===")
    t_wing = B.WING_BACK - B.X_FW
    b_wing = 6.4
    f_w = F_PULL / 2.0
    lever = 1.0
    sig_b = 6.0 * f_w * lever / (b_wing * t_wing ** 2)
    say("  front wing stop (-x, pulling the nose out of an adapter): block %.2f mm thick (x %.2f..%.2f) x %.1f wide, %.2f mm gap to the shoulder; F %.0f N total = %.0f N per wing:" % (
        t_wing, B.X_FW, B.WING_BACK, b_wing, B.SHOULDER_X - B.WING_BACK, F_PULL, f_w))
    say("    bending of the web as a cantilever from the lower body (lever %.1f mm): %.1f MPa across the layers (allowable %.0f [?]) margin %.1f; bearing on the shoulder %.2f MPa; limit force %.0f N total" % (
        lever, sig_b, SIG_Z, SIG_Z / sig_b, f_w / (1.6 * 4.75), 2 * SIG_Z * b_wing * t_wing ** 2 / (6.0 * lever)))
    ok &= SIG_Z / sig_b >= 1.5
    t_stop = B.X_RO - B.STOP_X[0]
    b_stop = B.STOP_Y[1] - B.STOP_Y[0]
    h_stop = (-0.2) - B.Z_FT
    f_s = F_PUSH / 2.0
    lev = h_stop - 0.8
    sig_s2 = 6.0 * f_s * lev / (b_stop * t_stop ** 2)
    say("  rear stop blocks (+x, insertion into the adapter): %d blocks %.2f thick (merged with the 2.0 wall) x %.2f wide x %.1f high, F %.0f N total = %.0f N per block at the board edge (lever %.1f mm above the floor): bending %.1f MPa across the layers (allowable %.0f [?]) margin %.1f" % (
        2, t_stop, b_stop, h_stop, F_PUSH, f_s, lev, sig_s2, SIG_Z, SIG_Z / sig_s2))
    ok &= SIG_Z / sig_s2 >= 1.5
    say("  holding down / sideways: 4 cap pillars dia %.1f press the board on the two ledges (1.6 mm wide, both sides); the slit (0.15 above and below the board) and the side gaps (0.30) limit play; no screw, no glue." % B.PILLAR_D)

    say("=== 5. cable clip DP-M-104-A (unchanged part; RF lead dia %.1f, LiYY dia %.1f): two C-rings, arms %.1f mm, wall %.1f, width %.1f ===" % (B.RF_D, B.CABLE_D, B.CLIP_ARM, B.CLIP_WALL, B.CLIP_H))
    y_def = B.CLIP_SLOT_LESS / 2.0
    for usage in ("frequent", "once"):
        s = sf.Snap("cable clip arm (%s)" % usage, h=B.CLIP_WALL, b=B.CLIP_H, a=B.CLIP_ARM, y=y_def, lead_in_deg=45.0, return_deg=60.0, usage=usage, layers_ok=True)
        r = sf.evaluate(s, "PETG")
        say("  %-9s: strain %.2f %% (limit %.2f %%, ratio %.2f), force per arm %.2f N, insertion %s, release %s, verdict %s" % (usage, r["strain"] * 100, r["limit"] * 100, r["ratio"], r["P"], sf.fmt_force(r["W_in"]), sf.fmt_force(r["W_out"]), r["verdict"]))
        if usage == "frequent":
            ok &= r["verdict"] in ("OK", "CAUTION") and r["ratio"] <= 1.0

    say("=== 5b. tilted underside (v03-D): probe lying on the DUT, angle %.2f deg ===" % B.THETA_DEG)
    w_n = MASS_G * 1e-3 * 9.81
    say("  gravity component along the incline (nose-down side): %.3f N for %.0f g (taped probe: negligible; the wings are the -x stop, 0.10 gap) [?]" % (w_n * math.sin(B.THETA), MASS_G))
    t_rail = (B.Z_PCB_BOT - B.plane_z(B.X_RAIL0)) * math.cos(B.THETA)
    t_wing_min = (B.Z_TOP - B.plane_z(B.X_FW)) * math.cos(B.THETA)
    say("  floor: %.1f perpendicular (vertical %.2f) parallel to the plane from the cavity front x %.2f, flat floor top z %.2f behind x %.1f; PCB ledges start at x %.2f where they are %.2f thick; wing blocks x %.2f..%.2f stand %.1f high on the plane" % (
        B.UNDER_T, B.TV, B.X_FI, B.Z_FT, B.X_FLOOR_FLAT, B.X_RAIL0, t_rail, B.X_FW, B.WING_BACK, t_wing_min))
    ok &= t_rail >= B.UNDER_T - 0.05
    say("  front block under the board between the wings and the cavity (x %.2f..%.2f) is removed: the floor there would be thinner than %.1f (open front, nothing under the nose)" % (B.WING_BACK, B.X_FI, B.UNDER_T))
    say("=== 6. slender / thin features of the design: geometry check + load check ===")
    rows = [("cap curved tongues 1.6 x 9 (%d hooks, path %.1f)" % (N_HOOKS, l_path), "thin_feature_check on the cap", "section 1 (root strain, release, root tension)"),
            ("tray side wall 2.0 + ledge 1.6 (PCB support)", "thin check on the tray", "PCB 14 g: 0.07 N per ledge; wall 3.6 mm thick, not slender"),
            ("hold-down pillars dia 2.4 x 2.95", "thin check on the cap (>= 1.2)", "compression only: 2.4 mm dia, 4.5 mm2 x 15 MPa = 68 N"),
            ("front wing stops %.1f thick (x %.2f..%.2f)" % (B.WING_BACK - B.X_FW, B.X_FW, B.WING_BACK), "thin check on the tray (>= 1.2)", "section 4 (pull-out, bending of the web)"),
            ("centre front wall 1.33 thick (cap above the slit, tray below)", "thin check on tray and cap (>= 1.2)", "no load (PCB guide only)"),
            ("rear wall 2.0 + pads, slot legs, cap tab 1.6 x 9.2 x 2.0", "thin check on tray and cap", "section 2 (cable pull 50 N, pads)"),
            ("rear stop blocks 3.75 x 8.8", "thin check on the tray", "section 4 (insertion force)"),
            ("printed stem dia 8, root cone, wall + stop block 3.75", "thin check on the tray", "section 3 (root, shear, wall bending)"),
            ("floor under the tie pocket 1.5", "thin check on the tray", "section 2 (no load)"),
            ("cable clip arms 1.6 x 8", "thin check on the clip", "section 5 (strain)")]
    for r in rows:
        say("  - %-62s geometric: %-36s load: %s" % r)
    say("RESULT: " + ("PASS" if ok else "FAIL"))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    open(a.out, "w", encoding="utf-8").write("\n".join(log) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
