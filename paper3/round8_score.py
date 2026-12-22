"""Round 8 scorer (PREDICTIONS.md "Round 8"). E = R - 1, R from score_production's `band` convention:
sum_k N_k (P_B/P_A)_k / sum_k N_k over bin centres 0.5 < k <= 1 at z = 0, B and A of the same seed, phase and nu.
Item 1: rho(nu) = mean E(nu)/mean E(-0.05) (round 7 item 2's B1), paired delta-method SE; "linear in nu (negative
side)" iff rho(-0.02) +- 2 SE inside [0.25, 0.55] and rho(-0.01) +- 2 SE inside [0.1, 0.3].
Item 2: E(+0.035); fit E = a nu + b nu^2 (OLS on the four mean E at +0.01, +0.02, +0.035, +0.05), SEs by a paired
bootstrap over the 96 realisations (2000 resamples, numpy default_rng(20261221)). Run from paper3/ (uses out/)."""
from pathlib import Path

import numpy as np

O = Path("out")
X = [f"s{s}{p}" for s in range(101, 149) for p in "pm"]


def band(m, t):
    s = (m[0] > 0.5) & (m[0] <= 1.0)
    return float(np.sum(m[2][s] * m[1][s] / t[1][s]) / np.sum(m[2][s]))


pk = lambda d, j, x: np.load(d / f"{j}_s8_{x}" / "result.npz")["pk_0.0000"]
E = lambda dB, b, dA, a: np.array([band(pk(dB, b, x), pk(dA, a, x)) - 1 for x in X])
se = lambda v: float(v.std(ddof=1) / np.sqrt(len(v)))


def ratio(a, b):
    ma, mb = a.mean(), b.mean()
    r = ma / mb
    c = np.cov(a, b, ddof=1)[0, 1] / len(a)
    return float(r), float(np.sqrt(max(r * r * (se(a) ** 2 / ma ** 2 + se(b) ** 2 / mb ** 2 - 2 * c / (ma * mb)), 0)))


r7, r5, r8 = O / "round7", O / "round5" / "item3", O / "round8"
e05n = E(r7 / "item2", "B1_nu-0.05", r7 / "item2", "A_nu-0.05")
print(f"## Item 1\n\nE(-0.05) (round 7 item 2, B1 = B2) = {100 * e05n.mean():+.3f} ± {100 * se(e05n):.3f} % (n 96)\n")
print("| nu | E(B1 = B2) | rho = E(nu)/E(-0.05) | 2-SE interval | window | inside |\n|---|---|---|---|---|---|")
ok = True
for nu, lo, hi in (("-0.02", 0.25, 0.55), ("-0.01", 0.10, 0.30)):
    e = E(r8 / "item1", f"B1_nu{nu}", r8 / "item1", f"A_nu{nu}")
    r, s = ratio(e, e05n)
    inside = lo <= r - 2 * s and r + 2 * s <= hi
    ok &= inside
    print(f"| {nu} | {100 * e.mean():+.3f} ± {100 * se(e):.3f} % | {r:.3f} ± {s:.3f} | [{r - 2 * s:.3f}, {r + 2 * s:.3f}] | [{lo}, {hi}] | {inside} |")
print(f"\nreading: **{'linear in nu (negative side)' if ok else 'not linear'}**\n")
nus = np.array([0.01, 0.02, 0.035, 0.05])
print("## Item 2\n\n| variant | E(+0.01) | E(+0.02) | E(+0.035) | E(+0.05) | a | b | corr(a, b) |\n|---|---|---|---|---|---|---|---|")
rng = np.random.default_rng(20261221)
idx = [rng.integers(0, 96, 96) for _ in range(2000)]
for v in ("B1", "B2"):
    cols = [E(r7 / "item3", f"{v}_nu+0.01", r7 / "item3", "A_nu+0.01"),
            E(r7 / "item1", f"{v}_nu+0.02", r7 / "item1", "A_nu+0.02"),
            E(r8 / "item2", f"{v}_nu+0.035", r8 / "item2", "A_nu+0.035"),
            E(r5 if v == "B1" else r7 / "ref", f"{v}_nu+0.05", r5, "A_nu+0.05")]
    M = np.stack(cols, axis=1)                       # 96 realisations x 4 nu
    Xd = np.stack([nus, nus ** 2], axis=1)
    fit = lambda m: np.linalg.lstsq(Xd, m, rcond=None)[0]
    a, b = fit(M.mean(0))
    bs = np.array([fit(M[i].mean(0)) for i in idx])
    sa, sb = bs.std(ddof=1, axis=0)
    corr = np.corrcoef(bs.T)[0, 1]
    es = " | ".join(f"{100 * c.mean():+.3f} ± {100 * se(c):.3f} %" for c in cols)
    print(f"| {v} | {es} | {a:.4f} ± {sa:.4f} | {b:.3f} ± {sb:.3f} | {corr:+.2f} |")
print("\n(E in %, n 96 each; a and b fit E as a fraction: E = a nu + b nu^2; no mark.)")
