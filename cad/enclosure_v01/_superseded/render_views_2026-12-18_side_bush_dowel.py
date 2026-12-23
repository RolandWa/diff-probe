"""render_views.py - section and 3D preview images of the diff-probe enclosure v0.1 (matplotlib, flat shading).

USAGE
    cd ...\\diff-probe\\cad\\enclosure_v01 ; python -B render_views.py [out_dir] [png_dir]        (defaults: out, renders; Python 3.12, numpy, trimesh, matplotlib)
    Reads out\\*.stl (assembly pose, my frame: x = KiCad X, y = 98 - KiCad Y, z up from the F.Cu surface) written by diffprobe_enclosure_builder.py and writes PNG files into png_dir:
      sec_Y0.png        section y = 0 (x-z): front port, LED, header + plug, SMA, stem boss and dowel, label recess
      sec_X185.png    section x = 143.5 (y-z): stem boss, dowel, PCB on the ledges, hold-down pillars region
      sec_X143.png      section x = 141 (y-z): snap tongue, hook and groove (+y side); zoom sec_hook.png
      sec_X155.png    section x = 153.7 (y-z): cable bush in the side wall; zoom sec_bush.png
      sec_Zm5p6.png     plan section z = -5.6 (back cavity): jacket, loose cores, header, plug, bush, boss, LED windows
      sec_Zp1.png       plan section z = +1 (top cavity): hold-down pillars, parts, SMA
      sec_Ym7p5.png     section y = -7.5 (x-z): LED window slot and light path
      iso_*.png         3D views (top/label, back with dowel, front with port and LED windows, open without cap, exploded)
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


parts = {"tray": (L("tray"), "#e8e8e8"), "cap": (L("cap"), "#d6e4f0"), "bush": (L("bush"), "#f0c070"), "dowel": (L("dowel"), "#707070"),
         "pcb": (L("ref_pcb"), "#2e8b57"), "ctop": (L("ref_comp_top"), "#222222"), "cbot": (L("ref_comp_bot"), "#444444"), "j3": (L("ref_j3"), "#8a2be2"),
         "plug": (L("ref_plug"), "#cc3333"), "led": (L("ref_led"), "#ffd700"), "sma": (L("ref_sma"), "#b08d57"), "jacket": (L("jacket"), "#aa5500"), "wires": (L("wires"), "#ff8800"),
         "nut": (L("ref_nut"), "#888888")}
ALL = ["tray", "cap", "bush", "dowel", "pcb", "ctop", "cbot", "j3", "plug", "led", "sma", "jacket", "wires"]


def section_polys(mesh, origin, normal, to2d):
    sec = mesh.section(plane_origin=origin, plane_normal=normal)
    if sec is None:
        return []
    return [np.array([to2d(p) for p in seg]) for seg in sec.discrete]


def draw_section(fname, origin, normal, to2d, xl, yl, title, names, zoom=None, size=(12, 7)):
    fig, ax = plt.subplots(figsize=size)
    for nm in names:
        mesh, col = parts[nm]
        for poly in section_polys(mesh, origin, normal, to2d):
            ax.add_patch(MplPoly(poly, closed=True, facecolor=col, edgecolor="k", lw=0.5, alpha=0.9))
    ax.set_aspect("equal")
    ax.set_xlabel(xl)
    ax.set_ylabel(yl)
    ax.set_title(title)
    ax.grid(True, lw=0.3)
    if zoom:
        ax.set_xlim(*zoom[0])
        ax.set_ylim(*zoom[1])
    else:
        allp = np.vstack([np.array([to2d(v) for v in parts[n][0].vertices[::5]]) for n in names if n not in ("jacket",)])
        ax.set_xlim(allp[:, 0].min() - 2, allp[:, 0].max() + 2)
        ax.set_ylim(allp[:, 1].min() - 2, allp[:, 1].max() + 2)
    fig.savefig(os.path.join(png, fname), dpi=105, bbox_inches="tight")
    plt.close(fig)


xz = lambda p: (p[0], p[2])  # noqa: E731
yz = lambda p: (p[1], p[2])  # noqa: E731
xy = lambda p: (p[0], p[1])  # noqa: E731
draw_section("sec_Y0.png", [0, 0, 0], [0, 1, 0], xz, "x", "z", "Section y = 0: port, LED, header + plug, SMA, stem boss + dowel, label recess", ALL)
draw_section("sec_X185.png", [185.0, 0, 0], [1, 0, 0], yz, "y", "z", "Section x = 185: rear tail with the stem dowel (behind the rear wall)", ALL, size=(10, 9))
draw_section("sec_X143.png", [143.0, 0, 0], [1, 0, 0], yz, "y", "z", "Section x = 143: snap tongue with hook in the groove (both sides)", ALL, size=(10, 9))
draw_section("sec_hook.png", [143.0, 0, 0], [1, 0, 0], yz, "y", "z", "Zoom: hook (cap skirt tongue) in the tray groove, +y side", ALL, zoom=((10.5, 15), (-12, -6.5)), size=(9, 8))
draw_section("sec_X155.png", [155.0, 0, 0], [1, 0, 0], yz, "y", "z", "Section x = 155: cable bush in the +y side wall, tube inside, relief outside", ALL, size=(10, 9))
draw_section("sec_bush.png", [155.0, 0, 0], [1, 0, 0], yz, "y", "z", "Zoom: cable bush (collar in the countersink, barbs behind the wall, skirt slot)", ALL, zoom=((0, 26), (-11.5, 0)), size=(12, 6))
draw_section("sec_Zm5p6.png", [0, 0, -5.6], [0, 0, 1], xy, "x", "y", "Plan section z = -5.6 (back cavity): jacket, loose cores, header, plug, bush, boss, LED windows", ALL, size=(13, 7))
draw_section("sec_Zp1.png", [0, 0, 1.0], [0, 0, 1], xy, "x", "y", "Plan section z = +1 (top cavity): hold-down pillars, parts, SMA", ALL, size=(13, 7))
draw_section("sec_Ym7p5.png", [0, 3.0, 0], [0, 1, 0], xz, "x", "z", "Section y = 0 low part: LED window slot (front wall at the left) and the free light path", ALL, zoom=((120, 145), (-12, 6)), size=(11, 7))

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


HOUSING = ["tray", "cap", "bush", "dowel"]
iso("iso_top.png", HOUSING + ["sma"], 28, -60, "Label side (top): cap with sticker recess, SMA at the right, cable bush on the +y side")
iso("iso_back.png", HOUSING + ["sma"], -35, -120, "Back face with the dowel stem (8 mm), flat back")
iso("iso_front.png", HOUSING, 15, -150, "Front: card-edge port and the wide LED window below it")
iso("iso_open.png", ["tray", "bush", "dowel", "pcb", "ctop", "cbot", "j3", "plug", "led", "sma", "jacket", "wires"], 40, -60, "Cap removed: PCB on the ledges, header, plug, cores, bush, stem boss")
iso("iso_exploded.png", ["tray", "cap", "bush", "dowel", "pcb", "ctop", "cbot", "j3", "plug", "led", "sma"], 25, -55, "Exploded: cap, PCB assembly, tray, bush, dowel",
    shift={"cap": [0, 0, 30], "pcb": [0, 0, 14], "ctop": [0, 0, 14], "cbot": [0, 0, 14], "j3": [0, 0, 14], "plug": [0, 0, 14], "led": [0, 0, 14], "sma": [0, 0, 14], "bush": [0, 22, 0], "dowel": [0, 0, -30]}, size=(10, 9))
iso("iso_cut_Y0.png", ALL, 25, -50, "Assembly cut at y = 0 (the -y half is shown)", clip=([0, 0, 0], [0, 1, 0]))
print(sorted(os.listdir(png)))
