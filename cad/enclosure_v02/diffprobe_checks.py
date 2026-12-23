"""diffprobe_checks.py - verification suite of the diff-probe enclosure v0.2 (called by diffprobe_enclosure_builder.py): seated overlaps, assembly sweeps, LED line of sight through the open front,
front-geometry audit, print screening, thin-feature gate.

PURPOSE
    Implements the verification ladder of Mechanical_Hardware_Database\\MECHANICAL_DESIGN_RULES.md section 6 for the diff-probe enclosure: (1) every printed part is one watertight solid,
    (2) all seated overlaps are 0 (assembly pose), (3) every assembly step is swept with assembly_sweep.py (flexing barbs and hooks are swept in the flexed state), (4) the LED beam leaves through the
    open front (rays from the emitting face to the plane in front of the housing), (5) overhang screening in the print orientation, (6) thin-feature gate (thin_feature_check.py) for every own part,
    (7) dimensional audit of the clearances that matter (front faces against R1 / R2 / J1, PCB in the cavity, stem, bush seat).

USAGE
    Not run directly: python -B diffprobe_enclosure_builder.py (imports this module). run_checks(B, args, say, P, bp, spots) returns True when every hard check passes.
    Environment: as the builder (trimesh with rtree for ray casting). Inputs: meshes in P (assembly pose, mm); B = builder module (constants). Writes print\\*.stl and checks.json into args.out.

ASSEMBLY ORDER SWEPT (v0.2, the feasible order: the SMA lead plug and the LiYY cannot pass the 11.5 mm bush hole together, and the J3 plug cannot be pushed under an installed SMA plug)
    A1  PCB assembly into the open tray
    A2a the lead's SMA plug (hex + sleeve) through the rear hole along the hole axis, A2b parked on the floor beside the LiYY route
    A3a J3 plug lowered behind the J4 jack, A3b INFO: J3 plug slid forward onto the header (collides with the J4 flange: board-level finding, not gated)
    A4a/b/c SMA plug lifted from the park pose, moved onto the SMA axis and screwed on J4;  A5 8 mm wrench lowered onto the nut (cap still open)
    A6  bush pressed sideways onto the RF lead (slit), A7 bush pressed into the rear hole;  A8 cap lowered, A9 cap lifted (service)
    C1  snap coupon, C2 / C3 cable clip with the RF and LiYY cables.   Negative controls: oversized SMA plug fails A2a; J3 plug lowering with the SMA plug already seated fails A3a.

PARAMETERS / THRESHOLDS
    TOL_SEATED   0.5 mm3  seated overlap treated as zero (numerical dust; the builder prints everything >= 0.05)
    SWEEP_STEP   1.0 mm   sampling step of the sweeps (thinnest feature that can be hit is the 0.8 mm slit; hooks are 0.4 mm but flexed away in the sweep)
    RAYS         grid of 5 x 3 emitter points x 9 x 5 target points on the plane 0.5 mm in front of the wings; the centre ray must be clear and >= 70 % of all rays
    GATED        parts that must pass the thin-feature gate (all own printed parts)

STATUS
    2026-12-18 v0.2, verified by running the builder. State change: writes files into args.out only.
"""
import itertools
import json
import math
import os

import numpy as np
import trimesh

import assembly_sweep as asw
import mech_cad_lib as mc
import printability_check as pc
import thin_feature_check as tf

TOL_SEATED = 0.5
SWEEP_STEP = 1.0
GATED = ("DP-M-101-B_tray", "DP-M-102-B_cap", "AP-M-107-B_cable_bush", "DP-M-104-A_cable_clip", "DP-M-106-B_bush_seat_coupon", "DP-M-107-B_snap_coupon_tray", "DP-M-108-B_snap_coupon_cap", "DP-M-109-A_stem_fit_coupon")
PCBSET = ["ref_pcb", "ref_comp_top", "ref_comp_bot", "ref_j3", "ref_led", "ref_j1", "ref_sma"]


