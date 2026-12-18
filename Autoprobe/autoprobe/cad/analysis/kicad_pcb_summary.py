"""Summarise a KiCad .kicad_pcb: board outline (Edge.Cuts), mounting holes and footprint placements.

Usage: python kicad_pcb_summary.py <pcb_path>
Output: bounding box of Edge.Cuts graphics, then one line per footprint:
        reference, value, library id, layer, x, y, rotation (board coordinates, mm; KiCad Y axis points down).
Pure text parsing of the s-expression (no KiCad install needed). Read-only.
Status: untested scratch analysis (2026-12-18).
"""
import re
import sys

text = open(sys.argv[1], encoding="utf-8", errors="ignore").read()


def blocks(src, head):
    """Yield top-level (depth-1) s-expression blocks that start with '(head'."""
    out, i = [], 0
    pat = "(" + head
    while True:
        i = src.find(pat, i)
        if i < 0:
            return out
        depth, j = 0, i
        while j < len(src):
            if src[j] == "(":
                depth += 1
            elif src[j] == ")":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        out.append(src[i:j + 1])
        i = j + 1


num = r"(-?\d+(?:\.\d+)?)"
pts = []
for kind in ("gr_line", "gr_rect", "gr_arc", "gr_circle", "gr_poly"):
    for b in blocks(text, kind):
        if "Edge.Cuts" not in b:
            continue
        for m in re.finditer(r"\((?:start|end|mid|center|xy)\s+" + num + r"\s+" + num, b):
            pts.append((float(m.group(1)), float(m.group(2))))
if pts:
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    print(f"Edge.Cuts bbox: x {min(xs):.2f}..{max(xs):.2f}  y {min(ys):.2f}..{max(ys):.2f}  "
          f"size {max(xs) - min(xs):.2f} x {max(ys) - min(ys):.2f} mm  (points={len(pts)})")
else:
    print("no Edge.Cuts graphics found")

print("footprints:")
for fp in blocks(text, "footprint"):
    lib = re.match(r'\(footprint\s+"([^"]+)"', fp).group(1)
    layer = re.search(r'\(layer\s+"([^"]+)"', fp)
    at = re.search(r"\(at\s+" + num + r"\s+" + num + r"(?:\s+" + num + r")?\)", fp)
    ref = re.search(r'\(property\s+"Reference"\s+"([^"]*)"', fp) or re.search(r'\(fp_text\s+reference\s+"([^"]*)"', fp)
    val = re.search(r'\(property\s+"Value"\s+"([^"]*)"', fp) or re.search(r'\(fp_text\s+value\s+"([^"]*)"', fp)
    print(f"  {ref.group(1) if ref else '?':8s} {val.group(1) if val else '?':24s} "
          f"{lib[:55]:55s} {layer.group(1) if layer else '?':7s} "
          f"x={at.group(1)} y={at.group(2)} rot={at.group(3) or 0}")
    # Optional pad dump: set env PADS=J1,J2 to list absolute pad centres (rotation applied) of those parts.
    import os
    import math
    wanted = os.environ.get("PADS", "").split(",")
    if ref and ref.group(1) in wanted:
        fx, fy, fr = float(at.group(1)), float(at.group(2)), float(at.group(3) or 0)
        a = math.radians(-fr)  # KiCad rotation is CCW on screen with Y down
        for pb in blocks(fp, "pad"):
            hdr = re.match(r'\(pad\s+"?([^"\s]*)"?\s+(\w+)\s+(\w+)', pb)
            pat = re.search(r"\(at\s+" + num + r"\s+" + num, pb)
            size = re.search(r"\(size\s+" + num + r"\s+" + num, pb)
            drill = re.search(r"\(drill\s+" + num, pb)
            px, py = float(pat.group(1)), float(pat.group(2))
            ax = fx + px * math.cos(a) - py * math.sin(a)
            ay = fy + px * math.sin(a) + py * math.cos(a)
            print(f"      pad {hdr.group(1):4s} {hdr.group(2):8s} {hdr.group(3):8s} "
                  f"abs=({ax:.3f},{ay:.3f}) size=({size.group(1)}x{size.group(2)}) drill={drill.group(1) if drill else '-'}")
