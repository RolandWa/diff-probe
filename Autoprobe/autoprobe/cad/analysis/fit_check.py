"""Collision check of the AutoProbe PCB (and connector envelopes) against AutoProbePartsV24 body + rear cover.

Usage: python fit_check.py <stl_path> <Z0_mm> [h_mm]
  Z0   STL Z of the J1 pad row (mm). Board x_b (KiCad) maps to STL Z = Z0 + (x_b - 140.705).
  h    height of the J1/pogo axis above the F.Cu surface (mm), default 1.27 (half of a 2.54 mm header body,
       KiCad horizontal header model; the real pogo mounting height is NOT measured [?]).
Mapping (user answers 2026-12-18): F.Cu faces the BNC (+X), J2 on B.Cu faces the flat D wall (-X); contact axis
at STL X = 2.0; the PCB plane is parallel to the plug axis; right-handed => STL Y = y_b - 89.495.
Envelopes (mm, board coordinates x_b,y_b; height above F.Cu or below B.Cu):
  board 1.6 thick keyhole outline (wide 23.9 mm part, taper, 17.5 mm tail) - from Edge.Cuts;
  J1 plastic x_b 136.6..139.2 (footprint local 1.5..4.1, rot 180), 2.54 high; J2 5-pin vertical on B.Cu,
  8.5 mm total reach (2.5 plastic + 6 pin); J3 CLIK-Mate envelope 6.5 x 15 x 3.5 [?] (height not verified);
  U1 SOIC-8 envelope 5.8 x 6.1 x 1.75.
Output: per item, the volume (mm3) intersecting the body part and the rear cover part, and its X/Z extents.
Read-only. Status: untested scratch analysis (2026-12-18); sampling step 0.4 mm.
"""
import sys
import numpy as np
import trimesh

STL, Z0, H = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]) if len(sys.argv) > 3 else 1.27
STEP = 0.4  # sampling pitch, mm; volume error ~ surface area * STEP
XB0, YB0 = 140.705, 89.495  # J1 pad column x_b and J1 row centre y_b (KiCad board coordinates)
XPIN = 2.0                  # STL X of the nine contact axes (hole centres)
T = 1.6                     # board thickness, mm (autoprobe.kicad_pcb general section)
XF = XPIN - H               # STL X of the F.Cu surface
XBOT = XF - T               # STL X of the B.Cu surface

mesh = trimesh.load(STL, force="mesh")
mesh.merge_vertices()
parts = sorted(mesh.split(only_watertight=False), key=lambda p: p.bounds[0][2])
body, cover = parts[1], parts[3]


def to_stl(xb, yb, x_stl):
    return np.column_stack([x_stl, yb - YB0, Z0 + (xb - XB0)])


def board_mask(xb, yb):
    # keyhole outline: wide 77.53..101.43 up to x_b 150.6, linear taper to 80.7..98.2 at 158.2, then the tail
    lo = np.where(xb <= 150.6, 77.53, np.where(xb >= 158.2, 80.7, 77.53 + (xb - 150.6) / 7.6 * (80.7 - 77.53)))
    hi = np.where(xb <= 150.6, 101.43, np.where(xb >= 158.2, 98.2, 101.43 - (xb - 150.6) / 7.6 * (101.43 - 98.2)))
    return (xb >= 130.16) & (xb <= 170.38) & (yb >= lo) & (yb <= hi)


def grid(x0, x1, y0, y1, z0, z1):
    return [np.arange(a, b + 1e-9, STEP) for a, b in ((x0, x1), (y0, y1), (z0, z1))]


items = {}
# board slab
xs, ys, zs = grid(130.16, 170.38, 77.53, 101.43, XBOT, XF)  # here xs=x_b, ys=y_b, zs=STL X
gx, gy, gz = np.meshgrid(xs, ys, zs, indexing="ij")
m = board_mask(gx, gy)
items["PCB 1.6 mm"] = to_stl(gx[m], gy[m], gz[m])


def box(name, xb0, xb1, yb0, yb1, xs0, xs1):
    a, b, c = grid(xb0, xb1, yb0, yb1, xs0, xs1)
    gx, gy, gz = np.meshgrid(a, b, c, indexing="ij")
    items[name] = to_stl(gx.ravel(), gy.ravel(), gz.ravel())


box("J1 plastic (F.Cu)", 136.6, 139.2, 78.065, 100.925, XF, XF + 2.54)
box("J2 header (B.Cu, 8.5 mm)", 145.28 - 1.27, 145.28 + 1.27, 88.225, 100.925, XBOT - 8.5, XBOT)
box("J3 CLIK-Mate envelope [?]", 161.5, 168.0, 82.0, 97.0, XF, XF + 3.5)
box("U1 SOIC-8 envelope", 150.45, 156.25, 91.2, 97.3, XF, XF + 1.75)

print(f"Z0={Z0}  h={H}  -> F.Cu at X={XF:.2f}, B.Cu at X={XBOT:.2f}; board Z {Z0 - 10.545:.2f}..{Z0 + 29.675:.2f}")
cell = STEP ** 3
for name, pts in items.items():
    inb = body.contains(pts)
    inc = cover.contains(pts)
    ext = f"X {pts[:, 0].min():.2f}..{pts[:, 0].max():.2f}  Y {pts[:, 1].min():.2f}..{pts[:, 1].max():.2f}  Z {pts[:, 2].min():.2f}..{pts[:, 2].max():.2f}"
    print(f"{name:28s} in-body {inb.sum() * cell:7.1f} mm3  in-cover {inc.sum() * cell:7.1f} mm3   {ext}")
