"""make_drawings.py - ISO-style drawing set of the diff-probe enclosure v0.3 as PDF (A3 landscape, frame ISO 5457, title block after ISO 7200, first-angle projection) + print cards.

PURPOSE
    Deliverable of AGENTS.md section 8a / KB 17-DRW, 17-PRN for the printed parts of the SHORT rounded housing: assembly (front, plan, rear view), tray, cap, FRONT-END drawing (what sticks out at
    R1 / R2), REAR drawing with the cable path (rear slot, SMA neck, LiYY with the tie anchor, SMA plug outside), OUTLINE drawing (section y = 0 with the housing outline, clearances to the SMA flange and
    nut, comparison with v02), STEM joint drawing, STEM ACCEPTANCE SHEET (options, fit strategy, strength, sources) and print cards. The cable clip drawing DP-M-104-A is the unchanged v02 drawing (copied).
    Views are made from the assembly-pose meshes written by diffprobe_enclosure_builder.py (silhouettes = union of projected triangles, sections = mesh sections with hatching); dimensions are
    placed by hand-coded rules from the builder constants (they are the model values, not measured from the pictures).

USAGE
    cd ...\\diff-probe\\cad\\enclosure_v03 ; python -B make_drawings.py            (Python 3.12, numpy, trimesh, shapely, matplotlib; needs out\\*.stl, out\\front_geometry.json,
    out\\calcs.txt, out\\checks.txt, out\\slice_parts.txt, reference\\STAND_REFERENCE.md)
    Output: drawings\\DP-M-000-D_assembly.pdf, DP-M-101-D_tray.pdf, DP-M-102-D_cap.pdf, DP-M-110-D_front_end.pdf, DP-M-111-D_stem_joint.pdf, DP-M-112-D_rear_cable_path.pdf, DP-M-113-D_outline_section.pdf,
    DP-M-114-D_stem_acceptance.pdf, DP-M-115-D_probe_on_DUT.pdf, DP-M-200-D_print_cards.pdf and a PNG of every page (drawings\\png\\) for the visual check. Exit 0.

CONSTANTS
    SHEET 420 x 297 mm (A3), MARGIN 10 mm (20 mm binding edge on the left), GENERAL_TOL +-0.2 mm (FDM, PETG [?]: to be confirmed by the coupons), PROJECTION first angle (ISO 5456-2 symbol drawn as text),
    SCALE per drawing (printed in the title block), line widths 0.25 mm (thin) / 0.5 mm (outline) as plotted. View conventions: plan = from +z (x right, y up); front view = from -y (x right, z up);
    rear view = from +x (y right, z up); view from the front end = from -x (paper right = -y). Printing data on the cards come from out\\slice_parts.txt (Bambu Studio headless, user's H2D PETG template).

STATUS
    2026-12-23 v0.3 drawing set generated from the model; checked by viewing the PNGs. Dimensions on the drawings are model values; fit values are [?] until the coupons are printed. State change: writes drawings\\ only.
"""
import json
import math
import os
import shutil
import sys
import textwrap

import matplotlib
import numpy as np
import trimesh
from shapely.geometry import Point, Polygon, box as sbox
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch
from matplotlib.path import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import diffprobe_enclosure_builder as B  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
DRW = os.path.join(HERE, "drawings")
V02 = os.path.join(os.path.dirname(HERE), "enclosure_v02", "drawings")
os.makedirs(os.path.join(DRW, "png"), exist_ok=True)
SW, SH, MARGIN, BIND = 420.0, 297.0, 10.0, 20.0
DATE, AUTHOR = "2026-12-23 (rev D)", "mechanical agent"
GENERAL_TOL = "general tolerance +-0.2 mm (FDM PETG) [?]"
V02_BOX = dict(x0=128.35, x1=231.30, z0=-11.6, z1=6.5, w=28.7)   # v02 housing (README v02): 103 x 28.7 x 18.1


def L(n):
    return trimesh.load(os.path.join(OUT, n + ".stl"))


def read(name):
    return open(os.path.join(OUT, name), encoding="utf-8").read()


class Sheet:
    def __init__(self, number, title, scale, sheet="1/1", part_mass="-", rev="D"):
        self.fig = plt.figure(figsize=(SW / 25.4, SH / 25.4))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, SW)
        self.ax.set_ylim(0, SH)
        self.ax.axis("off")
        self.number, self.title = number, title
        self.frame(scale, sheet, part_mass, rev)

    def frame(self, scale, sheet, mass, rev):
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
        t(x0 + 2, y0 + 36, "Diff-probe encl. v0.3 | " + self.title, 8.5, weight="bold")
        t(x0 + 122, y0 + 36, "Dwg no. " + self.number, 9, weight="bold")
        t(x0 + 2, y0 + 21, "Scale %s" % scale, 6.5)
        t(x0 + 62, y0 + 21, "Mass / print: %s" % mass, 6.5)
        t(x0 + 122, y0 + 21, "Sheet %s   Rev %s   %s" % (sheet, rev, DATE))
        t(x0 + 2, y0 + 7, "Drawn: %s  (all dimensions mm)" % AUTHOR, 6.5)
        t(x0 + 62, y0 + 7, "gen. tol. +-0.2 mm [?]", 6.5)
        t(x0 + 122, y0 + 7, "First angle, ISO 5456-2 / 128 / 129-1", 6.5)
        a.text(BIND + 3, MARGIN + 3, "Material: white PETG (Bambu Lab H2D, 0.4 mm nozzle). NOT PRINTED YET - fits [?] until the coupons are measured.", fontsize=6.5, va="bottom")


def silhouette(mesh, to2d_idx, sign=(1, 1)):
    i, j = to2d_idx
    tri = mesh.vertices[mesh.faces][:, :, [i, j]] * np.array(sign)
    polys = [Polygon(t) for t in tri if abs(np.cross(t[1] - t[0], t[2] - t[0])) > 1e-9]
    return unary_union([p.buffer(0.001) for p in polys])


PLAN, FRONT, REAR, NOSE = (0, 1), (0, 2), (1, 2), (1, 2)       # silhouette index pairs (NOSE view uses sign (-1, 1))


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


def note(ax, x, y, s, width=120, fs=6.6, **k):
    """Wrapped note text block with its top-left corner at paper (x, y)."""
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


def balloon(ax, x, y, n):
    ax.add_patch(plt.Circle((x, y), 3.2, fill=False, lw=0.6))
    ax.text(x, y, str(n), ha="center", va="center", fontsize=7)


def pcb_poly():
    pcb = B.load_pcb()
    return Polygon([(x, B.Y0 - y) for x, y in pcb["outline"]]).buffer(0)


def slice_info():
    p = os.path.join(OUT, "slice_parts.txt")
    info = {}
    if os.path.exists(p):
        for ln in open(p, encoding="utf-8").read().splitlines():
            parts = ln.split()
            if parts:
                info[parts[0]] = ln
    return info


def sl_field(info, key, what):
    ln = info.get(key, "")
    if what == "time":
        return ln.split("time=")[1].split("filament")[0].strip() if "time=" in ln else "?"
    if what == "fil":
        return ln.split("filament=")[1].split(" g")[0] if "filament=" in ln else "?"
    return ln.split("SUPPORT blocks=")[1].split()[0] if "SUPPORT blocks=" in ln else "?"


