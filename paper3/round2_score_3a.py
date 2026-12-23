"""Round 2 step 3a: resolution. nu = +0.05 onset (fa), A, B1, B2 at 512^3 vs 256^3 (same box, seeds 1-2 x 2 phases),
each as a ratio to its own-resolution twin, paired per realisation. No pass mark (PREDICTIONS Round 2).
    python round2_score_3a.py DIR512 DIR256"""
import sys
from pathlib import Path

import numpy as np

D512, D256 = Path(sys.argv[1]), Path(sys.argv[2])
REAL = [f"s{s}{p}" for s in (1, 2) for p in "pm"]


def band(m, t, lo, hi):
    k, Pm, modes = m
    s = (k > lo) & (k <= hi)
    return float(np.sum(modes[s] * Pm[s] / t[1][s]) / np.sum(modes[s]))


def ratios(d, r, z, lo, hi):
    out = []
    for x in REAL:
        f, t = d / f"{r}_nu+0.05_fa_{x}" / "result.npz", d / f"twin_onset_fa_{x}" / "result.npz"
        if f.exists() and t.exists():
            out.append((x, band(np.load(f)[f"pk_{z:.4f}"], np.load(t)[f"pk_{z:.4f}"], lo, hi)))
    return dict(out)


ms = lambda v: f"{np.mean(v):.4f} ± {np.std(v, ddof=1) / np.sqrt(len(v)):.4f} (n {len(v)})" if len(v) > 1 else "n < 2"
print("| variant | band (h/Mpc) | z | P/P_twin at 256^3 | P/P_twin at 512^3 | 512/256 - 1, paired |")
print("|---|---|---|---|---|---|")
for r in ("A", "B1", "B2"):
    for lo, hi in ((0.0, 0.05), (0.5, 1.0)):
        for z in (2.0, 1.0, 0.5, 0.0):
            a, b = ratios(D256, r, z, lo, hi), ratios(D512, r, z, lo, hi)
            c = [x for x in REAL if x in a and x in b]
            print(f"| {r} | {lo}-{hi} | {z} | {ms([a[x] for x in c])} | {ms([b[x] for x in c])} | "
                  f"{ms([b[x] / a[x] - 1 for x in c])} |")
