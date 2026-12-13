"""Fig 3 (and 3b): P(k)/P_GR(k) at z = 0 from the 256^3 runs on pod 3 (2026-12-12, cosmology-sims 2.1.3;
pod_results/paper_pod3/REPORT_POD.md). Models, each against GR from the same seed: Yukawa (beta 0.3, range 20 Mpc/h),
linear Hu-Sawicki f(R) (|f_R0| = 1e-5, no screening), screened Hu-Sawicki f(R) (|f_R0| = 1e-5) and nDGP (r_c H0 = 1).
PM-200, 256^3 particles, seeds 1-3.
  fig3_gravity        box 256 Mpc/h, k = 0.1, 0.3, 1.0 h/Mpc   (pod_results/paper_pod3/fig3_gravity.csv)
  fig3b_gravity_large box 1024 Mpc/h, k = 0.1, 0.3 h/Mpc      (pod_results/paper_pod3/fig3b_gravity_large.csv; Nyquist
                      0.785 h/Mpc, so no k = 1)
The pod kept only these per-seed ratios (log-interpolated in k from each seed's spectrum, as the earlier version of this
script did); the spectra (.npz) were not copied back, so the figure shows the ratios at those k with the ±1 SE over the
3 seeds, not continuous curves. Mean and SE are recomputed here from the per-seed values and checked against the
CSV's own columns. This replaces the 128^3 version (git history, before 2026-12-13).
Writes fig3_gravity.pdf/.png/.csv and fig3b_gravity_large.pdf/.png/.csv (pdf.fonttype 42, mathtext stix)."""
import csv
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
POD = HERE / "pod_results" / "paper_pod3"
OI = {"blue": "#0072B2", "green": "#009E73", "vermillion": "#D55E00", "purple": "#CC79A7", "grey": "#7F7F7F"}
MODELS = [("yukawa", r"Yukawa, $\beta = 0.3$, $\lambda = 20\,h^{-1}{\rm Mpc}$", OI["blue"], "o", (0, (1, 1))),
          ("linfr", r"linear $f(R)$, $|f_{R0}| = 10^{-5}$", OI["green"], "s", (0, (5, 2))),
          ("fr", r"screened $f(R)$, $|f_{R0}| = 10^{-5}$", OI["vermillion"], "D", "-"),
          ("ndgp", r"nDGP, $r_c H_0 = 1$", OI["purple"], "^", (0, (5, 2, 1, 2)))]
plt.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42, "mathtext.fontset": "stix", "font.family": "STIXGeneral",
                     "font.size": 10, "legend.frameon": False})


def draw(src, stem, box):
    rows = list(csv.DictReader(open(src)))
    fig, ax = plt.subplots(figsize=(5.6, 4.0), layout="constrained")
    out = []
    for j, (m, label, color, marker, ls) in enumerate(MODELS):
        r = [x for x in rows if x["model"] == m]
        k = np.array([float(x["k_hMpc"]) for x in r])
        per = np.array([[float(x[f"ratio_s{s}"]) for s in (1, 2, 3)] for x in r])
        mean, se = per.mean(1), per.std(1, ddof=1) / np.sqrt(per.shape[1])
        assert np.allclose(mean, [float(x["ratio_mean"]) for x in r], rtol=0, atol=1e-12), (src, m)
        assert np.allclose(se, [float(x["ratio_se"]) for x in r], rtol=0, atol=1e-12), (src, m)
        assert all(int(x["n_seeds"]) == per.shape[1] == 3 for x in r)
        kx = k * 1.035 ** (j - 1.5)          # small horizontal offsets so the error bars do not overlap
        ax.errorbar(kx, mean, yerr=se, color=color, marker=marker, ms=6, mfc="white", mew=1.4, ls=ls, lw=1.0,
                    capsize=3, label=label)
        out += [[box, m, f"{kk:g}", f"{mm:.6f}", f"{ss:.6f}", per.shape[1], *[f"{v:.6f}" for v in p]]
                for kk, mm, ss, p in zip(k, mean, se, per)]
    ax.axhline(1, color=OI["grey"], lw=0.8)
    ax.set_xscale("log")
    ax.set_xlim(0.07, 1.5)
    ax.set_xticks([0.1, 0.3, 1.0]); ax.set_xticklabels(["0.1", "0.3", "1"])
    ax.minorticks_off()
    ax.set_xlabel(r"$k\ [h\,{\rm Mpc}^{-1}]$")
    ax.set_ylabel(r"$P(k)/P_{\rm GR}(k)$")
    ax.legend(fontsize=8, loc="upper left")
    for ext in ("pdf", "png"):
        fig.savefig(HERE / f"{stem}.{ext}", dpi=300)
    with open(HERE / f"{stem}.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["box_Mpc_h", "model", "k_hMpc", "ratio_mean", "ratio_se", "n_seeds", "ratio_s1", "ratio_s2", "ratio_s3"])
        w.writerows(out)
    for x in out:
        print(f"box {box}: {x[1]:6s} k = {x[2]:>3}: P/P_GR = {x[3]} ± {x[4]} (n = {x[5]})")


draw(POD / "fig3_gravity.csv", "fig3_gravity", 256)
draw(POD / "fig3b_gravity_large.csv", "fig3b_gravity_large", 1024)