# ------------------------------------------------------------------------------------------------------------------------------
def sheet_assembly(M, info):
    sh = Sheet("DP-M-000-D", "Assembly", "2.5:1 (front, plan), 4:1 (rear view)")
    ax, s = sh.ax, 2.5
    ax.text(BIND + 4, SH - 18, "ASSEMBLY - 1 tray DP-M-101-D (with the printed stem dia 8), 2 cap DP-M-102-D, 3 cable clip DP-M-104-A (optional, unchanged), 4 mini cable tie (LiYY anchor); PCB, SMA lead, LiYY, J3 plug as references", fontsize=7.5)
    xend = B.STEM_TIP_X
    org_f = (BIND + 8 - B.X_FW * s, 215)
    for nm in ("tray", "cap"):
        draw_geom(ax, silhouette(M[nm], FRONT), s, org_f, fc="#f2f2f2")
    draw_geom(ax, silhouette(M["ref_pcb"], FRONT), s, org_f, fc="#9ad0aa", lw=0.4)
    draw_geom(ax, silhouette(M["ref_smaplug"], FRONT).intersection(sbox(0, -20, 215, 20)), s, org_f, lw=0.4, ls="--", fc="#e8eaf6")
    draw_geom(ax, silhouette(M["jacket"], FRONT).intersection(sbox(0, -20, 215, 20)), s, org_f, lw=0.4, ls="--", fc="#f5deb3")
    label(ax, B.X_FW, B.Z_TOP + 12, "FRONT VIEW (from -y): dashed = SMA plug + sleeve and LiYY OUTSIDE the rear wall", s, org_f)
    dim_h(ax, B.X_FW, B.X_RO, B.Z_TOP, "%.2f housing" % (B.X_RO - B.X_FW), s, org_f, off=4)
    dim_h(ax, B.X_FW, xend, B.Z_TOP, "%.1f with stem" % (xend - B.X_FW), s, org_f, off=12)
    dim_v(ax, B.Z_BOT, B.Z_TOP, B.X_FW, "%.2f" % (B.Z_TOP - B.Z_BOT), s, org_f, off=-6)
    dim_h(ax, B.X_RO, xend, B.Z_BOT, "stem %.0f" % B.STEM_L, s, org_f, off=-8)
    for (bx_, bz_, n_, tx_, tz_) in ((B.X_FW + 25, B.Z_TOP + 7, 2, B.X_FW + 30, B.Z_TOP - 0.5), (B.X_FW + 22, B.Z_BOT - 6, 1, B.X_FW + 24, B.Z_BOT + 0.5), (B.X_RO + 10, B.Z_TOP + 7, 4, B.X_RO - 3.0, B.CAB_Z + 2.0)):
        ax.plot([org_f[0] + bx_ * s, org_f[0] + tx_ * s], [org_f[1] + bz_ * s, org_f[1] + tz_ * s], "k", lw=0.4)
        balloon(ax, org_f[0] + bx_ * s, org_f[1] + bz_ * s, n_)
    org_p = (BIND + 8 - B.X_FW * s, 135)
    draw_geom(ax, silhouette(M["tray"], PLAN), s, org_p, fc="#f2f2f2")
    draw_geom(ax, silhouette(M["cap"], PLAN), s, org_p, fc="#eaf1f8", lw=0.5)
    draw_geom(ax, silhouette(M["ref_pcb"], PLAN), s, org_p, fc="#9ad0aa", lw=0.4, alpha=0.6)
    draw_geom(ax, silhouette(M["ref_smaplug"], PLAN).intersection(sbox(0, -20, 215, 20)), s, org_p, lw=0.4, ls="--", fc="#e8eaf6")
    draw_geom(ax, silhouette(M["jacket"], PLAN).intersection(sbox(0, -20, 215, 20)), s, org_p, lw=0.4, ls="--", fc="#f5deb3")
    lab = sbox(B.LABEL_X0, -B.LABEL_W / 2, B.LABEL_X0 + B.LABEL_L, B.LABEL_W / 2)
    draw_geom(ax, lab, s, org_p, lw=0.4, ls="--")
    label(ax, B.X_FW, B.HW + 4, "PLAN (from +z, label side): dashed = label recess, SMA plug, LiYY", s, org_p)
    dim_v(ax, -B.HW, B.HW, B.X_FW, "%.1f wide" % (2 * B.HW), s, org_p, off=-6)
    ax.annotate("PCB nose + J1 pads exposed (DP-M-110-D)", xy=(org_p[0] + 126.5 * s, org_p[1]), xytext=(org_p[0] + 134 * s, org_p[1] - 22 * s), fontsize=7, arrowprops=dict(arrowstyle="->", lw=0.5))
    ax.annotate("rear slot: SMA neck + LiYY (DP-M-112-D)", xy=(org_p[0] + (B.X_RO - 1) * s, org_p[1]), xytext=(org_p[0] + (B.X_RO - 40) * s, org_p[1] + 20 * s), fontsize=7, arrowprops=dict(arrowstyle="->", lw=0.5))
    ax.annotate("printed stem dia 8 (rear, -y)", xy=(org_p[0] + (B.X_RO + 8) * s, org_p[1] + B.STEM_Y * s), xytext=(org_p[0] + (B.X_RO - 20) * s, org_p[1] - 20 * s), fontsize=7, arrowprops=dict(arrowstyle="->", lw=0.5))
    org_e, s3 = (322, 112), 3.4
    draw_geom(ax, silhouette(M["tray"], REAR), s3, org_e, fc="#f2f2f2")
    draw_geom(ax, silhouette(M["cap"], REAR), s3, org_e, fc="#e4eef8", lw=0.5)
    draw_geom(ax, Point(0, 0).buffer(B.NUT_R, 6), s3, org_e, fc="#c5cae9", lw=0.4)
    draw_geom(ax, Point(0, B.CAB_Z).buffer(B.CABLE_D / 2, 32), s3, org_e, fc="#aa5500")
    ax.text(org_e[0] - 55, org_e[1] + 28, "REAR VIEW (from +x), 4:1: plug nut (corners r %.2f) on the neck,\nLiYY z %.2f below it, stem lower left (y %.0f)" % (B.NUT_R, B.CAB_Z, B.STEM_Y), fontsize=6.5)
    ax.text(BIND + 8, 86, "PARTS LIST (ISO 7573)\n1  DP-M-101-D tray with stem, PETG, 1\n2  DP-M-102-D cap, PETG, 1\n3  DP-M-104-A cable clip (unchanged from v01 / v02), PETG, 2 (optional)\n4  mini cable tie, band <= 1.8 x 0.5, about 100 mm (anchor on the LiYY), 1 (+ spares)\n-  PCB diff-probe.kicad_pcb; SMA lead Amphenol 095-850-249-018 (RG-174 2.7) screwed on OUTSIDE; LiYY 4x0.14 dia 3.9; Molex 502439-0400 + 4 x 502438-0100 (references)\nNo screws, no inserts, no bush, no metal stem.\nUNDERSIDE: flat inclined DUT plane, %.2f deg (DP-M-113-D, DP-M-115-D)." % B.THETA_DEG,
            fontsize=6.6, va="top", linespacing=1.45)
    note(ax, BIND + 8, 44, "ASSEMBLY ORDER (all steps swept, checks.txt A1..A5): (1) PCB assembly with the J3 plug, cores and the LiYY (tie on the jacket) lowered into the open tray: neck and cable drop through the rear slot; (2) cap snapped on; (3) the lead's SMA plug screwed onto the jack OUTSIDE (the order of 1 and 3 is free: A1b); 8 mm wrench from above.", width=120, fs=6.6)
    save(sh, "DP-M-000-D_assembly")


def sheet_tray(M, info):
    sh = Sheet("DP-M-101-D", "Tray (back half)", "1.5:1 (views), 3:1 (sections)", part_mass="%s g" % sl_field(info, "DP-M-101-D_tray", "fil"))
    ax, s = sh.ax, 1.5
    t = M["tray"]
    org = (BIND + 8 - B.X_FW * s, 62)
    draw_geom(ax, silhouette(t, PLAN), s, org, lw=0.4, ls="--")
    draw_geom(ax, section_geom(t, [0, 0, -5.6], [0, 0, 1], lambda p: (p[0], p[1])), s, org, hatch="////", lw=0.8)
    label(ax, B.X_FW, 17, "PLAN section at z = -5.6 (from +z); dashed = outer outline", s, org)
    dim_h(ax, B.X_FW, B.STEM_TIP_X, -B.HW, "%.1f with stem" % (B.STEM_TIP_X - B.X_FW), s, org, off=-12)
    dim_v(ax, -B.HW, B.HW, B.X_FW, "%.1f" % (2 * B.HW), s, org, off=-6)
    dim_h(ax, B.X_FW, B.X_RO, -B.HW, "housing %.2f" % (B.X_RO - B.X_FW), s, org, off=-4)
    org2 = (BIND + 8 - B.X_FW * s, 150)
    draw_geom(ax, section_geom(t, [0, B.STEM_Y, 0], [0, 1, 0], lambda p: (p[0], p[2])), s, org2, hatch="////", lw=0.8)
    draw_geom(ax, section_geom(t, [0, 0, 0], [0, 1, 0], lambda p: (p[0], p[2])), s, org2, lw=0.3, ec="#888888")
    label(ax, B.X_FW, B.Z_TOP + 8, "SECTION A-A (y = %.0f: stem axis, stop block, wall; thin line: section y = 0 with the slot)" % B.STEM_Y, s, org2)
    dim_v(ax, B.Z_BOT, B.Z_TOP, B.X_FW, "%.2f" % (B.Z_TOP - B.Z_BOT), s, org2, off=-6)
    dim_h(ax, B.X_FI, B.X_RI, B.Z_TOP, "cavity %.2f" % (B.X_RI - B.X_FI), s, org2, off=4)
    dim_v(ax, B.Z_FT, B.Z_PCB_BOT, B.X_RI + 1, "%.1f" % (B.Z_PCB_BOT - B.Z_FT), s, org2, off=6)
    s3 = 3.0
    o_b = (BIND + 40 + 14.5 * s3, 228)
    draw_geom(ax, section_geom(t, [150.0, 0, 0], [1, 0, 0], lambda p: (p[1], p[2])), s3, o_b, hatch="////", lw=0.8)
    ax.text(BIND + 8, 281, "SECTION B-B (x = 150), 3:1: lower body R%.0f, wall 2.0, ledge, hook groove" % B.RC_BOT, fontsize=6.6)
    dim_h(ax, -B.HW, B.HW, B.Z_BOT, "%.1f" % (2 * B.HW), s3, o_b, off=-7)
    o_c = (265 + 0 * s3, 228)
    draw_geom(ax, section_geom(t, [176.8, 0, 0], [1, 0, 0], lambda p: (p[1], p[2])), s3, o_c, hatch="////", lw=0.8)
    ax.text(215, 281, "SECTION C-C (x = 176.8, rear wall), 3:1: slot %.2f / %.2f, saddle, stem" % (B.SLOT_W, B.CAB_SLOT_W), fontsize=6.6)
    dim_h(ax, -B.SLOT_W / 2, B.SLOT_W / 2, B.Z_SLOT_STEP + 1.5, "%.2f" % B.SLOT_W, s3, o_c, off=0)
    dim_h(ax, -B.CAB_SLOT_W / 2, B.CAB_SLOT_W / 2, B.CAB_Z, "%.1f" % B.CAB_SLOT_W, s3, o_c, off=0)
    note(ax, 250, 190, "FRONT (user 2026-12-18 22:57): wing blocks x %.2f..%.2f (|y - %.2f| > %.1f) stand %.2f in front of the board shoulders (x %.2f) = -x stop; centre notch face x %.2f (R pad rear edge %.3f + %.2f); open below the board between the wings and the cavity (x %.2f .. %.2f: the floor would be < 1.6 thick there); slit z %.2f..%.2f; cavity front x %.2f. UNDERSIDE: inclined DUT plane, nothing below it (DP-M-113-D)."
         % (B.X_FW, B.WING_BACK, B.YC, B.NOTCH_HW, B.SHOULDER_X - B.WING_BACK, B.SHOULDER_X, B.X_FC, B.R_PAD_X[1], B.FRONT_CLEAR, B.WING_BACK, B.X_FI, B.SLIT_Z[0], B.SLIT_Z[1], B.X_FI), width=80)
    note(ax, 250, 160, "REAR: wall x %.2f..%.2f (%.1f) between the SMA flange (x %.2f) and the plug nut face (x %.2f): top-open slot, wide part %.2f (neck dia %.2f) down to z %.2f, narrow part %.1f with a round saddle (LiYY axis z %.2f). Pads x %.2f..%.2f beside the slot (z <= %.1f), tie pocket in the floor x %.2f..%.2f (floor left %.1f). +x PCB stop blocks x %.1f..%.2f, |y| %.1f..%.2f, z <= -0.2. Rear recess z > %.2f for the cap tab. Section profile R%.0f (top, cap) / R%.0f (back), plan R%.0f; seam z %.1f; side walls end at z %.1f. Hook groove = hook %.1f + %.2f clearance. Stem dia %.1f (tunable STEM_D), free length %.0f, lying along +x, axis y %.1f z %.2f."
         % (B.X_RI, B.X_RO, B.T_END_REAR, B.SMA_FLANGE_X, B.SMA_THREAD_X0, B.SLOT_W, 2 * B.SMA_NECK_R, B.Z_SLOT_STEP, B.CAB_SLOT_W, B.CAB_Z, B.PAD_X0, B.X_RI, B.PAD_Z_TOP, B.TIE_POCKET_X[0], B.TIE_POCKET_X[1], B.TIE_POCKET_Z - B.Z_BOT, B.STOP_X[0], B.STOP_X[1], B.STOP_Y[0], B.STOP_Y[1], B.Z_WT_TOP, B.RC_TOP, B.RC_BOT, B.R_CORNER, B.Z_SEAM_T, B.Z_SIDE_TOP, B.HOOK_D, B.GROOVE_CLEAR, B.STEM_D, B.STEM_L, B.STEM_Y, B.STEM_Z), width=80)
    note(ax, 250, 84, "Print: INCLINED UNDERSIDE (theta %.2f deg) on the bed, slicer support blocks: %s (under the flat rear bottom and the stem); print card DP-M-200-D. %s" % (B.THETA_DEG, sl_field(info, "DP-M-101-D_tray", "sup"), GENERAL_TOL), width=80, fs=6.6)
    save(sh, "DP-M-101-D_tray")


