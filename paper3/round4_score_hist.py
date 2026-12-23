"""Round 4 item 3: growth history, re-registered (PREDICTIONS.md "Round 4" item 3).
    python round4_score_hist.py DIR SEED...     (DIR: hist4_*, B1_/A_nu+0.05_s8_*, twin_onset_fa_*)
Validity: P_hist/P_twin over k <= 0.05 divided by [(D_B1(z)/D_B1(0)) / (D_twin(z)/D_twin(0))]^2 (B1's linear ODE at
s8), minus 1, within 0.5 % at every z in {2, 1, 0.5, 0} (mean over realisations). q = E_H/E_B1, E = P/P_A - 1 over
0.5 < k <= 1 at z = 0. Prediction: "history does not explain it" if mean(q) + 2 SE < 0.5; INVALID if validity fails."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import linear as L  # noqa: E402
import production as pr  # noqa: E402
import sim  # noqa: E402

D = Path(sys.argv[1])
REAL = [f"s{s}{p}" for s in sys.argv[2:] for p in "pm"]
bg = pr._onset_bg(L, 0.05)
tw = L.twin(bg)
zs = [2.0, 1.0, 0.5, 0.0]
gb, gt = L.solve(bg, "B1", zs), L.solve(tw, "A", zs)
exp = {z: float(((gb.D[i] / gb.D0) / (gt.D[i] / gt.D0)) ** 2) for i, z in enumerate(zs)}


def band(m, t, lo, hi):
    s = (m[0] > lo) & (m[0] <= hi)
    return float(np.sum(m[2][s] * m[1][s] / t[1][s]) / np.sum(m[2][s]))


ld = lambda j, x: np.load(D / f"{j}_{x}" / "result.npz")
val = {z: [] for z in zs}
q, eb, eh = [], [], []
for x in REAL:
    h, b, a, t = ld("hist4", x), ld("B1_nu+0.05_s8", x), ld("A_nu+0.05_s8", x), ld("twin_onset_fa", x)
    for z in zs:
        k = f"pk_{z:.4f}"
        val[z].append(band(h[k], t[k], 0.0, 0.05) / exp[z] - 1)
    e1, e2 = band(b["pk_0.0000"], a["pk_0.0000"], 0.5, 1.0) - 1, band(h["pk_0.0000"], a["pk_0.0000"], 0.5, 1.0) - 1
    eb.append(e1); eh.append(e2); q.append(e2 / e1)
ms = lambda v: (np.mean(v), np.std(v, ddof=1) / np.sqrt(len(v)), len(v))
print("| z | linear expectation | P_hist/P_twin / expectation - 1 | within 0.5 % |\n|---|---|---|---|")
for z in zs:
    m, s, n = ms(val[z])
    print(f"| {z} | {exp[z]:.5f} | {100 * m:+.3f} ± {100 * s:.3f} % (n {n}) | {abs(m) < 0.005} |")
valid = all(abs(np.mean(v)) < 0.005 for v in val.values())
m, s, n = ms(q)
print(f"\nE_B1 = {ms(eb)[0]:+.4f} ± {ms(eb)[1]:.4f}; E_H = {ms(eh)[0]:+.4f} ± {ms(eh)[1]:.4f} (n {n})")
print(f"q = {m:.3f} ± {s:.3f} (n {n}); mean + 2 SE = {m + 2 * s:.3f}")
print("verdict: " + ("INVALID (validity check failed); q above is post hoc only" if not valid else
                     "history does not explain it (q + 2 SE < 0.5): prediction holds" if m + 2 * s < 0.5 else "prediction fails"))
