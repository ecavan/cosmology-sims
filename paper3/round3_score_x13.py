"""Round 3 extras X13/X14 (256^3, nu = +0.05 onset, s8, seeds 1-24, n 48): (i) R = P_B1/P_A (0.5 < k <= 1, z = 0);
(ii) the frozen P3 RSD statistic (P2/P0)_B1/(P2/P0)_A - 1, mode-weighted over k <= 0.1 at z = 0.5 (weighted
rsd_multipoles; B1 seeds 1-4 from step 2's rerun), mark +4 to +6 %; (iii) P2's B2 rows: B2/A and B2 < B1.
    python round3_score_x13.py DIR SEED...     (DIR holds A_, B1_, B2_nu+0.05_s8_<real> for every realisation)"""
import sys
from pathlib import Path

import numpy as np

D = Path(sys.argv[1])
REAL = [f"s{s}{p}" for s in sys.argv[2:] for p in "pm"]
L = lambda r, x: np.load(D / f"{r}_nu+0.05_s8_{x}" / "result.npz")


def band(m, t):
    k, P, mo = m
    s = (k > 0.5) & (k <= 1.0)
    return float(np.sum(mo[s] * P[s] / t[1][s]) / np.sum(mo[s]))


def q(d):
    k, p0, p2, _, m = d["rsd_0.5000"]
    s = (k > 0) & (k <= 0.1)
    return np.sum(m[s] * p2[s]) / np.sum(m[s] * p0[s])


r1, r2, rsd = [], [], []
for x in REAL:
    a, b1, b2 = L("A", x), L("B1", x), L("B2", x)
    r1.append(band(b1["pk_0.0000"], a["pk_0.0000"]))
    r2.append(band(b2["pk_0.0000"], a["pk_0.0000"]))
    rsd.append(q(b1) / q(a) - 1)
ms = lambda v: (np.mean(v), np.std(v, ddof=1) / np.sqrt(len(v)), len(v))
f = lambda m: f"{m[0]:.4f} ± {m[1]:.4f} (n {m[2]})"
m = ms(rsd)
print(f"(i) R = P_B1/P_A: {f(ms(r1))}")
print(f"(ii) RSD (P2/P0)_B1/(P2/P0)_A - 1: {100 * m[0]:+.2f} ± {100 * m[1]:.2f} % (n {m[2]}); mark +4 to +6 %: "
      f"{'PASS' if 0.04 <= m[0] <= 0.06 else 'FAIL'}")
print(f"(iii) B2/A: {f(ms(r2))}; B2 below B1 (frozen P2 'B2 lies below B1'): {'PASS' if ms(r2)[0] < ms(r1)[0] else 'FAIL'}")
