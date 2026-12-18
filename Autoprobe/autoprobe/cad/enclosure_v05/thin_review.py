"""thin_review.py - pictures of the thin features of reused (third-party) parts for the user's decision: red = material thinner than 1.2 mm.

USAGE   python -B thin_review.py part.stl out.png [min_load=1.2]      (Python 3.12, numpy, scipy, trimesh, matplotlib; thin_feature_check.py from Mechanical_Hardware_Database\\scripts)
OUTPUT  one PNG with the XY, XZ and YZ projections of the part (grey outline = vertices) and the thin voxels in red (clusters smaller than 3 mm3 dropped).
STATUS  2026-12-18, used for the AutoProbe body and lever review; read-only on the STL.
"""
import sys

import matplotlib
import numpy as np
import trimesh
from scipy import ndimage as ndi

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, r"D:\Ansys_proj\Mechanical_Hardware_Database\scripts")
import thin_feature_check as tf  # noqa: E402


def main():
    stl, png = sys.argv[1], sys.argv[2]
    t = float(sys.argv[3]) if len(sys.argv) > 3 else 1.2
    m = trimesh.load(stl, force="mesh")
    mat, pitch, origin = tf._voxelise(m, 0.1)
    edt = ndi.distance_transform_edt(mat, sampling=pitch)
    r = t / 2.0 + pitch
    opened = ndi.distance_transform_edt(~(edt >= r), sampling=pitch) <= r
    thin = mat & ~opened & (edt >= tf.EDT_REAL * r)
    lab, n = ndi.label(thin, structure=np.ones((3, 3, 3)))
    keep = np.zeros_like(thin)
    for i in range(1, n + 1):
        sel = lab == i
        if sel.sum() * pitch ** 3 >= 3.0:
            keep |= sel
    idx = np.argwhere(keep)
    pts = idx * pitch + origin
    fig, axs = plt.subplots(1, 3, figsize=(15, 5.5))
    for ax, (a, b, name) in zip(axs, ((0, 1, "X-Y"), (0, 2, "X-Z"), (1, 2, "Y-Z"))):
        ax.scatter(m.vertices[:, a], m.vertices[:, b], s=0.3, c="0.6")
        if len(pts):
            ax.scatter(pts[:, a], pts[:, b], s=2, c="red")
        ax.set_aspect("equal")
        ax.set_title("%s (red = thinner than %.1f mm, %d voxels)" % (name, t, len(pts)))
        ax.grid(True)
    plt.tight_layout()
    plt.savefig(png, dpi=70)
    print("wrote", png, "thin voxels", len(pts))


if __name__ == "__main__":
    main()
