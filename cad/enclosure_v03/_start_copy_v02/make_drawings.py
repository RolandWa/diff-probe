"""make_drawings.py - ISO-style drawing set of the diff-probe enclosure v0.2 as PDF (A3 landscape, frame ISO 5457, title block after ISO 7200, first-angle projection) + print cards.

PURPOSE
    Deliverable of AGENTS.md section 8a / KB 17-DRW, 17-PRN for the printed parts: assembly drawing (front, plan, rear view), tray, cap, FRONT-END drawing (what sticks out of the housing at R1 / R2,
    positions of R1 / R2 / J1, retention), CABLE-PATH drawing (SMA lead plug inside, RF lead and LiYY through the AutoProbe bush, assembly order), stem joint with the load case, cable clip
    (optional accessory) and print cards (material, nozzle, layers, walls, infill, orientation image, supports, time and mass from the slicer, post-processing).
    Views are made from the assembly-pose meshes written by diffprobe_enclosure_builder.py (silhouettes = union of projected triangles, sections = mesh sections with hatching); dimensions are
    placed by hand-coded rules from the builder constants (they are the model values, not measured from the pictures).

USAGE
    cd ...\\diff-probe\\cad\\enclosure_v02 ; python -B make_drawings.py            (Python 3.12, numpy, trimesh, shapely, matplotlib; needs out\\*.stl, out\\front_geometry.json, out\\led_beam.json,
    out\\calcs.txt, out\\checks.txt, out\\slice_parts.txt)
    Output: drawings\\DP-M-000-B_assembly.pdf, DP-M-101-B_tray.pdf, DP-M-102-B_cap.pdf, DP-M-110-B_front_end.pdf, DP-M-111-B_stem_joint.pdf, DP-M-112-B_cable_path.pdf, DP-M-104-A_cable_clip.pdf,
    DP-M-200-B_print_cards.pdf and a PNG of every page (drawings\\png\\) for the visual check. Exit 0.

CONSTANTS
    SHEET 420 x 297 mm (A3), MARGIN 10 mm (20 mm binding edge on the left), GENERAL_TOL +-0.2 mm (FDM, PETG [?]: to be confirmed by the coupons), PROJECTION first angle (ISO 5456-2 symbol drawn as text),
    SCALE per drawing (printed in the title block), line widths 0.25 mm (thin) / 0.5 mm (outline) as plotted. View conventions: plan = from +z (x right, y up); front view = from -y (x right, z up);
    rear view = from +x (y right, z up); view from the front end = from -x (paper right = -y).
    Printing data on the cards come from out\\slice_parts.txt and bambu\\slice_report.txt (Bambu Studio headless, user's H2D PETG template).

STATUS
    2026-12-18 v0.2 drawing set generated from the model; checked by viewing the PNGs. Dimensions on the drawings are model values; fit values are [?] until the coupons are printed. State change: writes drawings\\ only.
"""
import json
import math
import os
import sys
import textwrap

import matplotlib
import numpy as np
import trimesh
from shapely.geometry import Polygon, box as sbox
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
os.makedirs(os.path.join(DRW, "png"), exist_ok=True)
SW, SH, MARGIN, BIND = 420.0, 297.0, 10.0, 20.0
DATE, AUTHOR = "2026-12-18", "mechanical agent"
GENERAL_TOL = "general tolerance +-0.2 mm (FDM PETG) [?]"


def L(n):
    return trimesh.load(os.path.join(OUT, n + ".stl"))


def read(name):
    return open(os.path.join(OUT, name), encoding="utf-8").read()


class Sheet:
    def __init__(self, number, title, scale, sheet="1/1", part_mass="-", rev="B"):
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
        t(x0 + 2, y0 + 36, "Diff-probe encl. v0.2 | " + self.title, 8.5, weight="bold")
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


