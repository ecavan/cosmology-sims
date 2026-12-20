"""Round 7 (PREDICTIONS.md "Round 7"): coupling scaling. 256^3 / 256 Mpc/h, onset, s8, seeds 101-148 x 2 (n 96).
E_i(nu) = R_i - 1, R = P_B/P_A mode-weighted over 0.5 < k <= 1 at z = 0. rho = mean E(nu) / mean E(0.05), paired delta-
method SE with the covariance. Item 1 (+0.02): "linear in nu" iff rho +- 2 SE inside [0.25, 0.55]; item 3 (+0.01):
inside [0.1, 0.3]; item 2 (-0.05): "sign flips" iff E + 2 SE < 0, rho reported. No-mark large-scale offset:
[P/P_twin over k <= 0.05 at z = 0] / [extra_scale^2 x ODE] - 1, for A, B1, B2 at each nu.
    python round7_score.py R5_ITEM3 R7_OUT"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cosmology_sims as cs  # noqa: E402
import linear as L  # noqa: E402
import production as pr  # noqa: E402
import sim  # noqa: E402

R5, O = Path(sys.argv[1]), Path(sys.argv[2])
X = [f"s{s}{p}" for s in range(101, 149) for p in "pm"]
DIRS = {"+0.05": {"A": R5, "B1": R5, "B2": O / "ref"}, "+0.02": O / "item1", "-0.05": O / "item2", "+0.01": O / "item3"}
d_of = lambda nu, r: DIRS[nu][r] if isinstance(DIRS[nu], dict) else DIRS[nu]
pk = lambda nu, r, x: np.load(d_of(nu, r) / f"{r}_nu{nu}_s8_{x}" / "result.npz")["pk_0.0000"]


def band(m, t, lo, hi):
    s = (m[0] > lo) & (m[0] <= hi)
    return float(np.sum(m[2][s] * m[1][s] / t[1][s]) / np.sum(m[2][s]))


E = {nu: {v: np.array([band(pk(nu, v, x), pk(nu, "A", x), 0.5, 1.0) - 1 for x in X]) for v in ("B1", "B2")} for nu in DIRS}
se = lambda v: v.std(ddof=1) / np.sqrt(len(v))


def ratio(a, b):
    ma, mb, n = a.mean(), b.mean(), len(a)
    rho = ma / mb
    cov = np.cov(a, b, ddof=1)[0, 1] / n
    var = rho ** 2 * (se(a) ** 2 / ma ** 2 + se(b) ** 2 / mb ** 2 - 2 * cov / (ma * mb))
    return rho, float(np.sqrt(max(var, 0.0)))


print("## E(nu) = R - 1, R = B/A over 0.5 < k <= 1, z = 0 (n 96)\n\n| nu | E(B1) | E(B2) |\n|---|---|---|")
for nu in ("+0.05", "+0.02", "+0.01", "-0.05"):
    print(f"| {nu} | {100 * E[nu]['B1'].mean():+.3f} ± {100 * se(E[nu]['B1']):.3f} % | {100 * E[nu]['B2'].mean():+.3f} ± {100 * se(E[nu]['B2']):.3f} % |")
print("\n## Readings\n\n| item | nu | variant | rho = E(nu)/E(0.05) | 2-SE interval | rule | reading |\n|---|---|---|---|---|---|---|")
for item, nu, lo, hi in (("1", "+0.02", 0.25, 0.55), ("3", "+0.01", 0.10, 0.30)):
    for v in ("B1", "B2"):
        r, s = ratio(E[nu][v], E["+0.05"][v])
        rd = "linear in nu" if lo <= r - 2 * s and r + 2 * s <= hi else "not linear"
        print(f"| {item} | {nu} | {v} | {r:.3f} ± {s:.3f} | [{r - 2 * s:.3f}, {r + 2 * s:.3f}] | inside [{lo}, {hi}] | **{rd}** |")
for v in ("B1", "B2"):
    e = E["-0.05"][v]
    r, s = ratio(e, E["+0.05"][v])
    rd = "sign flips" if e.mean() + 2 * se(e) < 0 else "sign does not flip at 2 SE"
    print(f"| 2 | -0.05 | {v} | {r:.3f} ± {s:.3f} (no mark) | [{r - 2 * s:.3f}, {r + 2 * s:.3f}] | E + 2 SE < 0: E = {100 * e.mean():+.3f} ± {100 * se(e):.3f} % | **{rd}** |")
# large-scale offsets (no mark)
tw = L.twin(pr._onset_bg(L, 0.05))
base = cs.Cosmology(omega_m=float(tw.om0), sigma8=0.811)
fcore = lambda c: cs.Gravity(c, n=16, box=256.0, a_init=sim.A_INIT, steps=pr.STEPS).pm.growth(sim.A_INIT)[1]
zz = [0.0, 1 / sim.A_INIT - 1]
gt = L.solve(tw, "A", zz, start=(sim.A_INIT, fcore(sim.cosmo_for(tw, "A", base, lcdm=True))))
print("\n## Large-scale offset from the ODE (no mark): [P/P_twin, k <= 0.05, z = 0] / (extra^2 ODE) - 1 (n 96)\n")
print("| nu | A | B1 | B2 |\n|---|---|---|---|")
for nu in ("+0.05", "+0.02", "+0.01", "-0.05"):
    bg = pr._onset_bg(L, float(nu))
    row = []
    for v in ("A", "B1", "B2"):
        gm = L.solve(bg, v, zz, start=(sim.A_INIT, fcore(sim.cosmo_for(bg, v, base))))
        ex = pr.setup(f"{v}_nu{nu}_s8_s101p")[2]["extra_scale"]
        expv = ex ** 2 * float(((gm.D[0] / gm.D[1]) / (gt.D[0] / gt.D[1])) ** 2)
        off = np.array([band(pk(nu, v, x), np.load(O / "twins" / f"twin_onset_fa_{x}" / "result.npz")["pk_0.0000"], 0.0, 0.05) / expv - 1 for x in X])
        row.append(f"{100 * off.mean():+.3f} ± {100 * se(off):.3f} %")
    print(f"| {nu} | " + " | ".join(row) + " |")
