"""diffprobe_checks.py - verification suite of the diff-probe enclosure v0.3 (called by diffprobe_enclosure_builder.py): seated overlaps, assembly sweeps, LED line of sight through the open front,
front / rear geometry audit, print screening, thin-feature gate.

PURPOSE
    Implements the verification ladder of Mechanical_Hardware_Database\\MECHANICAL_DESIGN_RULES.md section 6 for the diff-probe enclosure v0.3: (1) every printed part is one watertight solid,
    (2) all seated overlaps are 0 (assembly pose), (3) every assembly step is swept with assembly_sweep.py (hooks are swept in the flexed state), (4) the LED beam leaves through the open front
    (rays from the emitting face to the plane in front of the housing), (5) overhang screening in the print orientation, (6) thin-feature gate (thin_feature_check.py) for every own part,
    (7) dimensional audit (front faces against R1 / R2 / J1, rear wall against the SMA flange and the plug nut, PCB in the cavity, stem).

USAGE
    Not run directly: python -B diffprobe_enclosure_builder.py (imports this module). run_checks(B, args, say, P, spots) returns True when every hard check passes.
    Environment: as the builder (trimesh with rtree for ray casting). Inputs: meshes in P (assembly pose, mm); B = builder module (constants). Writes print\\*.stl, outline_v03.json and checks.json into args.out.

ASSEMBLY ORDER SWEPT (v0.3; the lead's SMA plug is outside, so the order is free: the plug may be screwed on before or after the PCB goes in)
    A1  PCB assembly WITH the J3 plug, the 4 loose cores and the LiYY jacket (straight, rigid in the sweep) lowered (-z) into the open tray: the SMA neck and the jacket drop through the top-open rear slot
    A1b same with the lead's SMA plug + nut already screwed on (proves that the order is free)
    A2  cap lowered (-z) over the tray with everything in place (hooks flexed);  A3 lead's SMA plug moved (-x) onto the J4 thread outside the rear wall
    A4  8 mm open-end wrench lowered (-z) onto the nut (access outside);  A5 service: cap lifted off with everything connected
    C1  snap coupon, C2 / C3 cable clip with the RF and LiYY cables.
    Negative controls: (a) cap with RELAXED hooks must fail A2; (b) a jack scaled x 1.25 (neck dia 6.7 > slot 5.85) must fail A1.

PARAMETERS / THRESHOLDS
    TOL_SEATED   0.5 mm3  seated overlap treated as zero (numerical dust; the builder prints everything >= 0.05)
    SWEEP_STEP   1.0 mm   sampling step of the sweeps (thinnest feature that can be hit is the 0.8 mm slit; hooks are 0.4 mm but flexed away in the sweep)
    RAYS         grid of 5 x 3 emitter points x 9 x 5 target points on the plane 0.5 mm in front of the wings; the centre ray must be clear and >= 70 % of all rays
    GATED        parts that must pass the thin-feature gate (all own printed parts)

STATUS
    2026-12-23 v0.3, verified by running the builder. State change: writes files into args.out only.
"""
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
GATED = ("DP-M-101-D_tray", "DP-M-102-D_cap", "DP-M-104-C_cable_clip", "DP-M-106-D_rear_slot_coupon", "DP-M-107-D_snap_coupon_tray", "DP-M-108-D_snap_coupon_cap", "DP-M-109-D_stem_fit_coupon")
PCBSET = ["ref_pcb", "ref_comp_top", "ref_comp_bot", "ref_j3", "ref_led", "ref_j1", "ref_sma"]
CARRIED = PCBSET + ["ref_plug", "wires", "jacket", "ref_tie"]      # everything that is lowered with the PCB assembly (J3 plug mated, cores, LiYY jacket)


