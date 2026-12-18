"""Round 3 (b) / X1: R = P_B1/P_A (mode-weighted, 0.5 < k <= 1, z = 0), nu = +0.05 onset, s8, at 512^3, against 1.028
(256^3, n 8, STAGE3 step 1) and paired against round 1's 256^3 runs of the same realisations. No mark.
    python round3_score_b.py DIR512 DIR256 SEED...   (realisations missing at 512^3 are listed, not scored)"""
import sys
from pathlib import Path

import numpy as np

D5, D2 = Path(sys.argv[1]), Path(sys.argv[2])
REAL = [f"s{s}{p}" for s in sys.argv[3:] for p in "pm"]


def R(d, x, z="0.0000"):
    b, a = (np.load(d / f"{r}_nu+0.05_s8_{x}" / "result.npz")[f"pk_{z}"] for r in ("B1", "A"))
    k, P, m = b
    s = (k > 0.5) & (k <= 1.0)
    return float(np.sum(m[s] * P[s] / a[1][s]) / np.sum(m[s]))


have = [x for x in REAL if all((D5 / f"{r}_nu+0.05_s8_{x}" / "result.json").exists() for r in ("B1", "A"))]
missing = [x for x in REAL if x not in have]
ms = lambda v: f"{np.mean(v):.4f} ± {np.std(v, ddof=1) / np.sqrt(len(v)):.4f} (n {len(v)})" if len(v) > 1 else "n < 2"
r5, r2 = [R(D5, x) for x in have], [R(D2, x) for x in have]
print(f"R at 512^3: {ms(r5)}; R at 256^3 (same realisations): {ms(r2)}; 512/256 - 1 paired: {ms([a / b - 1 for a, b in zip(r5, r2)])}")
print(f"reference: 1.028 (256^3, seeds 1-4, n 8); missing at 512^3: {missing or 'none'}")
print("per realisation (512, 256): " + ", ".join(f"{x} {a:.4f}/{b:.4f}" for x, a, b in zip(have, r5, r2)))
