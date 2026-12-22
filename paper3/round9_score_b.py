"""Round 9 item B (PREDICTIONS.md "Round 9", corrected 03:01 UTC). R = band(P_B1/P_A) at z = 0 (score_production's
`band`: sum_k N_k (P_B1/P_A)_k / sum_k N_k over bin centres 0.5 < k <= 1), nu = +0.05 onset, s8, seeds 41-42 x 2 phases.
c_i = R_i(512^3/256 Mpc/h, h = 0.5)/R_i(256^3/256 Mpc/h, h = 1) - 1, paired; "spacing-converged in the 256 box" iff
mean ± 1.96 SE lies within ±1 %. No mark: pooled h = 0.5 (n 22), unpaired same-box h = 1 (seeds 101-148, n 96), and
the Round 6 comparison against 512^3 in the 512 Mpc/h box (seeds 1-8, n 16).   Run from paper3/."""
from pathlib import Path

import numpy as np

O = Path("out")


def R(d, x):
    b, a = (np.load(d / f"{r}_nu+0.05_s8_{x}" / "result.npz")["pk_0.0000"] for r in ("B1", "A"))
    s = (b[0] > 0.5) & (b[0] <= 1.0)
    return float(np.sum(b[2][s] * b[1][s] / a[1][s]) / np.sum(b[2][s]))


real = lambda seeds: [f"s{s}{p}" for s in seeds for p in "pm"]
ms = lambda v: (float(np.mean(v)), float(np.std(v, ddof=1) / np.sqrt(len(v))), len(v))
f = lambda m, k=4: f"{m[0]:.{k}f} ± {m[1]:.{k}f} (n {m[2]})"
X = real((41, 42))
h05, h1 = [R(O / "round9b" / "b512", x) for x in X], [R(O / "round9b" / "b256", x) for x in X]
c = ms([a / b - 1 for a, b in zip(h05, h1)])
lo, hi = c[0] - 1.96 * c[1], c[0] + 1.96 * c[1]
print(f"R(h = 0.5, 512^3/256 Mpc/h) = {f(ms(h05))}; R(h = 1, 256^3/256 Mpc/h) = {f(ms(h1))}")
print("per realisation (h 0.5, h 1, c): " + ", ".join(f"{x} {a:.4f}/{b:.4f}/{100 * (a / b - 1):+.2f} %" for x, a, b in zip(X, h05, h1)))
print(f"c = R(0.5)/R(1) - 1, paired: {100 * c[0]:+.3f} ± {100 * c[1]:.3f} % (n {c[2]}); 95 % interval "
      f"[{100 * lo:+.2f}, {100 * hi:+.2f}] % -> **{'spacing-converged in the 256 box' if -0.01 <= lo and hi <= 0.01 else 'not spacing-converged in the 256 box'}**")
d3 = lambda x: (O / "round4" / "box256") if int(x[1:-1]) <= 4 else (O / "round6" / "item3")
pool = ms([R(d3(x), x) for x in real(range(1, 10))] + h05)
same = ms([R(O / "round5" / "item3", x) for x in real(range(101, 149))])
ref512 = ms([R((O / "round3" / "b_512") if int(x[1:-1]) <= 6 else (O / "round5" / "item4"), x) for x in real(range(1, 9))])
print(f"\nNo mark: pooled R(h = 0.5, 256 box), seeds 1-9 and 41-42: {f(pool)}")
for name, ref in (("same-box h = 1 (256^3/256, seeds 101-148)", same), ("Round 6 reference, h = 1 in the 512 Mpc/h box (512^3/512, seeds 1-8)", ref512)):
    cc = pool[0] / ref[0] - 1
    se = (pool[0] / ref[0]) * np.hypot(pool[1] / pool[0], ref[1] / ref[0])
    print(f"  pooled / {name} {f(ref)} - 1 = {100 * cc:+.3f} ± {100 * se:.3f} % (unpaired)")
