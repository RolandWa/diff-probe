"""make_drawings.py - ISO-style drawing set of the diff-probe enclosure v0.1 as PDF (A3 landscape, frame ISO 5457, title block after ISO 7200, first-angle projection) + print cards.

PURPOSE
    Deliverable of AGENTS.md section 8a / KB 17-DRW, 17-PRN for the printed parts: assembly drawing with the stem position, tray, cap, cable bush, LED beam-path / window drawing,
    stem joint drawing with the load case, and print cards (material, nozzle, layers, walls, infill, orientation image, supports, time and mass from the slicer, post-processing).
    Views are made from the assembly-pose meshes written by diffprobe_enclosure_builder.py (silhouettes = union of projected triangles, sections = mesh sections with hatching); dimensions are
    placed by hand-coded rules from the builder constants (they are the model values, not measured from the pictures).

USAGE
    cd ...\\diff-probe\\cad\\enclosure_v01 ; python -B make_drawings.py            (Python 3.12, numpy, trimesh, shapely, matplotlib; needs out\\*.stl, out\\led_beam.json, out\\slice_parts.txt)
    Output: drawings\\DP-M-000-A_assembly.pdf, DP-M-101-A_tray.pdf, DP-M-102-A_cap.pdf, DP-M-103-A_cable_bush.pdf, DP-M-110-A_led_beam_window.pdf, DP-M-111-A_stem_joint.pdf,
    DP-M-200-A_print_cards.pdf and a PNG of every page (drawings\\png\\) for the visual check. Exit 0.

CONSTANTS
    SHEET 420 x 297 mm (A3), MARGIN 10 mm (20 mm binding edge on the left), GENERAL_TOL +-0.2 mm (FDM, PETG [?]: to be confirmed by the coupons), PROJECTION first angle (ISO 5456-2 symbol drawn as text),
    SCALE per drawing (printed in the title block), LED_HALF_ANGLE 60 degrees (OSXX4008C1F viewing angle 120 degrees [DS]), line widths 0.25 mm (thin) / 0.5 mm (outline) as plotted.
    Printing data on the cards come from out\\slice_parts.txt and bambu\\slice_report.txt (Bambu Studio headless, user's H2D PETG template).

STATUS
    2026-12-18 v0.1 drawing set generated from the model; checked by viewing the PNGs. Dimensions on the drawings are model values; fit values are [?] until the coupons are printed. State change: writes drawings\\ only.
"""
import json
import math
import os
import sys
import textwrap
import matplotlib
import numpy as np
import trimesh
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Polygon as MPoly
from matplotlib.path import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import diffprobe_enclosure_builder as B  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
DRW = os.path.join(HERE, "drawings")
os.makedirs(os.path.join(DRW, "png"), exist_ok=True)
SW, SH, MARGIN, BIND = 420.0, 297.0, 10.0, 20.0
DATE, AUTHOR = "2026-12-18", "mechanical agent"
GENERAL_TOL = "general tolerance +-0.2 mm (FDM PETG) [?]"


def L(n):
    return trimesh.load(os.path.join(OUT, n + ".stl"))


class Sheet:
    def __init__(self, number, title, scale, sheet="1/1", part_mass="-"):
        self.fig = plt.figure(figsize=(SW / 25.4, SH / 25.4))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, SW)
        self.ax.set_ylim(0, SH)
        self.ax.axis("off")
        self.number, self.title = number, title
        self.frame(scale, sheet, part_mass)

    def frame(self, scale, sheet, mass):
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
        t(x0 + 2, y0 + 36, "Diff-probe enclosure v0.1  |  " + self.title, 9, weight="bold")
        t(x0 + 122, y0 + 36, "Dwg no. " + self.number, 9, weight="bold")
        t(x0 + 2, y0 + 21, "Scale %s" % scale, 6.5)
        t(x0 + 62, y0 + 21, "Mass / print: %s, mm" % mass, 6.5)
        t(x0 + 122, y0 + 21, "Sheet %s   Rev A   %s" % (sheet, DATE))
        t(x0 + 2, y0 + 7, "Drawn: %s" % AUTHOR, 6.5)
        t(x0 + 62, y0 + 7, "gen. tol. +-0.2 mm [?]", 6.5)
        t(x0 + 122, y0 + 7, "First angle, ISO 5456-2 / 128 / 129-1", 6.5)
        a.text(BIND + 3, MARGIN + 3, "Material: white PETG (Bambu Lab H2D, 0.4 mm nozzle). NOT PRINTED YET - fits [?] until the coupons are measured.", fontsize=6.5, va="bottom")

    # ---- drawing primitives (paper mm = scale * model mm + offset) ----
    def view(self, poly_or_mesh, to2d, scale, org, **kw):
        pass


def silhouette(mesh, i, j, sign=(1, 1)):
    tri = mesh.vertices[mesh.faces][:, :, [i, j]] * np.array(sign)
    polys = [Polygon(t) for t in tri if abs(np.cross(t[1] - t[0], t[2] - t[0])) > 1e-9]
    return unary_union([p.buffer(0.001) for p in polys])


def section_geom(mesh, origin, normal, to2d):
    sec = mesh.section(plane_origin=origin, plane_normal=normal)
    if sec is None:
        return Polygon()
    geom = Polygon()
    for loop in sec.discrete:
        pts = [to2d(p) for p in loop]
        if len(pts) >= 4:
            geom = geom.symmetric_difference(Polygon(pts).buffer(0))
    return geom


