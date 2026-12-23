"""Article Fig 1: R(k) = P_B/P_A at z = 0, nu = +0.05, fixed sigma8: 256^3 in 256 Mpc/h (n 96) with 256^3 in 128 Mpc/h
(spacing 0.5, n 400) overlaid (FIGURE_NOTES.md, "R(k) and resolution"). The band-mean gates are in ../r_of_k.py."""
import sys

import numpy as np
from style import *

sys.path.insert(0, os.path.join(HERE, ".."))
from r_of_k import load, ms

kny2 = np.pi / 2
fig, ax = plt.subplots(figsize=(W, 2.8))
ax.axvspan(0.5, 1, color="#DDDDDD", lw=0); ax.axhline(1, color=REF, lw=0.5)
for c, ls, lw, al, lab in (("H", "-", 1.1, 0.3, "spacing 1, box 256"), ("L05", ":", 1.1, 0.2, "spacing 0.5, box 128")):
    k, _, r = load(c)
    s = k <= kny2 * 1.0005
    for v in ("B2", "B1"):
        y, e = ms(r[v][:, s])
        ax.fill_between(k[s], y - e, y + e, color=VAR[v]["color"], alpha=al, lw=0)
        ax.plot(k[s], y, ls, color=VAR[v]["color"], lw=lw, label=f"{v}, {lab}")
        print(c, v, "n", len(r[v]), "bins", s.sum(), f"k {k[s][0]:.4f} to {k[s][-1]:.4f}")
ax.set_xscale("log"); ax.set_xlim(0.031, kny2); ax.set_ylim(0.945, 1.21)
ax.set_xlabel(r"$k$ [$h$/Mpc]"); ax.set_ylabel(r"$R(k)=P_{\rm B}/P_{\rm A}$")
ax.legend(frameon=False, loc="upper left", fontsize=6.5)
fig.tight_layout(pad=0.3)
save(fig, "fig9_rk")
