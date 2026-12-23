"""Paper 3, post-freeze statistic for P3 (Eli's ruling 5b, 2026-12-15; labelled post-freeze, no pass mark):
D(k) = [f_theta_pi - f_delta]_B - [f_theta_pi - f_delta]_A, paired per realisation (same phases), against psi.
The common residual (the f_delta finite-difference floor, present in A and C too) cancels in D.
Same estimators as score_production.py P3 (k <= k_Nyq/3).  python post_freeze_p3.py [OUT] > table"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
import contextlib, io  # noqa: E402
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()):
    import score_production as sp  # noqa: E402  (the frozen scorer runs on import; its tables are discarded here)


def resid(job, z, a0):
    o = sp.load(job)
    if not o:
        return None
    d = o[1]; dln = 0.02; tag = lambda a: f"{1 / a - 1:.4f}"
    if z == 0.5:
        fd = 0.5 * (np.log(d[f"pk_{tag(a0 * np.exp(dln))}"][1]) - np.log(d[f"pk_{tag(a0 * np.exp(-dln))}"][1])) / (2 * dln)
    else:
        p0, p1, p2 = (d[f"pk_{tag(np.exp(-s * dln))}"][1] for s in (0, 1, 2))
        fd = 0.5 * (3 * np.log(p0) - 4 * np.log(p1) + np.log(p2)) / (2 * dln)
    k = d[f"pk_{sp.ZT[z]}"][0]; t = d[f"tpi_{sp.ZT[z]}"]
    s = (k > 0) & (k <= np.pi * o[0]["n"] / o[0]["box"] / 3)
    return k[s], np.interp(k[s], t[0], -t[2] / t[1]) - fd[s]


print("| reading | coupling | z | psi | D (mean over k and realisations) ± SE (n) | D / psi | max_k |mean D - psi| |")
print("|---|---|---|---|---|---|---|")
for r in ("B1", "B2"):
    for c in sp.pr.BCOUP:
        psi_f = lambda a, b=sp.bg_of(c): float(b.psi(a))
        for z, a0 in ((0.5, sp.A05), (0.0, 1.0)):
            per, curves = [], []
            for x in sp.REAL:
                b, a = resid(f"{r}_{c}_fa_{x}", z, a0), resid(f"A_{c}_fa_{x}", z, a0)
                if b is None or a is None:
                    continue
                dk = b[1] - a[1]
                curves.append(dk); per.append(float(dk.mean()))
            if not per:
                continue
            psi = psi_f(a0); m = np.mean(per); se = np.std(per, ddof=1) / np.sqrt(len(per))
            worst = float(np.max(np.abs(np.mean(curves, axis=0) - psi)))
            print(f"| {r} | {c} | {z} | {psi:+.4f} | {m:+.4f} ± {se:.4f} ({len(per)}) | {m / psi:.3f} | {worst:.4f} |")
