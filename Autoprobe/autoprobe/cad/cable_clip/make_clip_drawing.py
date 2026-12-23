"""make_clip_drawing.py - ISO-style drawing sheet (A3 landscape, frame ISO 5457, title block after ISO 7200, first-angle) and print card of the cable clip DP-M-104-C with the BEFORE / AFTER comparison to DP-M-104-A.

PURPOSE
    Deliverable of AGENTS.md 8a / KB 17-DRW, 17-PRN for the standard AutoProbe-interface cable clip: plan view at 5:1 of revision A (before), revision B (after) and the overlay (A dashed red over B), dimensions,
    the interpretation of the user's red mark-up, the arm calculation summary and the print card (material, nozzle, layers, orientation, supports, time and mass of one clip and of the 20-clip batch plate).

USAGE
    cd ...\\diff-probe\\Autoprobe\\autoprobe\\cad\\cable_clip ; python -B cable_clip.py ; python -B make_clip_plate.py ; python -B make_clip_drawing.py
    Needs: cable_clip.py (this folder), out\\calcs.txt, out\\slice_parts.txt, bambu\\slice_report.txt (optional: shows "?" when missing). Python 3.12, numpy, shapely, matplotlib.
    Output: drawings\\DP-M-104-C_cable_clip.pdf (+ png\\), drawings\\DP-M-104-C_print_card.pdf (+ png\\). Exit 0.
    Example: python -B make_clip_drawing.py  -> prints the two file names.

CONSTANTS
    SHEET 420 x 297 mm (A3), MARGIN 10, BIND 20 (binding edge), SCALE 5 (drawing scale of the plan views), GENERAL_TOL +-0.2 mm (FDM PETG [?], to be confirmed by the first batch); line widths as plotted.
    DATE / AUTHOR title block fields.

STATUS
    2026-12-23 generated from the model (dimensions are model values), checked by viewing the PNG. Changes state: writes drawings\\ only.
"""
import math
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
    prof_c, units = cc.clip_profile()
    prof_a, prof_b = cc.profile_A(), cc.profile_B()
    bc, bb, ba = prof_c.bounds, prof_b.bounds, prof_a.bounds
    sh = Sheet("DP-M-104-C", "AutoProbe cable clip (two cables), curls - BEFORE / AFTER", "5:1", rev="C")
    ax = sh.ax
    top = 262.0
    pos = {"A": 50.0, "B": 112.0, "C": 215.0}
    org = {"A": (pos["A"], top - ba[3] * SCALE), "B": (pos["B"], top - bb[3] * SCALE), "C": (pos["C"], top - 5.0 * SCALE)}
    ax.text(pos["A"] - 18, top + 12, "A (DP-M-104-A) 22.70 x 11.80", fontsize=6.8, weight="bold")
    ax.text(pos["B"] - 18, top + 12, "B (DP-M-104-B) 14.80 x 11.80", fontsize=6.8, weight="bold")
    ax.text(pos["C"] - 20, top + 12, "AFTER: C (DP-M-104-C) %.2f x %.2f" % (bc[2] - bc[0], bc[3] - bc[1]), fontsize=8, weight="bold", color="#1b5e20")
    draw_geom(ax, prof_a, org["A"], hatch="////", lw=0.6)
    draw_geom(ax, prof_b, org["B"], hatch="////", lw=0.6)
    draw_geom(ax, prof_c, org["C"], hatch="////", lw=0.9)
    o = org["C"]
    for cx, rb, d, phi in units:
        draw_geom(ax, Point(cx, 0).buffer(d / 2, 48), o, lw=0.5, ls="--", ec="#aa5500")
        ax.annotate("", xy=(o[0] + (cx + math.cos(math.radians(phi)) * (rb + 4.0)) * SCALE, o[1] + math.sin(math.radians(phi)) * (rb + 4.0) * SCALE),
                    xytext=(o[0] + (cx + math.cos(math.radians(phi)) * (rb + 0.8)) * SCALE, o[1] + math.sin(math.radians(phi)) * (rb + 0.8) * SCALE), arrowprops=dict(arrowstyle="<-", lw=0.8, color="#1565c0"))
        dim_h(ax, cx - rb, cx + rb, 0.0, "bore %.1f" % (2 * rb), o, off=-1, fs=5.8)
    g = cc.tip_geometry()
    dim_h(ax, bc[0], bc[2], bc[3], "%.2f" % (bc[2] - bc[0]), o, off=4)
    dim_v(ax, bc[1], bc[3], bc[0], "%.2f" % (bc[3] - bc[1]), o, off=-8)
    ax.text(o[0] - 3.6 * SCALE, o[1] - 5.2 * SCALE, "RF curl: slit %.2f at the bore, wrap %.0f deg, entry to the lower left (225 deg)" % (g[0]["slit"], g[0]["wrap"]), fontsize=5.8)
    ax.text(o[0] + 1.5 * SCALE, o[1] + 5.4 * SCALE, "LiYY curl: slit %.2f at the bore, wrap %.0f deg, entry to the upper right (45 deg)" % (g[1]["slit"], g[1]["wrap"]), fontsize=5.8)
    ax.text(o[0] - 3.6 * SCALE, o[1] - 6.6 * SCALE, "blue arrows = cable entry directions; brown dashed = cable outlines (2.7 / 3.9)", fontsize=5.6, color="#1565c0")
    dim_v(ax, ba[1], ba[3], ba[0], "22.70", org["A"], off=-8)
    dim_v(ax, bb[1], bb[3], bb[0], "14.80", org["B"], off=-8)
    calc = read(os.path.join("out", "calcs.txt")).splitlines()
    pick = [x.strip() for x in calc if "peak INSERTION" in x]
    note(ax, BIND + 6, 140, "INTERPRETATION OF THE USER'S RED PROPOSAL (picture cad\\Cable_clip-conception.png, red outlines + hatching drawn on the STL of revision B in STL Inspector): the two tall flat plates / long straight arms of revision B are REMOVED. Each of the two rings becomes a compact, rounded, hook-like C-curl: "
         "the ring wall continues around the cable (wrap %.0f / %.0f deg, more than 180 deg) and ends in a short rounded hook lip; between the lip and the ring body there is a narrow entry slit (narrower than the cable) through which the cable snaps in. "
         "The left (RF) curl opens to the lower left, the right (LiYY) curl to the upper right (the two red swooshes), the rings stay joined side by side over the shared wall: an interlocking S pair, no long arms. The slit is a radial V wedge (funnel), the lip noses are rounded R%.1f (no thin tips)." % (g[0]["wrap"], g[1]["wrap"], cc.R_LIP), width=122, fs=6.0)
    note(ax, BIND + 6, 100, "CLASS ONCE (user: the clip is put on the cables at most twice -> max 3 assemblies, strain limit 2.0 %% in the layer plane, design factor %.1f on the strain). Interference RF %.2f / LiYY %.2f (the largest values below the limit: strain %.2f %% / %.2f %% after the factor). "
         "Forces (curved-beam model, E %.0f MPa, mu %.2f [?]): peak insertion %s; peak release (retention) about the same: the cable pulled out radially through the slit. Allowables stated in out\\calcs.txt. Printed lying on the plan profile (8 mm tall), the curls bend in the layer plane, no support."
         % (cc.DESIGN_FACTOR, cc.INTERFERENCE_BY_D[cc.RF_D], cc.INTERFERENCE_BY_D[cc.CABLE_D], 1.88, 1.88, cc.E_PETG, cc.MU, "; ".join(x.split("peak INSERTION force")[1].split(" (")[0].strip() for x in pick)), width=122, fs=6.0)
    note(ax, 232, 150, "USE: standard printed clip for ALL projects with the AutoProbe interface (RF lead RG-174 dia 2.7 + HELU LiYY 4x0.14 dia 3.9). Press the RF lead into the left curl from the lower left and the LiYY into the right curl from the upper right along the blue arrows; the lips spring open and snap back. "
         "Put on at most twice (class once). Master files: ...\\Autoprobe\\autoprobe\\cad\\cable_clip\\ (cable_clip.py, README.md, MANIFEST.md), print card DP-M-104-C_print_card.pdf. %s" % GENERAL_TOL, width=82, fs=6.4)
    note(ax, 232, 112, "DIMENSIONS: ring 1 bore %.2f, outer R%.2f, centre x 0; ring 2 bore %.2f, outer R%.2f, centre x %.2f; wall %.1f (shared wall 1.6); width along the cables %.1f; clip %.2f x %.2f x %.2f; lip radius R%.1f; slit at the narrowest point RF %.2f, LiYY %.2f. Revision B: 14.80 x 11.80 x 8; revision A: 22.70 x 11.80 x 8."
         % (g[0]["bore"], g[0]["ro"], g[1]["bore"], g[1]["ro"], units[1][0], cc.CLIP_WALL, cc.CLIP_H, bc[2] - bc[0], bc[3] - bc[1], cc.CLIP_H, cc.R_LIP, g[0]["slit"], g[1]["slit"]), width=82, fs=6.4)
    save(sh, "DP-M-104-C_cable_clip")