def draw_geom(ax, geom, scale, org, hatch=None, fc="none", lw=0.7, ec="k", alpha=1.0, ls="-"):
    geoms = list(geom.geoms) if hasattr(geom, "geoms") else [geom]
    for g in geoms:
        if g.is_empty or g.geom_type != "Polygon":
            continue
        g = orient(g, 1.0)
        rings = [g.exterior] + list(g.interiors)
        verts, codes = [], []
        for r in rings:
            c = np.asarray(r.coords) * scale + np.asarray(org)
            verts += list(c)
            codes += [Path.MOVETO] + [Path.LINETO] * (len(c) - 2) + [Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(verts, codes), fc=fc, ec=ec, lw=lw, hatch=hatch, alpha=alpha, ls=ls))


def dim_h(ax, x0, x1, y, text, scale, org, off=6, fs=6.5):
    X0, X1, Y = x0 * scale + org[0], x1 * scale + org[0], y * scale + org[1] + off
    ax.annotate("", xy=(X0, Y), xytext=(X1, Y), arrowprops=dict(arrowstyle="<->", lw=0.5, shrinkA=0, shrinkB=0))
    ax.plot([X0, X0], [y * scale + org[1] + 1, Y + 1.5], "k", lw=0.3)
    ax.plot([X1, X1], [y * scale + org[1] + 1, Y + 1.5], "k", lw=0.3)
    ax.text((X0 + X1) / 2, Y + 1.8, text, ha="center", va="bottom", fontsize=fs)


def dim_v(ax, y0, y1, x, text, scale, org, off=-6, fs=6.5):
    Y0, Y1, X = y0 * scale + org[1], y1 * scale + org[1], x * scale + org[0] + off
    ax.annotate("", xy=(X, Y0), xytext=(X, Y1), arrowprops=dict(arrowstyle="<->", lw=0.5, shrinkA=0, shrinkB=0))
    ax.plot([x * scale + org[0] - 1, X - 1.5 * np.sign(off)], [Y0, Y0], "k", lw=0.3)
    ax.plot([x * scale + org[0] - 1, X - 1.5 * np.sign(off)], [Y1, Y1], "k", lw=0.3)
    ax.text(X - 1.5 * np.sign(off), (Y0 + Y1) / 2, text, ha="right" if off < 0 else "left", va="center", fontsize=fs, rotation=90)


def label(ax, x, y, s, scale, org, fs=7, **k):
    ax.text(x * scale + org[0], y * scale + org[1], s, fontsize=fs, **k)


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


def balloon(ax, x, y, n):
    ax.add_patch(plt.Circle((x, y), 3.2, fill=False, lw=0.6))
    ax.text(x, y, str(n), ha="center", va="center", fontsize=7)


