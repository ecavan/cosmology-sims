"""Round 5 item 3: box at fixed mesh spacing (256^3 in a 256 Mpc/h box, s8, B1 and A, seeds 101-148 x 2 phases).
R = P_B1/P_A (mode-weighted, 0.5 < k <= 1, z = 0), paired; "box-converged at 1 %" iff |R/R_ref - 1| + 2 SE <= 1.0 %,
R_ref = 512^3 in the 512 Mpc/h box, seeds 1-6 (n 12), SEs in quadrature.   python round5_score_box.py DIR DIR_REF"""
import sys
from pathlib import Path

import numpy as np

D, DR = Path(sys.argv[1]), Path(sys.argv[2])


def R(d, x):
    b, a = (np.load(d / f"{r}_nu+0.05_s8_{x}" / "result.npz")["pk_0.0000"] for r in ("B1", "A"))
    s = (b[0] > 0.5) & (b[0] <= 1.0)
    return float(np.sum(b[2][s] * b[1][s] / a[1][s]) / np.sum(b[2][s]))


real = lambda seeds: [f"s{s}{p}" for s in seeds for p in "pm"]
ms = lambda v: (float(np.mean(v)), float(np.std(v, ddof=1) / np.sqrt(len(v))), len(v))
r = ms([R(D, x) for x in real(range(101, 149))])
ref = ms([R(DR, x) for x in real(range(1, 7))])
c = r[0] / ref[0] - 1
se = (r[0] / ref[0]) * np.hypot(r[1] / r[0], ref[1] / ref[0])
print(f"R, 256^3 in 256 Mpc/h: {r[0]:.4f} ± {r[1]:.4f} (n {r[2]})")
print(f"R_ref, 512^3 in 512 Mpc/h, seeds 1-6: {ref[0]:.4f} ± {ref[1]:.4f} (n {ref[2]})")
print(f"R/R_ref - 1 = {100 * c:+.2f} ± {100 * se:.2f} %; |.| + 2 SE = {100 * (abs(c) + 2 * se):.2f} % -> "
      f"{'box-converged at 1 %' if abs(c) + 2 * se <= 0.01 else 'not converged at 1 %'}")