def seated_overlaps(P, say):
    ok = True
    res = {}
    big = ["tray", "cap"]
    others = ["ref_pcb", "ref_comp_top", "ref_comp_bot", "ref_j3", "ref_plug", "ref_led", "ref_j1", "ref_sma", "ref_nut", "ref_smaplug", "ref_rf_lead", "jacket", "wires", "ref_tie"]
    pairs = [(a, o) for a in big for o in others]
    pairs += [("tray", "cap"), ("wires", "ref_j3"), ("wires", "ref_plug"), ("wires", "ref_pcb"), ("wires", "ref_comp_bot"), ("wires", "ref_sma"), ("ref_plug", "ref_sma"), ("ref_plug", "ref_j3"),
              ("jacket", "ref_j3"), ("jacket", "ref_comp_bot"), ("jacket", "ref_plug"), ("jacket", "ref_sma"), ("jacket", "ref_smaplug"), ("jacket", "ref_nut"), ("ref_tie", "ref_comp_bot"), ("ref_tie", "ref_sma"), ("ref_tie", "ref_plug"), ("ref_smaplug", "ref_sma"),
              ("ref_smaplug", "ref_pcb"), ("ref_smaplug", "ref_comp_top"), ("ref_smaplug", "ref_comp_bot")]
    for a, b in pairs:
        v = asw.overlap_volume(P[a], P[b])
        res[a + "|" + b] = v
        if v >= 0.05:
            say("  %-14s x %-16s %9.2f mm3%s" % (a, b, v, "   <-- COLLISION" if v >= TOL_SEATED else "   (below tolerance)"))
        ok = ok and v < TOL_SEATED
    say("  all other pairs below 0.05 mm3 (%d pairs checked)" % len(pairs))
    return ok, res


def sweep_steps(B, P, with_plug=False, relaxed_cap=False):
    """All assembly sweeps of the v0.3 order. with_plug: the lead's SMA plug is already on the jack (step A1b); relaxed_cap: cap with relaxed hooks (negative control)."""
    S = asw
    carried = CARRIED + (["ref_smaplug"] if with_plug else [])
    steps = [dict(name="A1%s PCB assembly (J4 jack%s, J3 plug mated, cores, LiYY jacket) lowered (-z) into the open tray: neck and jacket drop through the top-open rear slot" % (
        "b" if with_plug else "", " + the lead's SMA plug already screwed on" if with_plug else ""), moving=carried, fixed=["tray"], direction=[0, 0, -1], offsets=S.offsets(-60, 0, SWEEP_STEP),
                  note="jacket held straight (flexible in reality); the nose passes the open front notch")]
    if with_plug:
        return steps
    cap = "cap" if relaxed_cap else "cap_f"
    steps += [
        dict(name="A2 cap lowered (-z) over the tray with the PCB, plug and cables in place%s" % (" [RELAXED hooks: negative control]" if relaxed_cap else ", hooks flexed"), moving=[cap],
             fixed=["tray", "ref_pcb", "ref_comp_top", "ref_comp_bot", "ref_sma", "ref_j1", "jacket", "wires", "ref_j3", "ref_plug", "ref_tie"], direction=[0, 0, -1], offsets=S.offsets(-30, 0, SWEEP_STEP),
             note="hook bumps removed (flexed state); the rear tab drops into the recess above the neck; pillars touch the PCB top at the end"),
    ]
    if relaxed_cap:
        return steps
    steps += [
        dict(name="A3 lead's SMA plug (hex 12 + sleeve) moved (-x) onto the J4 thread outside the rear wall and screwed on (translation part)", moving=["ref_smaplug"],
             fixed=["tray", "cap", "ref_sma", "jacket", "ref_pcb"], direction=[-1, 0, 0], offsets=S.offsets(-30, 0, SWEEP_STEP), note="nut front face stops %.2f mm behind the rear face" % B.NUT_CLEAR),
        dict(name="A4 8 mm open-end wrench (head r 7.3, arms 2.9, jaw opens downwards, handle up) lowered (-z) onto the nut, housing closed", moving=["ref_wrench"],
             fixed=["tray", "cap", "ref_sma", "ref_smaplug", "jacket"], direction=[0, 0, -1], offsets=S.offsets(-60, 0, SWEEP_STEP), note="access from above and behind: the whole plug is outside"),
        dict(name="A5 service: cap lifted (+z) off the tray with everything connected", moving=["cap_f"], fixed=["tray", "ref_pcb", "ref_comp_top", "ref_sma", "ref_smaplug", "wires", "jacket"],
             direction=[0, 0, -1], offsets=S.offsets(-30, 0, SWEEP_STEP), note="same path as A2 reversed"),
    ]
    return steps


def j3_slide_info(B, P, say):
    """INFO (not gated): the J3 plug slid forward from the pre-mate pose onto the header collides with the J4 flange / thread (board-level finding, same as v02; independent of the enclosure)."""
    full = trimesh.creation.box(extents=[B.PLUG_LEN, B.PLUG_W, B.PLUG_H])
    full.apply_translation([B.J3_BODY[1] + B.PLUG_LEN / 2.0, 0.0, B.PLUG_Z_C])
    worst = 0.0
    for d in np.arange(0.0, 6.01, 0.5):
        m = asw.moved(full, [-6.0 + d, 0.0, 0.0])
        worst = max(worst, asw.overlap_volume(m, P["ref_sma"]))
    say("  INFO (board level, not gated): J3 plug (9.65 x 12.0 x 6.6, top z %.2f) during the last 6 mm of mating vs the J4 flange (bottom z %.2f): max overlap %.1f mm3 -> %s" % (
        B.PLUG_Z_C + B.PLUG_H / 2, P["ref_sma"].bounds[0][2], worst, "COLLIDES (check the real plug outline / flange on the board) [?]" if worst >= 0.5 else "free"))
    return worst


