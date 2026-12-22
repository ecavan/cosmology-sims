"""Fig 8: F(k, z) = E_nl,hist / E_nl,B1 per k bin for the growth-history runs, read from ../ez_hist.txt (rule in
FIGURE_NOTES.md, "Fraction of E_nl reproduced by the growth-history runs"). Masked bins are left as gaps."""
import os
import numpy as np
from style import HERE, REF, W, plt, save

rows = [l.split() for l in open(os.path.join(HERE, "..", "ez_hist.txt")) if l[:2] in ("R3", "R4")]
ZSTY = {"0": ("-", True, "#000000"), "0.5": ("--", False, "#0072B2"), "1": ("-.", True, "#009E73"),
        "2": (":", False, "#D55E00")}
nan = lambda v: np.nan if v == "masked" else float(v)
fig, axs = plt.subplots(2, 1, figsize=(W, 4.4), sharex=True)
for ax, st, lab in zip(axs, ("R4", "R3"), ("(a) R4", "(b) R3")):
    for y in (0, 1):
        ax.axhline(y, color=REF, lw=0.5)
    for z, (ls, filled, c) in ZSTY.items():
        sel = [x for x in rows if x[0] == st and x[1] == z]
        d = np.array([[float(x[2]), nan(x[8]), nan(x[9])] for x in sel])
        n = {x[10] for x in sel}.pop()
        ax.errorbar(d[:, 0], d[:, 1], yerr=d[:, 2], ls=ls, lw=0.8, color=c, marker="o", ms=2.3,
                    mfc=c if filled else "white", mec=c, mew=0.6, elinewidth=0.6, capsize=0, label=f"z = {z} (n {n})")
        print(f"{st} z {z}: {np.isfinite(d[:, 1]).sum()} of {len(d)} bins plotted, n {n}")
    ax.set_xscale("log")
    ax.set_xlim(0.014, 1.1)
    ax.set_ylabel(r"$F = E_{\rm nl,hist}/E_{\rm nl,B1}$")
    ax.text(0.03, 0.95, lab, transform=ax.transAxes, va="top", fontsize=7)
axs[0].legend(frameon=False, fontsize=6.5, loc="lower right")
axs[1].set_xlabel(r"$k$ ($h$/Mpc)")
fig.tight_layout()
save(fig, "fig8_hist_fraction")