# ------------------------------------------------------------------------------------------------------------------------------
def sheet_assembly(M):
    sh = Sheet("DP-M-000-A", "Assembly, rear exit", "2:1 (front, plan), 4:1 (rear view)")
    ax, s = sh.ax, 2.0
    ax.text(BIND + 4, SH - 18, "ASSEMBLY - 1 tray DP-M-101-A (with the printed stem), 2 cap DP-M-102-A, 3 cable bush DP-M-103-A, 4 cable clip DP-M-104-A (x4, not shown); PCB, SMA cable and J3 cable as references", fontsize=8)
    parts = ["tray", "cap", "bush"]
    xend = B.X_RO + B.STEM_L
    org_f = (BIND + 10 - B.X_FO * s, 215 - B.Z_TOP * s)
    for nm in parts:
        draw_geom(ax, silhouette(M[nm], 0, 2), s, org_f, fc="#f2f2f2")
    draw_geom(ax, silhouette(M["ref_pcb"], 0, 2), s, org_f, fc="#9ad0aa", lw=0.4)
    draw_geom(ax, silhouette(M["ref_nut"], 0, 2), s, org_f, lw=0.4, ls="--")
    label(ax, B.X_FO, B.Z_TOP + 4, "FRONT VIEW (from -y)", s, org_f)
    dim_h(ax, B.X_FO, B.X_RO, B.Z_TOP, "%.1f housing" % (B.X_RO - B.X_FO), s, org_f, off=4)
    dim_h(ax, B.X_FO, xend, B.Z_TOP, "%.1f with stem" % (xend - B.X_FO), s, org_f, off=12)
    dim_v(ax, B.Z_BOT, B.Z_TOP, B.X_FO, "%.1f" % (B.Z_TOP - B.Z_BOT), s, org_f, off=-6)
    dim_h(ax, B.X_RO, xend, B.Z_BOT, "stem %.0f" % B.STEM_L, s, org_f, off=-8)
    for (bx_, bz_, n_, tx_, tz_) in ((B.X_FO + 20, B.Z_TOP + 14, 2, B.X_FO + 26, B.Z_TOP - 1), (B.X_FO + 12, B.Z_BOT - 6, 1, B.X_FO + 14, B.Z_BOT + 0.5), (B.X_RO + 8, B.Z_TOP + 8, 3, B.X_RO - 2, -4.5)):
        ax.plot([org_f[0] + bx_ * s, org_f[0] + tx_ * s], [org_f[1] + bz_ * s, org_f[1] + tz_ * s], "k", lw=0.4)        # balloon leader
        balloon(ax, org_f[0] + bx_ * s, org_f[1] + bz_ * s, n_)
    org_p = (BIND + 10 - B.X_FO * s, 85)
    for nm in ("tray", "cap"):
        draw_geom(ax, silhouette(M[nm], 0, 1, (1, -1)), s, org_p, fc="none" if nm == "tray" else "#f2f2f2")
    draw_geom(ax, silhouette(M["bush"], 0, 1, (1, -1)), s, org_p, fc="#f0c070")
    lab = B.sbox(B.LABEL_X0, -B.LABEL_W / 2, B.LABEL_X0 + B.LABEL_L, B.LABEL_W / 2)
    draw_geom(ax, lab, s, org_p, lw=0.4, ls="--")
    draw_geom(ax, B.Point(B.NUT_X[0], 0).buffer(0.1), s, org_p)
    label(ax, B.X_FO, 24, "PLAN (from +z, label side)", s, org_p)
    dim_v(ax, -B.HW_BAY, B.HW, B.X_FO, "%.1f wide" % (B.HW + B.HW_BAY), s, org_p, off=-6)
    ax.annotate("cable bush (rear wall, +y bay)", xy=(org_p[0] + B.X_RO * s, org_p[1] - B.BUSH_Y * s), xytext=(org_p[0] + (B.X_RO - 30) * s, org_p[1] - 34 * s), fontsize=7, arrowprops=dict(arrowstyle="->", lw=0.5))
    ax.annotate("printed stem dia 8 (rear, -y)", xy=(org_p[0] + (B.X_RO + 14) * s, org_p[1] - B.STEM_Y * s), xytext=(org_p[0] + (B.X_RO - 8) * s, org_p[1] + 24 * s), fontsize=7, arrowprops=dict(arrowstyle="->", lw=0.5))
    # rear view (from +x): paper right = +y
    org_e, s4 = (330, 215), 4.0
    draw_geom(ax, silhouette(M["tray"], 1, 2), s4, org_e, fc="#f2f2f2")
    draw_geom(ax, silhouette(M["cap"], 1, 2), s4, org_e, fc="#e4eef8", lw=0.5)
    draw_geom(ax, silhouette(M["bush"], 1, 2), s4, org_e, fc="#f0c070", lw=0.5)
    draw_geom(ax, silhouette(M["ref_nut"], 1, 2), s4, org_e, fc="#bbbbbb", lw=0.6)
    draw_geom(ax, B.Point(0, 0).buffer(B.WRENCH_R, 64), s4, org_e, lw=0.5, ls="--", ec="r")
    draw_geom(ax, B.Point(0, 0).buffer(B.RF_D / 2, 32), s4, org_e, fc="#333333")
    draw_geom(ax, B.Point(B.BUSH_Y, B.BUSH_Z).buffer(B.CABLE_D / 2, 32), s4, org_e, fc="#aa5500")
    ax.text(org_e[0] - 52, org_e[1] + 14 * s4 * 0.5 + 18, "REAR VIEW (from +x): red dashed = wrench zone r %.0f round the SMA axis;\nSMA nut (grey hex) with RF cable, bush + LiYY cable at y +%.0f, printed stem at y %.0f" % (B.WRENCH_R, B.BUSH_Y, B.STEM_Y), fontsize=6.5)
    ax.text(200, 140, "PARTS LIST (ISO 7573)\n1  DP-M-101-A tray with stem, PETG, 1\n2  DP-M-102-A cap, PETG, 1\n3  DP-M-103-A cable bush, PETG, 1 (+1 spare)\n4  DP-M-104-A cable clip, PETG, 4 (around RF + 4-wire cable)\n-  PCB diff-probe.kicad_pcb, SMA cable (RG-174 dia 2.7 assumed), LiYY 4x0.14 dia 3.9 (references)\nNo screws, no inserts, no metal stem.\nORDER: (1) SMA nut on J4, (2) 4-wire plug on J3 with the cable through the bush,\n(3) PCB into the tray, bush into the rear wall, (4) snap the cap on; coupons first (plate 1), then plate 2", fontsize=7, va="top", linespacing=1.5)
    save(sh, "DP-M-000-A_assembly")