def clip_checks(B, P, say):
    """Cable snap-in into the flexed clip DP-M-104-C (shared master geometry, rev C curls): each cable (cylinder along z, RF dia 2.7 / LiYY dia 3.9) is moved from the seated pose out through the
    entry slit along the slit axis (the removal path; the insertion path is the same line reversed) with the curl lips flexed. Seated overlap in the relaxed clip must be < cc.TOL_SEATED; a negative
    control (RELAXED clip, same path) must FAIL. Tolerance cc.SWEEP_TOL (0.05 mm3): the assembly_sweep default 0.3 mm3 is larger than the interference lens (about 0.2 mm3). Returns ok."""
    cc = B.cclip
    prof, units = B.clip_profile()
    ok = True
    for i, (cx, rb, d, phi) in enumerate(units):
        cab = cc._cable_mesh(cx, d)
        P["clip_cable%d" % i] = cab
        v = asw.overlap_volume(P["clip"], cab)
        say("  C%d cable dia %.1f seated in the relaxed clip: overlap %.3f mm3" % (i + 2, d, v))
        ok &= v < cc.TOL_SEATED
        ax = [math.cos(math.radians(phi)), math.sin(math.radians(phi)), 0.0]
        L = rb + cc.CLIP_WALL + d / 2.0 + 2.0
        step = dict(name="C%d cable dia %.1f through the entry slit of the FLEXED clip (path along %.0f deg)" % (i + 2, d, phi), moving=["clip_cable%d" % i], fixed=["clip_f"], direction=ax, offsets=asw.offsets(0, L, 0.5))
        ok &= asw.run_sequence([step], P, say=say, tol=cc.SWEEP_TOL)
        neg = dict(step, name="NEG C%d relaxed clip" % (i + 2), fixed=["clip"])
        blocked = not asw.check_step(neg, P, tol=cc.SWEEP_TOL)["ok"]
        say("  negative control (the RELAXED clip must block the %.1f cable): %s" % (d, "FAILS as it must" if blocked else "PASSES - SWEEP NOT SENSITIVE"))
        ok &= blocked
    return ok

def led_rays(B, P, say):
    """Rays from the LED emitting face to the plane 0.5 mm in front of the wings (the beam leaves through the open front below the board), against tray, cap, PCB, B-side parts, header."""
    obstacles = trimesh.util.concatenate([P[k] for k in ("tray", "cap", "ref_pcb", "ref_comp_bot", "ref_j3")])
    inter = trimesh.ray.ray_triangle.RayMeshIntersector(obstacles)
    zc = B.LED_AXIS_Z
    xo = B.X_FW - 0.5
    em = [(B.LED_FACE_X - 0.02, y, z) for y in np.linspace(-1.5, 1.5, 5) for z in np.linspace(zc - 0.5, zc + 0.5, 3)]
    tg = [(xo, y, z) for y in np.linspace(B.YC - B.NOTCH_HW + 0.3, B.YC + B.NOTCH_HW - 0.3, 9) for z in np.linspace(B.plane_z(xo) + 0.05, B.Z_PCB_BOT - 0.05, 5)]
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
    say("  LED beam through the open front (notch y %.2f +- %.1f, between the DUT plane z %.2f and the nose z %.2f at x %.2f): %d / %d rays reach the front plane (INFO, not gated: the beam leaves towards the DUT surface), centre ray %s" % (B.YC, B.NOTCH_HW, B.plane_z(xo), B.Z_PCB_BOT, xo, clear, n, "CLEAR" if centre_clear else "BLOCKED"))
    say("  beam angles that leave the housing (from the LED axis; the cone is +-%.0f deg [DS 120 deg viewing angle]): plan +-%.0f deg, downwards up to %.0f deg, upwards only %.0f deg (the PCB covers the rest)" % (B.LED_HALF_ANGLE, plan, vdown, vup))
    json.dump(dict(rays=n, clear=clear, centre_clear=bool(centre_clear), plan_deg=round(plan, 1), down_deg=round(vdown, 1), up_deg=round(vup, 1)), open(os.path.join(B.HERE, "out", "led_rays.json"), "w"), indent=1)
    return True        # INFO only (user 2026-12-23: the LED light is not visible when the probe lies on the DUT: acceptable, no window)


