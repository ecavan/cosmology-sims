"""Article Fig 1: R(k) = P_B/P_A at z = 0, nu = +0.05, fixed sigma8, 256^3 in 256 Mpc/h, n 96 (FIGURE_NOTES.md, fig9_rk)."""
import numpy as np
from style import *

REAL = [f"s{s}{p}" for s in range(101, 149) for p in "pm"]
SRC = {"A": "round5/item3/A", "B1": "round5/item3/B1", "B2": "round7/ref/B2"}
P = {v: np.array([np.load(f"{OUT}/{d}_nu+0.05_s8_{x}/result.npz")["pk_0.0000"] for x in REAL]) for v, d in SRC.items()}
k, N = P["A"][0, 0], P["A"][0, 2]
assert all(np.array_equal(p[:, 0], P["A"][:, 0]) and np.array_equal(p[:, 2], P["A"][:, 2]) for p in P.values())
kny2 = np.pi * 256 / 256 / 2
sel, band = k <= kny2, (k > 0.5) & (k <= 1)
ms = lambda x: (x.mean(0), x.std(0, ddof=1) / len(x) ** 0.5)
t = read("round7/scores.txt").split("## Readings")[0]
want = one(r"\| \+0\.05 \| " + MS + r" % \| " + MS + r" % \|", t)
fig, ax = plt.subplots(figsize=(W, 2.7))
ax.axvspan(0.5, 1, color="#DDDDDD", lw=0); ax.axhline(1, color=REF, lw=0.5)
for v, w, ls in (("B2", want[2:], "--"), ("B1", want[:2], "-")):
    r = P[v][:, 1] / P["A"][:, 1]
    m, s = ms(100 * ((r[:, band] * N[band]).sum(1) / N[band].sum() - 1))
    assert (f"{m:+.3f}", f"{s:.3f}") == tuple(w), (v, m, s, w)
    y, e = ms(r[:, sel])
    ax.fill_between(k[sel], y - e, y + e, color=VAR[v]["color"], alpha=0.3, lw=0)
    ax.plot(k[sel], y, ls, color=VAR[v]["color"], lw=1, label=v)
    show(f"band E({v})", m, s, len(REAL), " %")
    for i in np.flatnonzero(sel)[[0, 1, 3, 8, 15, 20, 30, 40, -1]]:
        print(f"  {v} k {k[i]:.3f}: R = {r[:, i].mean():.4f} ± {r[:, i].std(ddof=1) / len(r) ** 0.5:.4f}")
print(sel.sum(), "bins, k", k[sel][0], "to", k[sel][-1])
ax.set_xscale("log"); ax.set_xlim(k[sel][0], kny2)
ax.set_xlabel(r"$k$ [$h$/Mpc]"); ax.set_ylabel(r"$R(k)=P_{\rm B}/P_{\rm A}$")
ax.legend(frameon=False, loc="upper left")
fig.tight_layout(pad=0.3)
save(fig, "fig9_rk")