def seated_overlaps(P, say):
    ok = True
    res = {}
    big = ["tray", "cap"]
    others = ["ref_pcb", "ref_comp_top", "ref_comp_bot", "ref_j3", "ref_plug", "ref_led", "ref_j1", "ref_sma", "ref_nut", "ref_smaplug", "bush", "jacket", "wires"]
    pairs = [(a, o) for a in big for o in others]
    pairs += [("tray", "cap"), ("bush", "jacket"), ("bush", "ref_smaplug"), ("bush", "ref_pcb"), ("bush", "ref_comp_bot"), ("bush", "ref_j3"), ("bush", "ref_plug"), ("wires", "ref_j3"), ("wires", "ref_plug"),
              ("wires", "ref_pcb"), ("wires", "ref_comp_bot"), ("wires", "ref_sma"), ("ref_plug", "ref_sma"), ("ref_plug", "ref_j3"), ("jacket", "ref_j3"), ("jacket", "ref_comp_bot"), ("jacket", "ref_plug"),
              ("jacket", "ref_sma"), ("jacket", "ref_smaplug"), ("jacket", "ref_nut"), ("ref_smaplug", "ref_sma"), ("ref_smaplug", "ref_pcb"), ("ref_smaplug", "ref_comp_top")]
    for a, b in pairs:
        v = asw.overlap_volume(P[a], P[b])
        res[a + "|" + b] = v
        if v >= 0.05:
            say("  %-14s x %-16s %9.2f mm3%s" % (a, b, v, "   <-- COLLISION" if v >= TOL_SEATED else "   (below tolerance)"))
        ok = ok and v < TOL_SEATED
    say("  all other pairs below 0.05 mm3 (%d pairs checked)" % len(pairs))
    return ok, res