def print_orientations(B, P):
    """name -> (mesh in print orientation, note). Tray as modelled (floor down); cap and cap coupon flipped (label face down)."""
    out = {}

    def lay(m):
        m = m.copy()
        m.apply_translation([0, 0, -m.bounds[0][2]])
        return m

    def tilt(m):
        """Rotate about y by -theta so that the inclined DUT plane becomes horizontal (it lies on the bed), then drop to z = 0."""
        m = m.copy()
        m.apply_transform(trimesh.transformations.rotation_matrix(-B.THETA, [0, 1, 0]))
        return lay(m)

    def flip(m):
        m = m.copy()
        m.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0]))
        return lay(m)

    out["DP-M-101-D_tray"] = (tilt(P["tray"]), "INCLINED UNDERSIDE (DUT plane, theta %.2f deg) on the bed: the nose end is at the bed, the rear rises (supports under the flat rear bottom and the stem expected); walls, wings, rear block tilted by theta; hook grooves with 45 degree roofs" % B.THETA_DEG)
    out["DP-M-102-D_cap"] = (flip(P["cap"]), "label face down: the raised IN + / IN - marks (0.6) touch the bed and the label face floats 0.6 above it on thin supports (top-up would need 267 blocks, 8 g); top arcs / skirts / tongues / front wall up, hooks at the top end with 45 degree undersides")
    out["DP-M-106-D_rear_slot_coupon"] = (lay(P["coupon_slot"]), "flat; real rear wall slot profile 2.0 thick")
    out["DP-M-107-D_snap_coupon_tray"] = (tilt(P["snap_tray"]), "slab of the real tray (wall, lower body, groove), inclined underside on the bed")
    out["DP-M-108-D_snap_coupon_cap"] = (flip(P["snap_cap"]), "slab of the real cap (plate, top arc, skirt, one curved tongue with hook)")
    out["DP-M-109-D_stem_fit_coupon"] = (lay(P["coupon_stem"]), "pegs lying along the bed, 7.8 / 7.9 / 8.0 / 8.1, lower arc flat")
    out["DP-M-104-C_cable_clip"] = (lay(P["clip"]), "lying flat on its plan profile, 8 mm tall: the curls bend in the layer plane, no support (shared part, master cable_clip.py)")
    return out


