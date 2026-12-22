"""Round 4 item 2: box study. R = P_B1/P_A (mode-weighted, 0.5 < k <= 1, z = 0), nu = +0.05 onset, s8, 512^3 in a
256 Mpc/h box (n 8) against 512^3 in the 512 Mpc/h box (seeds 1-4, n 8; seeds 1-6, n 12 beside it). Not paired
(different boxes): change = R_256box/R_512box - 1, SE in quadrature. "converged" iff |change| + 2 SE <= 0.5 %.
    python round4_score_box.py DIR_BOX256 DIR_BOX512"""
import sys
from pathlib import Path

import numpy as np

D2, D5 = Path(sys.argv[1]), Path(sys.argv[2])


def R(d, x):
    b, a = (np.load(d / f"{r}_nu+0.05_s8_{x}" / "result.npz")["pk_0.0000"] for r in ("B1", "A"))
    s = (b[0] > 0.5) & (b[0] <= 1.0)
    return float(np.sum(b[2][s] * b[1][s] / a[1][s]) / np.sum(b[2][s]))


ms = lambda v: (np.mean(v), np.std(v, ddof=1) / np.sqrt(len(v)), len(v))
real = lambda seeds: [f"s{s}{p}" for s in seeds for p in "pm"]
r2 = ms([R(D2, x) for x in real((1, 2, 3, 4))])
print(f"R, 512^3 in 256 Mpc/h: {r2[0]:.4f} ± {r2[1]:.4f} (n {r2[2]}); per realisation " +
      ", ".join(f"{x} {R(D2, x):.4f}" for x in real((1, 2, 3, 4))))
for seeds in ((1, 2, 3, 4), (1, 2, 3, 4, 5, 6)):
    r5 = ms([R(D5, x) for x in real(seeds)])
    c = r2[0] / r5[0] - 1
    se = (r2[0] / r5[0]) * np.hypot(r2[1] / r2[0], r5[1] / r5[0])
    tag = "(registered comparison)" if len(seeds) == 4 else "(beside it)"
    print(f"vs 512^3 in 512 Mpc/h, seeds {seeds[0]}-{seeds[-1]} {tag}: R = {r5[0]:.4f} ± {r5[1]:.4f} (n {r5[2]}); "
          f"change = {100 * c:+.2f} ± {100 * se:.2f} %; |change| + 2 SE = {100 * (abs(c) + 2 * se):.2f} % -> "
          f"{'converged' if abs(c) + 2 * se <= 0.005 else 'not converged'}")