# ------------------------------------------------------------------------------------------------------------------------------
def sheet_assembly(M):
    sh = Sheet("DP-M-000-B", "Assembly", "2:1 (front, plan), 3:1 (rear view)")
    ax, s = sh.ax, 2.0
    ax.text(BIND + 4, SH - 18, "ASSEMBLY - 1 tray DP-M-101-B (with the printed stem), 2 cap DP-M-102-B, 3 cable bush AP-M-107-B (AutoProbe part, identical), 4 cable clip DP-M-104-A (optional); PCB, SMA lead, LiYY, J3 plug as references", fontsize=7.5)
    xend = B.X_RO + B.STEM_L
    org_f = (BIND + 8 - B.X_FW * s, 225)
    for nm in ("tray", "cap", "bush"):
        draw_geom(ax, silhouette(M[nm], FRONT), s, org_f, fc="#f2f2f2")
    draw_geom(ax, silhouette(M["ref_pcb"], FRONT), s, org_f, fc="#9ad0aa", lw=0.4)
    draw_geom(ax, silhouette(M["ref_smaplug"], FRONT).intersection(sbox(0, -20, B.X_RO, 20)), s, org_f, lw=0.4, ls="--")
    label(ax, B.X_FW, B.Z_TOP + 12, "FRONT VIEW (from -y)", s, org_f)
    dim_h(ax, B.X_FW, B.X_RO, B.Z_TOP, "%.1f housing" % (B.X_RO - B.X_FW), s, org_f, off=4)
    dim_h(ax, B.X_FW, xend, B.Z_TOP, "%.1f with stem" % (xend - B.X_FW), s, org_f, off=12)
    dim_v(ax, B.Z_BOT, B.Z_TOP, B.X_FW, "%.1f" % (B.Z_TOP - B.Z_BOT), s, org_f, off=-6)
    dim_h(ax, B.X_RO, xend, B.Z_BOT, "stem %.0f" % B.STEM_L, s, org_f, off=-8)
    for (bx_, bz_, n_, tx_, tz_) in ((B.X_FW + 30, B.Z_TOP + 7, 2, B.X_FW + 40, B.Z_TOP - 0.5), (B.X_FW + 22, B.Z_BOT - 6, 1, B.X_FW + 24, B.Z_BOT + 0.5), (B.X_RO + 12, B.Z_TOP + 7, 3, B.X_RO + 8, -4.0)):
        ax.plot([org_f[0] + bx_ * s, org_f[0] + tx_ * s], [org_f[1] + bz_ * s, org_f[1] + tz_ * s], "k", lw=0.4)
        balloon(ax, org_f[0] + bx_ * s, org_f[1] + bz_ * s, n_)
    org_p = (BIND + 8 - B.X_FW * s, 150)
    draw_geom(ax, silhouette(M["tray"], PLAN), s, org_p, fc="#f2f2f2")
    draw_geom(ax, silhouette(M["cap"], PLAN), s, org_p, fc="#eaf1f8", lw=0.5)
    draw_geom(ax, silhouette(M["ref_pcb"], PLAN), s, org_p, fc="#9ad0aa", lw=0.4, alpha=0.6)
    draw_geom(ax, silhouette(M["bush"], PLAN), s, org_p, fc="#f0c070", lw=0.5)
    draw_geom(ax, silhouette(M["ref_smaplug"], PLAN).intersection(sbox(0, -20, B.X_RO, 20)), s, org_p, lw=0.4, ls="--")
    lab = sbox(B.LABEL_X0, -B.LABEL_W / 2, B.LABEL_X0 + B.LABEL_L, B.LABEL_W / 2)
    draw_geom(ax, lab, s, org_p, lw=0.4, ls="--")
    label(ax, B.X_FW, B.HW + 4, "PLAN (from +z, label side): dashed = label recess, SMA plug", s, org_p)
    dim_v(ax, -B.HW, B.HW, B.X_FW, "%.1f wide" % (2 * B.HW), s, org_p, off=-6)
    ax.annotate("PCB nose + J1 pads exposed (drawing DP-M-110-B)", xy=(org_p[0] + 126.5 * s, org_p[1]), xytext=(org_p[0] + 134 * s, org_p[1] - 26 * s), fontsize=7, arrowprops=dict(arrowstyle="->", lw=0.5))
    ax.annotate("AutoProbe bush AP-M-107-B (rear wall)", xy=(org_p[0] + (B.X_RO + 6) * s, org_p[1]), xytext=(org_p[0] + (B.X_RO - 38) * s, org_p[1] + 24 * s), fontsize=7, arrowprops=dict(arrowstyle="->", lw=0.5))
    ax.annotate("printed stem dia 8 (rear, -y)", xy=(org_p[0] + (B.X_RO + 14) * s, org_p[1] + B.STEM_Y * s), xytext=(org_p[0] + (B.X_RO - 14) * s, org_p[1] - 22 * s), fontsize=7, arrowprops=dict(arrowstyle="->", lw=0.5))
    org_e, s3 = (352, 120), 3.0
    draw_geom(ax, silhouette(M["tray"], REAR), s3, org_e, fc="#f2f2f2")
    draw_geom(ax, silhouette(M["cap"], REAR), s3, org_e, fc="#e4eef8", lw=0.5)
    draw_geom(ax, silhouette(M["bush"], REAR), s3, org_e, fc="#f0c070", lw=0.5)
    draw_geom(ax, B.Point(0, 0).buffer(B.RF_D / 2, 32), s3, org_e, fc="#333333")
    draw_geom(ax, B.Point(0, B.BUSH_Z + B.BUSH_P.cable_x[0]).buffer(B.CABLE_D / 2, 32), s3, org_e, fc="#aa5500")
    ax.text(org_e[0] - 45, org_e[1] + 30, "REAR VIEW (from +x): RF lead (black, z 0) and LiYY (brown, z %.2f)\nthrough the ONE bush AP-M-107-B; printed stem lower left (y %.0f)" % (B.BUSH_Z + B.BUSH_P.cable_x[0], B.STEM_Y), fontsize=6.5)
    ax.text(BIND + 8, 92, "PARTS LIST (ISO 7573)\n1  DP-M-101-B tray with stem, PETG, 1\n2  DP-M-102-B cap, PETG, 1\n3  AP-M-107-B cable bush (AutoProbe part, preset autoprobe_v05), PETG, 1 (+1 for the AutoProbe)\n4  DP-M-104-A cable clip, PETG, 2 (optional)\n-  PCB diff-probe.kicad_pcb; SMA lead Amphenol 095-850-249-018 (RG-174 2.7); LiYY 4x0.14 dia 3.9; Molex 502439-0400 plug + 4 x 502438-0100 (references)\nNo screws, no inserts, no metal stem.",
            fontsize=7, va="top", linespacing=1.5)
    ax.text(BIND + 8, 60, "ASSEMBLY ORDER (all steps swept, see DP-M-112-B): (1) PCB into the open tray; (2) lead's SMA plug through the rear hole, parked; (3) LiYY (bush already on it) through the hole, plug mated to J3;\n(4) SMA plug onto J4, wrench from above; (5) bush on the RF lead (slit) and into the rear hole; (6) cap snapped on.", fontsize=7, va="top", linespacing=1.5)
    save(sh, "DP-M-000-B_assembly")