def dimension_audit(B, P, fg, say):
    pcb = P["ref_pcb"]
    b = pcb.bounds
    sb = P["ref_sma"].bounds
    say("  PCB x %.2f..%.2f, y %.2f..%.2f" % (b[0][0], b[1][0], b[0][1], b[1][1]))
    say("  FRONT: wing front x %.2f (R pad front edge %.3f: +%.2f), centre face x %.2f (R pad rear edge %.3f: clearance %.2f), tray wing back x %.2f (board shoulder x %.2f: gap %.2f), cavity front x %.2f (U1/U2 pads x 131.80: gap %.2f)" % (
        B.X_FW, B.R_PAD_X[0], B.X_FW - B.R_PAD_X[0], B.X_FC, B.R_PAD_X[1], B.X_FC - B.R_PAD_X[1], B.WING_BACK, B.SHOULDER_X, B.SHOULDER_X - B.WING_BACK, B.X_FI, 131.80 - B.X_FI))
    say("  FRONT: J1 pads x %.2f..%.2f are %.2f mm in front of the wings; exposed nose length %.2f mm (wings) / %.2f mm (centre); exposed PCB area %.1f mm2; nose tip %.2f" % (
        fg["J1"]["pad_x"][0], fg["J1"]["pad_x"][1], B.X_FW - fg["J1"]["pad_x"][1], B.X_FW - B.NOSE_X0, B.X_FC - B.NOSE_X0, fg["exposed_region"]["area_mm2"], B.NOSE_X0))
    say("  cavity x %.2f..%.2f, y +-%.2f (PCB side gap %.2f), ceiling z %.2f (SMA neck top %.2f, flange top %.2f, tallest top part %.2f), floor top z %.2f (J3 header bottom %.2f, LiYY bottom %.2f)" % (
        B.X_FI, B.X_RI, B.HW_IN, B.HW_IN - b[1][1], B.Z_CEIL, B.SMA_NECK_R, B.SMA_FLANGE_HZ, P["ref_comp_top"].bounds[1][2], B.Z_FT, B.Z_PCB_BOT - B.H_J3, B.CAB_Z - B.CABLE_D / 2))
    say("  REAR: SMA mesh flange front face x %.2f (model bounds x %.2f..%.2f); rear wall inner face x %.2f (gap %.2f), rear face x %.2f (wall %.1f), plug nut front face x %.2f -> clearance rear face to nut %.2f mm" % (
        B.SMA_FLANGE_X, sb[0][0], sb[1][0], B.X_RI, B.X_RI - B.SMA_FLANGE_X, B.X_RO, B.T_END_REAR, B.SMA_THREAD_X0, B.NUT_CLEAR))
    say("  REAR: plug hex part x %.1f..%.1f (corners r %.2f), sleeve dia %.1f to x %.1f; thread end x %.1f; stem axis y %.1f z %.2f, free length %.1f mm; stop blocks x %.1f..%.2f (PCB edge %.2f: gap %.2f)" % (
        B.NUT_X[0], B.NUT_X[1], B.NUT_R, B.SLEEVE_D, B.X_SLEEVE_END, sb[1][0], B.STEM_Y, B.STEM_Z, B.STEM_L, B.STOP_X[0], B.STOP_X[1], b[1][0], B.STOP_X[0] - b[1][0]))
    say("  REAR slot: wide part %.2f (neck dia %.2f), narrow part %.2f below z %.2f (LiYY dia %.1f at z %.2f, top %.2f; nut corner bottom %.2f), cap tab half width %.1f" % (
        B.SLOT_W, 2 * B.SMA_NECK_R, B.CAB_SLOT_W, B.Z_SLOT_STEP, B.CABLE_D, B.CAB_Z, B.CAB_Z + B.CABLE_D / 2, -B.NUT_R, B.TAB_HW))
    say("  total: %.2f long x %.2f wide x %.2f high (label face z %.2f, back face z %.2f); with the stem %.2f long; section corner radii top %.1f / back %.1f, plan R %.1f" % (
        B.X_RO - B.X_FW, 2 * B.HW, B.Z_TOP - B.Z_BOT, B.Z_TOP, B.Z_BOT, B.STEM_TIP_X - B.X_FW, B.RC_TOP, B.RC_BOT, B.R_CORNER))
    keys = ["X_FW", "X_FC", "X_FI", "X_RI", "X_RO", "NUT_CLEAR", "SMA_FLANGE_X", "SMA_THREAD_X0", "HW", "Z_TOP", "Z_BOT", "Z_CEIL", "Z_FT", "CAB_Z", "RC_TOP", "RC_BOT", "R_CORNER", "STEM_D", "STEM_Y", "STEM_Z", "STEM_L",
            "SLOT_W", "CAB_SLOT_W", "Z_SLOT_STEP", "TAB_HW", "Z_SEAM_C", "Z_SEAM_T", "Z_SIDE_TOP", "M_SLOPE", "THETA_DEG", "TV", "X_BOT_FLAT", "X_FLOOR_FLAT", "X_RAIL0", "STEM_TIP_X", "NOSE_STANDOFF", "UNDER_T"]
    json.dump({k: getattr(B, k) for k in keys}, open(os.path.join(B.HERE, "out", "outline_v03.json"), "w"), indent=1)


