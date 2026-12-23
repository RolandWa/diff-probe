"""render_views.py - section and 3D preview images of the diff-probe enclosure v0.1 (rear-exit layout, printed stem) (matplotlib, flat shading).

USAGE
    cd ...\\diff-probe\\cad\\enclosure_v01 ; python -B render_views.py [out_dir] [png_dir]        (defaults: out, renders; Python 3.12, numpy, trimesh, matplotlib)
    Reads out\\*.stl (assembly pose, my frame: x = KiCad X, y = 98 - KiCad Y, z up from the F.Cu surface; front = -x, rear = +x) written by diffprobe_enclosure_builder.py and writes PNG files into png_dir:
      sec_Y0.png        section y = 0 (x-z): front port, LED, header + plug, SMA, nut, rear tail
      sec_X182.png      section x = 182 (y-z): nut + wrench, printed stem root, wrench zone (behind the rear wall)
      sec_X176.png      section x = 176.6 (y-z): rear wall with the SMA U-notch, bush hole and bush
      sec_stem.png      section y = -10 (x-z): printed stem along its axis, root cone, rear wall, flat back face
      sec_X143.png      section x = 143 (y-z): snap tongue + hook + groove (both sides); zoom sec_hook.png
      sec_Zm5p6.png     plan section z = -5.6 (back cavity): jacket, cores, header, plug, bush, LED window
      sec_Zm8p8.png     plan section z = -8.77 (stem axis plane): stem, wrench zone, bush, header
      sec_Zp1.png       plan section z = +1 (top cavity): hold-down pillars, parts, SMA
      sec_led.png       section y = 0 zoom of the LED window and the beam half-angle fan (assumed +-60 degrees from the LED axis)
      iso_*.png         3D views (top/label, back with stem, front with port + LED window, open without cap, exploded, clip)
    Constants: dpi 105 and figure sizes are display choices only; LIGHT is the light direction of the flat shading. Read-only except the PNGs. Status: scratch visualisation, checked by viewing the PNGs.
"""
import os
import sys

import matplotlib
import numpy as np
import trimesh

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPoly
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

out = sys.argv[1] if len(sys.argv) > 1 else "out"
png = sys.argv[2] if len(sys.argv) > 2 else "renders"
os.makedirs(png, exist_ok=True)


def L(n):
    return trimesh.load(os.path.join(out, n + ".stl"))


parts = {"tray": (L("tray"), "#e8e8e8"), "cap": (L("cap"), "#d6e4f0"), "bush": (L("bush"), "#f0c070"),
         "pcb": (L("ref_pcb"), "#2e8b57"), "ctop": (L("ref_comp_top"), "#222222"), "cbot": (L("ref_comp_bot"), "#444444"), "j3": (L("ref_j3"), "#8a2be2"),
         "plug": (L("ref_plug"), "#cc3333"), "led": (L("ref_led"), "#ffd700"), "sma": (L("ref_sma"), "#b08d57"), "jacket": (L("jacket"), "#aa5500"), "wires": (L("wires"), "#ff8800"),
         "smaplug": (L("ref_smaplug"), "#9090c0"), "wrench": (L("ref_wrench"), "#5577aa"), "clip": (L("clip"), "#e0e0e0")}
for _k in ("smaplug", "jacket"):      # cables are long: cut at x = 215 for display only (scale of the views)
    parts[_k] = (parts[_k][0].slice_plane([215.0, 0, 0], [-1, 0, 0], cap=True), parts[_k][1])
ALL = ["tray", "cap", "bush", "pcb", "ctop", "cbot", "j3", "plug", "led", "sma", "jacket", "wires", "smaplug"]


def section_polys(mesh, origin, normal, to2d):
    sec = mesh.section(plane_origin=origin, plane_normal=normal)
    if sec is None:
        return []
    return [np.array([to2d(p) for p in seg]) for seg in sec.discrete]


