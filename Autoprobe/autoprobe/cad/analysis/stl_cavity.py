"""Measure the internal cavity of the AutoProbePartsV24 housing (rear cover + body) for PCB fit checks.

Usage: python stl_cavity.py <stl_path>
Parts are identified by minimum Z (flange -15, body -4, lever 6, rear cover 14). Prints:
  - inner-loop bbox of the rear cover at several Z levels (cavity cross-section),
  - ceiling Z of the cover cavity (first hit of a +Z ray from inside),
  - body (part at Z -4..9) section loops at Z=7 (pocket next to the 9 contact holes).
Units mm, STL coordinates. Read-only. Status: untested scratch analysis (2026-12-18).
"""
import sys
import numpy as np
import trimesh

mesh = trimesh.load(sys.argv[1], force="mesh")
mesh.merge_vertices()
parts = sorted(mesh.split(only_watertight=False), key=lambda p: p.bounds[0][2])
flange, body, lever, cover = parts


def loops(part, z):
    sec = part.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if sec is None:
        return []
    p2, _ = sec.to_2D(to_2D=np.eye(4))
    return [np.asarray(l) for l in p2.discrete]


def bbox(l):
    return l.min(0), l.max(0)


for name, part, zs in (("cover", cover, (15, 18, 25, 35, 40, 41, 42)), ("body", body, (-3, 0, 3, 5, 7, 8.5)),
                       ("flange(plate+D frame)", flange, (-14, -9, -6))):
    print(f"== {name}  z-range {part.bounds[0][2]:.2f}..{part.bounds[1][2]:.2f}")
    for z in zs:
        ls = loops(part, z)
        # sort loops by bbox area: biggest = outer wall
        info = []
        for l in ls:
            lo, hi = bbox(l)
            info.append(((hi[0] - lo[0]) * (hi[1] - lo[1]), lo, hi))
        info.sort(key=lambda t: -t[0])
        txt = "; ".join(f"x[{lo[0]:.1f},{hi[0]:.1f}] y[{lo[1]:.1f},{hi[1]:.1f}]" for _, lo, hi in info[:4])
        print(f"  z={z:5.1f} loops={len(ls)}  {txt}")

# ceiling of the rear cover cavity: ray from inside upward
for (x, y) in ((11, 0), (5, 5), (18, -8)):
    hits = cover.ray.intersects_location([[x, y, 20.0]], [[0, 0, 1]])[0]
    print(f"cover ray up from ({x},{y},20): hit Z =", np.round(sorted(h[2] for h in hits), 2))
# floor of the cover (open at bottom Z=14?) and body-top relation
hits = cover.ray.intersects_location([[11, 0, 30.0]], [[0, 0, -1]])[0]
print("cover ray down from (11,0,30): hit Z =", np.round(sorted(h[2] for h in hits), 2))
