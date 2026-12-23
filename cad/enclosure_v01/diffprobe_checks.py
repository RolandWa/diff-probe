"""diffprobe_checks.py - verification suite of the diff-probe enclosure v0.1 (called by diffprobe_enclosure_builder.py): seated overlaps, assembly sweeps, LED line of sight, print screening, thin-feature gate.

PURPOSE
    Implements the verification ladder of Mechanical_Hardware_Database\\MECHANICAL_DESIGN_RULES.md section 6 for the diff-probe enclosure: (1) every printed part is one watertight solid,
    (2) all seated overlaps are 0 (assembly pose), (3) every assembly step is swept with assembly_sweep.py (flexing barbs and hooks are swept in the flexed state), (4) the LED is seen from the front
    (rays from the emitting face through the two windows against all solids), (5) overhang screening in the print orientation, (6) thin-feature gate (thin_feature_check.py) for every own part,
    (7) dimensional audit of the clearances that matter (PCB in the cavity, SMA wall, nut, plug).

USAGE
    Not run directly: python -B diffprobe_enclosure_builder.py (imports this module). run_checks(B, args, say, P, bp, spots) returns True when every hard check passes.
    Environment: as the builder (trimesh with rtree for ray casting). Inputs: meshes in P (assembly pose, mm); B = builder module (constants). Writes print\\*.stl and checks.json into args.out.

PARAMETERS / THRESHOLDS
    TOL_SEATED   0.5 mm3  seated overlap treated as zero (numerical dust; the builder prints everything >= 0.05)
    SWEEP_STEP   1.0 mm   sampling step of the sweeps (thinnest feature that can be hit is the 0.8 mm slit; hooks are 0.4 mm but flexed away in the sweep)
    RAYS         grid of 5 x 3 emitter points x 5 x 3 window points per window; the centre ray must be clear and >= 70 % of all rays (the slot is skewed to the LED centre, edge rays are cut by the 1.6 mm wall)
    GATED        parts that must pass the thin-feature gate (all own printed parts)

STATUS
    2026-12-18 v0.1, verified by running the builder. State change: writes files into args.out only.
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
GATED = ("DP-M-101-A_tray", "DP-M-102-A_cap", "DP-M-103-A_cable_bush", "DP-M-104-A_cable_clip", "DP-M-106-A_bush_fit_coupon", "DP-M-107-A_snap_coupon_tray", "DP-M-108-A_snap_coupon_cap", "DP-M-109-A_stem_fit_coupon")


def seated_overlaps(P, say):
    ok = True
    res = {}
    big = ["tray", "cap"]
    others = ["ref_pcb", "ref_comp_top", "ref_comp_bot", "ref_j3", "ref_plug", "ref_led", "ref_j1", "ref_sma", "ref_nut", "ref_smaplug", "ref_wrench_zone", "bush", "jacket", "wires"]
    pairs = [(a, o) for a in big for o in others]
    pairs += [("tray", "cap"), ("bush", "jacket"), ("bush", "wires"), ("bush", "ref_pcb"), ("bush", "ref_comp_bot"), ("bush", "ref_j3"), ("bush", "ref_plug"), ("wires", "ref_j3"), ("wires", "ref_plug"),
              ("wires", "ref_pcb"), ("wires", "ref_comp_bot"), ("wires", "ref_sma"), ("ref_plug", "ref_sma"), ("ref_plug", "ref_j3"), ("jacket", "ref_j3"), ("jacket", "ref_comp_bot"), ("jacket", "ref_plug"),
              ("ref_smaplug", "ref_sma"), ("ref_smaplug", "bush"), ("ref_smaplug", "jacket")]
    info_only = {("bush", "ref_wrench_zone"): "INFO: with the bush installed its relief edge (y 7.25) enters the r 8 wrench zone on the +y side; the wrench is swept in step A2 with the bush present"}
    for a, b in pairs:
        v = asw.overlap_volume(P[a], P[b])
        res[a + "|" + b] = v
        if v >= 0.05:
            say("  %-14s x %-16s %9.2f mm3%s" % (a, b, v, "   <-- COLLISION" if v >= TOL_SEATED else "   (below tolerance)"))
        ok = ok and v < TOL_SEATED
    v = asw.overlap_volume(P["bush"], P["ref_wrench_zone"])
    res["bush|ref_wrench_zone"] = v
    say("  %s: bush x wrench zone %.1f mm3" % (info_only[("bush", "ref_wrench_zone")], v))
    say("  all other pairs below 0.05 mm3 (%d pairs checked)" % len(pairs))
    return ok, res


def sweep_steps(B, P):
    S = asw
    pcbset = ["ref_pcb", "ref_comp_top", "ref_comp_bot", "ref_j3", "ref_led", "ref_j1", "ref_sma"]
    steps = [
        dict(name="A0 cable bush (already on the cable jacket) pressed into the REAR wall from outside (-x), barbs flexed", moving=["bush_f"], fixed=["tray", "jacket"], direction=[-1, 0, 0],
             offsets=S.offsets(-16, 0, SWEEP_STEP), note="rigid sweep with the barbs flexed to the shaft dia; relaxed barbs are tested as a seated overlap against the tray"),
        dict(name="A1 SMA cable plug + nut already tightened and J3 plug already mated (done outside): PCB assembly lowered (-z) into the open tray, SMA neck into the rear U-notch", moving=pcbset + ["ref_plug", "ref_smaplug"],
             fixed=["tray", "bush", "jacket"], direction=[0, 0, -1], offsets=S.offsets(-60, 0, SWEEP_STEP), note="the cores (dia 2.2 bundle, 50 mm stripped) and the coax are flexible and not swept; PCB removal is the same path reversed"),
        dict(name="A2 8 mm open-end wrench (head r 7.3, arms 2.9, jaw opens downwards, handle up) lowered (-z) onto the tightened nut, bush installed (worst case)", moving=["ref_wrench"],
             fixed=["tray", "cap", "bush", "jacket", "ref_sma", "ref_smaplug"], direction=[0, 0, -1], offsets=S.offsets(-60, 0, SWEEP_STEP), note="access from above, also with the cap closed and the bush in place"),
        dict(name="A3 cap lowered (-z) over the tray side walls with the PCB, SMA cable, J3 plug, cores and bush in place, hooks flexed", moving=["cap_f"],
             fixed=["tray", "ref_pcb", "ref_comp_top", "ref_comp_bot", "ref_sma", "ref_j1", "bush", "jacket", "wires", "ref_j3", "ref_plug", "ref_smaplug"], direction=[0, 0, -1], offsets=S.offsets(-30, 0, SWEEP_STEP),
             note="hook bumps removed (flexed state); pillars touch the PCB top at the end"),
        dict(name="A4 service: cap lifted (+z) off the tray with everything connected", moving=["cap_f"], fixed=["tray", "ref_pcb", "ref_comp_top", "ref_sma", "bush", "ref_smaplug", "wires"], direction=[0, 0, -1],
             offsets=S.offsets(-30, 0, SWEEP_STEP), note="same path as A3 reversed"),    ]
    return steps


def clip_sweeps(B, P):
    """Cable insertion into the flexed clip: the RF cable (slot towards +y) and the 4-wire cable (slot towards -y) are pushed through their slots; cables are cylinders along z."""
    import trimesh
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
    """Rays from the LED emitting face to the wide front window (outer face plane), against tray, cap, PCB, B-side parts, header, bush; plus the beam angles covered by the window."""
    obstacles = trimesh.util.concatenate([P[k] for k in ("tray", "cap", "ref_pcb", "ref_comp_bot", "ref_j3", "bush")])
    inter = trimesh.ray.ray_triangle.RayMeshIntersector(obstacles)
    zc = B.LED_AXIS_Z
    k = (-6.6 - zc) / (B.LED_FACE_X - B.X_FI)
    xo = B.X_FO - 0.05
    dz = k * (B.X_FI - xo)
    em = [(B.LED_FACE_X - 0.02, y, z) for y in np.linspace(-1.5, 1.5, 5) for z in np.linspace(zc - 0.5, zc + 0.5, 3)]
    zmid = 0.5 * (B.LED_WIN_Z[0] + B.LED_WIN_Z[1]) + dz
    tg = [(xo, y, z) for y in np.linspace(-B.LED_WIN_HW + 0.3, B.LED_WIN_HW - 0.3, 9) for z in np.linspace(B.LED_WIN_Z[0] + dz + 0.3, B.LED_WIN_Z[1] + dz - 0.3, 3)]
    n, clear = 0, 0
    for a in em:
        for b in tg:
            d = np.array(b) - np.array(a)
            L = np.linalg.norm(d)
            loc, _, _ = inter.intersects_location([np.array(a)], [d / L], multiple_hits=False)
            hit = len(loc) > 0 and np.linalg.norm(loc[0] - np.array(a)) < L - 0.05
            n += 1
            clear += 0 if hit else 1
    a0, b0 = np.array((B.LED_FACE_X - 0.02, 0.0, zc)), np.array((xo, 0.0, zmid))
    d0 = b0 - a0
    loc, _, _ = inter.intersects_location([a0], [d0 / np.linalg.norm(d0)], multiple_hits=False)
    centre_clear = not (len(loc) > 0 and np.linalg.norm(loc[0] - a0) < np.linalg.norm(d0) - 0.05)
    dx = B.LED_FACE_X - B.X_FI
    plan = math.degrees(math.atan2(B.LED_WIN_HW, dx))
    v0 = math.degrees(math.atan2(zc - B.LED_WIN_Z[1], dx))
    v1 = math.degrees(math.atan2(zc - B.LED_WIN_Z[0], dx))
    say("  LED window y +-%.1f, z %.1f..%.1f (skewed %.2f mm over the wall): %d / %d rays clear (%.0f %%), centre ray %s" % (B.LED_WIN_HW, B.LED_WIN_Z[0], B.LED_WIN_Z[1], dz, clear, n, 100.0 * clear / n, "CLEAR" if centre_clear else "BLOCKED"))
    say("  beam angles covered by the window (from the LED axis, 120 degree viewing angle = +-%.0f [DS]): plan +-%.0f degrees, downwards %.0f..%.0f degrees" % (B.LED_HALF_ANGLE, plan, v0, v1))
    return clear / n >= 0.7 and centre_clear and plan < B.LED_HALF_ANGLE and v1 < B.LED_HALF_ANGLE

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

    out["DP-M-101-A_tray"] = (lay(P["tray"]), "floor down; walls, boss, rails vertical; hook grooves 45 degree roofs")
    out["DP-M-102-A_cap"] = (flip(P["cap"]), "label face down (smooth plate on the bed), skirts and tongues up, hooks at the top end with 45 degree undersides")
    bl = mc.to_trimesh(B.build_bush_local(B.bush_params()))
    out["DP-M-103-A_cable_bush"] = (lay(bl), "tongue end down, collar and relief up (reference design)")
    out["DP-M-106-A_bush_fit_coupon"] = (lay(P["coupon_bush"]), "flat; hole + 60 degree countersink of the tray")
    out["DP-M-107-A_snap_coupon_tray"] = (lay(P["snap_tray"]), "slab of the real tray (wall, rim, groove)")
    out["DP-M-108-A_snap_coupon_cap"] = (flip(P["snap_cap"]), "slab of the real cap (plate, skirt, one tongue with hook)")
    out["DP-M-109-A_stem_fit_coupon"] = (lay(P["coupon_stem"]), "pegs lying along the bed, 7.8 / 7.9 / 8.0 / 8.1, lower arc flat")
    out["DP-M-104-A_cable_clip"] = (lay(P["clip"]), "standing 8 mm tall on its plan profile: arms bend in the layer plane, no support")
    return out


def dimension_audit(B, P, say):
    pcb = P["ref_pcb"]
    b = pcb.bounds
    say("  PCB x %.2f..%.2f, y %.2f..%.2f" % (b[0][0], b[1][0], b[0][1], b[1][1]))
    say("  cavity x %.2f..%.2f (PCB nose gap %.2f, flange wall gap %.2f), cavity y +-%.2f (PCB side gap %.2f), ceiling z %.2f (tallest top part %.2f, SMA flange top %.2f)"
        % (B.X_FI, B.X_RI, b[0][0] - B.X_FI, B.X_RI - B.SMA_FLANGE_X, B.HW_IN, B.HW_IN - b[1][1], B.Z_CEIL, P["ref_comp_top"].bounds[1][2], P["ref_sma"].bounds[1][2]))
    say("  SMA model bounds x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % tuple(np.asarray(P["ref_sma"].bounds).T.flatten()[[0, 1, 2, 3, 4, 5]]))
    say("  rear face x %.2f, thread start x %.2f: nut face gap %.2f; J3 header top (back) z %.2f vs floor top %.2f: gap %.2f" % (B.X_RO, B.SMA_THREAD_X0, B.SMA_THREAD_X0 - B.X_RO,
        P["ref_j3"].bounds[0][2], B.Z_FT, P["ref_j3"].bounds[0][2] - B.Z_FT))
    say("  plug protrudes to x %.2f; SMA model lower-leg / B-side extent: z min %.2f; plug z %.2f..%.2f" % (P["ref_plug"].bounds[1][0], P["ref_sma"].bounds[0][2], P["ref_plug"].bounds[0][2], P["ref_plug"].bounds[1][2]))
    say("  stem axis y %.1f z %.2f: distance to the SMA axis %.2f, minus stem r %.1f = %.2f (wrench zone r %.1f); stem free length %.1f mm behind the rear wall; bush axis y %.1f z %.2f" % (B.STEM_Y, B.STEM_Z, math.hypot(B.STEM_Y, B.STEM_Z), B.STEM_D / 2, math.hypot(B.STEM_Y, B.STEM_Z) - B.STEM_D / 2, B.WRENCH_R, B.STEM_L, B.BUSH_Y, B.BUSH_Z))
    say("  total height %.1f mm: label face z %.1f, back face z %.1f; floor %.1f, plate %.1f, side walls %.1f + skirt %.1f" % (B.Z_TOP - B.Z_BOT, B.Z_TOP, B.Z_BOT, B.T_FLOOR, B.T_PLATE, B.T_TRAY_WALL, B.T_SKIRT))


def run_checks(B, args, say, P, bp, spots):
    ok = True
    # slabs for the snap coupons
    from manifold3d import Manifold  # noqa: F401
    sl = B.bx(136.0, 150.0, 7.0, B.HW + 1, B.Z_BOT - 1, B.Z_TOP + 1)
    tray_m, cap_m, capf_m = B.build_tray(spots, bp), B.build_cap(spots), B.build_cap(spots, flexed=True)
    P["snap_tray"], P["snap_cap"], P["snap_cap_f"] = mc.to_trimesh(tray_m ^ sl), mc.to_trimesh(cap_m ^ sl), mc.to_trimesh(capf_m ^ sl)
    for k in ("snap_tray", "snap_cap"):
        ok &= B.solid_report(k, P[k], say)
        P[k].export(os.path.join(args.out, k + ".stl"))
    say("--- 1. dimensional audit ---")
    dimension_audit(B, P, say)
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
        # negative control: a 3.9 mm wide SMA notch (neck 5.3) must make step A1 fail, otherwise the sweep would not be sensitive
        old = B.NOTCH_W
        B.NOTCH_W = 3.9
        Pn = dict(P)
        Pn["tray"] = mc.to_trimesh(B.build_tray(spots, bp))
        B.NOTCH_W = old
        neg = [s for s in sweep_steps(B, Pn) if s["name"].startswith("A1")]
        neg_ok = not asw.check_step(neg[0], Pn)["ok"]
        say("  negative control (rear notch 3.9 mm instead of 5.8): step A1 %s" % ("FAILS as it must" if neg_ok else "PASSES - SWEEP NOT SENSITIVE"))
        ok &= neg_ok
    say("--- 3b. J3 plug mating in place: plug length 9.65 [RS/Arrow], mate start rear end x %.2f vs rear wall inner face x %.2f -> shortfall %.2f mm: the plug MUST be mated before the PCB is lowered (cores 50 mm) ---" % (B.J3_BODY[1] + 9.65, B.X_RI, B.J3_BODY[1] + 9.65 - B.X_RI))
    say("--- 4. LED line of sight through the wide front window ---")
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
