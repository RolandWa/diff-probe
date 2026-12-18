"""Plot cross-sections of AutoProbePartsV24.stl at given Z levels and list circular holes.

Usage: python stl_slices.py <stl_path> <out_png> <z1,z2,...>
For each Z plane the section outline (all components) is drawn and every closed inner loop
that is approximately circular is reported with centre (X,Y) and diameter in mm.
Status: untested scratch analysis (2026-12-18).
"""
import sys
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

stl, out_png = sys.argv[1], sys.argv[2]
zs = [float(v) for v in sys.argv[3].split(",")]
mesh = trimesh.load(stl, force="mesh")
cols = 4
rows = int(np.ceil(len(zs) / cols))
fig, axes = plt.subplots(rows, cols, figsize=(4.5 * cols, 4.5 * rows))
axes = np.atleast_1d(axes).ravel()
for ax, z in zip(axes, zs):
    sec = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    ax.set_title(f"Z={z}")
    ax.set_aspect("equal")
    ax.set_xlim(-18, 35); ax.set_ylim(-24, 24)
    ax.grid(True, lw=0.3)
    if sec is None:
        continue
    p2, _ = sec.to_2D(to_2D=np.eye(4))
    for ent in p2.discrete:
        ax.plot(ent[:, 0], ent[:, 1], lw=0.8)
        # circle test: loop whose radius spread is small
        c = ent.mean(axis=0)
        r = np.linalg.norm(ent - c, axis=1)
        if len(ent) > 12 and r.std() / max(r.mean(), 1e-9) < 0.03 and r.mean() < 12:
            print(f"Z={z}: circle centre=({c[0]:.2f},{c[1]:.2f}) d={2 * r.mean():.2f}")
fig.tight_layout()
fig.savefig(out_png, dpi=90)
print("saved", out_png)