def sheet_tray(M):
    sh = Sheet("DP-M-101-A", "Tray (back half)", "2:1", part_mass="10.4 g")
    ax, s = sh.ax, 2.0
    t = M["tray"]
    org = (BIND + 14 - B.X_FO * s, 60)
    draw_geom(ax, silhouette(t, 0, 1, (1, -1)), s, org, lw=0.4, ls="--")
    draw_geom(ax, section_geom(t, [0, 0, -5.6], [0, 0, 1], lambda p: (p[0], -p[1])), s, org, hatch="////", lw=0.8)
    label(ax, B.X_FO, 17, "PLAN section at z = -5.6 (from +z); dashed = outer outline", s, org)
    dim_h(ax, B.X_FO, B.X_RO + B.STEM_L, -B.HW, "%.1f with stem" % (B.X_RO + B.STEM_L - B.X_FO), s, org, off=-10)
    dim_v(ax, -B.HW, B.HW, B.X_FO, "%.1f" % (2 * B.HW), s, org, off=-6)
    dim_h(ax, B.X_RO, B.X_RO + B.STEM_L, B.STEM_Y - B.STEM_D / 2, "stem %.0f" % B.STEM_L, s, org, off=-4)
    # section A-A y = 0 (x-z), above the plan
    org2 = (BIND + 14 - B.X_FO * s, 170)
    draw_geom(ax, section_geom(t, [0, 0, 0], [0, 1, 0], lambda p: (p[0], p[2])), s, org2, hatch="////", lw=0.8)
    label(ax, B.X_FO, B.Z_WT + 6, "SECTION A-A (y = 0)", s, org2)
    dim_v(ax, B.Z_BOT, B.Z_WT, B.X_FO, "%.1f" % (B.Z_WT - B.Z_BOT), s, org2, off=-6)
    dim_h(ax, B.X_FI, B.X_RI, B.Z_WT, "cavity %.2f" % (B.X_RI - B.X_FI), s, org2, off=4)
    dim_v(ax, B.Z_FT, B.Z_PCB_BOT, B.X_RI, "back cavity %.1f" % B.CAV_B, s, org2, off=10)
    ax.text(org2[0] + (B.X_FO - 2) * s, org2[1] + (B.Z_BOT - 7) * s, "front wall %.1f, port 10 x 5, LED window y +-%.1f z %.1f..%.1f (skewed); rear wall %.1f, SMA notch %.1f wide, bush hole y %.1f z %.1f; printed stem dia %.1f lying along +x"
            % (B.T_END, B.LED_WIN_HW, B.LED_WIN_Z[0], B.LED_WIN_Z[1], B.T_END_REAR, B.NOTCH_W, B.BUSH_Y, B.BUSH_Z, B.STEM_D), fontsize=6.5)
    # section B-B x = 143 (y-z), right
    org3 = (300, 190)
    draw_geom(ax, section_geom(t, [143.0, 0, 0], [1, 0, 0], lambda p: (p[1], p[2])), s, org3, hatch="////", lw=0.8)
    ax.text(org3[0] - 28, org3[1] + (B.Z_WT + 5) * s, "SECTION B-B (x = 143)", fontsize=7)
    dim_h(ax, -B.HW, B.HW, B.Z_WT, "%.1f" % (2 * B.HW), s, org3, off=4)
    dim_h(ax, -B.HW_IN, B.HW_IN, B.Z_FT, "inner %.2f (PCB 20.5)" % (2 * B.HW_IN), s, org3, off=4)
    dim_v(ax, B.Z_BOT, B.Z_FT, B.HW + 0.5, "floor %.1f" % B.T_FLOOR, s, org3, off=8)
    ax.text(300, 120, "FUNCTIONAL DIMENSIONS (toleranced, PETG fit values [?])\nside wall %.1f; PCB ledge y %.2f..%.2f, top z %.1f (PCB 1.6 thick, 0.30 per side)\nskirt gap %.1f; hook groove = hook %.1f + %.2f clearance, 45 deg flanks\nbush hole dia 7.6 (+0.1/0) with 60 deg countersink in the REAR wall, y %.1f, z %.1f\nprinted stem dia %.1f (tunable STEM_D; fit coupon 7.8..8.1)\nrear wall face x %.1f; thread starts x %.1f (nut face gap %.1f)\n%s"
            % (B.T_TRAY_WALL, B.RAIL_Y[0], B.RAIL_Y[1], B.Z_PCB_BOT, B.GAP, B.HOOK_D, B.GROOVE_CLEAR, B.BUSH_Y, B.BUSH_Z, B.STEM_D, B.X_RO, B.SMA_THREAD_X0, B.SMA_THREAD_X0 - B.X_RO, GENERAL_TOL),
            fontsize=7, va="top", linespacing=1.5)
    ax.text(300, 60, "Print: floor down, 0 support (slicer); see print card DP-M-200-A.", fontsize=7)
    save(sh, "DP-M-101-A_tray")


def sheet_cap(M):
    sh = Sheet("DP-M-102-A", "Cap (label half)", "2:1", part_mass="5.2 g")
    ax, s = sh.ax, 2.0
    c = M["cap"]
    org = (BIND + 14 - B.X_FO * s, 60)
    draw_geom(ax, silhouette(c, 0, 1, (1, -1)), s, org)
    draw_geom(ax, section_geom(c, [0, 0, 2.0], [0, 0, 1], lambda p: (p[0], -p[1])), s, org, hatch="////", lw=0.8)
    label(ax, B.X_FO, 17, "PLAN (from +z, label face) with section at z = 2 (skirts, pillars)", s, org)
    lab = B.sbox(B.LABEL_X0, -B.LABEL_W / 2, B.LABEL_X0 + B.LABEL_L, B.LABEL_W / 2)
    draw_geom(ax, lab, s, org, lw=0.4, ls="--")
    dim_h(ax, B.LABEL_X0, B.LABEL_X0 + B.LABEL_L, B.LABEL_W / 2, "recess %.1f x %.1f, R%.1f, depth %.1f" % (B.LABEL_L, B.LABEL_W, B.LABEL_R, B.LABEL_DEPTH), s, org, off=6)
    dim_h(ax, B.X_FO, B.X_RO, -B.HW, "%.1f" % (B.X_RO - B.X_FO), s, org, off=-10)
    org2 = (BIND + 14 - B.X_FO * s, 170)
    draw_geom(ax, section_geom(c, [0, 0, 0], [0, 1, 0], lambda p: (p[0], p[2])), s, org2, hatch="////", lw=0.8)
    draw_geom(ax, section_geom(c, [0, 12.0, 0], [0, 1, 0], lambda p: (p[0], p[2])), s, org2, lw=0.4, ec="#777777")
    label(ax, B.X_FO, B.Z_TOP + 6, "SECTION A-A (y = 0)  (thin line: tongues seen at y = 12)", s, org2)
    dim_v(ax, B.Z_FT, B.Z_TOP, B.X_FO, "%.1f" % (B.Z_TOP - B.Z_FT), s, org2, off=-6)
    org3 = (300, 190)
    draw_geom(ax, section_geom(c, [143.0, 0, 0], [1, 0, 0], lambda p: (p[1], p[2])), s, org3, hatch="////", lw=0.8)
    ax.text(org3[0] - 28, org3[1] + (B.Z_TOP + 5) * s, "SECTION B-B (x = 143, tongue)", fontsize=7)
    dim_h(ax, B.HW_SKIRT_IN, B.HW, B.Z_FT, "skirt %.1f" % B.T_SKIRT, s, org3, off=-8)
    dim_h(ax, -B.HW, B.HW, B.Z_TOP, "%.1f" % (2 * B.HW), s, org3, off=4)
    ax.text(300, 120, "SNAP TONGUES (6): 1.6 x %.0f x 12.35 mm, hook %.1f deep, 45/45 deg flanks, slits %.1f\nclass once (<= 3 openings), strain 0.63 %% (limit 0.80 %%), release 5.7 N per hook [calc]\npillars dia %.1f at %s press the PCB top\nplate %.1f, skirt %.1f, corner radius R%.0f\n%s" % (B.TONGUE_W, B.HOOK_D, B.SLIT_W, B.PILLAR_D, "(141,+-7.5) (164,+-7.5)", B.T_PLATE, B.T_SKIRT, B.R_CORNER, GENERAL_TOL), fontsize=7, va="top", linespacing=1.5)
    ax.text(300, 60, "Print: label face down, skirts up; slicer: 1 support block at the label recess.", fontsize=7)
    save(sh, "DP-M-102-A_cap")