def draw_section(fname, origin, normal, to2d, xl, yl, title, names, zoom=None, size=(12, 7), extra=None):
    fig, ax = plt.subplots(figsize=size)
    for nm in names:
        mesh, col = parts[nm]
        for poly in section_polys(mesh, origin, normal, to2d):
            ax.add_patch(MplPoly(poly, closed=True, facecolor=col, edgecolor="k", lw=0.5, alpha=0.9))
    if extra:
        extra(ax)
    ax.set_aspect("equal")
    ax.set_xlabel(xl)
    ax.set_ylabel(yl)
    ax.set_title(title)
    ax.grid(True, lw=0.3)
    if zoom:
        ax.set_xlim(*zoom[0])
        ax.set_ylim(*zoom[1])
    else:
        allp = np.vstack([np.array([to2d(v) for v in parts[n][0].vertices[::5]]) for n in names if n not in ("jacket", "smaplug")])
        ax.set_xlim(allp[:, 0].min() - 2, allp[:, 0].max() + 2)
        ax.set_ylim(allp[:, 1].min() - 2, allp[:, 1].max() + 2)
    fig.savefig(os.path.join(png, fname), dpi=105, bbox_inches="tight")
    plt.close(fig)


xz = lambda p: (p[0], p[2])  # noqa: E731
yz = lambda p: (p[1], p[2])  # noqa: E731
xy = lambda p: (p[0], p[1])  # noqa: E731
WR = ALL + ["wrench"]


def wrench_zone_circle(ax):
    ax.add_patch(plt.Circle((0.0, 0.0), 8.0, fill=False, ls="--", color="r", lw=1.0))      # wrench zone r 8 about the SMA axis (builder WRENCH_R)


def led_fan(ax):
    # beam fan from the emitting face (builder LED_FACE_X 136.6, LED_AXIS_Z -2.3) towards -x, +-60 degrees half-angle (assumed from the 120 degree viewing angle)
    x0, z0 = 136.6, -2.3
    for a in (-60, -30, 0, 30, 60):
        r = 15.0
        ax.plot([x0, x0 - r * np.cos(np.radians(a))], [z0, z0 - r * np.sin(np.radians(a))], color="orange", lw=1.0, ls="-" if a == 0 else "--")


draw_section("sec_Y0.png", [0, 0, 0], [0, 1, 0], xz, "x", "z", "Section y = 0: port, LED, header + plug, SMA with nut, rear wall with notch", ALL)
draw_section("sec_X182.png", [182.0, 0, 0], [1, 0, 0], yz, "y", "z", "Section x = 182 (nut + wrench, behind the rear wall): printed stem root (lower left), SMA plug + nut, wrench zone r 8 (dashed)", WR, zoom=((-18, 22), (-14, 16)), size=(9, 7), extra=wrench_zone_circle)
draw_section("sec_X176.png", [176.6, 0, 0], [1, 0, 0], yz, "y", "z", "Section x = 176.6 (inside the rear wall): SMA U-notch, bush hole with the bush tube, plug and cores", ALL, size=(10, 8))
draw_section("sec_stem.png", [0, -10.0, 0], [0, 1, 0], xz, "x", "z", "Section y = -10: printed stem dia 8 with root cone, rear wall 2.5 mm, flat back face (z -11.6)", ALL, zoom=((168, 206), (-14, 6)), size=(12, 6))
draw_section("sec_X143.png", [143.0, 0, 0], [1, 0, 0], yz, "y", "z", "Section x = 143: snap tongue with hook in the groove (both sides)", ALL, size=(10, 9))
draw_section("sec_hook.png", [143.0, 0, 0], [1, 0, 0], yz, "y", "z", "Zoom: hook (cap skirt tongue) in the tray groove, +y side", ALL, zoom=((10.5, 15), (-12, -6.5)), size=(9, 8))
draw_section("sec_Zm5p6.png", [0, 0, -5.6], [0, 0, 1], xy, "x", "y", "Plan section z = -5.6 (back cavity): jacket, cores, header, plug, bush, LED window", ALL, size=(13, 7))
draw_section("sec_Zm8p8.png", [0, 0, -8.77], [0, 0, 1], xy, "x", "y", "Plan section z = -8.77 (stem axis plane): printed stem, wrench zone, bush tube", ALL + ["wrench"], size=(13, 7))
draw_section("sec_Zp1.png", [0, 0, 1.0], [0, 0, 1], xy, "x", "y", "Plan section z = +1 (top cavity): hold-down pillars, parts, SMA", ALL, size=(13, 7))
draw_section("sec_led.png", [0, 0, 0], [0, 1, 0], xz, "x", "z", "Section y = 0 at the LED: window in the front wall and the assumed beam fan (+-60 deg, dashed)", ALL, zoom=((115, 150), (-13, 6)), size=(11, 7), extra=led_fan)

