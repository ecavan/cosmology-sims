"""Round 3 (c) / X2 / X5 / X8 scorer (PREDICTIONS.md "Round 3" (c)): growth-history test.
    python round3_score_c.py HIST_DIR HIST_PREFIX B_DIR A_DIR READING SEEDS...    e.g. ... out/hist hist prod prod B1 1 2 3 4
Per realisation: E_B = P_B/P_A - 1 and E_H = P_hist/P_A - 1 (mode-weighted, 0.5 < k <= 1, z = 0; B and A s8, nu = +0.05);
q = E_H/E_B. Validity: P_hist/P_B over k <= 0.05 within 0.5 % at z = 2, 1, 0.5, 0 (each realisation's mean over the
band; the check uses the mean over realisations). Reading: "history explains it" iff (J) mean(q) - 2 SE >= 0.70."""
import sys
from pathlib import Path

import numpy as np

HD, HP, BD, AD, R = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]), sys.argv[5]
REAL = [f"s{s}{p}" for s in sys.argv[6:] for p in "pm"]


def band(m, t, lo, hi):
    k, Pm, modes = m
    s = (k > lo) & (k <= hi)
    return float(np.sum(modes[s] * Pm[s] / t[1][s]) / np.sum(modes[s]))


ms = lambda v: (np.mean(v), np.std(v, ddof=1) / np.sqrt(len(v)), len(v))
f = lambda m, d=4: f"{m[0]:+.{d}f} ± {m[1]:.{d}f} (n {m[2]})"
eb, eh, q, val = [], [], [], {z: [] for z in (2.0, 1.0, 0.5, 0.0)}
for x in REAL:
    h, b, a = (np.load(p) for p in (HD / f"{HP}_{x}" / "result.npz", BD / f"{R}_nu+0.05_s8_{x}" / "result.npz",
                                     AD / f"A_nu+0.05_s8_{x}" / "result.npz"))
    e1, e2 = band(b["pk_0.0000"], a["pk_0.0000"], 0.5, 1.0) - 1, band(h["pk_0.0000"], a["pk_0.0000"], 0.5, 1.0) - 1
    eb.append(e1); eh.append(e2); q.append(e2 / e1)
    for z in val:
        val[z].append(band(h[f"pk_{z:.4f}"], b[f"pk_{z:.4f}"], 0.0, 0.05) - 1)
valid = all(abs(np.mean(v)) < 0.005 for v in val.values())
print("| z | P_hist/P_B - 1, k <= 0.05 | within 0.5 % |\n|---|---|---|")
for z, v in val.items():
    print(f"| {z} | {f(ms(v), 5)} | {abs(np.mean(v)) < 0.005} |")
m = ms(q)
print(f"\nE_{R} = P_{R}/P_A - 1 (0.5 < k <= 1, z = 0): {f(ms(eb))}")
print(f"E_H = P_hist/P_A - 1: {f(ms(eh))}")
print(f"q = E_H/E_{R}: {f(m, 3)}; mean - 2 SE = {m[0] - 2 * m[1]:.3f}; literal mean >= 0.70: {m[0] >= 0.70}")
verdict = ("INVALID (validity check failed)" if not valid else "history explains it" if m[0] - 2 * m[1] >= 0.70
           else "history explains less than 70 %" if m[0] + 2 * m[1] < 0.70 else "history does not explain it (undecided at 2 SE)")
print(f"verdict: {verdict}")
print("per realisation q: " + ", ".join(f"{x} {v:.3f}" for x, v in zip(REAL, q)))