def sweep_steps(B, P, plug_scale=1.0, plug_seated=False):
    """All assembly sweeps of the v0.2 order. plug_scale > 1 and plug_seated are used only by the negative controls."""
    S = asw
    body = P["ref_smaplug_body"]
    if plug_scale != 1.0:
        m = body.copy()
        v = np.asarray(m.vertices).copy()
        v[:, 1] *= plug_scale
        v[:, 2] *= plug_scale
        body = trimesh.Trimesh(v, m.faces, process=False)
    dpk = B.PARK_DX
    P["plug_A2a"] = asw.moved(body, [dpk, 0.0, B.BUSH_Z])                       # on the hole axis, inside the cavity at the parking x
    P["plug_park"] = asw.moved(body, [dpk, B.PARK_Y, B.PARK_Z])                 # parked on the floor beside the LiYY route
    P["plug_lift_end"] = asw.moved(body, [dpk, B.PARK_Y, 0.0])                  # lifted to the SMA axis height at the parking y
    P["plug_slide_end"] = asw.moved(body, [dpk, 0.0, 0.0])                      # on the SMA axis, still dpk behind the thread
    P["plug_seated"] = body                                                    # seated on J4 (final pose)
    P["j3plug_hi"] = asw.moved(P["ref_plug"], [16.5, 0.0, 0.0])                # J3 plug body (protruding part) behind the jack, to be lowered
    vz = math.hypot(B.PARK_Y, B.PARK_Z - B.BUSH_Z)
    parked_fixed = ["plug_seated"] if plug_seated else ["plug_park"]
    steps = [
        dict(name="A1 PCB assembly (with J4 jack, nothing else attached) lowered (-z) into the open tray", moving=PCBSET, fixed=["tray"], direction=[0, 0, -1], offsets=S.offsets(-60, 0, SWEEP_STEP),
             note="SMA jack and thread stand free inside the long cavity"),
        dict(name="A2a lead's SMA plug (hex 12 + sleeve 5.6) pulled in through the dia 11.5 rear hole along the hole axis (y 0, z -2.45)", moving=["plug_A2a"], fixed=["tray"], direction=[-1, 0, 0],
             offsets=S.offsets(-70, 0, SWEEP_STEP), note="the RF lead (flexible) trails behind the sleeve and is not swept"),
        dict(name="A2b plug moved to the parking pose on the floor (y %.1f, z %.2f)" % (B.PARK_Y, B.PARK_Z), moving=["plug_park"], fixed=["tray"] + PCBSET, direction=[0, B.PARK_Y, B.PARK_Z - B.BUSH_Z],
             offsets=S.offsets(-vz, 0, 0.5), note="parking pose keeps x >= %.1f clear of the J3 plug zone" % (B.NUT_X[0] + B.PARK_DX)),
        dict(name="A3a J3 plug (4 circuits, assembled inside the open tray) lowered (-z) behind the J4 jack (x +16.5 from the mated pose)", moving=["j3plug_hi"], fixed=["tray", "ref_pcb", "ref_comp_bot", "ref_j3", "ref_sma"] + parked_fixed,
             direction=[0, 0, -1], offsets=S.offsets(-12, 0, SWEEP_STEP), note="needs the SMA plug NOT seated: otherwise the nut (z -4.62) blocks the path"),
    ]
    if plug_seated or plug_scale != 1.0:
        return steps
    steps += [
        dict(name="A4a lead's SMA plug lifted (+z) from the parking pose to the SMA axis height", moving=["plug_lift_end"], fixed=["tray", "ref_pcb", "ref_comp_bot", "ref_comp_top", "ref_j3", "ref_plug", "ref_sma", "wires"],
             direction=[0, 0, 1], offsets=S.offsets(-(0.0 - B.PARK_Z), 0, 0.5), note="J3 plug already mated (A3); the jacket (flexible) is routed aside meanwhile"),
        dict(name="A4b plug moved sideways (-y) onto the SMA axis, still %.1f mm behind the thread" % B.PARK_DX, moving=["plug_slide_end"], fixed=["tray", "ref_pcb", "ref_comp_bot", "ref_comp_top", "ref_j3", "ref_plug", "ref_sma", "wires"],
             direction=[0, -1, 0], offsets=S.offsets(-B.PARK_Y, 0, 0.5)),
        dict(name="A4c plug moved forward (-x) onto the J4 thread and screwed on (translation part)", moving=["plug_seated"], fixed=["tray", "ref_pcb", "ref_comp_bot", "ref_comp_top", "ref_j3", "ref_plug", "ref_sma", "wires"],
             direction=[-1, 0, 0], offsets=S.offsets(-B.PARK_DX, 0, SWEEP_STEP), note="the nut passes the thread; the jacket (flexible) lies on the floor meanwhile and is checked below the nut in the seated overlaps (corners down 4.62)"),
        dict(name="A5 8 mm open-end wrench (head r 7.3, arms 2.9, jaw opens downwards, handle up) lowered (-z) onto the nut, cap still open", moving=["ref_wrench"],
             fixed=["tray", "ref_sma", "ref_smaplug", "jacket", "wires", "ref_pcb", "ref_plug"], direction=[0, 0, -1], offsets=S.offsets(-60, 0, SWEEP_STEP), note="access from above, tray open"),
    ]
    P["bush_press"] = asw.moved(P["bush"], [20.0, 0.0, 0.0])
    steps += [
        dict(name="A6 bush pressed sideways (+y -> -y through the slit 2.9) onto the RF lead outside the wall, 20 mm behind the wall", moving=["bush_press"], fixed=["ref_rf_lead", "tray"], direction=[0, -1, 0],
             offsets=S.offsets(-16, 0, 0.5), note="the LiYY is threaded endwise through its lobe beforehand (not swept)"),
        dict(name="A7 bush (barbs flexed) pressed (-x) into the rear hole, tongues flexed, collar seats in the countersink", moving=["bush_f"], fixed=["tray", "ref_rf_lead", "jacket"], direction=[-1, 0, 0],
             offsets=S.offsets(-16, 0, SWEEP_STEP), note="rigid sweep with the barbs flexed to the shaft dia; relaxed barbs are tested as a seated overlap"),
        dict(name="A8 cap lowered (-z) over the tray side walls with the PCB, plug, cables and bush in place, hooks flexed", moving=["cap_f"],
             fixed=["tray", "ref_pcb", "ref_comp_top", "ref_comp_bot", "ref_sma", "ref_j1", "bush", "jacket", "wires", "ref_j3", "ref_plug", "ref_smaplug"], direction=[0, 0, -1], offsets=S.offsets(-30, 0, SWEEP_STEP),
             note="hook bumps removed (flexed state); pillars touch the PCB top at the end"),
        dict(name="A9 service: cap lifted (+z) off the tray with everything connected", moving=["cap_f"], fixed=["tray", "ref_pcb", "ref_comp_top", "ref_sma", "bush", "ref_smaplug", "wires", "jacket"], direction=[0, 0, -1],
             offsets=S.offsets(-30, 0, SWEEP_STEP), note="same path as A8 reversed"),
    ]
    return steps