def sheet_tray(M):
    sh = Sheet("DP-M-101-B", "Tray (back half)", "1.5:1 (views), 4:1 (details)", part_mass="17.3 g")
    ax, s = sh.ax, 1.5
    t = M["tray"]
    org = (BIND + 8 - B.X_FW * s, 70)
    draw_geom(ax, silhouette(t, PLAN), s, org, lw=0.4, ls="--")
    draw_geom(ax, section_geom(t, [0, 0, -5.6], [0, 0, 1], lambda p: (p[0], p[1])), s, org, hatch="////", lw=0.8)
    label(ax, B.X_FW, 17, "PLAN section at z = -5.6 (from +z); dashed = outer outline", s, org)
    dim_h(ax, B.X_FW, B.X_RO + B.STEM_L, -B.HW, "%.1f with stem" % (B.X_RO + B.STEM_L - B.X_FW), s, org, off=-12)
    dim_v(ax, -B.HW, B.HW, B.X_FW, "%.1f" % (2 * B.HW), s, org, off=-6)
    dim_h(ax, B.X_FW, B.X_RO, -B.HW, "housing %.1f" % (B.X_RO - B.X_FW), s, org, off=-4)
    org2 = (BIND + 8 - B.X_FW * s, 175)
    draw_geom(ax, section_geom(t, [0, -9.75, 0], [0, 1, 0], lambda p: (p[0], p[2])), s, org2, hatch="////", lw=0.8)
    draw_geom(ax, section_geom(t, [0, 0, 0], [0, 1, 0], lambda p: (p[0], p[2])), s, org2, lw=0.3, ec="#888888")
    label(ax, B.X_FW, B.Z_TOP + 8, "SECTION A-A (y = -9.75: wing, ledge, stop block, buttress, stem root; thin line: section y = 0)", s, org2)
    dim_v(ax, B.Z_BOT, B.Z_TOP, B.X_FW, "%.1f" % (B.Z_TOP - B.Z_BOT), s, org2, off=-6)
    dim_h(ax, B.X_FI, B.X_RI, B.Z_TOP, "cavity %.2f" % (B.X_RI - B.X_FI), s, org2, off=4)
    dim_v(ax, B.Z_FT, B.Z_PCB_BOT, B.X_RI + 1, "%.1f" % B.CAV_B, s, org2, off=6)
    o_d = (BIND + 10 - 125.0 * 4.0, 247)
    draw_geom(ax, section_geom(t, [0, 6.0, 0], [0, 1, 0], lambda p: (p[0], p[2])).intersection(sbox(125, -13, 149, 8)), 4.0, o_d, hatch="////", lw=0.8)
    ax.text(BIND + 10, 282, "DETAIL: section y = +6 (wing) of the front end, 4:1: wing block x %.2f..%.2f, slit, lower wall" % (B.X_FW, B.WING_BACK), fontsize=6.6)
    dim_h(ax, B.X_FW, B.WING_BACK, 4.7, "%.2f" % (B.WING_BACK - B.X_FW), 4.0, o_d, off=3)
    dim_v(ax, B.SLIT_Z[0], B.SLIT_Z[1], 131.0, "slit %.2f" % (B.SLIT_Z[1] - B.SLIT_Z[0]), 4.0, o_d, off=6)
    note(ax, 230, 262, "FRONT (user 2026-12-18 22:57): the plastic ends at the resistors R1 / R2. Wing blocks x %.2f..%.2f (|y - %.2f| > %.1f) stand %.2f in front of the board shoulders (x %.2f) = -x stop of the PCB; the centre notch (|y - %.2f| < %.1f) has its face at x %.2f (R pad rear edge %.3f + %.2f clearance); below the board the front is OPEN (z %.1f..%.2f, LED beam). Slit for the PCB z %.2f..%.2f. Cavity front x %.2f (U1/U2 pads x 131.80: %.2f clearance); centre wall %.2f thick."
         % (B.X_FW, B.WING_BACK, B.YC, B.NOTCH_HW, B.SHOULDER_X - B.WING_BACK, B.SHOULDER_X, B.YC, B.NOTCH_HW, B.X_FC, B.R_PAD_X[1], B.FRONT_CLEAR, B.Z_FT, B.SLIT_Z[0], B.SLIT_Z[0], B.SLIT_Z[1], B.X_FI, 131.80 - B.X_FI, B.X_FI - B.X_FC), width=105)
    note(ax, 230, 238, "REAR: full-height wall x %.2f..%.2f (%.1f thick = AutoProbe bush seat): hole dia %.1f + 60 degree countersink, axis y %.1f z %.2f (RF lobe on the SMA axis). Inside: wall pad (buttress) behind the stem root x %.1f..%.1f y %.1f..%.1f. +x PCB stop blocks x %.1f..%.1f, |y| %.1f..%.2f, up to z -0.2. PCB ledges y %.2f..%.2f, top z %.1f. Skirt gap %.1f; hook groove = hook %.1f + %.2f clearance. Printed stem dia %.1f (tunable STEM_D; fit coupon 7.8 / 7.9 / 8.0 / 8.1), free length %.0f, lying along +x."
         % (B.X_RI, B.X_RO, B.T_END_REAR, B.BUSH_P.hole_d, B.BUSH_Y, B.BUSH_Z, B.BUTTRESS[0], B.BUTTRESS[1], B.BUTTRESS[2], B.BUTTRESS[3], B.STOP_X[0], B.STOP_X[1], B.STOP_Y[0], B.STOP_Y[1], B.RAIL_Y[0], B.RAIL_Y[1], B.Z_PCB_BOT, B.GAP, B.HOOK_D, B.GROOVE_CLEAR, B.STEM_D, B.STEM_L), width=105)
    ax.text(230, 195, "Print: floor down, stem lying (flat at the bed), 0 support (slicer); print card DP-M-200-B. %s" % GENERAL_TOL, fontsize=6.6)
    save(sh, "DP-M-101-B_tray")


