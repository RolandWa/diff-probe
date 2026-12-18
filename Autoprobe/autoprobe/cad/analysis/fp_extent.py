"""Print the local-coordinate extent of a footprint's graphics and 3D model offset in a .kicad_pcb.

Usage: python fp_extent.py <pcb_path> <reference>   e.g. ... J1
Lists min/max of fp_line/fp_rect/fp_poly points (footprint-local mm), the (at ...) of the footprint and the
(model ... (offset)(rotate)) entries, so the body side and pin direction of horizontal headers can be read.
Read-only. Status: untested scratch analysis (2026-12-18).
"""
import re
import sys

text = open(sys.argv[1], encoding="utf-8", errors="ignore").read()
ref = sys.argv[2]
i = 0
while True:
    i = text.find("(footprint", i)
    if i < 0:
        sys.exit("reference not found")
    depth, j = 0, i
    while True:
        depth += text[j] == "("
        depth -= text[j] == ")"
        if depth == 0:
            break
        j += 1
    fp = text[i:j + 1]
    if re.search(r'\(property\s+"Reference"\s+"%s"' % re.escape(ref), fp):
        break
    i = j + 1
num = r"(-?\d+(?:\.\d+)?)"
print("at:", re.search(r"\(at [^)]*\)", fp).group(0))
for layer in ("F.Fab", "F.SilkS", "B.Fab", "B.SilkS", "F.CrtYd", "B.CrtYd"):
    pts = []
    for blk in re.findall(r"\((?:fp_line|fp_rect|fp_poly|fp_circle)[^\n]*?\n(?:.*?\n)*?\s*\)\n", fp):
        if f'"{layer}"' in blk:
            pts += [(float(a), float(b)) for a, b in re.findall(r"\((?:start|end|xy|center)\s+" + num + r"\s+" + num, blk)]
    if pts:
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        print(f"{layer:8s} local x {min(xs):.2f}..{max(xs):.2f}  y {min(ys):.2f}..{max(ys):.2f}")
for m in re.finditer(r'\(model\s+"([^"]+)"(.*?)\n\t\t\)', fp, re.S):
    print("model:", m.group(1))
    print("   ", " ".join(m.group(2).split()))
