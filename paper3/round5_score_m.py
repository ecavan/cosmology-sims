"""Round 5 item 2: is the s8 large-scale offset the model's own second-order term? (PREDICTIONS.md "Round 5" item 2)
    python round5_score_m.py DIR_FA1 DIR_FA15 DIR_S8_B1 DIR_S8_B2
Per realisation (seeds 5-8 x 2 phases), over k <= 0.05 at z = 0, the mode-weighted mean of the per-bin ratio:
m = [P(1.5x)/(2.25 P(1x)) - 1]/1.25; predicted P_s8/P_fa(1x) = A^2 (1 + m A^2)/(1 + m), A = extra_scale;
x = measured/predicted - 1. "second order in the model's amplitude" iff |mean(x)| + 2 SE <= 0.3 %, else "not explained".
Also the s8 offset per k bin, P_s8/(A^2 P_fa(1x)) - 1, up to k = 0.1 (no mark)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import production as pr  # noqa: E402

F1, F15 = Path(sys.argv[1]), Path(sys.argv[2])
S8 = {"B1": Path(sys.argv[3]), "B2": Path(sys.argv[4])}
REAL = [f"s{s}{p}" for s in (5, 6, 7, 8) for p in "pm"]


def ratio(a, b, kmax=0.05):
    s = (a[0] > 0) & (a[0] <= kmax)
    return float(np.sum(a[2][s] * a[1][s] / b[1][s]) / np.sum(a[2][s]))


ms = lambda v: (float(np.mean(v)), float(np.std(v, ddof=1) / np.sqrt(len(v))), len(v))
for r in ("B1", "B2"):
    A = pr.setup(f"{r}_nu+0.05_s8_s5p")[2]["extra_scale"]
    xs, mm, perk = [], [], []
    for x in REAL:
        p1, p15, p8 = (np.load(d / f"{r}_nu+0.05_{n}_{x}" / "result.npz")["pk_0.0000"]
                       for d, n in ((F1, "fa"), (F15, "fa"), (S8[r], "s8")))
        m = (ratio(p15, p1) / 2.25 - 1) / 1.25
        pred = A ** 2 * (1 + m * A ** 2) / (1 + m)
        xs.append(ratio(p8, p1) / pred - 1)
        mm.append(m)
        s = (p1[0] > 0) & (p1[0] <= 0.1)
        perk.append((p1[0][s], p8[1][s] / (A ** 2 * p1[1][s]) - 1))
    mx, sx, n = ms(xs)
    print(f"## {r}: A = extra_scale = {A!r}")
    print(f"  m = {ms(mm)[0]:+.5f} ± {ms(mm)[1]:.5f} (n {n})")
    print(f"  x = measured/predicted - 1 = {100 * mx:+.3f} ± {100 * sx:.3f} % (n {n}); |x| + 2 SE = {100 * (abs(mx) + 2 * sx):.3f} % -> "
          f"{'second order in the model amplitude' if abs(mx) + 2 * sx <= 0.003 else 'not explained'}")
    k = perk[0][0]
    off = np.array([o for _, o in perk])
    print("  s8 offset per k bin, P_s8/(A^2 P_fa(1x)) - 1 (k h/Mpc: mean ± SE %):")
    print("   " + "; ".join(f"{kk:.4f}: {100 * off[:, i].mean():+.2f} ± {100 * off[:, i].std(ddof=1) / np.sqrt(len(off)):.2f}"
                         for i, kk in enumerate(k)))