def wedge_audit(B, P, say):
    """Tilted underside (v03-D): (1) tray and cap have nothing below the DUT plane, (2) every PCB-side part (PCB, B-side parts, J3 plug, LiYY, tie) is above the plane, the nose tip touches it, (3) floor thickness by vertical ray
    casting (perpendicular thickness >= UNDER_T), (4) area and length of the flat underside, (5) heights above the DUT plane of the key points in the DUT frame (probe lying on the plane). Writes out\\wedge_v03d.json."""
    ok = True
    th, cs = B.THETA, math.cos(B.THETA)
    res = {}

    def dist(mesh):
        v = np.asarray(mesh.vertices)
        return (v[:, 2] - B.plane_z(v[:, 0])) * cs          # perpendicular distance to the plane (positive = above)
    for nm in ("tray", "cap"):
        d = dist(P[nm])
        res[nm + "_min_dist"] = float(d.min())
        ok &= d.min() > -0.01
        say("  %-4s lowest vertex %.3f mm from the DUT plane (must be >= -0.01)" % (nm, d.min()))
    for nm in ("ref_pcb", "ref_comp_bot", "ref_led", "ref_j3", "ref_plug", "wires", "jacket", "ref_tie"):
        d = dist(P[nm])
        res[nm + "_min_dist"] = float(d.min())
        say("  %-13s lowest point %.3f mm above the DUT plane (perpendicular)" % (nm, d.min()))
        ok &= d.min() > (-0.005 if nm == "ref_pcb" else 0.0)
    # floor thickness
    obstacle = trimesh.ray.ray_triangle.RayMeshIntersector(P["tray"])
    worst = 9.0
    worst_x = None
    for x in np.arange(B.X_FI + 0.5, 171.0, 1.0):
        for y in (0.0, 5.0, -5.0):
            z0 = B.floor_top(x) + 0.3
            loc, _, _ = obstacle.intersects_location([[x, y, z0]], [[0, 0, -1]], multiple_hits=True)
            if len(loc) < 2:
                continue
            zs = sorted(loc[:, 2], reverse=True)
            tv = zs[0] - zs[-1]
            if tv * cs < worst:
                worst, worst_x = tv * cs, x
    res["min_floor_thickness_perp"] = worst
    say("  floor thickness (vertical ray casting at 3 widths, x %.1f .. 171, perpendicular to the plane): minimum %.2f mm at x %s (rule >= %.1f)" % (B.X_FI + 0.5, worst, worst_x, B.UNDER_T))
    ok &= worst >= B.UNDER_T - 0.03
    # flat underside area
    n_plane = np.array([B.M_SLOPE, 0.0, 1.0]) / math.sqrt(1.0 + B.M_SLOPE ** 2)        # upward normal of the plane
    tr = P["tray"]
    tri = tr.vertices[tr.faces]
    on = (np.abs(dist_tri := (tri[:, :, 2] - B.plane_z(tri[:, :, 0])) * cs).max(axis=1) < 0.02) & (tr.face_normals @ (-n_plane) > math.cos(math.radians(1.0)))
    area = float(tr.area_faces[on].sum())
    xs = tri[on][:, :, 0]
    res["underside_area_mm2"] = area
    res["underside_x"] = [float(xs.min()), float(xs.max())]
    say("  flat underside (DUT plane contact face of the tray): area %.0f mm2, x %.2f .. %.2f (length along the incline %.1f mm); the cap skirt edges add the strips beside it" % (area, xs.min(), xs.max(), (xs.max() - xs.min()) / cs))
    ok &= area > 300.0
    # DUT frame heights
    pts = {"nose tip bottom edge": (B.NOSE_X0, B.Z_PCB_BOT), "J1 pad face (top of the pads, x 126.7)": (126.7, 0.1), "housing front bottom (wing, x %.2f)" % B.X_FW: (B.X_FW, B.plane_z(B.X_FW)),
           "housing top, front (x %.2f)" % B.X_FW: (B.X_FW, B.Z_TOP), "housing top, rear (x %.2f)" % B.X_RO: (B.X_RO, B.Z_TOP), "housing rear bottom (flat, z %.1f)" % B.Z_BOT: (B.X_RO, B.Z_BOT),
           "SMA axis at the rear face": (B.X_RO, 0.0), "LiYY axis at the rear face": (B.X_RO, B.CAB_Z), "stem axis at the root": (B.X_RO, B.STEM_Z), "stem axis at the tip (x %.1f)" % B.STEM_TIP_X: (B.STEM_TIP_X, B.STEM_Z)}
    heights = {}
    for k, (x, z) in pts.items():
        s, h = B.dut_frame(x, z)
        heights[k] = (round(s, 2), round(h, 2))
        say("  DUT frame: %-48s s %7.2f along the plane, h %6.2f above it" % (k, s, h))
    allv = np.vstack([np.asarray(P["tray"].vertices), np.asarray(P["cap"].vertices)])
    s_all, h_all = zip(*[B.dut_frame(x, z) for x, z in allv[:, [0, 2]]])
    res["housing_h_max"] = float(max(h_all))
    res["housing_s_span"] = [float(min(s_all)), float(max(s_all))]
    say("  DUT frame: housing (tray + cap incl. the stem) highest point %.2f mm above the DUT plane, length along the plane %.1f mm (s %.1f .. %.1f)" % (max(h_all), max(s_all) - min(s_all), min(s_all), max(s_all)))
    for nm, lab in (("ref_smaplug", "lead SMA plug + sleeve"), ("jacket", "LiYY jacket (to x 217.75)")):
        d = dist(P[nm])
        res[nm + "_min_h"] = float(d.min())
        say("  DUT frame: %-28s lowest point %.2f mm above the DUT plane (cable / plug direction rises at %.1f deg)" % (lab, d.min(), B.THETA_DEG))
    res["heights"] = heights
    res["theta_deg"], res["m_slope"], res["tv"] = B.THETA_DEG, B.M_SLOPE, B.TV
    res["binding_parts"] = [(round(r[0], 4), r[1], r[2], r[3]) for r in B.M_REQ[:6]]
    json.dump(res, open(os.path.join(B.HERE, "out", "wedge_v03d.json"), "w"), indent=1)
    return ok