def j3_slide_info(B, P, say):
    """INFO (not gated): the J3 plug slid forward from the pre-mate pose (rear end at x 176.8) onto the header collides with the J4 flange / thread (board-level finding)."""
    full = trimesh.creation.box(extents=[B.PLUG_LEN, B.PLUG_W, B.PLUG_H])
    full.apply_translation([B.J3_BODY[1] + B.PLUG_LEN / 2.0, 0.0, B.PLUG_Z_C])        # plug fully START pose: front at the header rear face
    worst = 0.0
    for d in np.arange(0.0, 6.01, 0.5):
        m = asw.moved(full, [-6.0 + d, 0.0, 0.0])                                      # d = 0: 6 mm withdrawn, d = 6: mated
        worst = max(worst, asw.overlap_volume(m, P["ref_sma"]))
    say("  INFO (board level, not gated): J3 plug (9.65 x 12.0 x 6.6, top z %.2f) during the last 6 mm of mating vs the J4 flange (x 173.7..175.3, bottom z %.2f): max overlap %.1f mm3 -> %s" % (
        B.PLUG_Z_C + B.PLUG_H / 2, P["ref_sma"].bounds[0][2], worst, "COLLIDES (check the real plug outline / flange on the board) [?]" if worst >= 0.5 else "free"))
    return worst


def clip_sweeps(B, P):
    """Cable insertion into the flexed clip: the RF cable (slot towards +y) and the 4-wire cable (slot towards -y) are pushed through their slots; cables are cylinders along z."""
    prof, units = B.clip_profile()
    out = []
    for i, (cx, rb, d, up) in enumerate(units):
        cab = trimesh.creation.cylinder(radius=d / 2.0, height=B.CLIP_H + 6.0, sections=48)
        cab.apply_translation([cx, 0.0, B.CLIP_H / 2.0])
        P["clip_cable%d" % i] = cab
        L = rb + B.CLIP_WALL + B.CLIP_ARM + 8.0
        out.append(dict(name="C%d cable dia %.1f pushed through the slot of the flexed clip" % (i + 2, d), moving=["clip_cable%d" % i], fixed=["clip_f"], direction=[0, -up, 0],
                        offsets=asw.offsets(-L, 0, 0.5), note="arms flexed to cable dia + 0.05 (rigid sweep); relaxed clip: seated overlap tested below"))
    return out