def sheet_bush(M):
    sh = Sheet("DP-M-103-A", "Snap-in cable bush (one cable)", "4:1", part_mass="0.9 g")
    ax, s = sh.ax, 4.0
    bl = trimesh.load(os.path.join(OUT, "print", "DP-M-103-A_cable_bush.stl"))
    org = (110, 40)
    draw_geom(ax, section_geom(bl, [bl.centroid[0], bl.centroid[1], 0], [1, 0, 0], lambda p: (p[1], p[2])), s, org, hatch="////", lw=0.8) if False else None
    cx = 0.5 * (bl.bounds[0][0] + bl.bounds[1][0])
    sil = silhouette(bl, 0, 2)
    draw_geom(ax, sil, s, (org[0] - cx * s, org[1] - bl.bounds[0][2] * s))
    sec = section_geom(bl, [cx, 0, 0], [1, 0, 0], lambda p: (p[1], p[2]))
    cy = 0.5 * (bl.bounds[0][1] + bl.bounds[1][1])
    draw_geom(ax, sec, s, (org[0] + 150 - cy * s, org[1] - bl.bounds[0][2] * s), hatch="////", lw=0.8)
    ax.text(org[0] - 30, org[1] + bl.extents[2] * s + 8, "ELEVATION (print orientation: tongue end down)", fontsize=7)
    ax.text(org[0] + 120, org[1] + bl.extents[2] * s + 8, "SECTION A-A (axis plane)", fontsize=7)
    p = B.bush_params()
    ax.text(BIND + 6, 255, "Derived from reference design cable_bush.py (Params): hole dia %.1f, shaft %.1f, barb crest %.1f, collar %.1f, bore %.1f, wall %.1f, tube %.1f, relief %.1f, 3 tongues x 43 deg + 3 posts x 33 deg, slits 22 deg\n(0.8 mm at the bore). Housing: hole dia %.1f + 60 deg countersink in a %.1f mm wall, installed in the REAR wall (y 11, z -5.6). Cable HELU LiYY 4x0.14 dia 3.9. Bending relief only; pull relief = cable tie against the tube end.\nChecks: thin-feature gate PASS, strain 1.66 %%, insertion 13.8 N, pull-out 159 / 122 N, sideways pull 20 N 3.9 MPa [calc]. Fit values [?]." % (p.hole_d, p.shaft_d, p.crest_d, p.collar_d, p.bore_d, p.wall, p.tube_l, p.relief_l, p.hole_d, p.wall_t), fontsize=7, va="top", linespacing=1.5)
    save(sh, "DP-M-103-A_cable_bush")


