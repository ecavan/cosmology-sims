"""Round 7 item 2 gate (PREDICTIONS.md "Round 7"): P1 at nu = -0.05 onset, fa, 256^3 / 256 Mpc/h, seed 101 both phases.
dev(z) = [P/P_twin over k <= 0.05, paired] / ODE [D/D_twin]^2 - 1 (score_production.py's ODE, from each run's start).
Pass iff |mean of the two phases| < 0.003 at every z in {2, 1, 0.5, 0}, for each of A, B1, B2.
    python round7_gate.py GATE_DIR     -> last line "GATE PASS" or "GATE FAIL ..." """
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cosmology_sims as cs  # noqa: E402
import linear as L  # noqa: E402
import production as pr  # noqa: E402
import sim  # noqa: E402

D = Path(sys.argv[1])
bg = pr._onset_bg(L, -0.05)
tw = L.twin(bg)
base = cs.Cosmology(omega_m=float(tw.om0), sigma8=0.811)
fcore = lambda cosmo: cs.Gravity(cosmo, n=16, box=256.0, a_init=sim.A_INIT, steps=pr.STEPS).pm.growth(sim.A_INIT)[1]
zs = [2.0, 1.0, 0.5, 0.0, 1 / sim.A_INIT - 1]
gt = L.solve(tw, "A", zs, start=(sim.A_INIT, fcore(sim.cosmo_for(tw, "A", base, lcdm=True))))
ok = True
print("| reading | z | ODE | dev s101p, s101m | mean | \\|mean\\| < 0.003 |\n|---|---|---|---|---|---|")
for r in ("A", "B1", "B2"):
    gm = L.solve(bg, r, zs, start=(sim.A_INIT, fcore(sim.cosmo_for(bg, r, base))))
    for i, z in enumerate(zs[:4]):
        exp = float(((gm.D[i] / gm.D[-1]) / (gt.D[i] / gt.D[-1])) ** 2)
        dv = []
        for x in ("s101p", "s101m"):
            m = np.load(D / f"{r}_nu-0.05_fa_{x}" / "result.npz")[f"pk_{z:.4f}"]
            t = np.load(D / f"twin_onset_fa_{x}" / "result.npz")[f"pk_{z:.4f}"]
            s = (m[0] > 0) & (m[0] <= 0.05)
            dv.append(float(np.sum(m[2][s] * m[1][s] / t[1][s]) / np.sum(m[2][s])) / exp - 1)
        good = abs(np.mean(dv)) < 0.003
        ok &= good
        print(f"| {r} | {z} | {exp:.5f} | {dv[0]:+.5f}, {dv[1]:+.5f} | {np.mean(dv):+.5f} | {good} |")
print("GATE PASS" if ok else "GATE FAIL (see rows marked False)")
