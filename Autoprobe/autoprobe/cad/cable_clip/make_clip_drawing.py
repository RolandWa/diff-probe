"""make_clip_drawing.py - ISO-style drawing sheet (A3 landscape, frame ISO 5457, title block after ISO 7200, first-angle) and print card of the cable clip DP-M-104-B with the BEFORE / AFTER comparison to DP-M-104-A.

PURPOSE
    Deliverable of AGENTS.md 8a / KB 17-DRW, 17-PRN for the standard AutoProbe-interface cable clip: plan view at 5:1 of revision A (before), revision B (after) and the overlay (A dashed red over B), dimensions,
    the interpretation of the user's red mark-up, the arm calculation summary and the print card (material, nozzle, layers, orientation, supports, time and mass of one clip and of the 20-clip batch plate).

USAGE
    cd ...\\diff-probe\\Autoprobe\\autoprobe\\cad\\cable_clip ; python -B cable_clip.py ; python -B make_clip_plate.py ; python -B make_clip_drawing.py
    Needs: cable_clip.py (this folder), out\\calcs.txt, out\\slice_parts.txt, bambu\\slice_report.txt (optional: shows "?" when missing). Python 3.12, numpy, shapely, matplotlib.
    Output: drawings\\DP-M-104-B_cable_clip.pdf (+ png\\), drawings\\DP-M-104-B_print_card.pdf (+ png\\). Exit 0.
    Example: python -B make_clip_drawing.py  -> prints the two file names.

CONSTANTS
    SHEET 420 x 297 mm (A3), MARGIN 10, BIND 20 (binding edge), SCALE 5 (drawing scale of the plan views), GENERAL_TOL +-0.2 mm (FDM PETG [?], to be confirmed by the first batch); line widths as plotted.
    DATE / AUTHOR title block fields.

STATUS
    2026-12-23 generated from the model (dimensions are model values), checked by viewing the PNG. Changes state: writes drawings\\ only.
"""
import os
import sys
import textwrap

import matplotlib
import numpy as np
from shapely.geometry import Point, Polygon, box as sbox
from shapely.geometry.polygon import orient

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch
from matplotlib.path import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cable_clip as cc  # noqa: E402

DRW = os.path.join(HERE, "drawings")
os.makedirs(os.path.join(DRW, "png"), exist_ok=True)
SW, SH, MARGIN, BIND = 420.0, 297.0, 10.0, 20.0
DATE, AUTHOR = "2026-12-23", "mechanical agent"
GENERAL_TOL = "general tolerance +-0.2 mm (FDM PETG) [?]"
SCALE = 5.0


def read(p):
    q = os.path.join(HERE, p)
    return open(q, encoding="utf-8").read() if os.path.exists(q) else ""


class Sheet:
    def __init__(self, number, title, scale, rev="B"):
        self.fig = plt.figure(figsize=(SW / 25.4, SH / 25.4))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, SW)
        self.ax.set_ylim(0, SH)
        self.ax.axis("off")
        a = self.ax
        a.add_patch(plt.Rectangle((BIND, MARGIN), SW - BIND - MARGIN, SH - 2 * MARGIN, fill=False, lw=1.4, ec="k"))
        x0, y0, w, h = SW - MARGIN - 180, MARGIN, 180, 42
        a.add_patch(plt.Rectangle((x0, y0), w, h, fill=False, lw=1.0, ec="k"))
        for yy in (y0 + 14, y0 + 28):
            a.plot([x0, x0 + w], [yy, yy], "k", lw=0.5)
        for xx in (x0 + 60, x0 + 120):
            a.plot([xx, xx], [y0, y0 + 28], "k", lw=0.5)
        a.plot([x0 + 120, x0 + 120], [y0 + 28, y0 + h], "k", lw=0.5)
        t = lambda x, y, s, fs=7, **k: a.text(x, y, s, fontsize=fs, va="center", **k)  # noqa: E731
        t(x0 + 2, y0 + 36, title, 8.5, weight="bold")
        t(x0 + 122, y0 + 36, "Dwg no. " + number, 9, weight="bold")
        t(x0 + 2, y0 + 21, "Scale %s" % scale, 6.5)
        t(x0 + 62, y0 + 21, "Qty 20 per batch plate", 6.5)
        t(x0 + 122, y0 + 21, "Sheet 1/1   Rev %s   %s" % (rev, DATE))
        t(x0 + 2, y0 + 7, "Drawn: %s  (all dimensions mm)" % AUTHOR, 6.5)
        t(x0 + 62, y0 + 7, "gen. tol. +-0.2 mm [?]", 6.5)
        t(x0 + 122, y0 + 7, "First angle, ISO 5456-2 / 128 / 129-1", 6.5)
        a.text(BIND + 3, MARGIN + 3, "Material: white PETG (Bambu Lab H2D, 0.4 mm nozzle). NOT PRINTED YET - fits [?] until the first batch is tried on the real cables.", fontsize=6.5, va="bottom")
        self.number = number


