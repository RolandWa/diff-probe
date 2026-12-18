"""Quick diagnostic: lever rotation overlaps (shell/body) and Z extents of the lever, plus access path of the set-screw hole.

Usage: python -B diag_lever.py   (cwd = enclosure_v04; reads out\\lever.stl, out\\shell.stl, out\\body.stl). Read-only. Status: scratch diagnostic, untested beyond v0.4.
Constants: AX = BNC axis (12, 0) [mm]; angles in degrees about +Z.
"""
import sys
import math

import numpy as np
import trimesh

sys.path.insert(0, r"D:\Ansys_proj\Mechanical_Hardware_Database\scripts")
import assembly_sweep as asw

AX = (12.0, 0.0)
lev = trimesh.load("out/lever.stl")
shell = trimesh.load("out/shell.stl")
body = trimesh.load("out/body.stl")
print("lever bounds", lev.bounds.round(2).tolist())
# Z extents of lever as function of radius from the axis
v = lev.vertices
r = np.hypot(v[:, 0] - AX[0], v[:, 1] - AX[1])
for lo, hi in ((0, 10), (10, 15), (15, 22), (22, 40)):
    sel = (r >= lo) & (r < hi)
    if sel.any():
        print("r %2d..%2d: Z %.2f..%.2f" % (lo, hi, v[sel, 2].min(), v[sel, 2].max()))


def rot(m, deg):
    q = m.copy()
    q.apply_transform(trimesh.transformations.rotation_matrix(math.radians(deg), [0, 0, 1], [AX[0], AX[1], 0]))
    return q


for ang in range(-60, 61, 5):
    q = rot(lev, ang)
    print(ang, "shell %.2f body %.2f" % (asw.overlap_volume(q, shell), asw.overlap_volume(q, body)))