def sheet_cap(M):
    sh = Sheet("DP-M-102-B", "Cap (label half)", "1.5:1", part_mass="10.4 g")
    ax, s = sh.ax, 1.5
    c = M["cap"]
    org = (BIND + 8 - B.X_FW * s, 70)
    draw_geom(ax, silhouette(c, PLAN), s, org)
    draw_geom(ax, section_geom(c, [0, 0, 2.0], [0, 0, 1], lambda p: (p[0], p[1])), s, org, hatch="////", lw=0.8)
    label(ax, B.X_FW, 17, "PLAN (from +z, label face) with section at z = 2 (front wall, skirts, pillars)", s, org)
    lab = sbox(B.LABEL_X0, -B.LABEL_W / 2, B.LABEL_X0 + B.LABEL_L, B.LABEL_W / 2)
    draw_geom(ax, lab, s, org, lw=0.4, ls="--")
    dim_h(ax, B.LABEL_X0, B.LABEL_X0 + B.LABEL_L, B.LABEL_W / 2, "recess %.1f x %.1f, R%.1f, depth %.1f" % (B.LABEL_L, B.LABEL_W, B.LABEL_R, B.LABEL_DEPTH), s, org, off=4)
    dim_h(ax, B.X_FW, B.X_RI - B.GAP, -B.HW, "%.1f" % (B.X_RI - B.GAP - B.X_FW), s, org, off=-10)
    org2 = (BIND + 8 - B.X_FW * s, 175)
    draw_geom(ax, section_geom(c, [0, 0, 0], [0, 1, 0], lambda p: (p[0], p[2])), s, org2, hatch="////", lw=0.8)
    label(ax, B.X_FW, B.Z_TOP + 8, "SECTION A-A (y = 0): plate %.1f, front wall behind the resistors (x %.2f..%.2f), z %.2f..%.2f" % (B.T_PLATE, B.X_FC, B.X_FI, B.SLIT_Z[1], B.Z_CEIL), s, org2)
    dim_v(ax, B.Z_FT, B.Z_TOP, B.X_FW, "%.1f" % (B.Z_TOP - B.Z_FT), s, org2, off=-6)
    org3 = (330, 235)
    s3 = 2.0
    draw_geom(ax, section_geom(c, [141.0, 0, 0], [1, 0, 0], lambda p: (p[1], p[2])), s3, org3, hatch="////", lw=0.8)
    ax.text(org3[0] - 30, org3[1] + (B.Z_TOP + 5) * s3, "SECTION B-B (x = 141, tongue)", fontsize=7)
    dim_h(ax, B.HW_SKIRT_IN, B.HW, B.Z_FT, "skirt %.1f" % B.T_SKIRT, s3, org3, off=-8)
    dim_h(ax, -B.HW, B.HW, B.Z_TOP, "%.1f" % (2 * B.HW), s3, org3, off=4)
    note(ax, 240, 170, "SNAP TONGUES (%d): 1.6 x %.0f x %.2f mm, hook %.1f deep, 45/45 deg flanks, slits %.1f; class once (<= 3 openings), strain 0.50 %% (limit 0.80 %%), assembly about 40 N, release 4.0 N per hook [calc]. Pillars dia %.1f at (141,+-7.5) (162.25,7.5) (164,-7.5) press the PCB top. Plate %.1f, skirt %.1f, corner radius R%.0f. The plate ends %.1f in front of the rear wall (full-height tray wall). %s"
         % (len(B.TONGUES), B.TONGUES[0][2], (B.Z_CEIL + 0.2) + 8.75, B.HOOK_D, B.SLIT_W, B.PILLAR_D, B.T_PLATE, B.T_SKIRT, B.R_CORNER, B.GAP, GENERAL_TOL), width=100)
    ax.text(240, 120, "Print: label face down, front wall and skirts up; slicer: 1 support block at the label recess.", fontsize=6.6)
    save(sh, "DP-M-102-B_cap")