def led_rays(B, P, say):
    """Rays from the LED emitting face to the plane 0.5 mm in front of the wings (the beam leaves through the open front below the board), against tray, cap, PCB, B-side parts, header."""
    obstacles = trimesh.util.concatenate([P[k] for k in ("tray", "cap", "ref_pcb", "ref_comp_bot", "ref_j3")])
    inter = trimesh.ray.ray_triangle.RayMeshIntersector(obstacles)
    zc = B.LED_AXIS_Z
    xo = B.X_FW - 0.5
    em = [(B.LED_FACE_X - 0.02, y, z) for y in np.linspace(-1.5, 1.5, 5) for z in np.linspace(zc - 0.5, zc + 0.5, 3)]
    tg = [(xo, y, z) for y in np.linspace(B.YC - B.NOTCH_HW + 0.3, B.YC + B.NOTCH_HW - 0.3, 9) for z in np.linspace(B.Z_FT + 0.3, B.SLIT_Z[0] - 0.05, 5)]
    n, clear = 0, 0
    for a in em:
        for b in tg:
            d = np.array(b) - np.array(a)
            L = np.linalg.norm(d)
            loc, _, _ = inter.intersects_location([np.array(a)], [d / L], multiple_hits=False)
            hit = len(loc) > 0 and np.linalg.norm(loc[0] - np.array(a)) < L - 0.05
            n += 1
            clear += 0 if hit else 1
    a0, b0 = np.array((B.LED_FACE_X - 0.02, 0.0, zc)), np.array((xo, 0.0, zc))
    d0 = b0 - a0
    loc, _, _ = inter.intersects_location([a0], [d0 / np.linalg.norm(d0)], multiple_hits=False)
    centre_clear = not (len(loc) > 0 and np.linalg.norm(loc[0] - a0) < np.linalg.norm(d0) - 0.05)
    dx = B.LED_FACE_X - B.X_FW
    plan = math.degrees(math.atan2(B.NOTCH_HW, dx))
    vdown = math.degrees(math.atan2(zc - B.Z_FT, dx))
    vup = math.degrees(math.atan2(B.Z_PCB_BOT - zc, dx))
    say("  LED beam through the open front (notch y %.2f +- %.1f, below the board z %.1f..%.2f): %d / %d rays clear (%.0f %%), centre ray %s" % (B.YC, B.NOTCH_HW, B.Z_FT, B.SLIT_Z[0], clear, n, 100.0 * clear / n, "CLEAR" if centre_clear else "BLOCKED"))
    say("  beam angles that leave the housing (from the LED axis; the cone is +-%.0f deg [DS 120 deg viewing angle]): plan +-%.0f deg, downwards up to %.0f deg, upwards only %.0f deg (the PCB covers the rest)" % (B.LED_HALF_ANGLE, plan, vdown, vup))
    return clear / n >= 0.7 and centre_clear


def print_orientations(B, P):
    """name -> (mesh in print orientation, note). Tray as modelled (floor down); cap and cap coupon flipped (label face down); bush as exported by cable_bush (tongue end down)."""
    out = {}

    def lay(m):
        m = m.copy()
        m.apply_translation([0, 0, -m.bounds[0][2]])
        return m

    def flip(m):
        m = m.copy()
        m.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0]))
        return lay(m)

    out["DP-M-101-B_tray"] = (lay(P["tray"]), "floor down; walls, wings, stops, rails vertical; stem lying along x (flat at the bed); hook grooves 45 degree roofs")
    out["DP-M-102-B_cap"] = (flip(P["cap"]), "label face down (smooth plate on the bed), front wall, skirts and tongues up, hooks at the top end with 45 degree undersides")
    out["AP-M-107-B_cable_bush"] = (lay(mc.to_trimesh(B.cb.build_bush(B.BUSH_P))), "AutoProbe part, preset autoprobe_v05: tongue end down, collar and relief up")
    out["DP-M-106-B_bush_seat_coupon"] = (lay(P["coupon_bush"]), "flat; hole 11.5 + 60 degree countersink of the rear wall, 2.4 thick")
    out["DP-M-107-B_snap_coupon_tray"] = (lay(P["snap_tray"]), "slab of the real tray (wall, rim, groove)")
    out["DP-M-108-B_snap_coupon_cap"] = (flip(P["snap_cap"]), "slab of the real cap (plate, skirt, one tongue with hook)")
    out["DP-M-109-A_stem_fit_coupon"] = (lay(P["coupon_stem"]), "pegs lying along the bed, 7.8 / 7.9 / 8.0 / 8.1, lower arc flat")
    out["DP-M-104-A_cable_clip"] = (lay(P["clip"]), "standing 8 mm tall on its plan profile: arms bend in the layer plane, no support")
    return out


