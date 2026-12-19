"""Round 5 items 1 and 4 (and extension E1): 512^3, 512 Mpc/h, nu = +0.05 onset, s8; R = P_X/P_A mode-weighted over
0.5 < k <= 1 at z = 0, paired per realisation.
    python round5_score_14.py R3B_512 ITEM1 ITEM4 PRODUCTION [EXT_B2]
Item 1: d = R(B2/A) - R(B1/A) (seeds 1-4), "ordering holds" iff mean(d) > 2 SE; R(B2/A, 512^3)/R(B2/A, 256^3) - 1 paired.
Item 4: pooled B1/A seeds 1-8 (n 16) beside seeds 1-6 (n 12); no reading. E1: B2/A and d pooled over seeds 1-8."""
import sys
from pathlib import Path

import numpy as np

R3, I1, I4, PR = (Path(a) for a in sys.argv[1:5])
EXT = Path(sys.argv[5]) if len(sys.argv) > 5 else None


def loc(r, s):
    if r == "B2":
        return I1 if s <= 4 else EXT
    return R3 if s <= 6 else I4


def R(num, x, d_num=None, d_a=None):
    s = int(x[1:-1])
    b = np.load((d_num or loc(num, s)) / f"{num}_nu+0.05_s8_{x}" / "result.npz")["pk_0.0000"]
    a = np.load((d_a or loc("A", s)) / f"A_nu+0.05_s8_{x}" / "result.npz")["pk_0.0000"]
    m = (b[0] > 0.5) & (b[0] <= 1.0)
    return float(np.sum(b[2][m] * b[1][m] / a[1][m]) / np.sum(b[2][m]))


real = lambda seeds: [f"s{s}{p}" for s in seeds for p in "pm"]
ms = lambda v: (float(np.mean(v)), float(np.std(v, ddof=1) / np.sqrt(len(v))), len(v))
f = lambda m, k=4: f"{m[0]:+.{k}f} ± {m[1]:.{k}f} (n {m[2]})"
X = real((1, 2, 3, 4))
b2, b1 = [R("B2", x) for x in X], [R("B1", x) for x in X]
d = ms(np.subtract(b2, b1))
print(f"Item 1: B2/A = {f(ms(b2))}; B1/A (same realisations) = {f(ms(b1))}")
print(f"  d = B2/A - B1/A = {f(d)}; mean > 2 SE: {d[0] > 2 * d[1]} -> {'ordering holds' if d[0] > 2 * d[1] else 'ordering does not hold at 2 SE'}")
b2_256 = [R("B2", x, PR, PR) for x in X]
print(f"  B2/A at 256^3 (same realisations) = {f(ms(b2_256))}; 512^3/256^3 - 1 paired = "
      f"{f(ms([a / b - 1 for a, b in zip(b2, b2_256)]))}")
p16, p12 = ms([R("B1", x) for x in real(range(1, 9))]), ms([R("B1", x) for x in real(range(1, 7))])
print(f"Item 4: B1/A pooled seeds 1-8 = {f(p16)}; seeds 1-6 = {f(p12)}")
if EXT:
    have = [x for x in real(range(5, 9)) if (EXT / f"B2_nu+0.05_s8_{x}" / "result.json").exists()]
    XX = X + have
    e2, e1 = [R("B2", x) for x in XX], [R("B1", x) for x in XX]
    print(f"E1 (extension, no reading): B2/A pooled = {f(ms(e2))}; d pooled = {f(ms(np.subtract(e2, e1)))}; "
          f"extension realisations done: {have or 'none'}")
