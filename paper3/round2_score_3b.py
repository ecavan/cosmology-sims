"""Round 2 step 3b: flipped B1 (fa, split 4) linear deficit at 512^3 against 256^3 and the registered prediction.
    python round2_score_3b.py DIR512 DIR256     (DIR256 = round 1 out/production)
deficit = P_B1/P_twin (mode-weighted, k <= 0.05, paired per realisation) / ODE [D_B1/D_twin]^2 - 1 (the P1 statistic,
score_production.py's ODE). Prediction (PREDICTIONS Round 2, 457dd80): -3.82 % at z = 0, and the deficit grows
(512 more negative than 256). "explained" iff |mean - pred| <= 2 SE and the sign condition holds."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cosmology_sims as cs  # noqa: E402
import linear as L  # noqa: E402
import production as pr  # noqa: E402
import sim  # noqa: E402

D512, D256 = Path(sys.argv[1]), Path(sys.argv[2])
REAL = [f"s{s}{p}" for s in (1, 2) for p in "pm"]
PRED = -0.0382
bg = L.flipped(**pr.P1)
tw = L.twin(bg)
base = cs.Cosmology(omega_m=float(tw.om0), sigma8=0.811)
fcore = lambda cosmo: cs.Gravity(cosmo, n=16, box=pr.BOX, a_init=sim.A_INIT, steps=pr.STEPS).pm.growth(sim.A_INIT)[1]
zs = [2.0, 1.0, 0.5, 0.0, 1 / sim.A_INIT - 1]
gt = L.solve(tw, "A", zs, start=(sim.A_INIT, fcore(sim.cosmo_for(tw, "A", base, lcdm=True))))
gm = L.solve(bg, "B1", zs, start=(sim.A_INIT, fcore(sim.cosmo_for(bg, "B1", base))))
exp = {z: float(((gm.D[i] / gm.D[-1]) / (gt.D[i] / gt.D[-1])) ** 2) for i, z in enumerate(zs[:4])}


def lsr(m, t, kmax=0.05):
    k, Pm, modes = m
    s = (k > 0) & (k <= kmax)
    return float(np.sum(modes[s] * Pm[s] / t[1][s]) / np.sum(modes[s]))


def defs(d, z):
    tag = f"pk_{z:.4f}"
    return [lsr(np.load(d / f"B1_flipped_fa_{x}" / "result.npz")[tag], np.load(d / f"twin_flipped_fa_{x}" / "result.npz")[tag]) / exp[z] - 1
            for x in REAL]


ms = lambda v: (np.mean(v), np.std(v, ddof=1) / np.sqrt(len(v)), len(v))
f = lambda m: f"{100 * m[0]:+.3f} ± {100 * m[1]:.3f} % (n {m[2]})"
print("| z | ODE [D_B1/D_twin]^2 | deficit 256^3 (round 1, seeds 1-2) | deficit 512^3 | 512 - 256, paired |")
print("|---|---|---|---|---|")
for z in (2.0, 1.0, 0.5, 0.0):
    a, b = defs(D256, z), defs(D512, z)
    print(f"| {z} | {exp[z]:.4f} | {f(ms(a))} | {f(ms(b))} | {f(ms(np.subtract(b, a)))} |")
a, b = defs(D256, 0.0), defs(D512, 0.0)
m, se, n = ms(b)
d = ms(np.subtract(b, a))
near = abs(m - PRED) <= 2 * se
sign = d[0] < 0
print(f"\nz = 0: deficit 512 = {f((m, se, n))}; prediction {100 * PRED:+.2f} %; |mean - pred| = {100 * abs(m - PRED):.3f} %"
      f" vs 2 SE = {200 * se:.3f} %: {near}; grows (512 - 256 < 0): {sign} ({f(d)}); "
      f"verdict: {'explained' if near and sign else 'NOT explained'}")
print("per realisation z = 0 (256, 512): " + ", ".join(f"{x} {100 * p:+.3f}/{100 * q:+.3f}" for x, p, q in zip(REAL, a, b)))