def marks_audit(B, P, spots, say):
    """Raised IN + / IN - marks on the cap top (user 2026-12-24): (1) each mark lies on its own pad side (y sign of Pad_P / Pad_N from the PCB), (2) stroke width >= 0.8 (erosion test), height measured by ray casting on the real cap mesh
    (letters top z = Z_TOP + MARK_H, plate beside them z = Z_TOP), (3) clearances: front edge X_FC, sticker recess, snap tongue slits and hooks, hold-down pillars (plan distance), outline inset; Returns ok."""
    from shapely.geometry import Point as SPoint
    from shapely.ops import unary_union
    ok = True
    marks = B.mark_polygons()
    lab = sbox_label(B)
    slits = [B.sbox(min(cx + sx * w / 2, cx + sx * w / 2 + sx * B.SLIT_W), (B.SLIT_Y0 if s > 0 else -B.HW - 1), max(cx + sx * w / 2, cx + sx * w / 2 + sx * B.SLIT_W), (B.HW + 1 if s > 0 else -B.SLIT_Y0))
             for s, cx, w in B.TONGUES for sx in (-1, 1)]
    keep_out = {"sticker recess": lab, "snap slits": unary_union(slits), "pillars": unary_union([SPoint(x, y).buffer(B.PILLAR_D / 2) for x, y in spots])}
    inter = trimesh.ray.ray_triangle.RayMeshIntersector(P["cap"])
    for key, (poly, boxes) in marks.items():
        side = 1 if key == "IN+" else -1
        pad_y = B.PAD_P_Y if key == "IN+" else B.PAD_N_Y
        x0, y0, x1, y1 = poly.bounds
        own = (y0 * side > 0) and (pad_y * side > 0)
        comps = list(poly.geoms) if poly.geom_type == "MultiPolygon" else [poly]
        stroke_ok = all(not c.buffer(-(B.MARK_STROKE / 2 - 0.01)).is_empty for c in comps)
        # height: rays down from z 10 at the centre of each stroke component
        zs = []
        for c in comps:
            p = c.representative_point()
            loc, _, _ = inter.intersects_location([[p.x, p.y, 10.0]], [[0, 0, -1]], multiple_hits=False)
            zs.append(float(loc[0][2]) if len(loc) else float("nan"))
        base, _, _ = inter.intersects_location([[(x0 + x1) / 2, (y0 + y1) / 2 + side * 2.0, 10.0]], [[0, 0, -1]], multiple_hits=False)
        z_plate = float(base[0][2]) if len(base) else float("nan")
        h_ok = all(abs(z - (B.Z_TOP + B.MARK_H)) < 0.01 for z in zs) and abs(z_plate - B.Z_TOP) < 0.01
        clear = {n: poly.distance(g) for n, g in keep_out.items()}
        front = x0 - B.X_FC
        c_ok = all(d >= 1.0 for d in clear.values()) and front >= 1.0
        say("  mark %s: x %.2f .. %.2f, y %.2f .. %.2f (height %.1f, centre y %+.2f; pad %s at y %+.2f), letters I x %.2f..%.2f, N x %.2f..%.2f, sign x %.2f..%.2f; own side %s; stroke >= %.1f %s; top z %s (plate %.2f, mark height %.2f) %s; "
            "clearance front edge %.2f, %s %s" % (key, x0, x1, y0, y1, y1 - y0, (y0 + y1) / 2, "P" if side > 0 else "N", pad_y, boxes["I"][0], boxes["I"][2], boxes["N"][0], boxes["N"][2], boxes["sign"][0], boxes["sign"][2],
                                                  "OK" if own else "WRONG SIDE", B.MARK_STROKE, "OK" if stroke_ok else "TOO THIN", ["%.3f" % z for z in zs], z_plate, B.MARK_H, "OK" if h_ok else "HEIGHT WRONG",
                                                  front, ", ".join("%s %.2f" % kv for kv in clear.items()), "OK" if c_ok else "TOO CLOSE"))
        ok &= own and stroke_ok and h_ok and c_ok
    a, b = marks["IN+"][0].bounds, marks["IN-"][0].bounds
    gap = a[1] - b[3]
    say("  gap between the two marks %.2f mm; embossed outward only (the cap top face is not cut); cap height with marks z %.2f (label face %.2f, +%.1f)" % (gap, B.Z_TOP + B.MARK_H, B.Z_TOP, B.MARK_H))
    ok &= gap >= 1.0
    return ok