def sheet_cap(M, info):
    sh = Sheet("DP-M-102-D", "Cap (label half)", "1.5:1 (views), 3:1 (section)", part_mass="%s g" % sl_field(info, "DP-M-102-D_cap", "fil"))
    ax, s = sh.ax, 1.5
    c = M["cap"]
    org = (BIND + 8 - B.X_FW * s, 62)
    draw_geom(ax, silhouette(c, PLAN), s, org)
    draw_geom(ax, section_geom(c, [0, 0, 2.0], [0, 0, 1], lambda p: (p[0], p[1])), s, org, hatch="////", lw=0.8)
    label(ax, B.X_FW, 17, "PLAN (from +z, label face) with section at z = 2 (front wall, skirts, pillars, tab)", s, org)
    lab = sbox(B.LABEL_X0, -B.LABEL_W / 2, B.LABEL_X0 + B.LABEL_L, B.LABEL_W / 2)
    draw_geom(ax, lab, s, org, lw=0.4, ls="--")
    dim_h(ax, B.LABEL_X0, B.LABEL_X0 + B.LABEL_L, B.LABEL_W / 2, "recess %.1f x %.1f, R%.1f, depth %.1f" % (B.LABEL_L, B.LABEL_W, B.LABEL_R, B.LABEL_DEPTH), s, org, off=4)
    dim_h(ax, B.X_FW, B.X_RO, -B.HW, "%.2f (tab to the rear face)" % (B.X_RO - B.X_FW), s, org, off=-10)
    org2 = (BIND + 8 - B.X_FW * s, 150)
    draw_geom(ax, section_geom(c, [0, 0, 0], [0, 1, 0], lambda p: (p[0], p[2])), s, org2, hatch="////", lw=0.8)
    label(ax, B.X_FW, B.Z_TOP + 8, "SECTION A-A (y = 0): plate %.1f, front wall behind the resistors (x %.2f..%.2f, z %.2f..%.2f), rear tab over the neck slot" % (B.T_PLATE, B.X_FC, B.X_FI, B.SLIT_Z[1], B.Z_CEIL), s, org2)
    dim_v(ax, B.Z_CEIL, B.Z_TOP, B.X_FW, "%.1f" % B.T_PLATE, s, org2, off=-6)
    s3 = 3.0
    org3 = (BIND + 10 + 15 * s3, 232)
    draw_geom(ax, section_geom(c, [141.0, 0, 0], [1, 0, 0], lambda p: (p[1], p[2])), s3, org3, hatch="////", lw=0.8)
    ax.text(BIND + 8, 281, "SECTION B-B (x = 141, through a tongue), 3:1: shell R%.0f / inner R%.1f, skirt 1.6, hook" % (B.RC_TOP, B.RC_TOP - B.T_SKIRT), fontsize=6.6)
    dim_h(ax, -B.HW, B.HW, B.Z_TOP, "%.1f" % (2 * B.HW), s3, org3, off=4)
    dim_v(ax, B.Z_SEAM_C, B.Z_TOP, B.HW, "%.1f skirt + arc" % (B.Z_TOP - B.Z_SEAM_C), s3, org3, off=6)
    note(ax, 250, 262, "SNAP TONGUES (%d): curved shell strips 1.6 x %.0f (skirt %.1f + quarter arc R%.1f, root at the plate), hook %.1f deep, 45/45 deg flanks, slits %.1f from the arc start down; class once (<= 3 openings): root strain 0.31 %% (worst case 0.61 %%, limit 0.80 %%), assembly about 16 N, release about 16 N for six hooks of width 7 [calc]. Pillars dia %.1f press the PCB top. Plate %.1f, skirt %.1f, plan corner R%.0f. Rear tab x %.2f..%.2f, |y| < %.1f closes the slot above the SMA neck. %s"
         % (len(B.TONGUES), B.TONGUES[0][2], -0.45 - B.HOOK_CREST_Z, B.RC_TOP - 0.8, B.HOOK_D, B.SLIT_W, B.PILLAR_D, B.T_PLATE, B.T_SKIRT, B.R_CORNER, B.X_RI - B.GAP, B.X_RO, B.TAB_HW, GENERAL_TOL), width=80)
    ax.text(250, 205, "Print: label face down (rounded top edges start on the bed), front wall, skirts and tongues up; slicer support blocks: %s." % sl_field(info, "DP-M-102-D_cap", "sup"), fontsize=6.6)
    save(sh, "DP-M-102-D_cap")