def sheet_front(M, fg):
    sh = Sheet("DP-M-110-B", "Front end at R1 / R2", "6:1 (plan), 4:1 (sections), 3:1 (front)", rev="B")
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
    # sections y = 0 and y = 6 at 4:1 (right of the plan)
    s4 = 4.0
    for k, (yy, ttl) in enumerate(((0.0, "SECTION y = 0 (nose + notch)"), (6.0, "SECTION y = +6 (wing)"))):
        o = (170 - 122.5 * s4 + k * 100.0 + 8, 225)
        for nm, col, hat in (("tray", "#e8e8e8", "////"), ("cap", "#d6e4f0", "\\\\\\\\"), ("ref_pcb", "#9ad0aa", None), ("ref_led", "#ffd700", None), ("ref_j1", "#ffd54f", None), ("ref_comp_top", "#555555", None)):
            g = section_geom(M[nm], [0, yy, 0], [0, 1, 0], lambda p: (p[0], p[2])).intersection(sbox(122, -14, 142, 8))
            draw_geom(ax, g, s4, o, fc=col, hatch=hat, lw=0.5)
        ax.text(o[0] + 122.5 * s4, o[1] + 8 * s4 + 3, ttl, fontsize=7)
        dim_v(ax, B.SLIT_Z[0], B.SLIT_Z[1], 131.0, "slit %.2f" % (B.SLIT_Z[1] - B.SLIT_Z[0]), s4, o, off=6)
    ax.text(300, 175, "LED D3: window = the open front\nbelow the board (z %.1f..%.2f, |y - %.2f| < %.1f)" % (B.Z_FT, B.SLIT_Z[0], B.YC, B.NOTCH_HW), fontsize=6.5, va="top")
    # view from the front end (-x), 3:1
    s3 = 3.0
    o3 = (320, 95)
    draw_geom(ax, silhouette(M["tray"], NOSE, (-1, 1)), s3, o3, fc="#f2f2f2", lw=0.5)
    draw_geom(ax, silhouette(M["cap"], NOSE, (-1, 1)), s3, o3, fc="#e4eef8", lw=0.4)
    draw_geom(ax, silhouette(M["ref_pcb"].copy().slice_plane([B.X_FW + 0.2, 0, 0], [-1, 0, 0]), NOSE, (-1, 1)), s3, o3, fc="#9ad0aa", lw=0.4)
    ax.text(o3[0] - 52, o3[1] + 27, "VIEW FROM THE FRONT END (-x), 3:1: wings, notch, slit, open below the board", fontsize=6.3)
    # tables
    rows = ["POSITIONS (from diff-probe.kicad_pcb; KiCad X, Y / my frame x, y = 98 - Y), mm",
            "R1  at (129.286, 96.700)  pads x %.3f..%.3f  KiCad Y %.3f..%.3f  y %.3f..%.3f" % (*fg["R1"]["pad_x"], *fg["R1"]["pad_kicad_y"], *fg["R1"]["pad_y_my_frame"]),
            "R2  at (129.286, 99.314)  pads x %.3f..%.3f  KiCad Y %.3f..%.3f  y %.3f..%.3f" % (*fg["R2"]["pad_x"], *fg["R2"]["pad_kicad_y"], *fg["R2"]["pad_y_my_frame"]),
            "J1  at (126.700, 98.000)  pads x %.3f..%.3f  KiCad Y %.3f..%.3f  y %.3f..%.3f (pads 0.3 wider than the 5.0 mm nose)" % (*fg["J1"]["pad_x"], *fg["J1"]["pad_kicad_y"], *fg["J1"]["pad_y_my_frame"]),
            "PCB nose: tip x %.2f, width 5.0 (Y 95.53..100.53), shoulder x %.2f (|y| 3.8..8.55), second step x 130.35 / full width from x 133.4" % (B.NOSE_X0, B.SHOULDER_X),
            "Housing front: wings x %.2f, centre face x %.2f, cavity x %.2f, slit z %.2f..%.2f; exposed PCB %.1f mm2; J1 pads %.2f mm in front of the wings" % (B.X_FW, B.X_FC, B.X_FI, B.SLIT_Z[0], B.SLIT_Z[1], fg["exposed_region"]["area_mm2"], B.X_FW - fg["J1"]["pad_x"][1])]
    ax.text(BIND + 8, 74, "\n".join(rows), fontsize=6.4, va="top", linespacing=1.5)
    ret = ("RETENTION: -x (pulling out of the adapter): wing blocks %.1f thick in front of the shoulders, 0.10 gap, 10 N total -> see calc section 4 (about 2.4 MPa). +x (insertion): two stop blocks x %.1f..%.1f behind the board rear edge (173.85), 20 N -> 6.5 MPa. z: slit 0.15 above / below the board, 2 ledges 1.6 wide, 4 cap pillars dia 2.4. y: side gaps 0.30. "
           "TIP ADAPTER: free space in front of x %.2f over the whole height (nothing above, below or around the pads); the adapter may be as wide as the notch (%.1f) at the resistors." % (B.WING_BACK - B.X_FW, B.STOP_X[0], B.STOP_X[1], B.X_FW, 2 * B.NOTCH_HW))
    note(ax, 230, 160, ret, width=95, fs=6.3)
    save(sh, "DP-M-110-B_front_end")