def dimension_audit(B, P, fg, say):
    pcb = P["ref_pcb"]
    b = pcb.bounds
    say("  PCB x %.2f..%.2f, y %.2f..%.2f" % (b[0][0], b[1][0], b[0][1], b[1][1]))
    say("  FRONT: wing front x %.2f (R pad front edge %.3f: +%.2f), centre face x %.2f (R pad rear edge %.3f: clearance %.2f), tray wing back x %.2f (board shoulder x %.2f: gap %.2f), cavity front x %.2f (U1/U2 pads x 131.80: gap %.2f)" % (
        B.X_FW, B.R_PAD_X[0], B.X_FW - B.R_PAD_X[0], B.X_FC, B.R_PAD_X[1], B.X_FC - B.R_PAD_X[1], B.WING_BACK, B.SHOULDER_X, B.SHOULDER_X - B.WING_BACK, B.X_FI, 131.80 - B.X_FI))
    say("  FRONT: J1 pads x %.2f..%.2f are %.2f mm in front of the wings; exposed nose length %.2f mm (wings) / %.2f mm (centre); exposed PCB area %.1f mm2; nose tip %.2f" % (
        fg["J1"]["pad_x"][0], fg["J1"]["pad_x"][1], B.X_FW - fg["J1"]["pad_x"][1], B.X_FW - B.NOSE_X0, B.X_FC - B.NOSE_X0, fg["exposed_region"]["area_mm2"], B.NOSE_X0))
    say("  cavity x %.2f..%.2f, y +-%.2f (PCB side gap %.2f, shoulder width |y| 9.05 up to x 133.4), ceiling z %.2f (SMA plug nut corners up %.2f, tallest top part %.2f)" % (
        B.X_FI, B.X_RI, B.HW_IN, B.HW_IN - b[1][1], B.Z_CEIL, B.NUT_R, P["ref_comp_top"].bounds[1][2]))
    say("  PCB rear edge x %.2f, +x stop blocks x %.1f..%.1f (gap %.2f), SMA model bounds x %.2f..%.2f" % (b[1][0], B.STOP_X[0], B.STOP_X[1], B.STOP_X[0] - b[1][0], P["ref_sma"].bounds[0][0], P["ref_sma"].bounds[1][0]))
    say("  SMA plug (AP drawing): hex part x %.1f..%.1f, sleeve dia %.1f to x %.1f (sleeve %.1f mm kept), tube mouth x %.1f (sleeve end + %.1f), rear wall x %.2f..%.2f (bush seat: wall %.1f, hole %.1f, groove %.1f)" % (
        B.NUT_X[0], B.NUT_X[1], B.SLEEVE_D, B.X_SLEEVE_END, B.SLEEVE_KEEP, B.X_TUBE_END, B.TUBE_CLEAR, B.X_RI, B.X_RO, B.T_END_REAR, B.BUSH_P.hole_d, B.BUSH_P.groove_w))
    say("  bush axis y %.2f z %.2f (RF lobe on the SMA axis z 0, LiYY lobe z %.2f); stem axis y %.1f z %.2f: free length %.1f mm behind the rear wall" % (B.BUSH_Y, B.BUSH_Z, B.BUSH_Z - B.BUSH_P.lobe_dx, B.STEM_Y, B.STEM_Z, B.STEM_L))
    say("  total height %.1f mm: label face z %.1f, back face z %.1f; floor %.1f, plate %.1f, side walls %.1f + skirt %.1f" % (B.Z_TOP - B.Z_BOT, B.Z_TOP, B.Z_BOT, B.T_FLOOR, B.T_PLATE, B.T_TRAY_WALL, B.T_SKIRT))