def draw_geom(ax, geom, org, hatch=None, fc="none", lw=0.8, ec="k", ls="-", scale=SCALE):
    geoms = list(geom.geoms) if hasattr(geom, "geoms") else [geom]
    for g in geoms:
        if g.is_empty or g.geom_type != "Polygon":
            continue
        g = orient(g, 1.0)
        verts, codes = [], []
        for r in [g.exterior] + list(g.interiors):
            c = np.asarray(r.coords) * scale + np.asarray(org)
            verts += list(c)
            codes += [Path.MOVETO] + [Path.LINETO] * (len(c) - 2) + [Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(verts, codes), fc=fc, ec=ec, lw=lw, hatch=hatch, ls=ls))


def dim_h(ax, x0, x1, y, text, org, off=6, fs=6.5, scale=SCALE):
    X0, X1, Y = x0 * scale + org[0], x1 * scale + org[0], y * scale + org[1] + off
    ax.annotate("", xy=(X0, Y), xytext=(X1, Y), arrowprops=dict(arrowstyle="<->", lw=0.5, shrinkA=0, shrinkB=0))
    ax.plot([X0, X0], [y * scale + org[1] + 1, Y + 1.5], "k", lw=0.3)
    ax.plot([X1, X1], [y * scale + org[1] + 1, Y + 1.5], "k", lw=0.3)
    ax.text((X0 + X1) / 2, Y + 1.8, text, ha="center", va="bottom", fontsize=fs)


def dim_v(ax, y0, y1, x, text, org, off=-6, fs=6.5, scale=SCALE):
    Y0, Y1, X = y0 * scale + org[1], y1 * scale + org[1], x * scale + org[0] + off
    ax.annotate("", xy=(X, Y0), xytext=(X, Y1), arrowprops=dict(arrowstyle="<->", lw=0.5, shrinkA=0, shrinkB=0))
    ax.plot([x * scale + org[0] - 1, X - 1.5 * np.sign(off)], [Y0, Y0], "k", lw=0.3)
    ax.plot([x * scale + org[0] - 1, X - 1.5 * np.sign(off)], [Y1, Y1], "k", lw=0.3)
    ax.text(X - 1.5 * np.sign(off), (Y0 + Y1) / 2, text, ha="right" if off < 0 else "left", va="center", fontsize=fs, rotation=90)


def note(ax, x, y, s, width=120, fs=6.6, **k):
    ax.text(x, y, "\n".join(textwrap.fill(par, width) for par in s.split("\n")), fontsize=fs, va="top", linespacing=1.45, **k)


def save(sh, name):
    fr = sh.ax.patches[0]
    for art in list(sh.ax.lines) + list(sh.ax.patches)[1:]:
        art.set_clip_path(fr)
    for tx in sh.ax.texts:
        tx.set_clip_on(True)
        tx.set_clip_path(fr)
    sh.fig.savefig(os.path.join(DRW, name + ".pdf"))
    sh.fig.savefig(os.path.join(DRW, "png", name + ".png"), dpi=70)
    plt.close(sh.fig)