def sheet_cablepath(M):
    sh = Sheet("DP-M-112-B", "Cable path, rear end", "2.4:1", rev="B")
    ax, s = sh.ax, 2.4
    x0 = 165.0
    org_p = (BIND + 8 - x0 * s, 250)
    t = M["tray"]
    draw_geom(ax, section_geom(t, [0, 0, -2.0], [0, 0, 1], lambda p: (p[0], p[1])).intersection(sbox(x0, -20, 265, 20)), s, org_p, hatch="////", lw=0.8)
    for nm, col in (("ref_sma", "#d7b46a"), ("ref_smaplug", "#c5cae9"), ("jacket", "#e0a050"), ("bush", "#f0c070")):
        draw_geom(ax, silhouette(M[nm], PLAN).intersection(sbox(x0, -20, 265, 20)), s, org_p, fc=col, lw=0.5, alpha=0.85)
    draw_geom(ax, silhouette(M["ref_pcb"], PLAN).intersection(sbox(x0, -20, 265, 20)), s, org_p, fc="#9ad0aa", lw=0.4, alpha=0.5)
    label(ax, x0, 13.5, "PLAN (from +z), tray section z = -2.0: RF lead + sleeve (blue), LiYY (orange), bush", s, org_p)
    org_e = (BIND + 8 - x0 * s, 182)
    draw_geom(ax, section_geom(t, [0, 0, 0], [0, 1, 0], lambda p: (p[0], p[2])).intersection(sbox(x0, -14, 265, 8)), s, org_e, hatch="////", lw=0.8)
    for nm, col in (("ref_smaplug", "#c5cae9"), ("jacket", "#e0a050"), ("bush", "#f0c070"), ("ref_sma", "#d7b46a"), ("ref_plug", "#ef9a9a"), ("ref_j3", "#b39ddb")):
        draw_geom(ax, section_geom(M[nm], [0, 0, 0], [0, 1, 0], lambda p: (p[0], p[2])).intersection(sbox(x0, -14, 265, 8)), s, org_e, fc=col, lw=0.5, alpha=0.9)
    draw_geom(ax, section_geom(M["jacket"], [0, 0, 0], [0, 1, 0], lambda p: (p[0], p[2])).intersection(sbox(x0, -14, 265, 8)), s, org_e, fc="#e0a050", lw=0.5)
    label(ax, x0, 9.5, "ELEVATION section y = 0: SMA plug (hex 12 + sleeve) on J4 inside the housing, LiYY below the nut", s, org_e)
    for xx, txt in ((B.NUT_X[0], "nut starts %.1f" % B.NUT_X[0]), (B.NUT_X[1], "hex ends %.1f" % B.NUT_X[1]), (B.X_SLEEVE_END, "sleeve ends %.1f" % B.X_SLEEVE_END), (B.X_TUBE_END, "tube mouth %.1f" % B.X_TUBE_END), (B.X_RO, "rear wall outer %.2f" % B.X_RO)):
        ax.plot([org_e[0] + xx * s] * 2, [org_e[1] - 12.5 * s, org_e[1] + 7.5 * s], color="#888888", lw=0.3, ls=":")
        ax.text(org_e[0] + xx * s + 0.8, org_e[1] - 12.8 * s, txt, fontsize=5.8, rotation=90, va="top")
    # rear-wall seat detail 4:1 (right of the plan)
    s4 = 4.0
    org_d = (288 - (B.X_RI - 6.0) * s4, 232)
    draw_geom(ax, section_geom(t, [0, 0, 0], [0, 1, 0], lambda p: (p[0], p[2])).intersection(sbox(B.X_RI - 6, -13, B.X_RO + 18, 8)), s4, org_d, hatch="////", lw=0.8)
    draw_geom(ax, section_geom(M["bush"], [0, 0, 0], [0, 1, 0], lambda p: (p[0], p[2])).intersection(sbox(B.X_RI - 6, -13, B.X_RO + 18, 8)), s4, org_d, fc="#f0c070", lw=0.5, hatch="\\\\\\\\")
    ax.text(286, 276, "BUSH SEAT, section y = 0, 4:1: wall %.1f, hole %.1f,\n60 deg countersink, groove %.1f = AutoProbe shell" % (B.T_END_REAR, B.BUSH_P.hole_d, B.BUSH_P.groove_w), fontsize=6.3, va="top")
    txt = ("CABLE PATH (documented in the AutoProbe project: ENCLOSURE_REQUIREMENTS.md, enclosure_v05 README / BOM): RF lead = Amphenol 095-850-249-018 (BNC plug - SMA plug, RG-174 dia %.1f, SMA hex 8 mm = 9.24 across corners, hex part %.0f long [?], heat-shrink sleeve dia %.1f x %.1f); LiYY = HELU 4x0.14 dia %.1f. "
           "Both leave through ONE bush AP-M-107-B (preset autoprobe_v05, unchanged, printed twice: AutoProbe + diff-probe). RF cable axis = bush local x +2.45 = SMA axis z 0 (straight, slit side); LiYY at local x -1.9 = z %.2f, routed below the nut (hex corners down 4.62) and the sleeve: z -6.95 under the nut, then rising to the lobe (bend radius about 9 mm at the J3 plug end [?]: hint: turn a hex flat downwards). "
           "Housing length is set by the plug: sleeve end %.1f + %.1f to the tube mouth (the LiYY steps up 0.45 there), tube 11.7 behind the wall; trimming the sleeve shortens the housing 1:1."
           % (B.RF_D, B.SMA_PLUG_L, B.SLEEVE_D, B.SLEEVE_KEEP, B.CABLE_D, B.BUSH_Z + B.BUSH_P.cable_x[0], B.X_SLEEVE_END, B.TUBE_CLEAR))
    note(ax, 28, 122, txt, width=118, fs=6.3)
    order = ("ASSEMBLY ORDER (swept: out\\checks.txt A1..A9): A1 PCB assembly into the open tray. A2 the lead's SMA plug (hex 9.24 + sleeve 5.6) through the dia 11.5 rear hole along the hole axis (y 0, z %.2f), then parked on the floor (y %.1f). "
             "A3 J3 plug lowered behind the J4 jack (LiYY end with the bush already on it, terminals crimped inside the open tray). A4 SMA plug lifted, moved onto the SMA axis, screwed on J4. A5 8 mm wrench lowered from above (cap still open). A6 bush pressed sideways onto the RF lead through the slit (2.9 for 2.7). A7 bush pressed into the hole. A8 cap snapped on. "
             "NEGATIVE CONTROLS [V]: a plug 30 %% larger fails A2; with the SMA plug already seated the J3 plug cannot be lowered (nut z -4.62 vs plug z -8.4..-1.8): J3 FIRST, then the SMA plug. Both cables cannot pass the hole together (9.24 + 3.9 > 11.5)." % (B.BUSH_Z, B.PARK_Y))
    note(ax, 28, 88, order, width=118, fs=6.3)
    save(sh, "DP-M-112-B_cable_path")


