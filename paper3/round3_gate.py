"""Round 3 (a) gate and no-change check (PREDICTIONS.md "Round 3" (a)), fixed before the runs.
    python round3_gate.py R3_OUT ROUND1_DIR      -> prints the tables; last line "GATE PASS" or "GATE FAIL ..."
Bitwise: A_flipped_fa_s1p, twin_flipped_fa_s1p, B1_nu+0.05_fa_s1p (R3_OUT/bitwise) equal round 1's P(k) arrays.
Gate: flipped B1 and B2 fa, seed 1 both phases (R3_OUT/flipped): |mean (P/P_twin, k <= 0.05) / ODE - 1| < 0.003 at
z = 2, 1, 0.5, 0, for both (twins: round 1). ODE as score_production.py."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cosmology_sims as cs  # noqa: E402
import linear as L  # noqa: E402
import production as pr  # noqa: E402
import sim  # noqa: E402

R3, R1 = Path(sys.argv[1]), Path(sys.argv[2])
ok = True
for j in ("A_flipped_fa_s1p", "twin_flipped_fa_s1p", "B1_nu+0.05_fa_s1p"):
    a, b = np.load(R3 / "bitwise" / j / "result.npz"), np.load(R1 / j / "result.npz")
    same = all(np.array_equal(a[k], b[k]) for k in b.files if k.startswith("pk_"))
    print(f"bitwise {j}: {same}")
    ok &= same
bg = L.flipped(**pr.P1)
tw = L.twin(bg)
base = cs.Cosmology(omega_m=float(tw.om0), sigma8=0.811)
fcore = lambda cosmo: cs.Gravity(cosmo, n=16, box=pr.BOX, a_init=sim.A_INIT, steps=pr.STEPS).pm.growth(sim.A_INIT)[1]
zs = [2.0, 1.0, 0.5, 0.0, 1 / sim.A_INIT - 1]
gt = L.solve(tw, "A", zs, start=(sim.A_INIT, fcore(sim.cosmo_for(tw, "A", base, lcdm=True))))
gate = True
print("| reading | z | dev per realisation (s1p, s1m) | mean dev | |mean| < 0.003 |\n|---|---|---|---|---|")
for r in ("B1", "B2"):
    gm = L.solve(bg, r, zs, start=(sim.A_INIT, fcore(sim.cosmo_for(bg, r, base))))
    for i, z in enumerate(zs[:4]):
        exp = float(((gm.D[i] / gm.D[-1]) / (gt.D[i] / gt.D[-1])) ** 2)
        devs = []
        for x in ("s1p", "s1m"):
            m, t = (np.load(d / f"{j}_{x}" / "result.npz")[f"pk_{z:.4f}"] for d, j in ((R3 / "flipped", f"{r}_flipped_fa"), (R1, "twin_flipped_fa")))
            sel = (m[0] > 0) & (m[0] <= 0.05)
            devs.append(float(np.sum(m[2][sel] * m[1][sel] / t[1][sel]) / np.sum(m[2][sel])) / exp - 1)
        good = abs(np.mean(devs)) < 0.003
        gate &= good
        print(f"| {r} | {z} | {devs[0]:+.5f}, {devs[1]:+.5f} | {np.mean(devs):+.5f} | {good} |")
print("GATE PASS" if gate and ok else f"GATE FAIL (gate {gate}, bitwise {ok})")
