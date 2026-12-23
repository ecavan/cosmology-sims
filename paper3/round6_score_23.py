"""Round 6 items 2 and 3 (PREDICTIONS.md "Round 6"). R = P_X/P_A mode-weighted over 0.5 < k <= 1 at z = 0.
Item 2 (256^3/128 Mpc/h, spacing 0.5, seeds 201-400): per variant c = R(item 2)/R(item 1) - 1; (J) the reading uses
the paired c over seeds 201-296 (n 192); the unpaired c (n 400 vs 192, quadrature) is reported beside it.
"mesh-converged at 1 %" iff |c| + 2 SE <= 1.0 %, else "not converged" (c = measured correction).
Item 3 (512^3/256 Mpc/h, spacing 0.5, seeds 1-9, n 18): c3 = R/R(512^3/512, seeds 1-8, n 16) - 1, quadrature; same
reading; disagreement with item 2's B1 c if |c2 - c3| > 2 x quadrature SE. Items not all present: "not done".
    python round6_score_23.py I1 I2 BOX256_R4 ITEM3_R6 R3B_512 ITEM4_R5"""
import sys
from pathlib import Path

import numpy as np

I1, I2, B4, I3, R3, R5 = (Path(a) for a in sys.argv[1:7])
real = lambda seeds: [f"s{s}{p}" for s in seeds for p in "pm"]
ms = lambda v: (float(np.mean(v)), float(np.std(v, ddof=1) / np.sqrt(len(v))), len(v))


def R(d, v, x, da=None):
    b, a = (np.load(dd / f"{r}_nu+0.05_s8_{x}" / "result.npz")["pk_0.0000"] for dd, r in ((d, v), (da or d, "A")))
    s = (b[0] > 0.5) & (b[0] <= 1.0)
    return float(np.sum(b[2][s] * b[1][s] / a[1][s]) / np.sum(b[2][s]))


have = lambda d, v, X: all((d / f"{v}_nu+0.05_s8_{x}" / "result.json").exists() for x in X)
verdict = lambda c, s: "mesh-converged at 1 %" if abs(c) + 2 * s <= 0.01 else "not converged"
X1, X2 = real(range(201, 297)), real(range(201, 401))
c2 = {}
print("## Item 2\n| variant | R item 2 (n 400) | R item 1 (n 192) | c paired (n 192) | \\|c\\| + 2 SE | reading | c unpaired |\n|---|---|---|---|---|---|---|")
for v in ("B1", "B2", "B1p"):
    if not (have(I2, v, X2) and have(I2, "A", X2) and have(I1, v, X1)):
        print(f"| {v} | not done | | | | | |"); continue
    r2, r1 = ms([R(I2, v, x) for x in X2]), ms([R(I1, v, x) for x in X1])
    cp = ms([R(I2, v, x) / R(I1, v, x) - 1 for x in X1])
    cu = r2[0] / r1[0] - 1
    su = (r2[0] / r1[0]) * np.hypot(r2[1] / r2[0], r1[1] / r1[0])
    c2[v] = cp
    print(f"| {v} | {r2[0]:.4f} ± {r2[1]:.4f} | {r1[0]:.4f} ± {r1[1]:.4f} | {100 * cp[0]:+.3f} ± {100 * cp[1]:.3f} % | "
          f"{100 * (abs(cp[0]) + 2 * cp[1]):.2f} % | **{verdict(*cp[:2])}** | {100 * cu:+.3f} ± {100 * su:.3f} % |")
print("\n## Item 3")
X3, XR = real(range(1, 10)), real(range(1, 9))
d3 = lambda x: B4 if int(x[1:-1]) <= 4 else I3
dr = lambda x: R3 if int(x[1:-1]) <= 6 else R5
if not all(have(d3(x), v, [x]) for x in X3 for v in ("B1", "A")):
    print("item 3: not done")
else:
    r3, rr = ms([R(d3(x), "B1", x) for x in X3]), ms([R(dr(x), "B1", x) for x in XR])
    c3 = r3[0] / rr[0] - 1
    s3 = (r3[0] / rr[0]) * np.hypot(r3[1] / r3[0], rr[1] / rr[0])
    print(f"R (512^3/256 Mpc/h, n {r3[2]}) = {r3[0]:.4f} ± {r3[1]:.4f}; R_ref (512^3/512, n {rr[2]}) = {rr[0]:.4f} ± {rr[1]:.4f}; "
          f"c3 = {100 * c3:+.3f} ± {100 * s3:.3f} %; |c3| + 2 SE = {100 * (abs(c3) + 2 * s3):.2f} % -> **{verdict(c3, s3)}**")
    if "B1" in c2:
        dd, sd = c2["B1"][0] - c3, np.hypot(c2["B1"][1], s3)
        print(f"item 2 (B1) vs item 3: c2 - c3 = {100 * dd:+.3f} ± {100 * sd:.3f} % -> "
              f"{'they DISAGREE by more than 2 SE' if abs(dd) > 2 * sd else 'consistent within 2 SE'} (no combined verdict)")