def sheet_stem(M):
    sh = Sheet("DP-M-111-B", "Printed stem, rear, joint", "3:1", rev="B")
    ax = sh.ax
    s3 = 3.0
    org_r = (95, 205)
    draw_geom(ax, silhouette(M["tray"], REAR), s3, org_r, fc="#f2f2f2")
    draw_geom(ax, silhouette(M["bush"], REAR), s3, org_r, fc="#f0c070", lw=0.5)
    draw_geom(ax, B.Point(0, 0).buffer(B.RF_D / 2, 32), s3, org_r, fc="#333333")
    draw_geom(ax, B.Point(0, B.BUSH_Z + B.BUSH_P.cable_x[0]).buffer(B.CABLE_D / 2, 32), s3, org_r, fc="#aa5500")
    draw_geom(ax, section_geom(M["tray"], [B.X_RO + 14.0, 0, 0], [1, 0, 0], lambda p: (p[1], p[2])), s3, org_r, hatch="////", lw=0.8)
    dim_h(ax, -B.HW, B.HW, B.Z_TOP, "%.1f" % (2 * B.HW), s3, org_r, off=4)
    dim_v(ax, B.Z_BOT, B.Z_TOP, -B.HW, "%.1f" % (B.Z_TOP - B.Z_BOT), s3, org_r, off=-6)
    ax.text(BIND + 8, 258, "REAR VIEW (from +x), 3:1", fontsize=7.5, weight="bold")
    ax.annotate("stem dia %.1f, axis y %.1f z %.2f" % (B.STEM_D, B.STEM_Y, B.STEM_Z), xy=(org_r[0] + B.STEM_Y * s3, org_r[1] + B.STEM_Z * s3), xytext=(org_r[0] - 60, org_r[1] - 50), fontsize=6.5, arrowprops=dict(arrowstyle="->", lw=0.5))
    ax.annotate("bush AP-M-107-B: RF z 0, LiYY z %.2f" % (B.BUSH_Z + B.BUSH_P.cable_x[0]), xy=(org_r[0], org_r[1] + B.BUSH_Z * s3), xytext=(org_r[0] + 18, org_r[1] - 50), fontsize=6.5, arrowprops=dict(arrowstyle="->", lw=0.5))
    note(ax, 196, 270, "LAYOUT (unchanged since v0.1, user: 26 mm is enough): the stem lies along +x behind the rear wall, on the -y side at the level of the back face, flat at z %.1f; printed lying so the bending stress acts ALONG the layers; conical root r %.1f, free length %.0f. "
         "Distance of the stem root to the bush collar %.2f mm; the cables leave at y 0 above it. The rear wall is only %.1f thick (bush seat): an inner pad x %.1f..%.1f (wall 3.6 there) carries the stem load; without it the wall margin would be 1.0."
         % (B.Z_BOT, B.STEM_ROOT_R, B.STEM_L, math.hypot(B.BUSH_Y - B.STEM_Y, B.BUSH_Z - B.STEM_Z) - B.BUSH_P.collar_d / 2 - B.STEM_ROOT_R, B.T_END_REAR, B.BUTTRESS[0], B.BUTTRESS[1]), width=125)
    org_e = (BIND + 8 - (B.X_RI - 8) * s3, 92)
    clipbox = sbox(B.X_RI - 8, -20, B.X_RO + B.STEM_L + 2, 20)
    draw_geom(ax, section_geom(M["tray"], [0, B.STEM_Y, 0], [0, 1, 0], lambda p: (p[0], p[2])).intersection(clipbox), s3, org_e, hatch="////", lw=0.8)
    dim_h(ax, B.X_RO, B.X_RO + B.STEM_L, B.STEM_Z + 4.0, "%.0f free length" % B.STEM_L, s3, org_e, off=3)
    ax.annotate("F = 5 N pull at 100 mm lever", xy=(org_e[0] + (B.X_RO + 18) * s3, org_e[1] + (B.STEM_Z - 4.2) * s3), xytext=(org_e[0] + (B.X_RO + 18) * s3, org_e[1] + (B.STEM_Z - 15) * s3), color="r", fontsize=7, arrowprops=dict(arrowstyle="->", color="r", lw=1.0))
    ax.text(BIND + 8, 128, "SECTION through the stem axis (y = %.0f), 3:1" % B.STEM_Y, fontsize=7.5, weight="bold")
    calc = read("calcs.txt")
    sec3 = calc[calc.index("=== 3. PRINTED"):calc.index("=== 4.")]
    lines = []
    for ln in sec3.splitlines():
        lines += textwrap.wrap(ln, 140, subsequent_indent="    ") or [""]
    ax.text(196, 218, "STEM JOINT - hand calculation (diffprobe_calcs.py, PETG allowables [?]):\n" + "\n".join(lines), fontsize=5.3, va="top", family="monospace", linespacing=1.3)
    save(sh, "DP-M-111-B_stem_joint")


