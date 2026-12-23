"""Fig 7: E_nl(k, z) for B1 per configuration at z = 2 and 0, read from ../ez_configs.txt (rule in FIGURE_NOTES.md,
"E_nl(k) for B1 by configuration")."""
import os
import numpy as np
from style import HERE, REF, W, plt, save

rows = [l.split() for l in open(os.path.join(HERE, "..", "ez_configs.txt")) if not l.startswith("#")]
CSTY = {"256^3/512": ("#D55E00", "s"), "512^3/512": ("#0072B2", "o"), "256^3/256": ("#CC79A7", "D"),
        "128^3/128": ("#56B4E9", "^")}
fig, axs = plt.subplots(2, 1, figsize=(W, 4.4), sharex=True)
for ax, z, lab in zip(axs, ("2", "0"), ("(a) z = 2", "(b) z = 0")):
    ax.axhline(0, color=REF, lw=0.5)
    for c, (col, mk) in CSTY.items():
        d = np.array([[float(x[2]), float(x[4]), float(x[5])] for x in rows if x[0] == c and x[1] == z])
        n = {x[6] for x in rows if x[0] == c and x[1] == z}.pop()
        N, L = c.split("/")
        ax.errorbar(d[:, 0], d[:, 1], yerr=d[:, 2], ls="-", lw=0.6, color=col, marker=mk, ms=2.2, mfc=col, mec=col,
                    mew=0.5, elinewidth=0.6, capsize=0, label=f"${N}$ / {L} (n {n})")
        print(f"{c} z {z}: {len(d)} bins, n {n}")
    ax.set_xscale("log")
    ax.set_xlim(0.014, 1.1)
    ax.set_ylabel(r"$E_{\rm nl}$ (%)")
    ax.text(0.03, 0.92, lab, transform=ax.transAxes, va="top")
axs[0].legend(frameon=False, fontsize=6.5, loc="center left")
axs[1].set_xlabel(r"$k$ ($h$/Mpc)")
fig.tight_layout()
save(fig, "fig7_enl_configs")
