"""extract_pcb.py - reads the mechanical facts of the diff-probe KiCad PCB (outline, footprints, pads, courtyards, holes) and writes out\\pcb_extract.json.

PURPOSE
    Step 1 of the diff-probe enclosure workflow (AutoProbe v0.5 pattern): the enclosure builder must not use hand-typed board data. This script parses
    kicad\\diff-probe.kicad_pcb (KiCad 9 s-expression, read-only) and gives, in KiCad board coordinates (mm, X right, Y DOWN):
    the Edge.Cuts outline polygon (lines + 3-point arcs sampled), every footprint (reference, name, side F/B, position, rotation), the absolute pad
    boxes and the courtyard / fab outline polygons, plus all drill holes (through-hole pads, vias are listed separately).

USAGE
    cd ...\\diff-probe\\cad\\enclosure_v01 ; python -B extract_pcb.py [--pcb <diff-probe.kicad_pcb>] [--out out\\pcb_extract.json]
    Environment: Python 3.12, shapely (numpy). Input is only read. Output: JSON written to --out; a summary table is printed. Exit 0 on success.
    Example: python -B extract_pcb.py   -> prints 47 footprints, outline 49.17 x 20.50 mm, and writes out\\pcb_extract.json.

PARAMETERS
    --pcb   path of the KiCad PCB (default: ..\\..\\kicad\\diff-probe.kicad_pcb relative to this file).
    --out   output JSON (default: out\\pcb_extract.json next to this file).

ALGORITHM
    Balanced-parenthesis block scanner (strings skipped) instead of a full s-expression parser; arcs: circle through three points (circumcentre formula), sampled every ARC_STEP_DEG;
    outline = largest polygon from shapely.polygonize of the Edge.Cuts segments (end points rounded to 1 um). Footprint-local points are transformed with
    x' = x cos a + y sin a, y' = -x sin a + y cos a, then translated by the footprint position (KiCad: angle positive counter-clockwise on the screen, Y down;
    for B.Cu footprints KiCad stores the local geometry already mirrored, so the same transform applies to both sides).

STATUS
    2026-12-18, verified against the numbers in DIFFPROBE_ENCLOSURE_REQUIREMENTS.md (outline X 124.68..173.85, Y 87.75..108.25; J1 (126.7, 98); J4 (173.71, 97.99); J3 (162, 98);
    D3 (137.414, 98.044)): see out\\pcb_extract.json. State change: writes only --out.
"""
import argparse
import json
import math
import os
import re

from shapely.geometry import LineString
from shapely.ops import polygonize, unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
ARC_STEP_DEG = 7.5   # deg; sampling step of Edge.Cuts arcs (chord error of an R 3 mm corner < 0.007 mm)
SNAP_UM = 1e-3       # mm; end points of outline segments are rounded to 1 um before polygonize (closes numerical gaps)
NUM = r"(-?\d+(?:\.\d+)?)"


def blocks(text, head):
    """All top-level-or-nested s-expression blocks that start with '(<head>' (strings skipped)."""
    out, i = [], 0
    while True:
        i = text.find("(" + head, i)
        if i < 0:
            return out
        d, j = 0, i
        while True:
            c = text[j]
            if c == '"':
                j = text.index('"', j + 1)
            elif c == "(":
                d += 1
            elif c == ")":
                d -= 1
                if d == 0:
                    break
            j += 1
        out.append(text[i:j + 1])
        i = j + 1


def xy(b, key):
    m = re.search(r"\(%s\s+%s\s+%s" % (key, NUM, NUM), b)
    return (float(m.group(1)), float(m.group(2))) if m else None


def arc_pts(p0, pm, p1):
    """Points of the arc p0 -> pm -> p1 (circle through three points), including both ends."""
    (ax, ay), (bx, by), (cx, cy) = p0, pm, p1
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    ux = ((ax ** 2 + ay ** 2) * (by - cy) + (bx ** 2 + by ** 2) * (cy - ay) + (cx ** 2 + cy ** 2) * (ay - by)) / d
    uy = ((ax ** 2 + ay ** 2) * (cx - bx) + (bx ** 2 + by ** 2) * (ax - cx) + (cx ** 2 + cy ** 2) * (bx - ax)) / d
    r = math.hypot(ax - ux, ay - uy)
    a0, am, a1 = (math.atan2(q[1] - uy, q[0] - ux) for q in (p0, pm, p1))
    nrm = lambda a: (a + 2 * math.pi) % (2 * math.pi)  # noqa: E731
    span = nrm(a1 - a0) if nrm(am - a0) < nrm(a1 - a0) else -nrm(a0 - a1)
    n = max(2, int(abs(math.degrees(span)) / ARC_STEP_DEG) + 1)
    return [(ux + r * math.cos(a0 + span * k / n), uy + r * math.sin(a0 + span * k / n)) for k in range(n + 1)]


def outline(text):
    lines = []
    for b in blocks(text, "gr_line"):
        if "Edge.Cuts" in b:
            lines.append(LineString([xy(b, "start"), xy(b, "end")]))
    for b in blocks(text, "gr_arc"):
        if "Edge.Cuts" in b:
            lines.append(LineString(arc_pts(xy(b, "start"), xy(b, "mid"), xy(b, "end"))))
    for b in blocks(text, "gr_rect"):
        if "Edge.Cuts" in b:
            (x0, y0), (x1, y1) = xy(b, "start"), xy(b, "end")
            lines.append(LineString([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]))
    lines = [LineString([(round(x / SNAP_UM) * SNAP_UM, round(y / SNAP_UM) * SNAP_UM) for x, y in ln.coords]) for ln in lines]
    return max(polygonize(unary_union(lines)), key=lambda p: p.area)