def sheet_front(M, fg):
    sh = Sheet("DP-M-110-D", "Front end at R1 / R2 (J1 nose)", "6:1 (plan), 4:1 (sections), 3:1 (front)")
    ax, s = sh.ax, 6.0
    pcb = pcb_poly()
    house = B.outline_tray()
    exposed = pcb.difference(house).intersection(sbox(100, -30, 140, 30))
    org = (BIND + 8 - 122.5 * s, 178)
    clipx = sbox(100, -30, 146, 30)
    draw_geom(ax, pcb.intersection(clipx), s, org, fc="#c8e6c9", lw=0.6)
    draw_geom(ax, silhouette(M["tray"], PLAN).intersection(clipx), s, org, lw=0.6, ls="-", ec="#444444", fc="#bbbbbb", alpha=0.45)
    draw_geom(ax, silhouette(M["cap"], PLAN).intersection(clipx), s, org, lw=0.4, ls="--", ec="#1565c0")
    draw_geom(ax, exposed, s, org, fc="none", hatch="xxxx", ec="#d32f2f", lw=0.8)
    for ref, col in (("R1", "#ffb300"), ("R2", "#ffb300"), ("J1", "#ffd54f")):
        d = fg[ref]
        draw_geom(ax, sbox(d["pad_x"][0], d["pad_y_my_frame"][0], d["pad_x"][1], d["pad_y_my_frame"][1]), s, org, fc=col, lw=0.5)
        ax.text(org[0] + d["pad_x"][0] * s + 1, org[1] + (d["pad_y_my_frame"][1] + 0.3) * s, ref, fontsize=7, weight="bold")
    label(ax, 123.0, 15.5, "PLAN (from +z): red hatch = PCB area OUTSIDE the housing (exposed): J1 pads, nose, R1 / R2 pads; solid line = tray, dashed = cap", s, org, fs=6.5)
    dim_h(ax, B.NOSE_X0, B.X_FW, -B.NOTCH_HW - 1.0, "%.2f" % (B.X_FW - B.NOSE_X0), s, org, off=-12)
    dim_h(ax, B.NOSE_X0, B.X_FC, B.NOTCH_HW + 1.0, "%.2f (centre)" % (B.X_FC - B.NOSE_X0), s, org, off=4)
    dim_h(ax, fg["R1"]["pad_x"][1], B.X_FC, 3.2, "%.2f" % B.FRONT_CLEAR, s, org, off=0)
    ax.annotate("wing face x %.2f\n(R pad front edge %.3f)" % (B.X_FW, B.R_PAD_X[0]), xy=(org[0] + B.X_FW * s, org[1] - 7.5 * s), xytext=(org[0] + 124 * s, org[1] - 12.5 * s), fontsize=6.5, arrowprops=dict(arrowstyle="->", lw=0.5))
    ax.annotate("centre face x %.2f\n(R pad rear edge %.3f + %.2f)" % (B.X_FC, B.R_PAD_X[1], B.FRONT_CLEAR), xy=(org[0] + B.X_FC * s, org[1] + 3.5 * s), xytext=(org[0] + 133 * s, org[1] + 11.5 * s), fontsize=6.5, arrowprops=dict(arrowstyle="->", lw=0.5))
    ax.annotate("board shoulder x %.2f\n(wing back %.2f: 0.10 gap = -x stop)" % (B.SHOULDER_X, B.WING_BACK), xy=(org[0] + B.SHOULDER_X * s, org[1] + 6.5 * s), xytext=(org[0] + 133.5 * s, org[1] + 14 * s), fontsize=6.5, arrowprops=dict(arrowstyle="->", lw=0.5))
    s4 = 4.0
    for k, (yy, ttl) in enumerate(((0.0, "SECTION y = 0 (nose + notch)"), (6.0, "SECTION y = +6 (wing)"))):
        o = (170 - 122.5 * s4 + k * 100.0 + 8, 225)
        for nm, col, hat in (("tray", "#e8e8e8", "////"), ("cap", "#d6e4f0", "\\\\\\\\"), ("ref_pcb", "#9ad0aa", None), ("ref_led", "#ffd700", None), ("ref_j1", "#ffd54f", None), ("ref_comp_top", "#555555", None)):
            g = section_geom(M[nm], [0, yy, 0], [0, 1, 0], lambda p: (p[0], p[2])).intersection(sbox(122, -14, 142, 8))
            draw_geom(ax, g, s4, o, fc=col, hatch=hat, lw=0.5)
        ax.text(o[0] + 122.5 * s4, o[1] + 8 * s4 + 3, ttl, fontsize=7)
        dim_v(ax, B.SLIT_Z[0], B.SLIT_Z[1], 131.0, "slit %.2f" % (B.SLIT_Z[1] - B.SLIT_Z[0]), s4, o, off=6)
    ax.text(300, 175, "LED D3: no window; with the probe on the DUT the\nbeam (toward -x) leaves under the nose towards the DUT\nsurface (INFO ray test, checks.txt section 4)", fontsize=6.5, va="top")
    s3 = 3.0
    o3 = (320, 95)
    draw_geom(ax, silhouette(M["tray"], NOSE, (-1, 1)), s3, o3, fc="#f2f2f2", lw=0.5)
    draw_geom(ax, silhouette(M["cap"], NOSE, (-1, 1)), s3, o3, fc="#e4eef8", lw=0.4)
    draw_geom(ax, silhouette(M["ref_pcb"].copy().slice_plane([B.X_FW + 0.2, 0, 0], [-1, 0, 0]), NOSE, (-1, 1)), s3, o3, fc="#9ad0aa", lw=0.4)
    ax.text(o3[0] - 52, o3[1] + 29, "VIEW FROM THE FRONT END (-x), 3:1: rounded section, wings, notch, slit, open below the board", fontsize=6.3)
    rows = ["POSITIONS (from diff-probe.kicad_pcb; KiCad X, Y / my frame x, y = 98 - Y), mm",
            "R1  at (129.286, 96.700)  pads x %.3f..%.3f  KiCad Y %.3f..%.3f  y %.3f..%.3f" % (*fg["R1"]["pad_x"], *fg["R1"]["pad_kicad_y"], *fg["R1"]["pad_y_my_frame"]),
            "R2  at (129.286, 99.314)  pads x %.3f..%.3f  KiCad Y %.3f..%.3f  y %.3f..%.3f" % (*fg["R2"]["pad_x"], *fg["R2"]["pad_kicad_y"], *fg["R2"]["pad_y_my_frame"]),
            "J1  at (126.700, 98.000)  pads x %.3f..%.3f  KiCad Y %.3f..%.3f  y %.3f..%.3f (pads 0.3 wider than the 5.0 mm nose)" % (*fg["J1"]["pad_x"], *fg["J1"]["pad_kicad_y"], *fg["J1"]["pad_y_my_frame"]),
            "PCB nose: tip x %.2f, width 5.0 (Y 95.53..100.53), shoulder x %.2f (|y| 3.8..8.55), second step x 130.35 / full width from x 133.4" % (B.NOSE_X0, B.SHOULDER_X),
            "Housing front: wings x %.2f, centre face x %.2f, cavity x %.2f, slit z %.2f..%.2f; exposed PCB %.1f mm2; J1 pads %.2f mm in front of the wings" % (B.X_FW, B.X_FC, B.X_FI, B.SLIT_Z[0], B.SLIT_Z[1], fg["exposed_region"]["area_mm2"], B.X_FW - fg["J1"]["pad_x"][1])]
    ax.text(BIND + 8, 74, "\n".join(rows), fontsize=6.4, va="top", linespacing=1.5)
    ret = ("RETENTION: -x (pulling out of the adapter): wing blocks %.1f thick in front of the shoulders, 0.10 gap, 10 N total -> calc section 4 (2.4 MPa). +x (insertion): two stop blocks x %.1f..%.2f (merged with the rear wall) behind the board rear edge (173.85), 20 N -> 6.9 MPa. z: slit 0.15 above / below the board, 2 ledges 1.6 wide, 4 cap pillars dia 2.4. y: side gaps 0.30. "
           "TIP ADAPTER: free space in front of x %.2f over the whole height; the adapter may be as wide as the notch (%.1f) at the resistors. Wings, slit and notch as in v02 (user: covered area starts at R1 / R2); below the board the front block between the wings and the cavity is removed (sloped underside)." % (B.WING_BACK - B.X_FW, B.STOP_X[0], B.X_RO, B.X_FW, 2 * B.NOTCH_HW))
    note(ax, 230, 160, ret, width=95, fs=6.3)
    save(sh, "DP-M-110-D_front_end")


def sheet_rear(M):
    sh = Sheet("DP-M-112-D", "Rear end, cable path, order", "3:1 (plan, elevation), 4:1 (rear view)")
    ax, s = sh.ax, 3.0
    x0 = 160.0
    box = sbox(x0, -20, 218, 20)
    org_p = (BIND + 8 - x0 * s, 232)
    draw_geom(ax, section_geom(M["tray"], [0, 0, B.CAB_Z], [0, 0, 1], lambda p: (p[0], p[1])).intersection(box), s, org_p, hatch="////", lw=0.8)
    for nm, col in (("ref_sma", "#d7b46a"), ("ref_smaplug", "#c5cae9"), ("jacket", "#e0a050"), ("ref_tie", "#80cbc4"), ("wires", "#ffb74d")):
        draw_geom(ax, silhouette(M[nm], PLAN).intersection(box), s, org_p, fc=col, lw=0.5, alpha=0.85)
    label(ax, x0, 16.5, "PLAN, tray section z = %.1f (LiYY axis): jacket (orange), tie ring + head (teal) against the pad face, rear wall, SMA plug outside" % B.CAB_Z, s, org_p, fs=6.5)
    org_e = (BIND + 8 - x0 * s, 160)
    draw_geom(ax, section_geom(M["tray"], [0, 0, 0], [0, 1, 0], lambda p: (p[0], p[2])).intersection(sbox(x0, -14, 218, 8)), s, org_e, hatch="////", lw=0.8)
    draw_geom(ax, section_geom(M["cap"], [0, 0, 0], [0, 1, 0], lambda p: (p[0], p[2])).intersection(sbox(x0, -14, 218, 8)), s, org_e, hatch="\\\\\\\\", lw=0.8)
    for nm, col in (("ref_smaplug", "#c5cae9"), ("jacket", "#e0a050"), ("ref_sma", "#d7b46a"), ("ref_plug", "#ef9a9a"), ("ref_j3", "#b39ddb"), ("ref_tie", "#80cbc4")):
        draw_geom(ax, section_geom(M[nm], [0, 0, 0], [0, 1, 0], lambda p: (p[0], p[2])).intersection(sbox(x0, -14, 218, 8)), s, org_e, fc=col, lw=0.5, alpha=0.9)
    label(ax, x0, 9.5, "ELEVATION section y = 0: neck through the slot, cap tab above, nut and sleeve OUTSIDE, LiYY in the saddle below the nut", s, org_e, fs=6.5)
    for k, (xx, txt) in enumerate(((B.SMA_FLANGE_X, "flange face %.2f" % B.SMA_FLANGE_X), (B.X_RI, "wall inner %.2f" % B.X_RI), (B.X_RO, "rear face %.2f" % B.X_RO), (B.NUT_X[0], "nut face %.1f" % B.NUT_X[0]), (B.NUT_X[1], "hex ends %.1f" % B.NUT_X[1]))):
        ax.plot([org_e[0] + xx * s] * 2, [org_e[1] - (12.5 + 2.2 * k) * s, org_e[1] + 7.5 * s], color="#888888", lw=0.3, ls=":")
        ax.text(org_e[0] + xx * s + 0.8, org_e[1] - (12.8 + 2.2 * k) * s, txt, fontsize=5.8, va="top")
    dim_h(ax, B.X_RO, B.NUT_X[0], B.NUT_R + 1.0, "%.2f" % B.NUT_CLEAR, s, org_e, off=2)
    s4 = 4.0
    org_r = (348, 215)
    draw_geom(ax, section_geom(M["tray"], [B.X_RO - 1.0, 0, 0], [1, 0, 0], lambda p: (p[1], p[2])), s4, org_r, hatch="////", lw=0.8)
    draw_geom(ax, section_geom(M["cap"], [B.X_RO - 1.0, 0, 0], [1, 0, 0], lambda p: (p[1], p[2])), s4, org_r, hatch="\\\\\\\\", lw=0.8)
    draw_geom(ax, Point(0, 0).buffer(B.SMA_NECK_R, 48), s4, org_r, fc="#d7b46a", lw=0.5)
    draw_geom(ax, Point(0, B.CAB_Z).buffer(B.CABLE_D / 2, 48), s4, org_r, fc="#e0a050", lw=0.5)
    ax.text(org_r[0] - 55, org_r[1] + 25, "SECTION x = %.2f (in the rear wall), 4:1: neck, LiYY, slot, cap tab" % (B.X_RO - 1.0), fontsize=6.5)
    txt = ("REAR (v0.3): the wall x %.2f..%.2f stands between the SMA flange (front face x %.2f [mesh]) and the plug nut front face (x %.2f [model]): clearance wall rear face to the nut %.2f mm. The neck dia %.2f passes the top-open slot (%.2f wide); the lead's SMA plug (hex 12 + sleeve) and the nut are OUTSIDE: wrench from above and behind, the plug body is %.2f mm from the wall. "
           "LiYY (dia %.1f) lies in the saddle at z %.2f: its top (%.2f) clears the nut corners (r %.2f, nut can be turned any way) by %.2f, so the cable leaves straight; the cores (bundle about %.1f) rise from the jacket start x 172.8 to the J3 plug at z -5.1."
           % (B.X_RI, B.X_RO, B.SMA_FLANGE_X, B.SMA_THREAD_X0, B.NUT_CLEAR, 2 * B.SMA_NECK_R, B.SLOT_W, B.NUT_CLEAR, B.CABLE_D, B.CAB_Z, B.CAB_Z + B.CABLE_D / 2, B.NUT_R, (-B.NUT_R) - (B.CAB_Z + B.CABLE_D / 2), B.WIRES_D))
    note(ax, 28, 108, txt, width=118, fs=6.2)
    tie = ("STRAIN RELIEF (no bush): a mini cable tie (band <= 1.8 x 0.5 [?]) cinched around the jacket inside the wall, x %.2f..%.2f: the ring (OD about %.1f) cannot pass the narrow slot (%.1f); the head turned to the side bears on the pad faces (x %.2f); the floor pocket (x %.2f..%.2f, floor left %.1f) lets the ring pass under the jacket. "
           "Load path and numbers: calc section 2 (50 N: bearing 14.7 MPa, pads 8.5 MPa); the slip of the tie on the jacket is NOT calculable [?]: pull-test with a spring scale. The cable clip DP-M-104-A bundles RF lead and LiYY outside, behind the stem root."
           % (B.TIE_POCKET_X[0] + 0.1, B.PAD_X0 - 0.1, B.CABLE_D + 1.0, B.CAB_SLOT_W, B.PAD_X0, B.TIE_POCKET_X[0], B.TIE_POCKET_X[1], B.TIE_POCKET_Z - B.Z_BOT))
    note(ax, 28, 72, tie, width=118, fs=6.2)
    order = ("ASSEMBLY ORDER (swept, out\\checks.txt): A1 PCB assembly WITH the J3 plug mated, the cores and the LiYY (tie already on the jacket) lowered (-z) into the open tray: neck and jacket drop through the slot (61 positions, 0.00 mm3). A2 cap lowered, hooks flexed. A3 lead's SMA plug moved (-x) onto the thread outside, wrench lowered from above (A4). A5 service: cap lifted off. "
             "A1b with the SMA plug already screwed on also passes: the order is free. NEGATIVE CONTROLS [V]: a cap with relaxed hooks fails A2; a jack scaled x 1.25 (neck 6.7) fails A1. The J3 plug must be mated BEFORE the PCB goes in (there is no room behind the board). Window: the slot is open 5.85 x 2.27 between the neck and the LiYY.")
    note(ax, 232, 108, order, width=88, fs=6.2)
    save(sh, "DP-M-112-D_rear_cable_path")


