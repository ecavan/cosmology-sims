"""Round 6 addendum: g = P_B1p/P_B1 - 1 over 0.5 < k <= 1 at z = 0, paired, at mesh spacing 2 (256^3/512 Mpc/h, seeds
1-4), 1 (128^3/128, item 1, seeds 201-296) and 0.5 (256^3/128, item 2, seeds 201-400). Reading at 0.5 only: "numerical"
if |g| + 2 SE <= 1.0 %; "persists" if g - 2 SE >= 1.5 %; else "unclear". B1p/A beside B1/A. A spacing whose runs are
not all present is reported as not done.
    python round6_score_g.py PROD_DIR B1P_512_DIR ITEM1_DIR ITEM2_DIR"""
import sys
from pathlib import Path

import numpy as np

PROD, B5, I1, I2 = (Path(a) for a in sys.argv[1:5])
real = lambda seeds: [f"s{s}{p}" for s in seeds for p in "pm"]
ms = lambda v: (float(np.mean(v)), float(np.std(v, ddof=1) / np.sqrt(len(v))), len(v))


def ratio(dn, num, dd, den, x):
    a, b = (np.load(d / f"{r}_nu+0.05_s8_{x}" / "result.npz")["pk_0.0000"] for d, r in ((dn, num), (dd, den)))
    s = (a[0] > 0.5) & (a[0] <= 1.0)
    return float(np.sum(a[2][s] * a[1][s] / b[1][s]) / np.sum(a[2][s]))


have = lambda d, r, X: all((d / f"{r}_nu+0.05_s8_{x}" / "result.json").exists() for x in X)
cases = [("2 (256^3/512 Mpc/h)", B5, PROD, real(range(1, 5))), ("1 (128^3/128 Mpc/h)", I1, I1, real(range(201, 297))),
         ("0.5 (256^3/128 Mpc/h)", I2, I2, real(range(201, 401)))]
print("| spacing (Mpc/h) | g = P_B1p/P_B1 - 1 | B1p/A | B1/A | n |\n|---|---|---|---|---|")
for name, dp, db, X in cases:
    if not (have(dp, "B1p", X) and have(db, "B1", X) and have(db, "A", X)):
        print(f"| {name} | not done | | | |"); continue
    g = ms([ratio(dp, "B1p", db, "B1", x) - 1 for x in X])
    pa, ba = ms([ratio(dp, "B1p", db, "A", x) for x in X]), ms([ratio(db, "B1", db, "A", x) for x in X])
    print(f"| {name} | {100 * g[0]:+.3f} ± {100 * g[1]:.3f} % | {pa[0]:.4f} ± {pa[1]:.4f} | {ba[0]:.4f} ± {ba[1]:.4f} | {g[2]} |")
    if name.startswith("0.5"):
        m, s = g[0], g[1]
        print(f"\nreading at spacing 0.5: |g| + 2 SE = {100 * (abs(m) + 2 * s):.2f} %, g - 2 SE = {100 * (m - 2 * s):.2f} % -> "
              + ("numerical" if abs(m) + 2 * s <= 0.01 else "persists" if m - 2 * s >= 0.015 else "unclear"))