def sheet_led(M, led):
    sh = Sheet("DP-M-110-A", "LED D3 beam path, window", "2.5:1")
    ax, s = sh.ax, 2.5
    lx, lz = led["my_frame_position"][0], led["my_frame_position"][2]
    t = M["tray"]
    org = (BIND + 14 - B.X_FO * s, 222)                 # plan section, y = 0 at paper y 222
    draw_geom(ax, section_geom(t, [0, 0, lz], [0, 0, 1], lambda p: (p[0], p[1])), s, org, hatch="////", lw=0.8)
    draw_geom(ax, silhouette(M["ref_led"], 0, 1), s, org, fc="#ffd700")
    draw_geom(ax, silhouette(M["ref_pcb"], 0, 1), s, org, lw=0.3, ls="--", ec="#2e8b57")
    ha = math.radians(B.LED_HALF_ANGLE)
    xw = B.X_FO
    for sg in (-1, 1):
        ax.plot([org[0] + B.LED_FACE_X * s, org[0] + xw * s], [org[1], org[1] + sg * (B.LED_FACE_X - xw) * math.tan(ha) * s], "r--", lw=0.6)
        ax.plot([org[0] + B.LED_FACE_X * s, org[0] + B.X_FI * s], [org[1], org[1] + sg * B.LED_WIN_HW * s], color="orange", lw=0.7)
    ax.plot([org[0] + B.LED_FACE_X * s, org[0] + xw * s], [org[1], org[1]], "r-", lw=0.8)
    dim_h(ax, B.X_FO, B.LED_FACE_X, 14.5, "%.1f from the LED face to the outer front wall" % (B.LED_FACE_X - B.X_FO), s, org, off=2)
    dim_v(ax, -B.LED_WIN_HW, B.LED_WIN_HW, B.X_FO, "window %.1f wide" % (2 * B.LED_WIN_HW), s, org, off=-6)
    ax.text(BIND + 6, 268, "PLAN section at z = %.1f (LED axis height)" % lz, fontsize=7.5, weight="bold")
    ax.text(196, 268, "LED D3 (OSM44008C1F) from diff-probe.kicad_pcb: position (%.3f, %.3f) mm, rotation %.0f deg, %s side; my frame x %.3f, y 0, axis z %.1f\nbeam axis = -x (lens bump of the footprint on the local +y side -> board -x); red dashed = +-%.0f deg cone (viewing angle %.0f deg [DS, TME/OptoSupply listing])\norange = window edges seen from the LED: plan +-%.0f deg. Hatched = tray section; dashed green = PCB outline above."
            % (led["kicad_at"][0], led["kicad_at"][1], led["kicad_rot_deg"], led["side"], lx, lz, B.LED_HALF_ANGLE, 2 * B.LED_HALF_ANGLE, math.degrees(math.atan2(B.LED_WIN_HW, B.LED_FACE_X - B.X_FI))),
            fontsize=6.5, va="top", linespacing=1.5)
    org2 = (BIND + 14 - B.X_FO * s, 95)                 # elevation y = 0, z = 0 at paper y 95
    draw_geom(ax, section_geom(t, [0, 0.0, 0], [0, 1, 0], lambda p: (p[0], p[2])), s, org2, hatch="////", lw=0.8)
    draw_geom(ax, silhouette(M["ref_led"], 0, 2), s, org2, fc="#ffd700")
    draw_geom(ax, silhouette(M["ref_pcb"], 0, 2), s, org2, fc="#9ad0aa", lw=0.4)
    for ang in (-B.LED_HALF_ANGLE, 0, B.LED_HALF_ANGLE):
        ax.plot([org2[0] + B.LED_FACE_X * s, org2[0] + B.X_FO * s], [org2[1] + lz * s, org2[1] + (lz + (B.LED_FACE_X - B.X_FO) * math.tan(math.radians(ang))) * s], "r--" if ang else "r-", lw=0.6)
    dim_v(ax, B.LED_WIN_Z[0], B.LED_WIN_Z[1], B.X_FO, "window z %.1f..%.1f" % (B.LED_WIN_Z[0], B.LED_WIN_Z[1]), s, org2, off=-6)
    ax.text(BIND + 6, 150, "ELEVATION section y = 0", fontsize=7.5, weight="bold")
    ax.text(196, 150, "Window FLOOR skewed 0.58 mm over the 1.6 mm wall (lower outside) along the sight line LED axis -> window centre (z -6.6); the ROOF is horizontal (1.6 mm bridge, no support),\nthe top corners are chamfered 3 x 3 mm. Open slot, no diffuser.\nWebs around the window: 1.5 mm to the card-edge port, 2.6 mm to the back face (both >= 1.2 mm).\nLED height above B.Cu 1.4 mm [DS]; the PCB covers the upper half of the cone (z > -1.6).\nWindow covers plan +-35 deg and 11..26 deg downwards of the +-60 deg cone; ray test 345 of 405 rays clear (85 %), centre ray clear.\nLight bleed through the 1.6-2.0 mm white PETG walls is expected and accepted [?, not measured].\nBeam direction -x (towards the J1 end) CONFIRMED by the user 2026-12-18 ~22:00; the +-60 deg half angle remains an assumption [?] (no datasheet in the project).",
            fontsize=6.5, va="top", linespacing=1.5)
    save(sh, "DP-M-110-A_led_beam_window")

