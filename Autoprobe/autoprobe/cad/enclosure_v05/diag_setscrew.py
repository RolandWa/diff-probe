"""Diagnostic: access path of the lever set-screw hole (radial hole dia 2.0 at Z 8.5, angle 319 deg, found by cad\\analysis\\lever_ring_holes.py).

Usage: python -B diag_setscrew.py   (cwd = enclosure_v04; reads out\\body.stl and out\\shell.stl). Read-only; scratch diagnostic.
For each lever angle (-45..45 step 5) the hole axis direction is rotated about the BNC axis and rays (centre + 4 offsets of +-0.5 mm in Z and
tangent) are cast outward from r = 9.75 mm; the first hit distance with body / shell is printed (inf = free).
Constants: AX (12, 0) BNC axis [mm]; HOLE_ANG 319 deg and HOLE_Z 8.5 mm from lever_ring_holes.py (resolution 2 deg / 0.1 mm).
"""
import math
import sys

import numpy as np
import trimesh

AX = np.array([12.0, 0.0])
HOLE_ANG, HOLE_Z = 319.0, 8.5
body = trimesh.load("out/body.stl")
shell = trimesh.load("out/shell.stl")
for ang in range(-45, 46, 5):
    a = math.radians(HOLE_ANG + ang)
    d = np.array([math.cos(a), math.sin(a), 0.0])
    t = np.array([-math.sin(a), math.cos(a), 0.0])
    res = []
    for m, nm in ((body, "body"), (shell, "shell")):
        hits = []
        for dz, dt in ((0, 0), (0.5, 0), (-0.5, 0), (0, 0.5), (0, -0.5)):
            o = np.array([AX[0] + 9.75 * d[0], AX[1] + 9.75 * d[1], HOLE_Z + dz]) + dt * t
            loc, idx, _ = m.ray.intersects_location([o], [d])
            hits.append(min(np.linalg.norm(l - o) for l in loc) if len(loc) else float("inf"))
        res.append("%s %s" % (nm, " ".join("%5.1f" % h for h in hits)))
    print("lever %+3d deg:  " % ang + "   |   ".join(res))
