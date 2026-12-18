"""Find radial holes (screw sockets) in the ring of the original AutoProbe lever.

Purpose
    The user asked whether the lever already contains a socket for a set screw that
    locks it to the BNC plug. The script samples the lever mesh on a cylinder of radius
    R_SAMPLE around the BNC axis and prints every connected void region in the
    (angle, Z) map, i.e. every radial hole through the ring wall.

Usage
    python -B lever_ring_holes.py [lever.stl]
    Default input: ..\\enclosure_v04\\out\\lever.stl (lever copied unchanged from AutoProbePartsV24.stl).
    Needs: trimesh, numpy, scipy (scipy.ndimage for the region labelling).

Parameters / constants
    AXIS_X, AXIS_Y  [mm]  BNC axis in the STL frame (12, 0); measured from the bore, see ENCLOSURE_REQUIREMENTS.md.
    R_SAMPLE        [mm]  sampling radius, middle of the ring wall (r 7.5 .. 9.75 -> 8.6).
    DZ              [mm]  Z step of the map (0.1).
    DTHETA          [deg] angle step of the map (2).

Example
    python -B lever_ring_holes.py
    Prints the ring Z range and one line per void region (Z range, angle range, size, equivalent diameter).

Method: point-in-mesh test (ray parity via trimesh.contains) on the sampling cylinder,
    connected-component labelling of the empty cells (angle axis is periodic).
Status: untested beyond the AutoProbe lever (2026-12-18). Read-only; changes nothing.
"""
import sys

import numpy as np
import trimesh
from scipy import ndimage

AXIS_X, AXIS_Y = 12.0, 0.0  # BNC axis in the STL frame [mm]
R_SAMPLE = 8.6              # sampling radius inside the ring wall [mm]
DZ = 0.1                    # Z step [mm]
DTHETA = 2.0                # angle step [deg]

path = sys.argv[1] if len(sys.argv) > 1 else r"..\enclosure_v04\out\lever.stl"
m = trimesh.load(path)
print("lever bounds Z %.2f..%.2f" % (m.bounds[0][2], m.bounds[1][2]))
zs = np.arange(m.bounds[0][2] + 0.05, m.bounds[1][2], DZ)
th = np.deg2rad(np.arange(0, 360, DTHETA))
zz, tt = np.meshgrid(zs, th, indexing="ij")
pts = np.column_stack([AXIS_X + R_SAMPLE * np.cos(tt).ravel(), AXIS_Y + R_SAMPLE * np.sin(tt).ravel(), zz.ravel()])
inside = m.contains(pts).reshape(zz.shape)

# ring Z range = Z rows where most of the circumference is solid
fill = inside.mean(axis=1)
ring = np.where(fill > 0.5)[0]
print("ring rows with >50 %% solid circumference: Z %.2f..%.2f" % (zs[ring[0]], zs[ring[-1]]))
r0, r1 = ring[0], ring[-1] + 1
sub = ~inside[r0:r1]
lab, n = ndimage.label(np.pad(sub, ((0, 0), (0, 0)), mode="constant"))
# merge labels across the periodic angle seam
for i in range(lab.shape[0]):
    a, b = lab[i, 0], lab[i, -1]
    if a and b and a != b:
        lab[lab == b] = a
for k in sorted(set(lab.ravel()) - {0}):
    zi, ai = np.where(lab == k)
    dz = (zi.max() - zi.min() + 1) * DZ
    da = (ai.max() - ai.min() + 1) * DTHETA
    chord = np.deg2rad(da) * R_SAMPLE
    print("void: Z %.2f..%.2f (height %.2f mm), angle %d..%d deg (arc %.2f mm), cells %d"
          % (zs[r0 + zi.min()], zs[r0 + zi.max()], dz, ai.min() * DTHETA, ai.max() * DTHETA, chord, len(zi)))