def sheet_stem(M):
    sh = Sheet("DP-M-111-A", "Printed stem, rear layout", "4:1 (rear view), 3:1 (elevation)")
    ax = sh.ax
    s4, s3 = 4.0, 3.0
    org_r = (95, 205)
    draw_geom(ax, silhouette(M["tray"], 1, 2), s4, org_r, fc="#f2f2f2")
    draw_geom(ax, silhouette(M["bush"], 1, 2), s4, org_r, fc="#f0c070", lw=0.5)
    draw_geom(ax, silhouette(M["ref_nut"], 1, 2), s4, org_r, fc="#bbbbbb", lw=0.6)
    draw_geom(ax, B.Point(0, 0).buffer(B.WRENCH_R, 64), s4, org_r, lw=0.6, ls="--", ec="r")
    draw_geom(ax, B.Point(0, 0).buffer(B.RF_D / 2, 32), s4, org_r, fc="#333333")
    draw_geom(ax, B.Point(B.BUSH_Y, B.BUSH_Z).buffer(B.CABLE_D / 2, 32), s4, org_r, fc="#aa5500")
    draw_geom(ax, section_geom(M["tray"], [B.X_RO + 14.0, 0, 0], [1, 0, 0], lambda p: (p[1], p[2])), s4, org_r, hatch="////", lw=0.8)
    dim_h(ax, -B.HW, B.HW_BAY, B.Z_TOP, "%.1f" % (B.HW + B.HW_BAY), s4, org_r, off=4)
    dim_v(ax, B.Z_BOT, B.Z_TOP, -B.HW, "%.1f" % (B.Z_TOP - B.Z_BOT), s4, org_r, off=-6)
    ax.text(BIND + 6, 255, "REAR VIEW (from +x), 4:1", fontsize=7.5, weight="bold")
    ax.annotate("stem dia %.1f, axis y %.1f z %.2f\n(%.1f mm from the SMA axis)" % (B.STEM_D, B.STEM_Y, B.STEM_Z, math.hypot(B.STEM_Y, B.STEM_Z)), xy=(org_r[0] + B.STEM_Y * s4, org_r[1] + B.STEM_Z * s4), xytext=(org_r[0] - 68, org_r[1] - 56), fontsize=6.5, arrowprops=dict(arrowstyle="->", lw=0.5))
    ax.annotate("wrench zone r %.0f (clear)" % B.WRENCH_R, xy=(org_r[0] - B.WRENCH_R * s4 * 0.7, org_r[1] + B.WRENCH_R * s4 * 0.7), xytext=(org_r[0] - 70, org_r[1] + 38), fontsize=6.5, color="r", arrowprops=dict(arrowstyle="->", lw=0.5, color="r"))
    ax.annotate("bush + LiYY dia %.1f\nat y %.0f z %.1f" % (B.CABLE_D, B.BUSH_Y, B.BUSH_Z), xy=(org_r[0] + B.BUSH_Y * s4, org_r[1] + B.BUSH_Z * s4), xytext=(org_r[0] + 25, org_r[1] - 62), fontsize=6.5, arrowprops=dict(arrowstyle="->", lw=0.5))
    note = ("LAYOUT CHOSEN: SMA axis in the centre, 4-wire cable bush in the +y bay, printed stem on the -y side at the level of the back face, behind the rear wall (DP0013A style). The stem lies along +x: "
            "printed lying, so the bending stress acts along the layer lines; flat at the back face (no support), conical root r %.1f, free length %.0f mm, %.1f mm outside the wrench zone; an 8 mm wrench is lowered "
            "from above (sweep A2 PASS). REJECTED: stem below the nut (z < -8.3: housing about 7 mm taller), stem in the middle of the back face (not behind the strain relief), vertical printed stem (loaded across the layers)."
            % (B.STEM_ROOT_R, B.STEM_L, math.hypot(B.STEM_Y, B.STEM_Z) - B.STEM_D / 2 - B.WRENCH_R))
    ax.text(196, 270, "\n".join(textwrap.wrap(note, 125)), fontsize=6.3, va="top", linespacing=1.4)
    org_e = (BIND + 8 - (B.X_RO - 10) * s3, 92)
    clipbox = B.sbox(B.X_RO - 10, -20, B.X_RO + B.STEM_L + 2, 20)              # keep only the part behind x = X_RO - 10 (cut line at the left)
    draw_geom(ax, section_geom(M["tray"], [0, B.STEM_Y, 0], [0, 1, 0], lambda p: (p[0], p[2])).intersection(clipbox), s3, org_e, hatch="////", lw=0.8)
    draw_geom(ax, silhouette(M["ref_nut"], 0, 2).intersection(clipbox), s3, org_e, lw=0.4, ls="--")
    dim_h(ax, B.X_RO, B.X_RO + B.STEM_L, B.STEM_Z + 4.0, "%.0f free length" % B.STEM_L, s3, org_e, off=3)
    ax.annotate("F = 5 N pull at 100 mm lever", xy=(org_e[0] + (B.X_RO + 18) * s3, org_e[1] + (B.STEM_Z - 4.2) * s3), xytext=(org_e[0] + (B.X_RO + 18) * s3, org_e[1] + (B.STEM_Z - 15) * s3), color="r", fontsize=7, arrowprops=dict(arrowstyle="->", color="r", lw=1.0))
    ax.text(BIND + 6, 128, "SECTION through the stem axis (y = %.0f), 3:1" % B.STEM_Y, fontsize=7.5, weight="bold")
    calc = open(os.path.join(OUT, "calcs.txt"), encoding="utf-8").read()
    sec3 = calc[calc.index("=== 3. PRINTED"):calc.index("=== 3b.")]
    lines = []
    for ln in sec3.splitlines():
        lines += textwrap.wrap(ln, 150, subsequent_indent="    ") or [""]
    ax.text(196, 218, "STEM JOINT - hand calculation (diffprobe_calcs.py, PETG allowables [?]):\n" + "\n".join(lines), fontsize=5.4, va="top", family="monospace", linespacing=1.3)
    save(sh, "DP-M-111-A_stem_joint")


def sheet_clip():
    sh = Sheet("DP-M-104-A", "Cable clip, RF + 4-wire", "5:1", part_mass="0.9 g")
    ax, s = sh.ax, 5.0
    prof, units = B.clip_profile()
    org = (110, 120)
    draw_geom(ax, prof, s, org, hatch="////", lw=0.9)
    for cx, rb, d, up in units:
        draw_geom(ax, B.Point(cx, 0).buffer(d / 2, 48), s, org, lw=0.5, ls="--", ec="#aa5500")
        dim_h(ax, cx - rb, cx + rb, 0, "bore %.1f" % (2 * rb), s, org, off=-4 + (0 if up > 0 else 0) - 20 * (1 if up > 0 else 0) * 0)
    b = prof.bounds
    dim_v(ax, b[1], b[3], b[0], "%.1f" % (b[3] - b[1]), s, org, off=-6)
    dim_h(ax, b[0], b[2], b[3], "%.1f" % (b[2] - b[0]), s, org, off=4)
    ax.text(BIND + 6, 262, "CABLE CLIP: two C-rings side by side; the RF cable (assumed RG-174 class, OD %.1f mm [?]) snaps in from +y, the 4-wire cable (HELU LiYY 4x0.14, OD %.1f mm, AutoProbe BOM) from -y.\nBore = cable + %.1f, slot = cable - %.1f (interference %.2f per arm), arms %.0f mm long x %.1f thick, 45 degree lead-in, clip width %.0f mm. Reusable (strain %.2f %% vs 1.0 %% frequent, calc section 3b).\nPrinted standing on its plan profile (profile in the bed plane): arms bend in the layer plane, no support. Quantity 4 on plate 1. Wall %.1f mm everywhere (thin-feature gate PASS)." % (
        B.RF_D, B.CABLE_D, B.CLIP_BORE_PLUS, B.CLIP_SLOT_LESS, B.CLIP_SLOT_LESS / 2, B.CLIP_ARM, B.CLIP_WALL, B.CLIP_H, 0.56, B.CLIP_WALL), fontsize=7, va="top", linespacing=1.5)
    ax.text(200, 200, "If the SMA cable is thicker (e.g. RG-58 5 mm) set RF_D in diffprobe_enclosure_builder.py and rebuild.\nBrim none; first layer: the clip lies flat; time 8 min [slicer, plate 1].", fontsize=7)
    save(sh, "DP-M-104-A_cable_clip")

