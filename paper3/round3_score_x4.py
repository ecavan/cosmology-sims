"""Round 3 extras X4/X6: 512^3 flipped B1 (fa, split 4) with the fixed removal; P1 deficit
= (P_B1/P_twin over k <= 0.05, mode-weighted) / ODE [D_B1/D_twin]^2 - 1, per realisation; reading: |mean| <= 2 SE at
every z in {2, 1, 0.5, 0} (J), z = 0 reported beside it. Round 2's old-removal deficit (-2.05 % at z = 0, seeds 1-2)
for comparison.   python round3_score_x4.py DIR_B DIR_TWIN SEED...   (DIR_TWIN: one directory with every twin)"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cosmology_sims as cs  # noqa: E402
import linear as L  # noqa: E402
import production as pr  # noqa: E402
import sim  # noqa: E402

DB, DT = Path(sys.argv[1]), Path(sys.argv[2])
REAL = [f"s{s}{p}" for s in sys.argv[3:] for p in "pm"]
bg = L.flipped(**pr.P1)
tw = L.twin(bg)
base = cs.Cosmology(omega_m=float(tw.om0), sigma8=0.811)
fcore = lambda cosmo: cs.Gravity(cosmo, n=16, box=pr.BOX, a_init=sim.A_INIT, steps=pr.STEPS).pm.growth(sim.A_INIT)[1]
zs = [2.0, 1.0, 0.5, 0.0, 1 / sim.A_INIT - 1]
gt = L.solve(tw, "A", zs, start=(sim.A_INIT, fcore(sim.cosmo_for(tw, "A", base, lcdm=True))))
gm = L.solve(bg, "B1", zs, start=(sim.A_INIT, fcore(sim.cosmo_for(bg, "B1", base))))
ok_all = True
print("| z | ODE | deficit (mean ± SE, n) | \\|mean\\| <= 2 SE |\n|---|---|---|---|")
for i, z in enumerate(zs[:4]):
    exp = float(((gm.D[i] / gm.D[-1]) / (gt.D[i] / gt.D[-1])) ** 2)
    v = []
    for x in REAL:
        m, t = (np.load(d / f"{j}_{x}" / "result.npz")[f"pk_{z:.4f}"] for d, j in ((DB, "B1_flipped_fa"), (DT, "twin_flipped_fa")))
        s = (m[0] > 0) & (m[0] <= 0.05)
        v.append(float(np.sum(m[2][s] * m[1][s] / t[1][s]) / np.sum(m[2][s])) / exp - 1)
    mu, se = np.mean(v), np.std(v, ddof=1) / np.sqrt(len(v))
    ok = abs(mu) <= 2 * se
    ok_all &= ok
    print(f"| {z} | {exp:.4f} | {100 * mu:+.3f} ± {100 * se:.3f} % (n {len(v)}) | {ok} |")
print(f"\nreading (J, every z): {'deficit within 2 SE of zero' if ok_all else 'NOT within 2 SE of zero'}")