def sheet_clip():
    sh = Sheet("DP-M-104-A", "Cable clip (optional)", "5:1", part_mass="0.9 g", rev="A")
    ax, s = sh.ax, 5.0
    prof, units = B.clip_profile()
    org = (110, 120)
    draw_geom(ax, prof, s, org, hatch="////", lw=0.9)
    for cx, rb, d, up in units:
        draw_geom(ax, B.Point(cx, 0).buffer(d / 2, 48), s, org, lw=0.5, ls="--", ec="#aa5500")
        dim_h(ax, cx - rb, cx + rb, 0, "bore %.1f" % (2 * rb), s, org, off=-4 - (20 if up > 0 else 0) * 0)
    b = prof.bounds
    dim_v(ax, b[1], b[3], b[0], "%.1f" % (b[3] - b[1]), s, org, off=-6)
    dim_h(ax, b[0], b[2], b[3], "%.1f" % (b[2] - b[0]), s, org, off=4)
    note(ax, BIND + 6, 262, "CABLE CLIP (OPTIONAL accessory, unchanged from v0.1): bundles the RF lead (RG-174 dia %.1f, Amphenol 095-850-249-018 / AutoProbe BOM) and the LiYY (dia %.1f, HELU 4x0.14) OUTSIDE the housing; the strain relief itself is the AutoProbe bush AP-M-107-B. "
         "Two C-rings side by side: the RF cable snaps in from +y, the LiYY from -y. Bore = cable + %.1f, slot = cable - %.1f (interference %.2f per arm), arms %.0f mm long x %.1f thick, 45 degree lead-in, width %.0f mm. Reusable (strain %.2f %% vs 1.0 %% frequent, calc section 5). "
         "Printed standing on its plan profile: arms bend in the layer plane, no support. Quantity 2 on plate 1." % (B.RF_D, B.CABLE_D, B.CLIP_BORE_PLUS, B.CLIP_SLOT_LESS, B.CLIP_SLOT_LESS / 2, B.CLIP_ARM, B.CLIP_WALL, B.CLIP_H, 0.56), width=150, fs=7)
    save(sh, "DP-M-104-A_cable_clip")


def sheet_cards(M):
    sl = open(os.path.join(OUT, "slice_parts.txt"), encoding="utf-8").read().splitlines()
    info = {}
    for ln in sl:
        parts = ln.split()
        if parts:
            info[parts[0]] = ln
    sh = Sheet("DP-M-200-B", "Print cards", "n/a", part_mass="see cards")
    ax = sh.ax
    cards = [("DP-M-101-B tray", "DP-M-101-B_tray", "floor down, stem lying along +x (flat at the bed); 0 support", "1", "deburr the hook grooves, bush hole, wings and slit; check the stem in the stand clamp (fit coupon first)"),
             ("DP-M-102-B cap", "DP-M-102-B_cap", "label face down, front wall and skirts up; 1 support block at the label recess", "1", "remove the label-recess support block; deburr the hooks; check the first layer of the label recess"),
             ("AP-M-107-B cable bush (AutoProbe part)", "AP-M-107-B_cable_bush", "tongue end down, relief up; 0 support (AutoProbe slice: 54 small tree blocks inside the tube: see its README)", "2 (1 here, 1 for the AutoProbe)", "test the bush in the bush seat coupon; cable tie on the LiYY inside the housing (optional)"),
             ("DP-M-104-A cable clip (optional)", "DP-M-104-A_cable_clip", "standing on the plan profile, 8 mm tall; 0 support", "2", "snap on the RF lead and the LiYY outside the housing"),
             ("Coupons (plate 1)", "DP-M-106-B_bush_seat_coupon", "bush seat (hole 11.5 + countersink), 2 snap slabs, stem pegs lying (7.8..8.1); 0 support", "1 each", "bush seat + 2 snap slabs + stem pegs 7.8 / 7.9 / 8.0 / 8.1 in the magnetic-stand clamp; write the measured fits into the README")]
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
        ax.text(x0 + 3, y0 - 14, txt, fontsize=6.4, va="top", linespacing=1.45)
        if key in ("DP-M-101-B_tray", "DP-M-102-B_cap"):
            m = trimesh.load(os.path.join(OUT, "print", key + ".stl"))
            sc = 0.85
            draw_geom(ax, silhouette(m, PLAN), sc, (x0 + 175 - m.bounds[1][0] * sc, y0 - 100 - m.bounds[0][1] * sc), fc="#eeeeee")
            ax.text(x0 + 130, y0 - 104.5, "bed plan 0.85:1", fontsize=5.5)
    save(sh, "DP-M-200-B_print_cards")


def main():
    M = {n: L(n) for n in ("tray", "cap", "bush", "ref_pcb", "ref_led", "ref_j1", "ref_comp_top", "ref_smaplug", "ref_sma", "ref_plug", "ref_j3", "jacket")}
    fg = json.load(open(os.path.join(OUT, "front_geometry.json")))
    sheet_assembly(M)
    sheet_tray(M)
    sheet_cap(M)
    sheet_front(M, fg)
    sheet_cablepath(M)
    sheet_stem(M)
    sheet_clip()
    sheet_cards(M)
    print(sorted(os.listdir(DRW)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