def alt_angle(**kw):
    """Wedge angle (deg) if builder constants were changed (e.g. UNDER_T, NOSE_STANDOFF): used for the option list on the outline sheet; the constants are restored."""
    old = {k: getattr(B, k) for k in kw}
    for k, v in kw.items():
        setattr(B, k, v)
    m, _ = B.wedge_slope()
    for k, v in old.items():
        setattr(B, k, v)
    return math.degrees(math.atan(m))

def sheet_outline(M):
    sh = Sheet("DP-M-113-D", "Housing outline, wedge underside, DUT plane", "3:1 (elevation), 2:1 (plan), 5:1 (detail)")
    ax, s = sh.ax, 3.0
    x0 = 122.0
    org_e = (BIND + 6 - x0 * s, 190)
    box = sbox(x0, -19, 200, 8)
    for nm, col in (("tray", "#e8e8e8"), ("cap", "#d6e4f0")):
        draw_geom(ax, section_geom(M[nm], [0, 0, 0], [0, 1, 0], lambda p: (p[0], p[2])).intersection(box), s, org_e, fc=col, lw=0.4)
    for nm, col in (("ref_pcb", "#9ad0aa"), ("ref_sma", "#d7b46a"), ("ref_smaplug", "#c5cae9"), ("jacket", "#e0a050"), ("ref_plug", "#ef9a9a"), ("ref_j3", "#b39ddb"), ("ref_comp_top", "#666666"), ("ref_comp_bot", "#888888"), ("ref_led", "#ffd700")):
        draw_geom(ax, section_geom(M[nm], [0, 0, 0], [0, 1, 0], lambda p: (p[0], p[2])).intersection(box), s, org_e, fc=col, lw=0.4, alpha=0.9)
    # DUT plane (blue) = the inclined underside, extended in front of the housing
    xa, xb = 122.0, 160.0
    ax.plot([org_e[0] + xa * s, org_e[0] + xb * s], [org_e[1] + B.plane_z(xa) * s, org_e[1] + B.plane_z(xb) * s], color="#1565c0", lw=1.6)
    ax.text(org_e[0] + 124.0 * s, org_e[1] + (B.plane_z(124.0) - 4.2) * s, "BLUE = DUT plane = inclined underside, theta %.2f deg (slope %.4f)" % (B.THETA_DEG, B.M_SLOPE), fontsize=7, color="#1565c0", rotation=-B.THETA_DEG, rotation_mode="anchor")
    # housing outline (section y = 0 of the closed envelope): red; v0.2 outline dashed
    ol = Polygon([(B.X_FW, B.plane_z(B.X_FW)), (B.X_BOT_FLAT, B.Z_BOT), (B.X_RO, B.Z_BOT), (B.X_RO, B.Z_TOP), (B.X_FW, B.Z_TOP)])
    draw_geom(ax, ol, s, org_e, lw=1.6, ec="#d32f2f")
    draw_geom(ax, sbox(128.35, -11.6, 200.0, 6.5), s, org_e, lw=0.5, ec="#d32f2f", ls="--")
    ax.text(org_e[0] + (B.X_FW + 1) * s, org_e[1] + (B.Z_TOP + 2.5) * s, "RED = v0.3-D housing outline (section y = 0); dashed red = v0.2 (103 x 18.1)", fontsize=7, color="#d32f2f")
    dim_h(ax, B.X_FW, B.X_RO, B.Z_BOT, "%.2f" % (B.X_RO - B.X_FW), s, org_e, off=-8)
    dim_v(ax, B.Z_BOT, B.Z_TOP, B.X_RO, "%.2f" % (B.Z_TOP - B.Z_BOT), s, org_e, off=8)
    dim_v(ax, B.plane_z(B.X_FW), B.Z_TOP, B.X_FW, "%.2f" % (B.Z_TOP - B.plane_z(B.X_FW)), s, org_e, off=-6)
    dim_h(ax, B.X_FW, B.X_BOT_FLAT, B.Z_BOT - 3.0, "inclined face x %.2f .. %.2f" % (B.X_FW, B.X_BOT_FLAT), s, org_e, off=-8)
    for k, (xx, txt) in enumerate(((B.SMA_FLANGE_X, "flange face"), (B.X_RO, "REAR FACE"), (B.NUT_X[0], "nut face"))):
        ax.plot([org_e[0] + xx * s] * 2, [org_e[1] - (13.0 + 2.5 * k) * s, org_e[1] + 6.5 * s], color="#d32f2f" if "REAR" in txt else "#888888", lw=0.4, ls=":")
        ax.text(org_e[0] + xx * s + 0.8, org_e[1] - (13.3 + 2.5 * k) * s, "%s x %.2f" % (txt, xx), fontsize=6, va="top")
    s2 = 2.0
    org_p = (BIND + 8 - x0 * s2, 55)
    draw_geom(ax, silhouette(M["tray"], PLAN).intersection(sbox(x0, -20, 200, 20)), s2, org_p, fc="#f2f2f2", lw=0.6)
    draw_geom(ax, silhouette(M["cap"], PLAN).intersection(sbox(x0, -20, 200, 20)), s2, org_p, fc="#eaf1f8", lw=0.4)
    draw_geom(ax, silhouette(M["ref_pcb"], PLAN), s2, org_p, fc="#9ad0aa", lw=0.4, alpha=0.5)
    flat = sbox(B.X_FW, -10.3, B.X_BOT_FLAT, 10.3)
    draw_geom(ax, flat, s2, org_p, lw=0.6, ec="#1565c0", hatch="////")
    label(ax, x0, 15.5, "PLAN 2:1 (from +z): blue hatch = the flat inclined face (contact / tape face, about 20.6 wide at its end)", s2, org_p, fs=6.5)
    s5 = 5.0
    org_d = (335 - 170.0 * s5, 232)
    for nm, col, hat in (("tray", "#e8e8e8", "////"), ("cap", "#d6e4f0", "\\\\\\\\"), ("ref_sma", "#d7b46a", None), ("ref_smaplug", "#c5cae9", None)):
        g = section_geom(M[nm], [0, 0, 0], [0, 0, 1], lambda p: (p[0], p[1])).intersection(sbox(170, -7.5, 184, 7.5))
        draw_geom(ax, g, s5, org_d, fc=col, hatch=hat, lw=0.5, alpha=0.9)
    ax.text(300, 232 + 9.2 * s5, "DETAIL, plan section z = 0 (SMA axis), 5:1: flange, wall, neck, nut", fontsize=6.5)
    dim_h(ax, B.X_RO, B.NUT_X[0], -5.5, "%.2f" % B.NUT_CLEAR, s5, org_d, off=0)
    dim_h(ax, B.SMA_FLANGE_X, B.X_RI, -5.5, "%.2f" % (B.X_RI - B.SMA_FLANGE_X), s5, org_d, off=-10)
    dim_h(ax, B.X_RI, B.X_RO, 5.5, "wall %.1f" % B.T_END_REAR, s5, org_d, off=2)
    wj = json.load(open(os.path.join(OUT, "wedge_v03d.json")))
    tab = ["WEDGE (computed from the B-side parts, out\\wedge_v03d.json)",
           "angle theta        %.2f deg   (slope %.4f)" % (B.THETA_DEG, B.M_SLOPE),
           "anchor             nose tip bottom edge (x %.2f, z %.2f) lies IN the plane" % (B.NOSE_X0, B.Z_PCB_BOT),
           "binding part       %s (x0 %.2f, bottom z %.2f), then %s, %s" % (B.M_REQ[0][1], B.M_REQ[0][2], B.M_REQ[0][3], B.M_REQ[1][1], B.M_REQ[2][1]),
           "floor              %.1f perpendicular = %.2f vertical (parallel to the plane)" % (B.UNDER_T, B.TV),
           "plane z at wing front x %.2f : %.2f  (body %.2f high)" % (B.X_FW, B.plane_z(B.X_FW), B.Z_TOP - B.plane_z(B.X_FW)),
           "plane z at R1 / R2 x 129.29  : %.2f" % B.plane_z(129.29),
           "plane reaches the flat rear bottom z %.1f at x %.2f" % (B.Z_BOT, B.X_BOT_FLAT),
           "rear (flat bottom, x >= %.1f): body %.2f high, floor 2.0" % (B.X_BOT_FLAT, B.Z_TOP - B.Z_BOT),
           "inclined face area   %.0f mm2 (tray) + cap skirt strips" % wj["underside_area_mm2"],
           "", "HOUSING vs v0.2 (mm)           v0.2     v0.3-C    v0.3-D",
           "length                            103.0     49.40     %.2f" % (B.X_RO - B.X_FW),
           "length incl. stem                 129.0     65.40     %.2f" % (B.STEM_TIP_X - B.X_FW),
           "height (housing frame)             18.1     15.55     %.2f" % (B.Z_TOP - B.Z_BOT),
           "width                              28.7     28.70     %.2f" % (2 * B.HW),
           "rear face x                      231.30    177.75     %.2f" % B.X_RO,
           "", "REAR CLEARANCES: flange face x %.2f, wall inner %.2f, REAR FACE %.2f, nut face %.2f -> %.2f mm" % (B.SMA_FLANGE_X, B.X_RI, B.X_RO, B.SMA_THREAD_X0, B.NUT_CLEAR)]
    ax.text(262, 168, "\n".join("\n".join(textwrap.wrap(r, 78, subsequent_indent="    ")) if r else "" for r in tab), fontsize=6.1, va="top", family="monospace", linespacing=1.35)
    note(ax, 262, 100, "OUTLINE: the user's blue line = the inclined underside (DUT plane) from the nose to the flat rear bottom (second line). The angle is NOT the 11 deg of the sketch: the small B-side capacitors C5 / C21 (x 132.1, bottom z -2.2 / -2.1; C_0306 height 0.6 is an assumption [?]) and the LED lens (x 135.9, z -3.0) sit only 7 .. 11 mm behind the nose tip and need the %.1f floor below them. Options NOT built: floor 1.2 -> %.1f deg; nose tip %.1f above the DUT -> %.1f deg; both -> %.1f deg; floor open under C5 / C21 -> %.1f deg. The J3 header / plug / LiYY do not bind (rear bottom z %.1f)." % (B.UNDER_T, alt_angle(UNDER_T=1.2), 0.5, alt_angle(NOSE_STANDOFF=0.5), alt_angle(UNDER_T=1.2, NOSE_STANDOFF=0.5), math.degrees(math.atan(B.M_REQ[2][0])), B.Z_BOT), width=84, fs=6.0)
    save(sh, "DP-M-113-D_outline_section")


