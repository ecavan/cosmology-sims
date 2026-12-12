"""Fig 3: P(k) / P_GR(k) at z = 0 for Yukawa (beta 0.3, range 1/mu = 20 Mpc/h), linear Hu-Sawicki f(R) (|f_R0| = 1e-5,
no screening), screened Hu-Sawicki f(R) (|f_R0| = 1e-5, FofRGravity) and nDGP (r_c H0 = 1, NDGPGravity), each against
GR from the same seed. Ratio per seed, then mean +- SE over seeds 1-3 (band). Resolution: 128^3 in a 256 Mpc/h box
(cut from 256^3 for budget, BUDGET.md); the 256^3 GR / Yukawa / linear f(R) runs are overplotted if present.
Writes fig3_gravity.pdf/.png and fig3_gravity.csv (ratio at k = 0.1, 0.3, 1 h/Mpc, log-interpolated per seed)."""
import csv
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
R = HERE / "out" / "runs"
SEEDS = (1, 2, 3)
MODELS = [("yukawa", r"Yukawa $\beta$=0.3, 20 Mpc/h", "C0"), ("linfr", r"linear f(R), $|f_{R0}|=10^{-5}$", "C2"),
          ("fr", r"screened f(R), $|f_{R0}|=10^{-5}$", "C3"), ("ndgp", r"nDGP, $r_cH_0=1$", "C1")]
KQ = (0.1, 0.3, 1.0)


def load(tag):
    p = R / f"{tag}.npz"
    if not p.exists():
        return None
    d = np.load(p)
    return d["k"], d["P"]


rows = []
fig, ax = plt.subplots(figsize=(6.2, 4.3))
for res, ls, alpha in ((128, "-", 0.25), (256, "--", 0.12)):
    for m, label, color in MODELS:
        rat, k = [], None
        for s in SEEDS:
            a, g = load(f"c{res}_{m}_s{s}"), load(f"c{res}_gr_s{s}")
            if a is None or g is None:
                break
            k = a[0]
            rat.append(a[1] / g[1])
        if len(rat) < len(SEEDS):
            continue
        rat = np.array(rat)
        mean, se = rat.mean(0), rat.std(0, ddof=1) / np.sqrt(len(rat))
        sel = k <= np.pi * res / 256.0  # up to the Nyquist wavenumber of the n^3 grid in a 256 Mpc/h box
        ax.plot(k[sel], mean[sel], ls, color=color, label=f"{label} ({res}³)" if res == 128 else f"({res}³)")
        ax.fill_between(k[sel], (mean - se)[sel], (mean + se)[sel], color=color, alpha=alpha, lw=0)
        for kq in KQ:
            per = np.array([np.interp(np.log(kq), np.log(k), r) for r in rat])
            rows.append([res, m, kq, per.mean(), per.std(ddof=1) / np.sqrt(len(per)), len(per), *per])
ax.axhline(1, color="0.5", lw=0.8)
ax.set_xscale("log")
ax.set_xlabel("k [h/Mpc]"); ax.set_ylabel(r"$P(k)/P_{\rm GR}(k)$, z = 0")
ax.set_title("same seeds; band: ±1 SE over 3 seeds", fontsize=9)
ax.legend(fontsize=7.5, ncol=1)
fig.tight_layout()
for ext in ("pdf", "png"):
    fig.savefig(HERE / f"fig3_gravity.{ext}", dpi=200)
with open(HERE / "fig3_gravity.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["n", "model", "k_hMpc", "ratio_mean", "ratio_se", "n_seeds", "ratio_s1", "ratio_s2", "ratio_s3"])
    w.writerows(rows)
for r in rows:
    print(f"{r[0]}^3 {r[1]:6s} k={r[2]:<4}: P/P_GR = {r[3]:.4f} +- {r[4]:.4f} (n = {r[5]})")