def sheet_clip():
    prof_b, units = cc.clip_profile()
    prof_a, _ = cc.clip_profile(legacy=True)
    bb, ba = prof_b.bounds, prof_a.bounds
    sh = Sheet("DP-M-104-B", "AutoProbe cable clip (two cables) - BEFORE / AFTER", "5:1")
    ax = sh.ax
    top = 250.0
    # three plan views side by side (x origin so that the ring-1 centre sits at the given paper x)
    pos = {"A": 45.0, "B": 140.0, "O": 250.0}
    org = {k: (v, top - (ba[3] * SCALE if k == "A" else ba[3] * SCALE)) for k, v in pos.items()}
    ax.text(pos["A"] - 18, top + 14, "BEFORE: DP-M-104-A, 22.70 x 11.80", fontsize=7, weight="bold")
    ax.text(pos["B"] - 18, top + 14, "AFTER: DP-M-104-B, %.2f x %.2f" % (bb[3] - bb[1], bb[2] - bb[0]), fontsize=7, weight="bold")
    ax.text(pos["O"] - 18, top + 14, "OVERLAY: A (red dashed) over B", fontsize=7, weight="bold", color="#b71c1c")
    draw_geom(ax, prof_a, org["A"], hatch="////")
    draw_geom(ax, prof_b, org["B"], hatch="////")
    draw_geom(ax, prof_b, org["O"], hatch="////", lw=0.6)
    draw_geom(ax, prof_a, org["O"], lw=0.9, ec="#d32f2f", ls="--")
    for k in ("A", "B"):
        for cx, rb, d, s, m in units:
            draw_geom(ax, Point(cx, 0).buffer(d / 2, 48), org[k], lw=0.5, ls="--", ec="#aa5500")
    # dimensions B
    o = org["B"]
    dim_v(ax, bb[1], bb[3], bb[0], "%.2f" % (bb[3] - bb[1]), o, off=-8)
    dim_h(ax, bb[0], bb[2], bb[3], "%.2f" % (bb[2] - bb[0]), o, off=4)
    for cx, rb, d, s, m in units:
        dim_h(ax, cx - rb, cx + rb, 0.0, "bore %.1f" % (2 * rb), o, off=-2 if s > 0 else 2, fs=5.8)
    g = cc.tip_geometry()
    ax.text(o[0] + 8 * SCALE, o[1] + 6.3 * SCALE, "RF ring: end line %.1f deg\nlong tip %.1f, stub tip %.1f\nlip %.2f" % (g[0]["slope_deg"], cc.LONG_TIP, cc.SHORT_TIP, cc.LIP), fontsize=5.8, va="bottom")
    ax.text(o[0] + 6.0 * SCALE, o[1] - 6.2 * SCALE, "LiYY ring: end line %.1f deg" % g[1]["slope_deg"], fontsize=5.8, va="top")
    ax.text(o[0] - 3.2 * SCALE, o[1] + 0.5 * SCALE, "ring 1: RF lead dia %.1f" % cc.RF_D, fontsize=5.5, rotation=90, va="bottom")
    ax.text(o[0] + 9.0 * SCALE, o[1] - 0.2 * SCALE, "ring 2: LiYY dia %.1f" % cc.CABLE_D, fontsize=5.5, rotation=90, va="top")
    dim_v(ax, ba[1], ba[3], ba[0], "22.70", org["A"], off=-8)
    # text blocks
    calc = read(os.path.join("out", "calcs.txt")).splitlines()
    pick = [x.strip() for x in calc if "ring RF" in x and "frequent" in x] + [x.strip() for x in calc if "ring LiYY" in x and "frequent" in x]
    note(ax, BIND + 6, 118, "INTERPRETATION OF THE RED MARKS (user picture Probe_clip_update.png, cad of the diff-probe project): the long straight ARMS are cut down along the slanted red lines: on the RF ring (left, arms up) the line rises from the left (outer) side to the right (inner side, facing the LiYY ring), on the LiYY ring (right, arms down) the line runs from the lower inner side up to the outer side. "
         "Read as: each ring keeps ONE long arm on the inner side and a SHORT STUB on the outer side; the end face is the straight diagonal line (38 / 33 deg). The user's line ends almost flush with the ring on the stub side (stub about 1 mm above the ring); a stub of %.1f mm above the ring was kept so that the slot stays a real slot." % g[0]["stub_above_ring"], width=125, fs=6.2)
    note(ax, BIND + 6, 88, "ARM / FORCES (hand calculation, snapfit_sim, PETG, arms in the layer plane; out\\calcs.txt): long arm a = %.1f mm (was 7.2), strain %.2f %% (limit 1.00 %% frequent), force %.1f N, insertion about 11 N, release about 28 N per cable [calc, ?]. "
         "The stub is rigid, so ALL interference (lip %.2f, was 0.15 per arm = 0.30) sits on the long arm: with the arm this short a 0.30 interference would give 2.0 %% strain (fails frequent). Shorter arms: tip 6.0 -> 1.15 %% FAIL, tip 5.0 -> 1.9 %% FAIL (calcs table): 14.8 mm is the shortest that meets the frequent class; the user's red line (about 12 mm total) is NOT reachable without losing the snap [?]. "
         "Ring wall 1.6, width 8.0, bore = cable + 0.2, slot = cable + %.2f - %.2f." % (g[0]["a_long"], 0.68, 5.4, cc.LIP, cc.STUB_CLEAR, cc.LIP), width=125, fs=6.2)
    note(ax, 232, 112, "USE: standard printed clip for ALL projects with the AutoProbe interface (RF lead RG-174 dia 2.7 + HELU LiYY 4x0.14 dia 3.9). Press the RF lead into the left ring from the +y side and the LiYY into the right ring from the -y side (the long arms spring open, the stub stays). "
         "Reusable (class frequent). Print standing on the plan profile (8 mm tall), 20 per plate (print card DP-M-104-B_print_card.pdf). Master files: ...\\Autoprobe\\autoprobe\\cad\\cable_clip\\ (cable_clip.py, README.md, MANIFEST.md). %s" % GENERAL_TOL, width=82, fs=6.4)
    note(ax, 232, 82, "DIMENSIONS: ring 1 bore %.2f, outer R%.2f; ring 2 bore %.2f, outer R%.2f; ring centre distance %.2f; wall %.1f; width along the cables %.1f; long tip %.1f, short tip %.1f above the ring centre line (outer corners); lead-in chamfer on the stub corner %.1f x 45 deg; revision A: 22.70 x 11.80, arms 8.0, slot = cable - 0.30."
         % (g[0]["bore"], g[0]["ro"], g[1]["bore"], g[1]["ro"], units[1][0], cc.CLIP_WALL, cc.CLIP_H, cc.LONG_TIP, cc.SHORT_TIP, cc.LEAD_IN), width=82, fs=6.4)
    save(sh, "DP-M-104-B_cable_clip")


