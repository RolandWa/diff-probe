"""render_views.py - section and 3D preview images of the diff-probe enclosure v0.3 (short rounded housing, SMA plug outside, rear slot, stem) (matplotlib, flat shading).

USAGE
    cd ...\\diff-probe\\cad\\enclosure_v03 ; python -B render_views.py [out_dir] [png_dir]        (defaults: out, renders; Python 3.12, numpy, trimesh, matplotlib)
    Reads out\\*.stl (assembly pose, my frame: x = KiCad X, y = 98 - KiCad Y, z up from the F.Cu surface; front = -x, rear = +x) written by diffprobe_enclosure_builder.py and writes PNG files into png_dir:
      sec_Y0.png / sec_Y0_front.png   section y = 0 (x-z): whole housing + outside SMA plug; front end (nose, notch, slit, LED)
      sec_Y6_front.png         section y = 6 (x-z) through a wing: stop block in front of the board shoulder, slit pocket, cap front wall
      sec_Zm0p8_front.png      plan section z = -0.8 (board mid plane) at the front: exposed nose, wings, notch, R1 / R2
      sec_Zm5p6.png / sec_Z0_rear.png   plan sections z = -5.6 (back cavity, LiYY) and z = 0 (SMA axis, rear)
      sec_X150.png / sec_X176.png / sec_X181.png / sec_X186.png   cross-sections: x = 150 (rounded section, tongue), x = 176.8 (rear wall: slot, neck, LiYY), x = 181 (nut + wrench), x = 186 (stem)
      iso_*.png                3D views (top, front, rear, back, open without cap, exploded, cut)
      cap_top_marks.png / cap_top_marks_plan.png   cap top, front part, with the raised IN + / IN - marks (oblique and plan view)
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


parts = {"tray": (L("tray"), "#e8e8e8"), "cap": (L("cap"), "#d6e4f0"),
         "pcb": (L("ref_pcb"), "#2e8b57"), "ctop": (L("ref_comp_top"), "#222222"), "cbot": (L("ref_comp_bot"), "#444444"), "j3": (L("ref_j3"), "#8a2be2"),
         "plug": (L("ref_plug"), "#cc3333"), "led": (L("ref_led"), "#ffd700"), "sma": (L("ref_sma"), "#b08d57"), "jacket": (L("jacket"), "#aa5500"), "wires": (L("wires"), "#ff8800"),
         "smaplug": (L("ref_smaplug"), "#9090c0"), "wrench": (L("ref_wrench"), "#5577aa"), "j1": (L("ref_j1"), "#ffd54f")}
for _k in ("smaplug", "jacket"):      # cables are long: cut at x = 215 for display only
    parts[_k] = (parts[_k][0].slice_plane([215.0, 0, 0], [-1, 0, 0], cap=True), parts[_k][1])
# the raised marks (faces above z 4.6 in front of the sticker recess) get their own colour for the cap-top renders (display only; faces of the real cap mesh)
_cap = parts["cap"][0]
_fc = _cap.triangles_center
_sel = (_fc[:, 2] > 4.6) & (_fc[:, 0] < 139.5) & (np.abs(_fc[:, 1]) < 4.6)
parts["marks"] = (trimesh.Trimesh(_cap.vertices, _cap.faces[_sel], process=False), "#d2691e")
ALL = ["tray", "cap", "pcb", "ctop", "cbot", "j3", "plug", "led", "sma", "jacket", "wires", "smaplug", "j1"]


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
    ax.set_title(title, fontsize=9)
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
draw_section("sec_Y0.png", [0, 0, 0], [0, 1, 0], xz, "x", "z", "Section y = 0: housing x 128.35 .. 177.75; nose and J1 pads exposed at the front; SMA plug + nut OUTSIDE the rear wall; LiYY in the rear slot", ALL, zoom=((120, 220), (-14, 8)), size=(18, 5))
draw_section("sec_Y0_front.png", [0, 0, 0], [0, 1, 0], xz, "x", "z", "Section y = 0, front: nose and J1 pads exposed, R1/R2 in the notch, cap front wall above the slit, open below the board (LED beam)", ALL, zoom=((122, 150), (-13, 8)), size=(13, 7))
draw_section("sec_Y6_front.png", [0, 6.0, 0], [0, 1, 0], xz, "x", "z", "Section y = +6 (wing): block in front of the board shoulder (x 129.85), slit pocket, cap front wall", ALL, zoom=((122, 150), (-13, 8)), size=(13, 7))
draw_section("sec_Zm0p8_front.png", [0, 0, -0.8], [0, 0, 1], xy, "x", "y", "Plan section z = -0.8 (board mid plane), front: exposed nose, wings in front of the board shoulders, notch round R1 / R2", ALL, zoom=((122, 142), (-16, 16)), size=(12, 9))
draw_section("sec_Zm5p6.png", [0, 0, -5.6], [0, 0, 1], xy, "x", "y", "Plan section z = -5.6 (back cavity): J3 header + plug, LiYY jacket, stops, rear slot", ALL, zoom=((120, 200), (-17, 17)), size=(16, 6))
draw_section("sec_Z0_rear.png", [0, 0, 0.0], [0, 0, 1], xy, "x", "y", "Plan section z = 0 (SMA axis), rear: J4 jack, neck through the slot, lead's SMA plug (hex + sleeve) outside, stem", ALL, zoom=((160, 215), (-16, 16)), size=(14, 6))
draw_section("sec_X150.png", [150.0, 0, 0], [1, 0, 0], yz, "y", "z", "Section x = 150: rounded section (R5 top / R4 back), cap shell with tongue, tray lower body and wall, PCB on the ledges", ALL, zoom=((-17, 17), (-13, 8)), size=(9, 6))
draw_section("sec_X176.png", [176.8, 0, 0], [1, 0, 0], yz, "y", "z", "Section x = 176.8 (rear wall): slot with the SMA neck (wide part) and the LiYY (narrow part with saddle), cap tab above", ALL, zoom=((-17, 17), (-13, 8)), size=(9, 6))
draw_section("sec_X181.png", [181.0, 0, 0], [1, 0, 0], yz, "y", "z", "Section x = 181: SMA plug nut (corners 4.62), 8 mm wrench from above, LiYY below the nut, stem", ALL + ["wrench"], zoom=((-17, 17), (-13, 20)), size=(9, 8))
draw_section("sec_X186.png", [186.0, 0, 0], [1, 0, 0], yz, "y", "z", "Section x = 186: printed stem dia 8 (lower arc flat), plug nut, LiYY", ALL, zoom=((-17, 17), (-13, 8)), size=(9, 6))

LIGHT = np.array([0.35, 0.45, 0.82])


def iso(fname, names, elev, azim, title, clip=None, shift=None, size=(11, 7), xr=None):
    """xr = (x_min, x_max): show only that x range (cut with caps)."""
    fig = plt.figure(figsize=size)
    ax = fig.add_subplot(111, projection="3d")
    lo = np.array([1e9] * 3)
    hi = np.array([-1e9] * 3)
    tris, cols = [], []                    # ONE collection for all parts: faces are depth-sorted together (separate collections are sorted by their centre only and hide each other wrongly)
    for nm in names:
        mesh, col = parts[nm]
        m = mesh.copy()
        if shift and nm in shift:
            m.apply_translation(shift[nm])
        if clip is not None:
            m = m.slice_plane(clip[0], clip[1], cap=True)
            if m.is_empty:
                continue
        if xr is not None:
            m = m.slice_plane([xr[0], 0, 0], [1, 0, 0], cap=True)
            if not m.is_empty:
                m = m.slice_plane([xr[1], 0, 0], [-1, 0, 0], cap=True)
            if m.is_empty:
                continue
        base = np.array(matplotlib.colors.to_rgb(col))
        sh = np.clip(np.abs(m.face_normals @ LIGHT), 0.3, 1.0)
        tris.append(m.vertices[m.faces])
        cols += [tuple(base * s) + (1,) for s in sh]
        lo = np.minimum(lo, m.bounds[0])
        hi = np.maximum(hi, m.bounds[1])
    pc = Poly3DCollection(np.concatenate(tris), linewidths=0)
    pc.set_facecolor(cols)
    ax.add_collection3d(pc)
    ax.set_xlim(lo[0], hi[0]); ax.set_ylim(lo[1], hi[1]); ax.set_zlim(lo[2], hi[2])
    ax.set_box_aspect(hi - lo)
    ax.view_init(elev=elev, azim=azim)
    ax.set_title(title, fontsize=9)
    fig.savefig(os.path.join(png, fname), dpi=105, bbox_inches="tight")
    plt.close(fig)


HOUSING = ["tray", "cap"]
iso("iso_top.png", HOUSING + ["pcb", "j1", "jacket", "smaplug"], 28, -60, "Label side: rounded cap with sticker recess; the J1 nose sticks out of the front; SMA plug and LiYY outside the rear wall; stem at the lower rear")
iso("iso_front.png", HOUSING + ["pcb", "j1"], 22, -145, "Front end: PCB nose with the J1 pads completely exposed; plastic ends at the resistors (wings, centre notch); open below the board", xr=(120, 165), size=(11, 8))
iso("iso_rear.png", HOUSING + ["jacket", "smaplug", "wrench"], 14, 30, "Rear end: SMA plug screwed onto the jack outside the wall, LiYY leaves through the slot below it, stem at the lower left", xr=(170, 215), size=(11, 8))
iso("iso_back.png", HOUSING, -35, -120, "Back face: rounded, flat bed face, printed stem along +x behind the rear wall")
iso("iso_open.png", ["tray", "pcb", "ctop", "cbot", "j3", "plug", "led", "sma", "jacket", "wires", "j1"], 62, -75, "Cap removed: PCB on the ledges, neck in the wide slot, LiYY in the saddle (narrow slot)", xr=(120, 200), size=(14, 8))
iso("iso_exploded.png", ["tray", "cap", "pcb", "ctop", "cbot", "j3", "plug", "led", "sma", "j1", "jacket", "wires", "smaplug"], 25, -55, "Exploded: cap, PCB assembly with J3 plug and LiYY, tray (with the stem), SMA plug",
    shift={"cap": [0, 0, 30], "pcb": [0, 0, 14], "ctop": [0, 0, 14], "cbot": [0, 0, 14], "j3": [0, 0, 14], "plug": [0, 0, 14], "led": [0, 0, 14], "sma": [0, 0, 14], "j1": [0, 0, 14], "wires": [0, 0, 14], "jacket": [0, 0, 14],
           "smaplug": [20, 0, 14]}, size=(14, 8))
iso("iso_cut_Y0.png", ALL, 25, -50, "Assembly cut at y = 0 (the -y half is shown)", clip=([0, 0, 0], [0, 1, 0]), size=(14, 7))
iso("cap_top_marks.png", ["cap", "pcb", "j1", "marks"], 62, -90, "Cap top, front part (x 126 .. 150): raised marks IN + (y +, Pad_P side) and IN - (y -, Pad_N side), 0.6 mm high, behind the exposed J1 nose; sticker recess at x 140 .. 172", xr=(126, 150), size=(13, 6))
iso("cap_top_marks_plan.png", ["cap", "pcb", "j1", "marks"], 90, -90, "Cap top, plan view (x right, y up): IN + over the Pad_P side (y +1.27 pad), IN - over the Pad_N side (y -1.27 pad)", xr=(126, 150), size=(13, 7))
print(sorted(os.listdir(png)))
