"""Paper 3 draft: E_nl(k, z) = [P_X/P_A](k, z) / L_X(z) - 1 per bin with centre k <= 1 h/Mpc (rule in FIGURE_NOTES.md,
"E_nl as a function of k"). Same realisations and L_X(z) as ez_checks.py section (a); committed files only.
    python ez_k.py > ez_k.txt"""
import os
import sys
from pathlib import Path

import numpy as np

os.environ["P3_BOX"] = "256"            # as ez_checks.py
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import cosmology_sims as cs  # noqa: E402
import linear as L  # noqa: E402
import production as pr  # noqa: E402
import sim  # noqa: E402

OUT = HERE.parent / "out"
ZS = ("2.0000", "1.0000", "0.5000", "0.0000")
DIRS = {"A": "round5/item3", "B1": "round5/item3", "B2": "round7/ref"}
X = [f"s{s}{p}" for s in range(101, 149) for p in "pm"]
PK = {r: [np.load(OUT / DIRS[r] / f"{r}_nu+0.05_s8_{x}" / "result.npz") for x in X] for r in DIRS}
PK = {r: [{z: f[f"pk_{z}"] for z in ZS} for f in v] for r, v in PK.items()}

# L_X(z): verbatim from ez_checks.py section (a)
bg = pr._onset_bg(L, 0.05)
tw = L.twin(bg)
base = cs.Cosmology(omega_m=float(tw.om0), sigma8=0.811)
zi = 1 / sim.A_INIT - 1
fcore = lambda r, box: cs.Gravity(sim.cosmo_for(bg, r, base), n=16, box=box, a_init=sim.A_INIT,
                                  steps=pr.STEPS).pm.growth(sim.A_INIT)[1]
zl = [2.0, 1.0, 0.5, 0.0, zi]
G = {r: L.solve(bg, r, zl, start=(sim.A_INIT, fcore(r, pr.BOX))) for r in ("A", "B1", "B2")}
Lx = {r: {z: float(((G[r].D[i] / G[r].D[3]) / (G["A"].D[i] / G["A"].D[3])) ** 2) for i, z in enumerate(ZS)}
      for r in ("B1", "B2")}

k0, modes = PK["A"][0]["0.0000"][0], PK["A"][0]["0.0000"][2]
for r in PK:
    for p in PK[r]:
        for z in ZS:
            assert np.array_equal(p[z][0], k0) and np.array_equal(p[z][2], modes), (r, z)
s = (k0 > 0) & (k0 <= 1.0)
print(f"# E_nl(k, z) = [P_X/P_A]/L_X(z) - 1, per realisation, mean, SE (ddof 1), in %. Bins with centre k <= 1: {s.sum()}")
print("# L_X(z): " + "; ".join(f"{r} " + ", ".join(f"z {float(z):g} {Lx[r][z]:.5f}" for z in ZS) for r in Lx))
print("# variant z k modes mean_pct se_pct n")
for r in Lx:
    for z in ZS:
        v = np.array([p[z][1][s] / a[z][1][s] for p, a in zip(PK[r], PK["A"])]) / Lx[r][z] - 1   # (96, nbins)
        m, se = v.mean(0), v.std(0, ddof=1) / np.sqrt(v.shape[0])
        for kk, nm, mm, ss in zip(k0[s], modes[s], m, se):
            print(f"{r} {float(z):g} {kk:.4f} {int(nm)} {100 * mm:+.3f} {100 * ss:.3f} {v.shape[0]}")