def sheet_card():
    sh = Sheet("DP-M-104-B-PC", "Print card - cable clip DP-M-104-B", "n/a")
    ax = sh.ax
    sl = read(os.path.join("out", "slice_parts.txt"))
    rep = read(os.path.join("bambu", "slice_report.txt"))

    def f(txt, key, end):
        return txt.split(key)[1].split(end)[0].strip() if key in txt else "?"
    t1, m1, s1 = f(sl, "time=", "filament"), f(sl, "filament=", " g"), f(sl, "SUPPORT blocks=", " ")
    tp, mp, sp = f(rep, "time=", "filament"), f(rep, "filament=", " g"), f(rep, "support-blocks=", " ")
    ax.add_patch(plt.Rectangle((BIND + 10, 120), 200, 150, fill=False, lw=0.9))
    ax.text(BIND + 14, 262, "PRINT CARD  DP-M-104-B cable clip (AutoProbe interface cables)", fontsize=10, weight="bold")
    txt = ("Quantity: 20 per batch plate (3MF bambu\\Clips_x20_H2D_PETG.3mf); one clip is 11.80 x 14.80 x 8.00 mm\nMaterial / colour: PETG, white (Bambu PETG Basic)\nPrinter / nozzle: Bambu Lab H2D, 0.4 mm standard\n"
           "Process: user template '0.20mm Standard @BBL H2D - Lukasz' (layer 0.20 mm; walls, top/bottom and infill as in the template [?: read them in Studio]); tree support, threshold 30 deg\n"
           "Orientation: lying flat ON ITS PLAN PROFILE (the 8 mm width is the print height, arms bend in the layer plane); no support\nSlicer result, one clip: time %s, filament %s g, support blocks %s\n"
           "Slicer result, plate of 20: time %s, filament %s g, support blocks %s (all 20 fit ONE plate: 2 rows of 10 at 8 mm gaps; fits a 256 x 256 mm bed as well)\nBrim: none planned\n"
           "Post-processing: none; if the slot is fused shut, open it with a knife blade; test the first clip on the real RF lead and LiYY (bore 2.9 / 4.1)\nHardware: none\nTolerance: %s\nUse: reference design page Mechanical_Hardware_Database\\reference_designs\\CABLE_CLIP_TWO_CABLE_AUTOPROBE.md"
           % (t1, m1, s1, tp, mp, sp, GENERAL_TOL))
    ax.text(BIND + 14, 252, "\n".join(textwrap.fill(p, 105) for p in txt.split("\n")), fontsize=7, va="top", linespacing=1.55)
    m = cc.clip_profile()[0]
    draw_geom(ax, m, (BIND + 110, 152), scale=3.0, fc="#eeeeee")
    ax.text(BIND + 135, 126, "plan 3:1 (as printed, lying on the bed)", fontsize=6)
    save(sh, "DP-M-104-B_print_card")


if __name__ == "__main__":
    sheet_clip()
    sheet_card()
    print(sorted(os.listdir(DRW)))
    sys.exit(0)