def sbox_label(B):
    """Sticker recess outline in plan (rounded rectangle, as in build_cap)."""
    return B.sbox(B.LABEL_X0 + B.LABEL_R, -B.LABEL_W / 2 + B.LABEL_R, B.LABEL_X0 + B.LABEL_L - B.LABEL_R, B.LABEL_W / 2 - B.LABEL_R).buffer(B.LABEL_R, quad_segs=12)


def run_checks(B, args, say, P, spots):
    ok = True
    sl = B.bx(141.5, 153.2, 7.0, B.HW + 1, B.Z_BOT - 1, B.Z_TOP + 1)   # x 141.5 .. 153.2: one whole tongue (144 .. 151 + slits) and 1.4 .. 1.7 mm of the strips on both sides (a cut closer than 1.2 mm to a slit leaves a thin sliver)
    tray_m, cap_m, capf_m = B.build_tray(stem=False), B.build_cap(spots), B.build_cap(spots, flexed=True)
    P["snap_tray"], P["snap_cap"], P["snap_cap_f"] = mc.to_trimesh(tray_m ^ sl), mc.to_trimesh(cap_m ^ sl), mc.to_trimesh(capf_m ^ sl)
    for k in ("snap_tray", "snap_cap"):
        ok &= B.solid_report(k, P[k], say)
        P[k].export(os.path.join(args.out, k + ".stl"))
    fg = json.load(open(os.path.join(args.out, "front_geometry.json")))
    say("--- 1. dimensional audit ---")
    dimension_audit(B, P, fg, say)
    say("--- 1b. tilted underside: DUT plane, floor, flat face, heights above the DUT (wedge angle %.2f deg, slope %.4f, vertical floor %.2f) ---" % (B.THETA_DEG, B.M_SLOPE, B.TV))
    say("  binding B-side parts (required slope, part, x0, bottom z): %s" % "; ".join("%.3f %s x %.2f z %.2f" % (r[0], r[1], r[2], r[3]) for r in B.M_REQ[:5]))
    ok &= wedge_audit(B, P, say)
    say("--- 1c. raised IN + / IN - marks on the cap top ---")
    ok &= marks_audit(B, P, spots, say)
    say("--- 2. seated overlaps in the assembly pose (mm3), must be < %.1f ---" % TOL_SEATED)
    o, res = seated_overlaps(P, say)
    ok &= o
    v = asw.overlap_volume(P["snap_tray"], P["snap_cap"])
    say("  snap coupon tray x cap (relaxed hooks in the grooves): %.2f mm3" % v)
    ok &= v < TOL_SEATED
    if not args.skip_sweeps:
        say("--- 3. assembly sequence (rigid sweeps; d = 0 is the seated pose) ---")
        ok &= asw.run_sequence(sweep_steps(B, P), P, say=say)
        ok &= asw.run_sequence(sweep_steps(B, P, with_plug=True), P, say=say)
        st = dict(name="C1 snap coupon: cap slab (flexed) lowered onto the tray slab", moving=["snap_cap_f"], fixed=["snap_tray"], direction=[0, 0, -1], offsets=asw.offsets(-30, 0, SWEEP_STEP))
        ok &= asw.run_sequence([st], P, say=say)
        ok &= clip_checks(B, P, say)
        # negative controls: (a) a cap with RELAXED hooks must fail A2; (b) a jack scaled x 1.25 must fail A1 (neck 6.7 > slot 5.85)
        Pn = dict(P)
        neg1 = [s for s in sweep_steps(B, Pn, relaxed_cap=True) if s["name"].startswith("A2")]
        n1 = not asw.check_step(neg1[0], Pn)["ok"]
        say("  negative control (a) (cap with relaxed hooks): step A2 %s" % ("FAILS as it must (hooks must be flexed)" if n1 else "PASSES - SWEEP NOT SENSITIVE"))
        Pn2 = dict(P)
        m = P["ref_sma"].copy()
        vv = np.asarray(m.vertices).copy()
        vv[:, 1] *= 1.25
        vv[:, 2] *= 1.25
        Pn2["ref_sma"] = trimesh.Trimesh(vv, m.faces, process=False)
        neg2 = [s for s in sweep_steps(B, Pn2) if s["name"].startswith("A1 ")]
        n2 = not asw.check_step(neg2[0], Pn2)["ok"]
        say("  negative control (b) (SMA jack scaled x 1.25, neck 6.7 mm in a 5.85 mm slot): step A1 %s" % ("FAILS as it must" if n2 else "PASSES - SWEEP NOT SENSITIVE"))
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
