"""Draw the Edge.Cuts outline of a .kicad_pcb with selected connector pads and J1 pin extent.

Usage: python pcb_outline_plot.py <pcb_path> <out_png>
Outline: gr_line / gr_arc (3-point arcs sampled) / gr_rect on Edge.Cuts, in board mm (KiCad Y down, so the
axis is inverted to show the board as in KiCad). Overlays: all pads of J1/J2/J3/H1 and the J1 horizontal pin
footprint (pins from 4.1 to 10.1 mm along the footprint's local +X, derived from the footprint silkscreen).
Read-only. Status: untested scratch visualisation (2026-12-18).
"""
import math
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

text = open(sys.argv[1], encoding="utf-8", errors="ignore").read()
num = r"(-?\d+(?:\.\d+)?)"


def blocks(src, head):
    out, i = [], 0
    while True:
        i = src.find("(" + head, i)
        if i < 0:
            return out
        d, j = 0, i
        while True:
            d += src[j] == "("
            d -= src[j] == ")"
            if d == 0:
                break
            j += 1
        out.append(src[i:j + 1])
        i = j + 1


def arc_points(p0, pm, p1, n=24):
    # circle through three points -> sample from p0 through pm to p1
    ax, ay = p0; bx, by = pm; cx, cy = p1
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    ux = ((ax**2 + ay**2) * (by - cy) + (bx**2 + by**2) * (cy - ay) + (cx**2 + cy**2) * (ay - by)) / d
    uy = ((ax**2 + ay**2) * (cx - bx) + (bx**2 + by**2) * (ax - cx) + (cx**2 + cy**2) * (bx - ax)) / d
    a0, am, a1 = (math.atan2(p[1] - uy, p[0] - ux) for p in (p0, pm, p1))
    r = math.hypot(ax - ux, ay - uy)
    # choose direction that passes through the mid point
    def norm(a): return (a + 2 * math.pi) % (2 * math.pi)
    ccw = norm(am - a0) < norm(a1 - a0)
    span = norm(a1 - a0) if ccw else -norm(a0 - a1)
    return [(ux + r * math.cos(a0 + span * k / n), uy + r * math.sin(a0 + span * k / n)) for k in range(n + 1)]


fig, ax = plt.subplots(figsize=(11, 7))
for b in blocks(text, "gr_line"):
    if "Edge.Cuts" in b:
        s = re.search(r"\(start\s+" + num + r"\s+" + num, b); e = re.search(r"\(end\s+" + num + r"\s+" + num, b)
        ax.plot([float(s.group(1)), float(e.group(1))], [float(s.group(2)), float(e.group(2))], "k-", lw=1.2)
for b in blocks(text, "gr_arc"):
    if "Edge.Cuts" in b:
        s = re.search(r"\(start\s+" + num + r"\s+" + num, b); m = re.search(r"\(mid\s+" + num + r"\s+" + num, b)
        e = re.search(r"\(end\s+" + num + r"\s+" + num, b)
        pts = arc_points((float(s.group(1)), float(s.group(2))), (float(m.group(1)), float(m.group(2))),
                         (float(e.group(1)), float(e.group(2))))
        ax.plot([p[0] for p in pts], [p[1] for p in pts], "k-", lw=1.2)
for b in blocks(text, "gr_rect"):
    if "Edge.Cuts" in b:
        s = re.search(r"\(start\s+" + num + r"\s+" + num, b); e = re.search(r"\(end\s+" + num + r"\s+" + num, b)
        x0, y0, x1, y1 = float(s.group(1)), float(s.group(2)), float(e.group(1)), float(e.group(2))
        ax.plot([x0, x1, x1, x0, x0], [y0, y0, y1, y1, y0], "k-", lw=1.2)

for fp in blocks(text, "footprint"):
    ref = re.search(r'\(property\s+"Reference"\s+"([^"]*)"', fp)
    at = re.search(r"\(at\s+" + num + r"\s+" + num + r"(?:\s+" + num + r")?\)", fp)
    if not ref or ref.group(1) not in ("J1", "J2", "J3", "H1", "U1", "R1", "R2", "R3", "C1"):
        continue
    fx, fy, fr = float(at.group(1)), float(at.group(2)), float(at.group(3) or 0)
    a = math.radians(-fr)
    ax.annotate(ref.group(1), (fx, fy), color="r", fontsize=9)
    for pb in blocks(fp, "pad"):
        pat = re.search(r"\(at\s+" + num + r"\s+" + num, pb)
        px, py = float(pat.group(1)), float(pat.group(2))
        X = fx + px * math.cos(a) - py * math.sin(a); Y = fy + px * math.sin(a) + py * math.cos(a)
        ax.plot(X, Y, "ro", ms=3)
    if ref.group(1) == "J1":
        for k in range(9):
            for xl in (4.1, 10.1):
                pass
            # pin line from local x=4.1 to 10.1 at local y = k*2.54 (pin k)
            ly = k * 2.54
            pts = [(4.1, ly), (10.1, ly)]
            xs = [fx + px * math.cos(a) - py * math.sin(a) for px, py in pts]
            ys = [fy + px * math.sin(a) + py * math.cos(a) for px, py in pts]
            ax.plot(xs, ys, "b-", lw=2)
ax.invert_yaxis()
ax.set_aspect("equal"); ax.grid(True, lw=0.3)
ax.set_title("AutoProbe PCB outline (KiCad coordinates, mm); blue = J1 horizontal pins")
fig.savefig(sys.argv[2], dpi=100)
print("saved")