def run_checks(B, args, say, P, bp, spots):
    ok = True
    sl = B.bx(136.0, 150.0, 7.0, B.HW + 1, B.Z_BOT - 1, B.Z_TOP + 1)
    tray_m, cap_m, capf_m = B.build_tray(), B.build_cap(spots), B.build_cap(spots, flexed=True)
    P["snap_tray"], P["snap_cap"], P["snap_cap_f"] = mc.to_trimesh(tray_m ^ sl), mc.to_trimesh(cap_m ^ sl), mc.to_trimesh(capf_m ^ sl)
    for k in ("snap_tray", "snap_cap"):
        ok &= B.solid_report(k, P[k], say)
        P[k].export(os.path.join(args.out, k + ".stl"))
    fg = json.load(open(os.path.join(args.out, "front_geometry.json")))
    say("--- 1. dimensional audit ---")
    dimension_audit(B, P, fg, say)
    say("--- 2. seated overlaps in the assembly pose (mm3), must be < %.1f ---" % TOL_SEATED)
    o, res = seated_overlaps(P, say)
    ok &= o
    v = asw.overlap_volume(P["snap_tray"], P["snap_cap"])
    say("  snap coupon tray x cap (relaxed hooks in the grooves): %.2f mm3" % v)
    ok &= v < TOL_SEATED
    if not args.skip_sweeps:
        say("--- 3. assembly sequence (rigid sweeps; d = 0 is the seated pose) ---")
        ok &= asw.run_sequence(sweep_steps(B, P), P, say=say)
        st = dict(name="C1 snap coupon: cap slab (flexed) lowered onto the tray slab", moving=["snap_cap_f"], fixed=["snap_tray"], direction=[0, 0, -1], offsets=asw.offsets(-30, 0, SWEEP_STEP))
        ok &= asw.run_sequence([st] + clip_sweeps(B, P), P, say=say)
        # negative controls: (a) an oversized SMA plug (x1.3) must fail A2a (hole 11.5); (b) lowering the J3 plug with the SMA plug already seated must fail A3a (nut in the way)
        Pn = dict(P)
        neg1 = [s for s in sweep_steps(B, Pn, plug_scale=1.3) if s["name"].startswith("A2a")]
        n1 = not asw.check_step(neg1[0], Pn)["ok"]
        say("  negative control (a) (SMA plug scaled x1.3): step A2a %s" % ("FAILS as it must" if n1 else "PASSES - SWEEP NOT SENSITIVE"))
        Pn2 = dict(P)
        neg2 = [s for s in sweep_steps(B, Pn2, plug_seated=True) if s["name"].startswith("A3a")]
        n2 = not asw.check_step(neg2[0], Pn2)["ok"]
        say("  negative control (b) (SMA plug already seated): step A3a %s -> the J3 plug must be mated BEFORE the SMA plug is screwed on" % ("FAILS as it must" if n2 else "PASSES - ORDER CLAIM NOT PROVEN"))
        ok &= n1 and n2
    say("--- 3b. J3 plug vs J4 flange during mating ---")
    j3_slide_info(B, P, say)
    say("--- 4. LED beam through the open front ---")
    ok &= led_rays(B, P, say)
    say("--- 5. print orientation, overhang screening, thin-feature gate ---")
    pdir = os.path.join(args.out, "print")
    os.makedirs(pdir, exist_ok=True)
    thin_ok, verdicts = {}, {}
    for name, (m, note) in print_orientations(B, P).items():
        m.export(os.path.join(pdir, name + ".stl"))
        say("  print/%s.stl  size %s  [%s]" % (name, np.round(m.extents, 1).tolist(), note))
        verdicts[name] = pc.overhang_report("  " + name, m, say=say)["verdict"]
        if not args.no_thin:
            thin_ok[name] = tf.check(m, name, say=say)["ok"]
    if not args.no_thin:
        g = all(thin_ok[n] for n in GATED)
        say("  thin-feature gate (%s): %s" % (", ".join(GATED), "PASS" if g else "FAIL"))
        ok &= g
    json.dump({"overlaps": res, "print": verdicts, "thin_ok": thin_ok, "pillar_spots": spots, "ok": bool(ok)}, open(os.path.join(args.out, "checks.json"), "w"), indent=1, default=str)
    return ok
