"""Fig 5: M1 full-fit residuals (Rbar - model)/SE against k h, z = 0 (FIGURE_NOTES.md, continuum extrapolation).
Reads ../fit_continuum.npz (written by fit_continuum.py)."""
import numpy as np

from style import *

d = np.load(os.path.join(HERE, "..", "fit_continuum.npz"))
VS = ("B1", "B1p", "B2")
fig, axs = plt.subplots(3, 1, figsize=(W, 5.0), sharex=True, gridspec_kw=dict(hspace=0.08))
for ax, v in zip(axs, VS):
    c, mk = VAR[v]["color"], VAR[v]["marker"]
    kh, res, h = d[f"{v}_kh"], d[f"{v}_res"], d[f"{v}_h"]
    for sp, kw in ((2.0, dict(marker=mk, mfc="none", mec=c)), (1.0, dict(marker=mk, mfc=c, mec=c)),
                   (0.5, dict(marker="+", mec=c))):
        s = h == sp
        if s.any():
            ax.plot(kh[s], res[s], ls="none", ms=2.5, mew=0.5, label=f"h = {sp:g}", **kw)
        print(f"{v} h {sp:g}: {s.sum()} points, mean residual {res[s].mean() if s.any() else float('nan'):+.3f}")
    ax.axhline(0, color=REF, lw=0.6)
    for y in (-2, 2):
        ax.axhline(y, color=REF, lw=0.6, ls=":")
    print(v, "; ".join(f"{int(N)}^3/{int(L)} h {h:g} n {int(n)}" for h, n, L, N in d[f"{v}_n"]))   # n in caption
    ax.text(0.02, 0.95, v, transform=ax.transAxes, va="top")
    ax.set_ylabel("(meas $-$ model)/SE")
    ax.legend(frameon=False, loc="lower right", fontsize=6, ncol=3, handletextpad=0.2, columnspacing=0.8)
axs[-1].set_xlabel("$k\\,h$  (h = mesh spacing [Mpc/$h$], k [$h$/Mpc])")
fig.subplots_adjust(left=0.16, right=0.97, top=0.99, bottom=0.08)
save(fig, "fig5_continuum_resid")
