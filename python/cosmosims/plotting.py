"""Matplotlib helpers (matplotlib is optional: pip install cosmosims[plot])."""
from __future__ import annotations

import numpy as np


WIDTH_IN = 7.0  # every gallery figure is 7 inches wide: at 600 px, 13 pt text is ~16 px high


def style():
    """The gallery style: readable at 600 px wide, plain (not mathtext) log-axis labels."""
    import matplotlib as mpl
    mpl.rcParams.update({"font.size": 13, "axes.titlesize": 13, "axes.labelsize": 13, "legend.fontsize": 11,
                         "xtick.labelsize": 12, "ytick.labelsize": 12, "lines.linewidth": 2.0, "savefig.dpi": 150,
                         "savefig.bbox": "tight", "figure.constrained_layout.use": True})


def subplots(nrows: int = 1, ncols: int = 1, height: float = 4.6, **kw):
    """Figure 7 in wide (gallery style); panel height `height` inches per row."""
    plt = _plt()
    style()
    return plt.subplots(nrows, ncols, figsize=(WIDTH_IN, height * nrows), **kw)


def log_ticks(ax, axis: str = "x"):
    """Major ticks only, labelled 0.01, 0.1, 1 ... (no overlapping minor labels)."""
    from matplotlib.ticker import LogLocator, NullFormatter, FuncFormatter
    a = ax.xaxis if axis == "x" else ax.yaxis
    a.set_major_locator(LogLocator(base=10))
    a.set_minor_formatter(NullFormatter())
    a.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))


def _plt():
    import matplotlib.pyplot as plt
    return plt


def plot_slice(grid, box: float, ax=None, title: str = "", log: bool = False, cmap: str = "viridis", path=None, **kw):
    """Middle z-slice of a cubic grid."""
    plt = _plt()
    if ax is None:
        _, ax = plt.subplots(figsize=(5, 4.4))
    s = np.asarray(grid)[grid.shape[0] // 2]
    if log:
        s = np.log10(np.maximum(s, 1e-3))
    im = ax.imshow(s, origin="lower", extent=[0, box, 0, box], cmap=cmap, **kw)
    ax.set_xlabel("x [Mpc/h]"); ax.set_ylabel("y [Mpc/h]"); ax.set_title(title)
    ax.figure.colorbar(im, ax=ax, shrink=0.85)
    if path:
        ax.figure.savefig(path, dpi=120, bbox_inches="tight")
    return ax


def plot_walls(chi, eps, box: float, ax=None, title: str = "", path=None):
    """Middle slice of the field chi, with the sign-change links (walls) inside the broken region marked."""
    plt = _plt()
    if ax is None:
        _, ax = plt.subplots(figsize=(5, 4.4))
    c, e = np.asarray(chi)[chi.shape[0] // 2], np.asarray(eps)[eps.shape[0] // 2]
    im = ax.imshow(c, origin="lower", extent=[0, box, 0, box], cmap="RdBu_r", vmin=-1, vmax=1)
    wall = ((np.sign(c) != np.sign(np.roll(c, -1, 0))) | (np.sign(c) != np.sign(np.roll(c, -1, 1)))) & (e < 0)
    ys, xs = np.nonzero(wall)
    d = box / c.shape[0]
    ax.scatter((xs + 0.5) * d, (ys + 0.5) * d, s=0.3, c="k")
    ax.contour(np.linspace(0, box, c.shape[0]), np.linspace(0, box, c.shape[0]), e, levels=[0], colors="0.4", linewidths=0.5)
    ax.set_xlabel("x [Mpc/h]"); ax.set_ylabel("y [Mpc/h]"); ax.set_title(title)
    ax.figure.colorbar(im, ax=ax, shrink=0.85, label="chi")
    if path:
        ax.figure.savefig(path, dpi=120, bbox_inches="tight")
    return ax


def plot_spectrum(ps, vs="linear", ax=None, path=None):
    plt = _plt()
    if ax is None:
        _, ax = plt.subplots(figsize=(5.5, 4))
    ax.loglog(ps.k, ps.P, label=f"simulation, z = {ps.z:g}")
    if vs == "linear" and ps.cosmo is not None:
        ax.loglog(ps.k, ps.linear(), "--", label="linear theory")
    ax.set_xlabel("k [h/Mpc]"); ax.set_ylabel("P(k) [(Mpc/h)^3]"); ax.legend()
    if path:
        ax.figure.savefig(path, dpi=120, bbox_inches="tight")
    return ax
