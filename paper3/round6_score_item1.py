"""Round 6 item 1: is a 128 Mpc/h box usable? 128^3 in 128 Mpc/h (spacing 1), nu = +0.05 onset, s8, seeds 201-296 x 2.
R = P_X/P_A (mode-weighted, 0.5 < k <= 1, z = 0), paired. B1: "128 box usable" iff |R/R_ref - 1| + 2 SE <= 1.0 %,
R_ref = 256^3/256 Mpc/h (round 5 item 3, n 96), SEs in quadrature. B2 (and B1p if present): no mark.
    python round6_score_item1.py DIR REF_DIR"""
import sys
from pathlib import Path

import numpy as np

D, DR = Path(sys.argv[1]), Path(sys.argv[2])


def R(d, num, x):
    b, a = (np.load(d / f"{r}_nu+0.05_s8_{x}" / "result.npz")["pk_0.0000"] for r in (num, "A"))
    s = (b[0] > 0.5) & (b[0] <= 1.0)
    return float(np.sum(b[2][s] * b[1][s] / a[1][s]) / np.sum(b[2][s]))


real = lambda seeds: [f"s{s}{p}" for s in seeds for p in "pm"]
ms = lambda v: (float(np.mean(v)), float(np.std(v, ddof=1) / np.sqrt(len(v))), len(v))
X = real(range(201, 297))
ref = ms([R(DR, "B1", x) for x in real(range(101, 149))])
print(f"R_ref (256^3/256 Mpc/h, B1/A): {ref[0]:.4f} ± {ref[1]:.4f} (n {ref[2]})")
for v in ("B1", "B2", "B1p"):
    if not all((D / f"{v}_nu+0.05_s8_{x}" / "result.json").exists() for x in X):
        print(f"{v}/A: not (all) present"); continue
    m = ms([R(D, v, x) for x in X])
    line = f"{v}/A (128^3/128 Mpc/h): {m[0]:.4f} ± {m[1]:.4f} (n {m[2]})"
    if v == "B1":
        c = m[0] / ref[0] - 1
        se = (m[0] / ref[0]) * np.hypot(m[1] / m[0], ref[1] / ref[0])
        line += (f"; R/R_ref - 1 = {100 * c:+.2f} ± {100 * se:.2f} %; |.| + 2 SE = {100 * (abs(c) + 2 * se):.2f} % -> "
                 f"{'128 box usable' if abs(c) + 2 * se <= 0.01 else '128 box NOT usable'}")
    print(line)
