# Redacted copy: machine names, IP addresses and home paths replaced (1 lines). sha256 of the original: 4222eb640d34174b6d2517586fa22913e935bf3eba6822b2e3f953d408880e74
"""One style for every paper-2 figure: Okabe-Ito colours (colour-blind safe), one font (DejaVu Sans, mathtext
dejavusans), TrueType in PDF, vector PDF plus a 300 dpi PNG. Field helpers shared by the slice figures."""
import os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
P2 = os.path.join(HERE, "..", "..", "..")
sys.path.insert(0, os.path.join(P2, "python", "walls")); sys.path.insert(0, os.path.join(P2, "python", "flood"))
RUNS = os.path.expanduser("~/runs_p2/p2figs/runs"); N = 256

PLUS, MINUS, WALL = "#E69F00", "#0072B2", "#000000"        # chi > 0 orange, chi < 0 blue, walls black
OI = ["#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7"]
GREY = "#F2F2F2"
LAB = ["#56B4E9", "#009E73", "#F0E442", "#D55E00", "#CC79A7", "#999999"]   # label maps: never the sign colours

plt.rcParams.update({"font.family": "DejaVu Sans", "mathtext.fontset": "dejavusans", "font.size": 8,
                     "pdf.fonttype": 42, "ps.fonttype": 42, "axes.linewidth": 0.6,
                     "axes.spines.top": True, "axes.spines.right": True})


def save(fig, name):
    fig.savefig(f"{HERE}/{name}.pdf"); fig.savefig(f"{HERE}/{name}.png", dpi=300)


def density(ddir, a):
    """1 + delta(x, a) from symm --dumpdens grids, linear in a between grids exactly as flood_symm.DensityDumps.eps
    (without the eps clip)"""
    import flood_symm as fs
    dd = fs.DensityDumps(ddir, N)
    i = int(np.searchsorted(dd.a, a, side="right")) - 1
    if i == len(dd.a) - 1:
        i -= 1
    w = min((a - dd.a[i]) / (dd.a[i + 1] - dd.a[i]), 1.0)
    return (1 - w) * dd.grid(i).astype(np.float64) + w * dd.grid(i + 1).astype(np.float64)


def fields(fdir, ft, z):
    eps = np.fromfile(f"{fdir}/eps_{ft}_z{z}.f32", "<f4").reshape(N, N, N).astype(np.float64)
    chi = np.fromfile(f"{fdir}/chi_{ft}_z{z}.i8", np.int8).reshape(N, N, N).astype(np.float64) / 100
    return eps, chi


def walls(cm, sgn):
    """in-plane sign-change links between condensed sites of a 2-D slice -> segments in cell units"""
    seg = []
    for ax in (0, 1):
        nb = np.roll(cm, -1, ax) & cm & (np.roll(sgn, -1, ax) != sgn)
        for y, x in zip(*np.nonzero(nb)):
            seg.append(((x + 1, y), (x + 1, y + 1)) if ax == 1 else ((x, y + 1), (x + 1, y + 1)))
    return seg


def draw_walls(ax, seg, h, lw=0.4, color=WALL):
    from matplotlib.collections import LineCollection
    ax.add_collection(LineCollection([[(x0 * h, y0 * h), (x1 * h, y1 * h)] for (x0, y0), (x1, y1) in seg],
                                     colors=color, lw=lw))


def sign_overlay(ax, sgn, settled, ext, alpha=0.55):
    """chi > 0 and chi < 0 as two translucent colours on settled sites (transparent elsewhere)"""
    from matplotlib.colors import to_rgba
    img = np.zeros(sgn.shape + (4,))
    img[settled & sgn] = to_rgba(PLUS, alpha); img[settled & ~sgn] = to_rgba(MINUS, alpha)
    ax.imshow(img, origin="lower", extent=ext, interpolation="nearest")


def grey_density(ax, d, ext, lo=0.1, hi=30):
    from matplotlib.colors import LogNorm
    return ax.imshow(np.clip(d, lo, hi), origin="lower", extent=ext, cmap="Greys", norm=LogNorm(lo, hi),
                     interpolation="nearest")