def sheet_stem(M):
    sh = Sheet("DP-M-111-D", "Printed stem, rear, joint", "3:1")
    ax = sh.ax
    s3 = 3.0
    org_r = (95, 205)
    draw_geom(ax, silhouette(M["tray"], REAR), s3, org_r, fc="#f2f2f2")
    draw_geom(ax, Point(0, 0).buffer(B.NUT_R, 6), s3, org_r, fc="#c5cae9", lw=0.4)
    draw_geom(ax, Point(0, B.CAB_Z).buffer(B.CABLE_D / 2, 32), s3, org_r, fc="#aa5500")
    draw_geom(ax, section_geom(M["tray"], [B.X_RO + 10.0, 0, 0], [1, 0, 0], lambda p: (p[1], p[2])), s3, org_r, hatch="////", lw=0.8)
    draw_geom(ax, Point(0, 0).buffer(B.WRENCH_R, 48), s3, org_r, lw=0.4, ls="--", ec="#5577aa")
    dim_h(ax, -B.HW, B.HW, B.Z_TOP, "%.1f" % (2 * B.HW), s3, org_r, off=4)
    dim_v(ax, B.Z_BOT, B.Z_TOP, -B.HW, "%.2f" % (B.Z_TOP - B.Z_BOT), s3, org_r, off=-6)
    ax.text(BIND + 8, 258, "REAR VIEW (from +x), 3:1: dashed circle = 8 mm wrench head r %.1f" % B.WRENCH_R, fontsize=7.5, weight="bold")
    ax.annotate("stem dia %.1f, axis y %.1f z %.2f" % (B.STEM_D, B.STEM_Y, B.STEM_Z), xy=(org_r[0] + B.STEM_Y * s3, org_r[1] + B.STEM_Z * s3), xytext=(org_r[0] - 60, org_r[1] - 55), fontsize=6.5, arrowprops=dict(arrowstyle="->", lw=0.5))
    ax.annotate("LiYY z %.2f" % B.CAB_Z, xy=(org_r[0], org_r[1] + B.CAB_Z * s3), xytext=(org_r[0] + 18, org_r[1] - 55), fontsize=6.5, arrowprops=dict(arrowstyle="->", lw=0.5))
    note(ax, 196, 270, "LAYOUT: the stem (user decision 2026-12-23: cylindrical dia 8 h6 only) lies along +x behind the rear wall, on the -y side at the back face (axis z %.2f, lower arc flat at z %.1f), beside the cables and clear of the wrench; printed lying so that the bending stress acts ALONG the layers; conical root r %.1f -> %.1f over %.0f mm, free length %.0f mm. "
         "The root stands on the wall + stop block (x %.1f..%.2f, 3.75 thick): wall margin 2.57 (calc 3). Stem diameter is the tunable STEM_D; coupon DP-M-109-D prints 7.8 / 7.9 / 8.0 / 8.1."
         % (B.STEM_Z, B.Z_BOT, B.STEM_ROOT_R, B.STEM_D / 2, B.STEM_ROOT_L, B.STEM_L, B.STOP_X[0], B.X_RO), width=125)
    org_e = (BIND + 8 - (B.X_RI - 8) * s3, 92)
    clipbox = sbox(B.X_RI - 8, -20, B.STEM_TIP_X + 2, 20)
    draw_geom(ax, section_geom(M["tray"], [0, B.STEM_Y, 0], [0, 1, 0], lambda p: (p[0], p[2])).intersection(clipbox), s3, org_e, hatch="////", lw=0.8)
    dim_h(ax, B.X_RO - 2.0 + B.STEM_ROOT_L, B.STEM_TIP_X, B.STEM_Z + 4.0, "%.0f dia 8 part" % B.STEM_L, s3, org_e, off=3)
    ax.annotate("F = 5 N pull at 100 mm lever", xy=(org_e[0] + (B.X_RO + 10) * s3, org_e[1] + (B.STEM_Z - 4.2) * s3), xytext=(org_e[0] + (B.X_RO + 10) * s3, org_e[1] + (B.STEM_Z - 14) * s3), color="r", fontsize=7, arrowprops=dict(arrowstyle="->", color="r", lw=1.0))
    ax.text(BIND + 8, 128, "SECTION through the stem axis (y = %.0f), 3:1" % B.STEM_Y, fontsize=7.5, weight="bold")
    calc = read("calcs.txt")
    sec3 = calc[calc.index("=== 3. PRINTED"):calc.index("=== 4.")]
    lines = []
    for ln in sec3.splitlines():
        lines += textwrap.wrap(ln, 140, subsequent_indent="    ") or [""]
    ax.text(196, 218, "STEM JOINT - hand calculation (diffprobe_calcs.py, PETG allowables [?]):\n" + "\n".join(lines), fontsize=5.3, va="top", family="monospace", linespacing=1.3)
    save(sh, "DP-M-111-D_stem_joint")