def to_board(pt, at, rot):
    a = math.radians(rot)
    x, y = pt
    return (at[0] + x * math.cos(a) + y * math.sin(a), at[1] - x * math.sin(a) + y * math.cos(a))


def footprints(text):
    out = []
    for b in blocks(text, "footprint "):
        name = re.match(r'\(footprint\s+"([^"]*)"', b).group(1)
        side = "B" if re.search(r'\n\s*\(layer\s+"B\.Cu"\)', b) else "F"
        m = re.search(r"\(at\s+%s\s+%s(?:\s+%s)?\)" % (NUM, NUM, NUM), b)
        at, rot = (float(m.group(1)), float(m.group(2))), float(m.group(3) or 0.0)
        ref = (re.search(r'\(property\s+"Reference"\s+"([^"]*)"', b) or re.search(r'\(fp_text\s+reference\s+"([^"]*)"', b)).group(1)
        val = (re.search(r'\(property\s+"Value"\s+"([^"]*)"', b) or re.search(r'\(fp_text\s+value\s+"([^"]*)"', b))
        fp = dict(ref=ref, name=name, value=val.group(1) if val else "", side=side, at=at, rot=rot, pads=[], courtyard=[], fab=[], models=re.findall(r'\(model\s+"([^"]*)"', b))
        for pb in blocks(b, "pad "):
            pm = re.match(r'\(pad\s+"([^"]*)"\s+(\w+)\s+(\w+)', pb)
            pat = re.search(r"\(at\s+%s\s+%s(?:\s+%s)?\)" % (NUM, NUM, NUM), pb)
            sz = re.search(r"\(size\s+%s\s+%s\)" % (NUM, NUM), pb)
            dr = re.search(r"\(drill\s+(?:oval\s+)?%s(?:\s+%s)?\)" % (NUM, NUM), pb)
            lx, ly, lrot = float(pat.group(1)), float(pat.group(2)), float(pat.group(3) or 0.0)
            cx, cy = to_board((lx, ly), at, rot)
            w, h = float(sz.group(1)), float(sz.group(2))
            # pad box in board coordinates: swap w/h when the total rotation is 90 / 270 deg (all pads of this board are axis aligned)
            tot = (rot + lrot) % 180
            if abs(tot - 90) < 1:
                w, h = h, w
            fp["pads"].append(dict(num=pm.group(1), type=pm.group(2), shape=pm.group(3), cx=cx, cy=cy, w=w, h=h, drill=float(dr.group(1)) if dr else 0.0, layers=re.search(r"\(layers([^)]*)\)", pb).group(1).strip()))
        for key, layer in (("courtyard", "CrtYd"), ("fab", "Fab")):
            segs = []
            for lb in blocks(b, "fp_line"):
                if re.search(r'\(layer\s+"[FB]\.%s"\)' % layer, lb):
                    segs.append((to_board(xy(lb, "start"), at, rot), to_board(xy(lb, "end"), at, rot)))
            for lb in blocks(b, "fp_rect"):
                if re.search(r'\(layer\s+"[FB]\.%s"\)' % layer, lb):
                    (x0, y0), (x1, y1) = xy(lb, "start"), xy(lb, "end")
                    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
                    segs += [(to_board(pts[i], at, rot), to_board(pts[i + 1], at, rot)) for i in range(4)]
            if segs:
                xs = [p[0] for s in segs for p in s]
                ys = [p[1] for s in segs for p in s]
                fp[key] = [min(xs), min(ys), max(xs), max(ys)]     # bounding box of the layer's outline (board coordinates)
        out.append(fp)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pcb", default=os.path.join(HERE, "..", "..", "kicad", "diff-probe.kicad_pcb"))
    ap.add_argument("--out", default=os.path.join(HERE, "out", "pcb_extract.json"))
    a = ap.parse_args()
    text = open(a.pcb, encoding="utf-8", errors="ignore").read()
    poly = outline(text)
    th = re.search(r"\(thickness\s+%s\)" % NUM, text)
    fps = footprints(text)
    vias = [xy(b, "at") + (float(re.search(r"\(size\s+%s" % NUM, b).group(1)), float(re.search(r"\(drill\s+%s" % NUM, b).group(1)))
            for b in blocks(text, "via") if re.search(r"\(size\s+", b) and re.search(r"\(drill\s+", b)]
    res = dict(pcb=os.path.abspath(a.pcb), thickness=float(th.group(1)) if th else None, outline=[list(p) for p in poly.exterior.coords], bounds=list(poly.bounds), area=poly.area,
               footprints=fps, vias=vias)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(res, open(a.out, "w"), indent=1)
    b = poly.bounds
    print("board thickness %s mm, outline X %.2f..%.2f Y %.2f..%.2f (%.2f x %.2f), area %.1f mm2; %d footprints; %d vias" % (res["thickness"], b[0], b[2], b[1], b[3], b[2] - b[0], b[3] - b[1], poly.area, len(fps), len(vias)))
    for f in fps:
        pb = f["pads"]
        if pb:
            xs0 = min(p["cx"] - p["w"] / 2 for p in pb); xs1 = max(p["cx"] + p["w"] / 2 for p in pb)
            ys0 = min(p["cy"] - p["h"] / 2 for p in pb); ys1 = max(p["cy"] + p["h"] / 2 for p in pb)
        else:
            xs0 = xs1 = ys0 = ys1 = float("nan")
        print("%-10s %s %-58s at (%.3f, %.3f) rot %5.1f  pads X %.2f..%.2f Y %.2f..%.2f  courtyard %s" % (f["ref"], f["side"], f["name"][:58], f["at"][0], f["at"][1], f["rot"], xs0, xs1, ys0, ys1,
              [round(v, 2) for v in f["courtyard"]] if f["courtyard"] else "-"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
