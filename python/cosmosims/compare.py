"""Side-by-side comparison of runs from the same initial conditions (e.g. GR against modified gravity)."""
from __future__ import annotations

import textwrap

import numpy as np


def compare(sims, labels=None, path=None, r_s: float = 1.0, slab: float = 16.0, k_max: float | None = None,
            title: str | None = None, voids: bool = False, void_kw: dict | None = None):
    """Figure with three rows: the density of each run (log10, a slab `slab` Mpc/h thick, smoothed with r_s), each
    run's density relative to the first (log10 rho / rho_first; red = more matter), and P(k) / P_first(k).
    The runs must share n and box (normally also the seed). Returns the figure; writes it to `path` if given.
    voids=True adds a panel with the void size function of each run (cs.find_voids; void_kw passed on, default
    r_s = 2 cells, delta_v = -0.8)."""
    import matplotlib.pyplot as plt
    sims = list(sims)
    if len(sims) < 2:
        raise ValueError("compare needs at least two runs")
    n, box = sims[0].n, sims[0].box
    if any(s.n != n or s.box != box for s in sims):
        raise ValueError("the runs must have the same n and box")
    labels = list(labels) if labels is not None else [type(s).__name__ for s in sims]
    m = max(1, int(round(slab / (box / n))))
    sl = lambda d: d[:, :, :m].mean(axis=2).T
    dens = [s.density(n, r_s) for s in sims]
    first = sl(dens[0])
    ps = [s.power_spectrum() for s in sims]
    k_max = k_max or ps[0].k.max()
    c = len(sims)
    fig = plt.figure(figsize=(2.6 * c, 8.2 + (2.8 if voids else 0)))
    gs = fig.add_gridspec(4 if voids else 3, c, height_ratios=[1, 1, 0.95] + ([0.95] if voids else []), hspace=0.3,
                          wspace=0.06)
    ext = [0, box, 0, box]
    for i, (d, lab) in enumerate(zip(dens, labels)):
        s = sl(d)
        ax = fig.add_subplot(gs[0, i])
        im0 = ax.imshow(np.log10(np.maximum(s, 1e-3)), origin="lower", extent=ext, cmap="magma", vmin=-0.8, vmax=1.0)
        ax.set_title(textwrap.fill(lab, 22), fontsize=9)
        ax.set_xticks([]); ax.set_yticks([])
        ax = fig.add_subplot(gs[1, i])
        ax.set_xticks([]); ax.set_yticks([])
        if i == 0:
            ax.axis("off")
            ax.text(0.5, 0.5, f"row 2: density relative to\n{lab}\nred = more matter, blue = less", ha="center",
                    va="center", transform=ax.transAxes, fontsize=8.5)
        else:
            im1 = ax.imshow(np.log10(np.maximum(s, 1e-3) / np.maximum(first, 1e-3)), origin="lower", extent=ext,
                            cmap="RdBu_r", vmin=-0.25, vmax=0.25)
    fig.colorbar(im0, ax=fig.axes[0::2][:c], shrink=0.8, pad=0.01, label="log10(1 + delta)")
    fig.colorbar(im1, ax=fig.axes[1::2][1:c], shrink=0.8, pad=0.01, label=f"log10(rho / rho[{labels[0]}])")
    ax = fig.add_subplot(gs[2, max(0, c // 2 - 2):min(c, c // 2 + 2) if c > 2 else c])
    colors = ["#0072B2", "#E69F00", "#D55E00", "#009E73", "#CC79A7", "#56B4E9"]
    for j, (p, lab) in enumerate(zip(ps[1:], labels[1:])):
        sel = (p.k <= k_max) & (ps[0].P > 0)
        ax.plot(p.k[sel], p.P[sel] / ps[0].P[sel], color=colors[j % len(colors)], lw=1.8, label=lab)
    ax.axhline(1, color="0.6", lw=0.8)
    ax.set_xscale("log")
    ax.set_xlabel("k (h/Mpc)")
    ax.set_ylabel(f"P(k) / P[{labels[0]}](k)")
    ax.legend(frameon=False, fontsize=8.5)
    if voids:
        from .voids import find_voids
        kw = {"r_s": 2 * box / n, "delta_v": -0.8, **(void_kw or {})}
        ax = fig.add_subplot(gs[3, max(0, c // 2 - 2):min(c, c // 2 + 2) if c > 2 else c])
        found = [find_voids(s, **kw) for s in sims]
        rmax = max([v.R.max() for v in found if len(v.R)] + [4 * box / n])
        bins = np.geomspace(2 * box / n, rmax * 1.05, 9)
        rc = np.sqrt(bins[1:] * bins[:-1])
        for j, (v, lab) in enumerate(zip(found, labels)):
            nf, err, cnt = v.size_function(bins)
            sel = cnt > 0
            col = "0.2" if j == 0 else colors[(j - 1) % len(colors)]
            ax.errorbar(rc[sel] * (1 + 0.015 * j), nf[sel], err[sel], color=col, lw=1.5, capsize=2,
                        label=f"{lab} ({len(v.R)} voids)")
        if any(len(v.R) for v in found):
            ax.set_xscale("log"); ax.set_yscale("log")
        else:
            ax.text(0.5, 0.5, f"no voids with Delta < {kw['delta_v']}", ha="center", transform=ax.transAxes)
        ax.set_xlabel("void radius R (Mpc/h)")
        ax.set_ylabel("dn/dlnR [(h/Mpc)^3]")
        ax.legend(frameon=False, fontsize=8)
    z = sims[0].z
    fig.suptitle(title or f"Same initial conditions, z = {z:.2f} ({n}^3 particles, {box:g} Mpc/h, {m * box / n:g} Mpc/h slab)",
                 fontsize=11)
    if path:
        fig.savefig(path, dpi=110, bbox_inches="tight")
    return fig