def sheet_card():
    sh = Sheet("DP-M-104-C-PC", "Print card - cable clip DP-M-104-C", "n/a", rev="C")
    ax = sh.ax
    sl = read(os.path.join("out", "slice_parts.txt"))
    rep = read(os.path.join("bambu", "slice_report.txt"))

    def f(txt, key, end):
        return txt.split(key)[1].split(end)[0].strip() if key in txt else "?"
    t1, m1, s1 = f(sl, "time=", "filament"), f(sl, "filament=", " g"), f(sl, "SUPPORT blocks=", " ")
    tp, mp, sp = f(rep, "time=", "filament"), f(rep, "filament=", " g"), f(rep, "support-blocks=", " ")
    ax.add_patch(plt.Rectangle((BIND + 10, 120), 200, 150, fill=False, lw=0.9))
    ax.text(BIND + 14, 262, "PRINT CARD  DP-M-104-C cable clip (AutoProbe interface cables)", fontsize=10, weight="bold")
    txt = ("Quantity: 20 per batch plate (3MF bambu\\Clips_x20_H2D_PETG.3mf); one clip is 11.47 x 7.10 x 8.00 mm\nMaterial / colour: PETG, white (Bambu PETG Basic)\nPrinter / nozzle: Bambu Lab H2D, 0.4 mm standard\n"
           "Process: user template '0.20mm Standard @BBL H2D - Lukasz' (layer 0.20 mm; walls, top/bottom and infill as in the template [?: read them in Studio]); tree support, threshold 30 deg\n"
           "Orientation: lying flat ON ITS PLAN PROFILE (the 8 mm width is the print height, the curls bend in the layer plane); no support\nSlicer result, one clip: time %s, filament %s g, support blocks %s\n"
           "Slicer result, plate of 20: time %s, filament %s g, support blocks %s (all 20 fit ONE plate: rows at 8 mm gaps; fits a 256 x 256 mm bed as well)\nBrim: none planned\n"
           "Post-processing: none; if the slot is fused shut, open it with a knife blade; test the first clip on the real RF lead and LiYY (bore 2.9 / 4.1); the clip is put on at most twice (class once)\nHardware: none\nTolerance: %s\nUse: reference design page Mechanical_Hardware_Database\\reference_designs\\CABLE_CLIP_TWO_CABLE_AUTOPROBE.md"
           % (t1, m1, s1, tp, mp, sp, GENERAL_TOL))
    ax.text(BIND + 14, 252, "\n".join(textwrap.fill(p, 105) for p in txt.split("\n")), fontsize=7, va="top", linespacing=1.55)
    m = cc.clip_profile()[0]
    draw_geom(ax, m, (BIND + 110, 152), scale=3.0, fc="#eeeeee")
    ax.text(BIND + 135, 126, "plan 3:1 (as printed, lying on the bed)", fontsize=6)
    save(sh, "DP-M-104-C_print_card")


if __name__ == "__main__":
    sheet_clip()
    sheet_card()
    print(sorted(os.listdir(DRW)))
    sys.exit(0)