def sheet_cards(M):
    sl = open(os.path.join(OUT, "slice_parts.txt"), encoding="utf-8").read().splitlines()
    info = {}
    for ln in sl:
        parts = ln.split()
        if parts:
            info[parts[0]] = ln
    sh = Sheet("DP-M-200-A", "Print cards", "n/a", part_mass="see cards")
    ax = sh.ax
    cards = [("DP-M-101-A tray", "DP-M-101-A_tray", "floor down, stem lying along +x (flat at the bed); 0 support", "1", "deburr the hook grooves, bush hole, SMA notch and the LED window; check the stem in the stand clamp (fit coupon first)"),
             ("DP-M-102-A cap", "DP-M-102-A_cap", "label face down, skirts up; 1 support block at the label recess", "1", "remove the label-recess support block; deburr the hooks; check the first layer of the label recess"),
             ("DP-M-103-A cable bush", "DP-M-103-A_cable_bush", "tongue end down, relief up; 0 support", "2 (1 spare)", "test the bush in the bush fit coupon; cable tie 2.5 mm on the jacket inside the housing"),
             ("DP-M-104-A cable clip", "DP-M-104-A_cable_clip", "standing on the plan profile, 8 mm tall; 0 support", "4", "snap on the RF cable and the 4-wire cable; if the RF cable is thicker, change RF_D and rebuild"),
             ("Coupons (plate 1)", "DP-M-106-A_bush_fit_coupon", "bush hole, snap slabs, stem pegs lying (7.8..8.1); 0 support", "1 each", "bush hole + 2 snap slabs + stem pegs 7.8 / 7.9 / 8.0 / 8.1 in the magnetic-stand clamp; write the measured fits into the README")]
    ys = (SH - 30, SH - 30, 149, 149, 83)
    hs = (108, 108, 56, 56, 56)
    for k, (name, key, orient_s, qty, post) in enumerate(cards):
        x0 = BIND + 6 + (k % 2) * 190
        y0, hh = ys[k], hs[k]
        ax.add_patch(plt.Rectangle((x0, y0 - hh), 182, hh, fill=False, lw=0.8))
        ax.text(x0 + 3, y0 - 6, "PRINT CARD  " + name, fontsize=9, weight="bold")
        ln = info.get(key, "")
        tm = ln.split("time=")[1].split("filament")[0].strip() if "time=" in ln else "?"
        fil = ln.split("filament=")[1].split(" g")[0] if "filament=" in ln else "?"
        sup = ln.split("SUPPORT blocks=")[1].split()[0] if "SUPPORT blocks=" in ln else "?"
        txt = ("Quantity: %s\nMaterial / colour: PETG, white (Bambu PETG Basic)\nPrinter / nozzle: Bambu Lab H2D, 0.4 mm standard\nProcess: user template '0.20mm Standard @BBL H2D - Lukasz' (layer 0.20 mm; walls, top/bottom and\n  infill as in the template [?: read them in Studio]); tree support, threshold 30 deg, PETG interface\nOrientation: %s\nSlicer result: time %s, filament %s g, support blocks %s\nBrim: none planned\nPost-processing: %s\nHardware: none (snap-fits only; no screws, no inserts)\nTolerance: %s" % (qty, orient_s, tm, fil, sup, post, GENERAL_TOL))
        ax.text(x0 + 3, y0 - 14, txt, fontsize=6.6, va="top", linespacing=1.45)
        if key in ("DP-M-101-A_tray", "DP-M-102-A_cap"):
            m = trimesh.load(os.path.join(OUT, "print", key + ".stl"))
            sc = 1.0
            draw_geom(ax, silhouette(m, 0, 1), sc, (x0 + 100 - m.bounds[0][0], y0 - 100 - m.bounds[0][1]), fc="#eeeeee")
            ax.text(x0 + 100, y0 - 104.5, "bed plan 1:1", fontsize=5.5)
    save(sh, "DP-M-200-A_print_cards")


def main():
    M = {n: L(n) for n in ("tray", "cap", "bush", "ref_pcb", "ref_led", "ref_nut")}
    led = json.load(open(os.path.join(OUT, "led_beam.json")))
    sheet_assembly(M)
    sheet_tray(M)
    sheet_cap(M)
    sheet_bush(M)
    sheet_led(M, led)
    sheet_stem(M)
    sheet_clip()
    sheet_cards(M)
    print(sorted(os.listdir(DRW)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
