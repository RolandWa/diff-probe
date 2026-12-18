"""Split AutoProbePartsV24.stl into connected components and list their bounding boxes.

Usage: python stl_components.py <stl_path>
Read-only analysis (no files written). Status: untested scratch analysis (2026-12-18).
Units: mm, as in the STL (OpenSCAD export).
"""
import sys
import numpy as np
import trimesh

mesh = trimesh.load(sys.argv[1], force="mesh")
print("watertight:", mesh.is_watertight, "faces:", len(mesh.faces), "volume mm3:", round(mesh.volume, 1))
# Merge vertices so connectivity is computed on shared vertices
mesh.merge_vertices()
parts = mesh.split(only_watertight=False)
print("components:", len(parts))
rows = []
for i, p in enumerate(parts):
    b = p.bounds
    s = b[1] - b[0]
    rows.append((i, len(p.faces), b[0], b[1], s, p.volume if p.is_watertight else float("nan")))
rows.sort(key=lambda r: -r[1])
for i, nf, lo, hi, s, vol in rows:
    print(f"#{i:3d} faces={nf:6d} min=({lo[0]:7.2f},{lo[1]:7.2f},{lo[2]:7.2f}) "
          f"max=({hi[0]:7.2f},{hi[1]:7.2f},{hi[2]:7.2f}) size=({s[0]:6.2f},{s[1]:6.2f},{s[2]:6.2f}) vol={vol:.1f}")
