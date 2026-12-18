"""Render AutoProbePartsV24.stl components from several viewpoints (matplotlib, painter's algorithm).

Usage: python stl_render.py <stl_path> <out_dir>
Writes PNG views into <out_dir>. Colors: one per connected component. Units mm.
Status: untested scratch visualisation (2026-12-18).
"""
import sys
import os
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

stl, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
mesh = trimesh.load(stl, force="mesh")
mesh.merge_vertices()
parts = sorted(mesh.split(only_watertight=False), key=lambda p: p.bounds[0][2])
colors = ["#8a8f98", "#5f7fbf", "#c0392b", "#7fae5f"]  # front flange, body, lever(?), rear cover
names = ["part0 flange z-15..-5", "part1 body z-4..9", "part2 lever? x3..33", "part3 rear z14..43"]
# sort order by min Z: flange(-15), body(-4), lever(6), rear(14)

views = {
    "front_-z": (-90 + 0, 0),   # looking along +Z from the scope side? set via elev/azim below
    "iso_a": (25, 35),
    "iso_b": (25, 215),
    "side_x": (0, 0),
    "top_y": (90, -90),
    "front_z": (0, -90),
}
for vname, (elev, azim) in views.items():
    fig = plt.figure(figsize=(7, 7))
    ax = fig.add_subplot(111, projection="3d")
    for p, c in zip(parts, colors):
        tris = p.vertices[p.faces]
        pc = Poly3DCollection(tris, facecolor=c, edgecolor="none", alpha=1.0, linewidths=0)
        # simple shading by face normal
        n = p.face_normals
        light = np.array([0.3, 0.4, 0.85])
        sh = np.clip(n @ light, 0.25, 1.0)
        pc.set_facecolor([(*matplotlib.colors.to_rgb(c) * 1, 1) if False else tuple(np.array(matplotlib.colors.to_rgb(c)) * s) + (1,) for s in sh])
        ax.add_collection3d(pc)
    b = mesh.bounds
    ax.set_xlim(b[0][0], b[1][0]); ax.set_ylim(b[0][1], b[1][1]); ax.set_zlim(b[0][2], b[1][2])
    ax.set_box_aspect(b[1] - b[0])
    ax.view_init(elev=elev, azim=azim)
    ax.set_xlabel("X"); ax.set_ylabel("Y"); ax.set_zlabel("Z")
    ax.set_title(vname + f" elev={elev} azim={azim}")
    fig.savefig(os.path.join(out, f"view_{vname}.png"), dpi=110)
    plt.close(fig)
print("done", os.listdir(out))