def sheet_acceptance(M):
    """DP-M-114-D: acceptance sheet for the rear mount (user decision 2026-12-23: only the dia 8 mm h6 stem, free length 10 mm; dovetail recorded, not built)."""
    sh = Sheet("DP-M-114-D", "Rear mount ACCEPTANCE SHEET (stem dia 8 x 10)", "4:1 (stem), 2.2:1 (rear)")
    ax = sh.ax
    wj = json.load(open(os.path.join(OUT, "wedge_v03d.json")))
    hs = wj["heights"]
    ax.text(BIND + 6, SH - 17, "REAR MOUNT FOR THE MAGNETIC DIAL-INDICATOR STAND - user answers of 2026-12-23: ONE 8 mm hole, depth 10 mm -> stem dia 8 h6, 10 mm", fontsize=8.5, weight="bold")
    s4 = 4.0
    org = (BIND + 14 - (B.X_RO - 12) * s4, 215)
    box = sbox(B.X_RO - 12, -20, B.STEM_TIP_X + 3, 20)
    draw_geom(ax, section_geom(M["tray"], [0, B.STEM_Y, 0], [0, 1, 0], lambda p: (p[0], p[2])).intersection(box), s4, org, hatch="////", lw=0.8)
    dim_h(ax, B.X_RO - 2.0 + B.STEM_ROOT_L, B.STEM_TIP_X, B.STEM_Z + 4.0, "%.0f (dia 8 part = hole depth)" % B.STEM_L, s4, org, off=3)
    dim_v(ax, B.STEM_Z - 4.0 * math.cos(math.radians(45)), B.STEM_Z + 4.0, B.STEM_TIP_X + 1.5, "dia %.1f (flat cut)" % B.STEM_D, s4, org, off=8)
    ax.text(BIND + 8, 265, "STEM dia 8 h6, ISO 463 / DIN 878 - section through the stem axis (y %.0f), 4:1; the root cone is the stop shoulder" % B.STEM_Y, fontsize=7.5, weight="bold")
    s2 = 2.2
    org_r = (150, 205)
    draw_geom(ax, silhouette(M["tray"], REAR), s2, org_r, fc="#f2f2f2")
    draw_geom(ax, Point(0, 0).buffer(B.NUT_R, 6), s2, org_r, fc="#c5cae9", lw=0.4)
    draw_geom(ax, Point(0, B.CAB_Z).buffer(B.CABLE_D / 2, 32), s2, org_r, fc="#aa5500")
    draw_geom(ax, section_geom(M["tray"], [B.STEM_TIP_X - 5.0, 0, 0], [1, 0, 0], lambda p: (p[1], p[2])), s2, org_r, hatch="////", lw=0.8)
    ax.text(org_r[0] - 40, org_r[1] + 40, "Rear view 2.2:1: stem at the lower left (y %.0f),\nbeside the cables and the nut" % B.STEM_Y, fontsize=6.4)
    note(ax, 215, 268, "DIMENSIONS: stem dia 8.0 nominal (ISO 463 / DIN 878 / PN-M-53260: 8 h6 = 8.000 / -0.009; user-provided [?], cross-check: ISO 463 Table 1 [V], Mitutoyo 2046S 8 -0.005 / -0.020 [V]). Dia 8 part %.0f mm long (USER: the stand has ONE 8 mm hole, depth 10 mm is fully enough; ISO 463 minimum straight stem 8.5 / 10 / 12 / 15.5 for dials 30 / 40 / 60 / 80 [V]), behind a conical root / stop shoulder (r %.1f -> 4.0, %.0f mm, %.0f mm of it behind the rear face); tip at x %.1f; axis y %.1f z %.2f; lower arc flat at the back face. Only this one variant is built." % (B.STEM_L, B.STEM_ROOT_R, B.STEM_ROOT_L, B.STEM_ROOT_L - 2.0, B.STEM_TIP_X, B.STEM_Y, B.STEM_Z), width=95, fs=6.3)
    fit = ("FIT STRATEGY FOR PETG: the stand bore is made for 8.000 / -0.009. FDM PETG prints holes small and pegs large (elephant foot, shrinkage) [?]: coupon DP-M-109-D = four pegs 7.8 / 7.9 / 8.0 / 8.1, %.0f long, lying, lower arc flat like the real stem. Procedure: caliper each peg (two directions), push each into the real stand hole, "
           "pick the largest peg that enters by hand and is held by the clamp screw without crushing, set STEM_D = that value (expected 7.9 .. 8.0 [?]; start from the h6 nominal 8.0 - elephant foot / shrinkage compensation), rebuild. The clamp screw presses on one spot: the flat side of the stem should face the screw (print: the flat is the lower arc)." % B.STEM_L)
    note(ax, 215, 212, fit, width=95, fs=6.3)
    calc = read("calcs.txt")
    sec3 = calc[calc.index("=== 3. PRINTED"):calc.index("=== 4.")]
    pick = [ln.strip() for ln in sec3.splitlines() if "design moment" in ln or "stem section" in ln or "load path into the wall" in ln or "limit:" in ln]
    note(ax, BIND + 6, 140, "STRENGTH (hand calculation, PETG allowables 20 MPa along / 15 MPa across the layers [?]): " + " | ".join(pick), width=150, fs=5.9)
    ax.text(BIND + 6, 104, "\n".join("\n".join(textwrap.wrap(x, 150, subsequent_indent="    ")) for x in [
        "STAND DATA (STAND_REFERENCE.md; PDFs in reference\\): Mitutoyo 7010S / 7033B bores 4, 6, 8, 3/8 in [V]; Noga Platinum 6, 8, 3/8 in + 1/4 in dovetail [V]; Insize 6201 4 mm + 3/8 in [V]; Hoffmann 8, 6, 3/8 in [V].",
        "DOVETAIL (recorded, NOT BUILT): TESA / B&S / Interapid W_max 8.54 / W_min 6.4 / H 1.85..2.0; Mitutoyo / Starrett / Insize 6.0..6.35 / 4.0..4.3 / 1.7..2.0, 60 deg [user-provided ?]. LATER VARIANTS (not built): 3/8 in (9.525), 6 mm / 6.35 mm, 4 mm."]), fontsize=5.6, va="top", family="monospace", linespacing=1.3)
    dirn = ("DIRECTION RELATIVE TO THE DUT PLANE (probe lying on the DUT, tilted %.2f deg nose-down): the stem is parallel to the PCB / housing axis, so it rises at %.1f deg above the DUT plane; stem axis h %.1f at the root, %.1f at the tip (x %.1f); lowest point of the stem above the plane %.1f. It clears the LiYY (y 0, h %.1f at the rear face) and the SMA plug / wrench. "
            "RECOMMENDATION: keep it PARALLEL to the PCB (as built): (a) a stand arm reaching from behind and above meets a stem that rises away from the DUT, the clamp block has more clearance to the DUT parts than with a stem parallel to the DUT (h 10.6 .. 14.7 instead of a constant 10.6); (b) a perpendicular stem would point up into the cable path and print upright (load across the layers); (c) a stem parallel to the DUT would print along the bed but floats 10 mm above it (support either way). "
            "Whether your stand can reach it: any universal clamp holder can grip a stem at any angle; check the arm length / swivel at the prototype [?]." % (B.THETA_DEG, B.THETA_DEG, hs["stem axis at the root"][1], hs["stem axis at the tip (x %.1f)" % B.STEM_TIP_X][1], B.STEM_TIP_X, hs["stem axis at the root"][1] - 4.0, hs["LiYY axis at the rear face"][1]))
    note(ax, 215, 150, dirn, width=95, fs=6.0)
    note(ax, BIND + 6, 66, "STATUS: user answers recorded: ONE 8 mm hole, depth 10 mm, stem dia 8 h6, free length 10 mm, only this variant (acceptance: pending the prototype). Open [?]: the real clamp bore tolerance (fit coupon), the stand reach at the tilted pose.", width=125, fs=6.8)
    save(sh, "DP-M-114-D_stem_acceptance")


