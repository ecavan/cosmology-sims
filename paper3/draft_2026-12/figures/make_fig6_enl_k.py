"""Fig 6: E_nl(k, z) for B1 and B2, read from ../ez_k.txt (rule in FIGURE_NOTES.md, "E_nl as a function of k")."""
import os
import numpy as np
from style import HERE, VAR, REF, W, plt, save

rows = [l.split() for l in open(os.path.join(HERE, "..", "ez_k.txt")) if not l.startswith("#")]
ZSTY = {"0": ("-", True), "0.5": ("--", False), "1": ("-.", True), "2": (":", False)}
fig, axs = plt.subplots(2, 1, figsize=(W, 4.4), sharex=True)
for ax, r, lab in zip(axs, ("B1", "B2"), ("(a) B1", "(b) B2")):
    ax.axhline(0, color=REF, lw=0.5)
    for z, (ls, filled) in ZSTY.items():
        d = np.array([[float(x[2]), float(x[4]), float(x[5])] for x in rows if x[0] == r and x[1] == z])
        c = VAR[r]["color"]
        ax.errorbar(d[:, 0], d[:, 1], yerr=d[:, 2], ls=ls, lw=0.8, color=c, marker=VAR[r]["marker"], ms=2.5,
                    mfc=c if filled else "white", mec=c, mew=0.6, elinewidth=0.6, capsize=0, label=f"z = {z}")
        for kk, m, s in d:
            print(f"{r} z {z} k {kk:.4f}: {m:+.3f} ± {s:.3f} % (n 96)")
    ax.set_xscale("log")
    ax.set_xlim(0.028, 1.1)
    ax.set_ylabel(r"$E_{\rm nl}$ (%)")
    ax.text(0.03, 0.92, lab, transform=ax.transAxes, va="top")
    ax.legend(frameon=False, fontsize=7, loc="center left")
axs[1].set_xlabel(r"$k$ ($h$/Mpc)")
fig.tight_layout()
save(fig, "fig6_enl_k")
