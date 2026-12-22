"""Round 2 step 2 (S* = 4): the RSD statistic of P3 on the 24 rerun B1 s8 jobs (weighted cs.rsd_multipoles),
against round 1's A s8 (weights all 1, its RSD stands). Same statistic and mark as score_production.py.
Also checks that the rerun B1 P(k) equals round 1's (same code path for P(k)).   python round2_score_step2.py"""
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
R1, R2 = HERE / "out" / "production", HERE / "out" / "round2_step2"
REAL = [f"s{s}{p}" for s in (1, 2, 3, 4) for p in "pm"]


def q(d, lo, hi):
    k, p0, p2, _, m = d["rsd_0.5000"]
    s = (k > lo) & (k <= hi)
    return np.sum(m[s] * p2[s]) / np.sum(m[s] * p0[s])


def fmt(v):
    v = np.asarray(v)
    return f"{v.mean():+.4f} ± {v.std(ddof=1) / np.sqrt(v.size):.4f} (n {v.size})"


print("| coupling | round 2: k <= 0.1 | mark | verdict | round 2: k in (0.3, 0.5] (no mark) | round 1 (invalid), k <= 0.1 | P(k) rerun = round 1 |")
print("|---|---|---|---|---|---|---|")
for c in ("flipped", "nu+0.02", "nu+0.05"):
    v, hk, old, same = [], [], [], []
    for x in REAL:
        b, a, b1 = (np.load(d / f"{r}_{c}_s8_{x}" / "result.npz") for d, r in ((R2, "B1"), (R1, "A"), (R1, "B1")))
        v.append(q(b, 0, 0.1) / q(a, 0, 0.1) - 1)
        hk.append(q(b, 0.3, 0.5) / q(a, 0.3, 0.5) - 1)
        old.append(q(b1, 0, 0.1) / q(a, 0, 0.1) - 1)
        same.append(all(np.array_equal(b[k], b1[k]) for k in b1.files if k.startswith("pk_")))
    m = np.mean(v)
    verdict = ("PASS" if 0.04 <= m <= 0.06 else "FAIL") if c == "nu+0.05" else "-"
    print(f"| {c} | {fmt(v)} | {'[0.04, 0.06]' if c == 'nu+0.05' else 'none'} | {verdict} | {fmt(hk)} | {fmt(old)} | {sum(same)}/{len(same)} |")
