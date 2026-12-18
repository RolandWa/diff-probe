"""Cross-section survey of the AutoProbe lever (arm, handle post, ring) for the strength check and the rounding of its corners.

Usage: python -B lever_sections.py [lever.stl]     (default ..\\enclosure_v04\\out\\lever.stl; mm, STL frame, BNC axis at (12, 0), Z = plug axis)
Prints, for horizontal planes (Z) and for planes across the arm (X), the section area and bounding box of the outer polygon, so that the load path
(ring -> arm -> handle post) can be read off. Read-only. Status: scratch survey (2026-12-18).
"""
import sys

import numpy as np
import shapely.geometry as sg
import trimesh

path = sys.argv[1] if len(sys.argv) > 1 else r"..\enclosure_v04\out\lever.stl"
m = trimesh.load(path)
print("bounds", m.bounds.round(2).tolist(), "volume %.0f mm3" % m.volume)


def poly(section):
    ps = [sg.Polygon(p) for p in section.discrete if len(p) > 2]
    ps.sort(key=lambda p: -p.area)
    out = ps[0]
    for p in ps[1:]:
        out = out.symmetric_difference(p)
    return out


for z in (6.5, 8.5, 10.5, 11.5, 13, 16, 20, 22.5):
    s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if s is None:
        print("Z %.1f: empty" % z)
        continue
    p = poly(s)
    parts = list(p.geoms) if hasattr(p, "geoms") else [p]
    print("Z %.1f: %s" % (z, "; ".join("area %.0f x %.1f..%.1f y %.1f..%.1f" % ((q.area,) + (q.bounds[0], q.bounds[2], q.bounds[1], q.bounds[3])) for q in parts if q.area > 1)))
for x in (20, 24, 28, 30, 32):
    s = m.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0])
    if s is None:
        print("X %d: empty" % x)
        continue
    p = poly(s)
    print("X %d: area %.0f y %.1f..%.1f z %.1f..%.1f" % (x, p.area, p.bounds[0], p.bounds[2], p.bounds[1], p.bounds[3]))
