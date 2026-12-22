"""Round 9 item A gate and B1 = B2 check (PREDICTIONS.md "Round 9"): frozen P1 at fixed amplitude, seed 101 both
phases, 256^3/256 Mpc/h; nu = +0.07 (A, B1, B2) and -0.07 (A, B1); twins round 7's twin_onset_fa_s101p/m.
Pass per nu iff |mean of two phases of dev| < 0.003 at every z in {2, 1, 0.5, 0} for every variant of that nu.
    python round9_gate.py GATE_DIR TWIN_DIR BITWISE_DIR   -> 'BITWISE ...' lines and 'GATE nu: PASS|FAIL' lines"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cosmology_sims as cs  # noqa: E402
import linear as L  # noqa: E402
import production as pr  # noqa: E402
import sim  # noqa: E402

G, T, B = (Path(a) for a in sys.argv[1:4])
zs = [2.0, 1.0, 0.5, 0.0, 1 / sim.A_INIT - 1]
fcore = lambda cosmo: cs.Gravity(cosmo, n=16, box=256.0, a_init=sim.A_INIT, steps=pr.STEPS).pm.growth(sim.A_INIT)[1]
for x in ("s101p", "s101m"):
    a, b = (np.load(B / f"{r}_nu-0.07_s8_{x}" / "result.npz") for r in ("B1", "B2"))
    print(f"BITWISE B1 == B2, nu -0.07, {x}: {all(np.array_equal(a[k], b[k]) for k in a.files if k.startswith('pk_'))}")
print("| nu | reading | z | ODE | dev s101p, s101m | mean | \\|mean\\| < 0.003 |\n|---|---|---|---|---|---|---|")
res = {}
for nu, vs in (("+0.07", ("A", "B1", "B2")), ("-0.07", ("A", "B1"))):
    bg = pr._onset_bg(L, float(nu))
    tw = L.twin(bg)
    base = cs.Cosmology(omega_m=float(tw.om0), sigma8=0.811)
    gt = L.solve(tw, "A", zs, start=(sim.A_INIT, fcore(sim.cosmo_for(tw, "A", base, lcdm=True))))
    ok = True
    for r in vs:
        gm = L.solve(bg, r, zs, start=(sim.A_INIT, fcore(sim.cosmo_for(bg, r, base))))
        for i, z in enumerate(zs[:4]):
            exp = float(((gm.D[i] / gm.D[-1]) / (gt.D[i] / gt.D[-1])) ** 2)
            dv = []
            for x in ("s101p", "s101m"):
                m = np.load(G / f"{r}_nu{nu}_fa_{x}" / "result.npz")[f"pk_{z:.4f}"]
                t = np.load(T / f"twin_onset_fa_{x}" / "result.npz")[f"pk_{z:.4f}"]
                s = (m[0] > 0) & (m[0] <= 0.05)
                dv.append(float(np.sum(m[2][s] * m[1][s] / t[1][s]) / np.sum(m[2][s])) / exp - 1)
            good = abs(np.mean(dv)) < 0.003
            ok &= good
            print(f"| {nu} | {r} | {z} | {exp:.5f} | {dv[0]:+.5f}, {dv[1]:+.5f} | {np.mean(dv):+.5f} | {good} |")
    res[nu] = ok
for nu, ok in res.items():
    print(f"GATE {nu}: {'PASS' if ok else 'FAIL'}")
