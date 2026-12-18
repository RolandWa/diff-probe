"""render_views.py - preview images of the AutoProbe enclosure v0.4 (sections and 3D views, matplotlib).

Usage: python -B render_views.py <out_dir> <png_dir>
    Example (cwd = enclosure_v04): python -B render_views.py out renders
Reads the STL files written by autoprobe_enclosure_builder.py (body, shell, lever, pin, bush, fx_base, ref_*) and writes into <png_dir>:
  sec_Y15p75.png  section through the screw ears (head recess, screw, heat-set insert)
  sec_Y0.png      section through the BNC axis (plug, bend relief, PCB, needles); scope face at the bottom
  sec_X1.png      section at X = 1.0 (plane of the PCB and the needle strip)
  sec_Z8p5.png    section at Z = 8.5 through the lever ring and the M2 set screw
  sec_Z*.png      cross-sections of the shell
  iso_*.png       3D views of the printed parts, the assembly cut and the soldering fixture
Units mm, STL frame. Read-only except the PNG files. Status: scratch visualisation, verified by viewing the PNGs (2026-12-18).
Constants: dpi 105 and figure sizes are display choices only; LIGHT is the light direction for flat shading.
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

out, png = sys.argv[1], sys.argv[2]
os.makedirs(png, exist_ok=True)
L = lambda n: trimesh.load(os.path.join(out, n + ".stl"))  # noqa: E731


def clip_z(mesh, z_max):
    """The ready-made lead is 457 mm long: show only the part below z_max (mm) so the views stay readable."""
    return mesh.slice_plane([0, 0, z_max], [0, 0, -1], cap=True)


parts = {"shell": (L("shell"), "#b8bec6"), "body": (L("body"), "#9aa3ad"), "lever": (L("lever"), "#c0392b"), "pin": (L("pin"), "#e08a00"),
         "pcb": (L("ref_pcb"), "#2e8b57"), "j3": (L("ref_j3"), "#222222"), "j3plug": (L("ref_j3plug"), "#444444"), "u1": (L("ref_u1"), "#222222"),
         "needles": (L("ref_needles"), "#d4af37"), "plug": (L("ref_plug"), "#808080"), "coax": (clip_z(L("ref_coax"), 95.0), "#333333"), "ffc": (L("ref_ffc"), "#aa5500"),
         "bush": (L("bush"), "#f2f2f2"), "screws": (L("ref_screws"), "#d62728"), "inserts": (L("ref_inserts"), "#1f77b4"),
         "setscrew": (L("ref_setscrew"), "#ff00ff"), "fx_base": (L("fx_base"), "#6c7a89")}


def section_polys(mesh, origin, normal, to2d):
    """Polygons (list of Nx2 arrays) of the section of mesh by a plane; to2d maps 3D points to the 2D view."""
    sec = mesh.section(plane_origin=origin, plane_normal=normal)
    if sec is None:
        return []
    return [np.array([to2d(p) for p in seg]) for seg in sec.discrete]


def draw_section(fname, origin, normal, to2d, xl, yl, title, names, zoom=None):
    fig, ax = plt.subplots(figsize=(11, 8))
    for nm in names:
        mesh, col = parts[nm]
        for poly in section_polys(mesh, origin, normal, to2d):
            ax.add_patch(MplPoly(poly, closed=True, facecolor=col, edgecolor="k", lw=0.5, alpha=0.9 if nm in ("shell", "body") else 0.8))
    ax.set_aspect("equal")
    ax.set_xlabel(xl)
    ax.set_ylabel(yl)
    ax.set_title(title)
    ax.grid(True, lw=0.3)
    allp = np.vstack([np.array([to2d(v) for v in parts[n][0].vertices[::7]]) for n in names])
    ax.set_xlim(*(zoom[0] if zoom else (allp[:, 0].min() - 2, allp[:, 0].max() + 2)))
    ax.set_ylim(*(zoom[1] if zoom else (allp[:, 1].min() - 2, allp[:, 1].max() + 2)))
    fig.savefig(os.path.join(png, fname), dpi=105, bbox_inches="tight")
    plt.close(fig)


ALL = ["shell", "body", "lever", "pin", "pcb", "j3", "j3plug", "u1", "needles", "plug", "coax", "ffc", "bush", "screws", "inserts", "setscrew"]
draw_section("sec_Y15p75.png", [0, 15.75, 0], [0, 1, 0], lambda p: (p[0], p[2]), "X", "Z", "Section Y = 15.75 (screw: head recess, shank, insert)", ALL)
draw_section("sec_Y0.png", [0, 0, 0], [0, 1, 0], lambda p: (p[0], p[2]), "X", "Z", "Section Y = 0 (BNC axis, bend relief); scope face at the bottom", ALL)
draw_section("sec_X1.png", [1.0, 0, 0], [1, 0, 0], lambda p: (p[1], p[2]), "Y", "Z", "Section X = 1.0 (plane of the PCB and the needle strip)", ALL)
draw_section("sec_Z8p5.png", [0, 0, 8.5], [0, 0, 1], lambda p: (p[0], p[1]), "X", "Y", "Section Z = 8.5: lever ring, plug nut and the M2 set screw (pink, lower right)", ALL,
             zoom=((-4, 36), (-24, 24)))
for z in (6, 17.3, 31, 45, 66):
    draw_section(f"sec_Z{z}.png", [0, 0, z], [0, 0, 1], lambda p: (p[0], p[1]), "X", "Y", f"Section Z = {z}", ALL)

LIGHT = np.array([0.35, 0.45, 0.82])


def iso(fname, names, elev, azim, title, clip=None):
    fig = plt.figure(figsize=(8.5, 8.5))
    ax = fig.add_subplot(111, projection="3d")
    lo = np.array([1e9] * 3)
    hi = np.array([-1e9] * 3)
    for nm in names:
        mesh, col = parts[nm]
        m = mesh
        if clip is not None:
            m = mesh.slice_plane(clip[0], clip[1], cap=True)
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
    ax.set_xlabel("X"); ax.set_ylabel("Y"); ax.set_zlabel("Z")
    ax.set_title(title)
    fig.savefig(os.path.join(png, fname), dpi=105, bbox_inches="tight")
    plt.close(fig)


PRINTED = ["shell", "body", "lever", "pin"]
iso("iso_rear_flat.png", PRINTED, 22, 215, "Printed parts, from the rear and the flat (debug opening, pin head) side")
iso("iso_rear_round.png", PRINTED, 22, -35, "Printed parts, from the rear and the round (label) side")
iso("iso_front.png", PRINTED + ["needles"], -28, 160, "Front (scope side) with needles")
iso("iso_setscrew.png", ["body", "lever", "plug", "setscrew", "screws"], 35, 300, "Body, lever, plug and the M2 set screw (shell hidden)")
iso("iso_cut_Y0.png", ALL, 25, -50, "Assembly cut at Y = 0 (the +Y half is shown)", clip=([0, 0, 0], [0, -1, 0]))
iso("iso_inside.png", ["pcb", "j3", "j3plug", "u1", "needles", "plug", "coax", "ffc", "body", "lever", "bush", "screws", "inserts", "pin"], 25, -40, "Inside without the shell")
iso("iso_label_side.png", PRINTED, 20, 130, "Round-side wall with the label recess, rear wall and bend relief")
iso("iso_fixture.png", ["fx_base", "pcb", "u1", "j3", "needles"], 40, -60, "Soldering fixture (one part, no lid) with PCB and uncompressed needles; tip wall at the front (X up)")
iso("iso_lever.png", ["lever"], 25, 35, "Lever with the oval handle post, paddle and rounded edges")
iso("iso_bush.png", ["bush"], 20, 30, "Snap-in cable bush: collar and cone above, barbed tongues below")
print(sorted(os.listdir(png)))