LIGHT = np.array([0.35, 0.45, 0.82])


def iso(fname, names, elev, azim, title, clip=None, shift=None, size=(9, 7)):
    fig = plt.figure(figsize=size)
    ax = fig.add_subplot(111, projection="3d")
    lo = np.array([1e9] * 3)
    hi = np.array([-1e9] * 3)
    for nm in names:
        mesh, col = parts[nm]
        m = mesh.copy()
        if shift and nm in shift:
            m.apply_translation(shift[nm])
        if clip is not None:
            m = m.slice_plane(clip[0], clip[1], cap=True)
            if m.is_empty:
                continue
        base = np.array(matplotlib.colors.to_rgb(col))
        sh = np.clip(np.abs(m.face_normals @ LIGHT), 0.3, 1.0)
        pc = Poly3DCollection(m.vertices[m.faces], linewidths=0)
        pc.set_facecolor([tuple(base * s) + (1,) for s in sh])
        ax.add_collection3d(pc)
        lo = np.minimum(lo, m.bounds[0])
        hi = np.maximum(hi, m.bounds[1])
    ax.set_xlim(lo[0], hi[0]); ax.set_ylim(lo[1], hi[1]); ax.set_zlim(lo[2], hi[2])
    ax.set_box_aspect(hi - lo)
    ax.view_init(elev=elev, azim=azim)
    ax.set_title(title)
    fig.savefig(os.path.join(png, fname), dpi=105, bbox_inches="tight")
    plt.close(fig)


HOUSING = ["tray", "cap", "bush"]
iso("iso_top.png", HOUSING + ["sma", "smaplug", "jacket"], 28, -60, "Label side (top): cap with sticker recess; rear: SMA cable, 4-wire cable in the bush, printed stem at the lower right")
iso("iso_back.png", HOUSING + ["sma", "smaplug", "jacket"], -35, -120, "Back face: flat, printed stem dia 8 along +x behind the rear wall")
iso("iso_rear.png", HOUSING + ["smaplug", "jacket"], 12, 30, "Rear view: SMA cable (centre), bush with the 4-wire cable (+y side), printed stem (-y, low)")
iso("iso_front.png", HOUSING, 15, -150, "Front: card-edge port and the wide LED window below it")
iso("iso_open.png", ["tray", "bush", "pcb", "ctop", "cbot", "j3", "plug", "led", "sma", "jacket", "wires", "smaplug"], 40, -60, "Cap removed: PCB on the ledges, header + plug, cores, bush, SMA with the cable, printed stem")
iso("iso_exploded.png", ["tray", "cap", "bush", "pcb", "ctop", "cbot", "j3", "plug", "led", "sma"], 25, -55, "Exploded: cap, PCB assembly, tray (with the stem), bush",
    shift={"cap": [0, 0, 30], "pcb": [0, 0, 14], "ctop": [0, 0, 14], "cbot": [0, 0, 14], "j3": [0, 0, 14], "plug": [0, 0, 14], "led": [0, 0, 14], "sma": [0, 0, 14], "bush": [20, 0, 0]}, size=(10, 9))
iso("iso_cut_Y0.png", ALL, 25, -50, "Assembly cut at y = 0 (the -y half is shown)", clip=([0, 0, 0], [0, 1, 0]))
iso("iso_clip.png", ["clip"], 35, -50, "Cable clip DP-M-104-A: RF ring (left, slot +y) and 4-wire ring (right, slot -y)", size=(7, 6))
print(sorted(os.listdir(png)))