def sheet_dut(M):
    """DP-M-115-D: the probe lying on the DUT (device-under-test) PCB, drawn in the DUT frame (s along the DUT plane, h above it)."""
    sh = Sheet("DP-M-115-D", "Probe placed on the DUT (tilted)", "3:1 (section y = 0)")
    ax, s = sh.ax, 3.0
    wj = json.load(open(os.path.join(OUT, "wedge_v03d.json")))
    org = (BIND + 8 + 12.0 * s, 142)
    to2d = lambda p: B.dut_frame(p[0], p[2])  # noqa: E731
    draw_geom(ax, sbox(-14, -7, 82, 0), s, org, fc="#cfd8dc", hatch="////", lw=0.8)
    ax.text(org[0] - 12 * s, org[1] - 9.5 * s, "DUT PCB (plane h = 0) - the probe's flat inclined underside rests on it", fontsize=7, color="#1565c0")
    for nm, col in (("tray", "#e8e8e8"), ("cap", "#d6e4f0"), ("ref_pcb", "#9ad0aa"), ("ref_comp_top", "#666666"), ("ref_comp_bot", "#888888"), ("ref_led", "#ffd700"), ("ref_j3", "#b39ddb"), ("ref_plug", "#ef9a9a"),
                    ("ref_sma", "#d7b46a"), ("ref_smaplug", "#c5cae9"), ("jacket", "#e0a050"), ("wires", "#ffb74d"), ("ref_tie", "#80cbc4")):
        g = section_geom(M[nm], [0, 0, 0], [0, 1, 0], to2d)
        if nm in ("ref_smaplug", "jacket"):
            g = g.intersection(sbox(-20, -10, 72, 40))
        draw_geom(ax, g, s, org, fc=col, lw=0.4, alpha=0.95)
    # direction arrows (body axis +x = DUT direction (cos theta, sin theta))
    c, sn = math.cos(B.THETA), math.sin(B.THETA)

    def arrow(sx, hy, length, txt, col, dy=0.0):
        X0, Y0 = org[0] + sx * s, org[1] + hy * s
        ax.annotate("", xy=(X0 + length * c * s, Y0 + length * sn * s), xytext=(X0, Y0), arrowprops=dict(arrowstyle="->", color=col, lw=1.0))
        ax.text(X0 + length * c * s + 1.5, Y0 + length * sn * s + dy, txt, fontsize=6.4, color=col, va="center")
    hs = wj["heights"]
    k_sma = "SMA axis at the rear face"
    k_liyy = "LiYY axis at the rear face"
    k_stem = "stem axis at the root"
    arrow(*hs[k_sma], 22.0, "RF lead (SMA axis) rises at %.1f deg" % B.THETA_DEG, "#303f9f", dy=3.0)
    arrow(*hs[k_liyy], 22.0, "LiYY power cable rises at %.1f deg" % B.THETA_DEG, "#aa5500", dy=-1.0)
    arrow(*hs[k_stem], 16.0, "stem (parallel to the PCB)", "#2e7d32", dy=-5.0)
    ax.plot([org[0] + (-12) * s, org[0] + 12 * s], [org[1], org[1]], color="#1565c0", lw=0.6, ls=":")
    # height dimensions at selected points
    for key, dx in (("housing top, rear (x %.2f)" % B.X_RO, 6), (k_sma, 6), (k_liyy, 6), ("J1 pad face (top of the pads, x 126.7)", -10)):
        sx, hy = hs[key]
        X, Y0, Y1 = org[0] + (sx + dx) * s, org[1], org[1] + hy * s
        ax.plot([X, X], [Y0, Y1], color="#6a1b9a", lw=0.5)
        ax.text(X + 0.8, (Y0 + Y1) / 2, "h %.1f" % hy, fontsize=6.2, color="#6a1b9a", rotation=90, va="center")
    ax.text(org[0] + 3.0 * s, org[1] + 12.0 * s, "nose-down tilt %.2f deg" % B.THETA_DEG, fontsize=8, weight="bold", color="#1565c0")
    ax.annotate("nose tip bottom edge touches the DUT (s 0)", xy=(org[0], org[1]), xytext=(org[0] - 12 * s, org[1] + 14 * s), fontsize=6.5, arrowprops=dict(arrowstyle="->", lw=0.5))
    ax.annotate("J1 pads (F.Cu, top face): face %.2f above the DUT" % hs["J1 pad face (top of the pads, x 126.7)"][1], xy=(org[0] + hs["J1 pad face (top of the pads, x 126.7)"][0] * s, org[1] + hs["J1 pad face (top of the pads, x 126.7)"][1] * s), xytext=(org[0] - 12 * s, org[1] + 24 * s),
                fontsize=6.5, arrowprops=dict(arrowstyle="->", lw=0.5))
    rows = ["PROBE ON THE DUT: heights h above the DUT plane (mm), s along it from the nose tip; computed in the DUT frame (out\\wedge_v03d.json)"]
    for k, (sx, hy) in hs.items():
        rows.append("  %-48s s %6.2f   h %6.2f" % (k, sx, hy))
    rows += ["  housing (tray + cap + stem) highest point              h %6.2f   length along the plane %.1f" % (wj["housing_h_max"], wj["housing_s_span"][1] - wj["housing_s_span"][0]),
             "  lowest points above the plane: PCB B-side parts %.2f, LED %.2f, J3 header %.2f, J3 plug %.2f, LiYY jacket %.2f, tie %.2f, lead SMA plug + sleeve %.2f" % (
                 wj["ref_comp_bot_min_dist"], wj["ref_led_min_dist"], wj["ref_j3_min_dist"], wj["ref_plug_min_dist"], wj["jacket_min_h"], wj["ref_tie_min_dist"], wj["ref_smaplug_min_h"]),
             "  flat inclined underside (tray): %.0f mm2, x %.2f .. %.2f (%.1f along the incline), full width at the front, 20.6 at its rear end; the cap skirts add edge strips" % (
                 wj["underside_area_mm2"], wj["underside_x"][0], wj["underside_x"][1], (wj["underside_x"][1] - wj["underside_x"][0]) / math.cos(B.THETA))]
    ax.text(BIND + 6, 100, "\n".join("\n".join(textwrap.wrap(r, 118, subsequent_indent="      ")) for r in rows), fontsize=5.7, va="top", family="monospace", linespacing=1.35)
    notes = ("ASSUMPTIONS / HOW TO USE: (1) J1 is on F.Cu = the TOP face of the PCB (checked in diff-probe.kicad_pcb: pads at KiCad Y 96.73 / 99.27, layers F.Cu F.Mask F.Paste only; no B.Cu pads). The probe therefore lies B.Cu-side down: the nose-tip bottom edge touches the DUT, the pad face is %.2f mm above it. "
             "If the pads must face the DUT the probe has to be flipped (label side down): this housing does not support that. (2) Fix it with double-sided tape, UHU Patafix-style adhesive mass or paper tape on the flat inclined underside (area above). "
             "(3) Everything behind the nose is higher above the DUT: the SMA plug / nut / wrench (lowest point %.1f mm above the plane), the LiYY (%.1f) and the cables point UP AT %.1f deg away from the DUT. (4) The nose may protrude below the plane by 0 (here exactly 0: the tip edge lies in the plane); nothing of the housing is in front of or under the exposed J1 area."
             % (hs["J1 pad face (top of the pads, x 126.7)"][1], wj["ref_smaplug_min_h"], wj["jacket_min_h"], B.THETA_DEG))
    note(ax, 232, 98, notes, width=88, fs=6.0)
    save(sh, "DP-M-115-D_probe_on_DUT")


def sheet_cards(M, info):
    sh = Sheet("DP-M-200-D", "Print cards", "n/a", part_mass="see cards")
    ax = sh.ax
    cards = [("DP-M-101-D tray", "DP-M-101-D_tray", "INCLINED UNDERSIDE (DUT plane, %.2f deg) on the bed: nose end at the bed, rear rises; supports under the flat rear bottom and the stem" % B.THETA_DEG, "1", "deburr the hook grooves, rear slot, wings and slit; remove the support under the rear bottom and the stem; the inclined underside must stay flat (tape face); check the stem in the stand clamp (fit coupon first)"),
             ("DP-M-102-D cap", "DP-M-102-D_cap", "label face down (rounded top edges start on the bed), front wall, skirts, tongues and tab up", "1", "deburr the hooks and the tab; check the first layer of the label recess and the arcs; support blocks (if any) come off outside"),
             ("DP-M-104-A cable clip (optional, unchanged)", "DP-M-104-A_cable_clip", "standing on the plan profile, 8 mm tall; 0 support", "2", "snap on the RF lead and the LiYY outside the housing, behind the stem root"),
             ("Coupons (plate 1): DP-M-106-D slot, 107-C / 108-C snap slabs, 109-C stem pegs", "DP-M-106-D_rear_slot_coupon", "rear slot flat; snap slabs as the real parts; stem pegs lying (7.8..8.1)", "1 each", "slot: real LiYY + a mini tie, jack neck; snap slabs: lid feel; pegs: caliper + the stand clamp; write the measured values into the README")]
    ys = (SH - 30, SH - 30, 149, 149)
    hs = (108, 108, 56, 56)
    for k, (name, key, orient_s, qty, post) in enumerate(cards):
        x0 = BIND + 6 + (k % 2) * 190
        y0, hh = ys[k], hs[k]
        ax.add_patch(plt.Rectangle((x0, y0 - hh), 182, hh, fill=False, lw=0.8))
        ax.text(x0 + 3, y0 - 6, "PRINT CARD  " + name, fontsize=9, weight="bold")
        txt = ("Quantity: %s\nMaterial / colour: PETG, white (Bambu PETG Basic)\nPrinter / nozzle: Bambu Lab H2D, 0.4 mm standard\nProcess: user template '0.20mm Standard @BBL H2D - Lukasz' (layer 0.20 mm; walls, top/bottom and\n  infill as in the template [?: read them in Studio]); tree support, threshold 30 deg, PETG interface\nOrientation: %s\nSlicer result: time %s, filament %s g, support blocks %s\nBrim: none planned\nPost-processing: %s\nHardware: none (snap-fits only; one mini cable tie on the LiYY)\nTolerance: %s" % (
            qty, orient_s, sl_field(info, key, "time"), sl_field(info, key, "fil"), sl_field(info, key, "sup"), post, GENERAL_TOL))
        ax.text(x0 + 3, y0 - 14, txt, fontsize=6.4, va="top", linespacing=1.45)
        if key in ("DP-M-101-D_tray", "DP-M-102-D_cap"):
            m = trimesh.load(os.path.join(OUT, "print", key + ".stl"))
            sc = 0.85
            draw_geom(ax, silhouette(m, PLAN), sc, (x0 + 175 - m.bounds[1][0] * sc, y0 - 100 - m.bounds[0][1] * sc), fc="#eeeeee")
            ax.text(x0 + 130, y0 - 104.5, "bed plan 0.85:1", fontsize=5.5)
    save(sh, "DP-M-200-D_print_cards")


def main():
    M = {n: L(n) for n in ("tray", "cap", "ref_pcb", "ref_led", "ref_j1", "ref_comp_top", "ref_comp_bot", "ref_smaplug", "ref_sma", "ref_plug", "ref_j3", "jacket", "wires", "ref_tie")}
    fg = json.load(open(os.path.join(OUT, "front_geometry.json")))
    info = slice_info()
    sheet_assembly(M, info)
    sheet_tray(M, info)
    sheet_cap(M, info)
    sheet_front(M, fg)
    sheet_rear(M)
    sheet_outline(M)
    sheet_stem(M)
    sheet_acceptance(M)
    sheet_dut(M)
    sheet_cards(M, info)
    for ext, sub in (("pdf", ""), ("png", "png")):       # the clip drawing is unchanged: copy the v02 sheet
        src = os.path.join(V02, sub, "DP-M-104-A_cable_clip." + ext) if sub else os.path.join(V02, "DP-M-104-A_cable_clip.pdf")
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(DRW, sub, "DP-M-104-A_cable_clip." + ext) if sub else os.path.join(DRW, "DP-M-104-A_cable_clip.pdf"))
    print(sorted(os.listdir(DRW)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
