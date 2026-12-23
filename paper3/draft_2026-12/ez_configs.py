"""Paper 3 draft: E_nl(k, z) for B1 = [P_B1/P_A](k, z) / L_B1(z) - 1 per configuration, z = 2 and 0 (rule in
FIGURE_NOTES.md, "E_nl(k) for B1 by configuration"). L_B1(z) as ez_checks.py section (a), with each configuration's
own box in f_core (N does not enter). Committed files only.
    python ez_configs.py > ez_configs.txt"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import cosmology_sims as cs  # noqa: E402
import linear as L  # noqa: E402
import production as pr  # noqa: E402
import sim  # noqa: E402

OUT = HERE.parent / "out"
ZS = ("2.0000", "0.0000")
CONF = [  # label, n, box, dirs, seeds (FIGURE_NOTES.md table)
    ("256^3/512", 256, 512.0, ["production", "round3/x2_s8", "round3/x13_s8", "round4/item3"], range(1, 33)),
    ("512^3/512", 512, 512.0, ["round3/b_512", "round5/item4"], range(1, 9)),
    ("256^3/256", 256, 256.0, ["round5/item3"], range(101, 149)),
    ("128^3/128", 128, 128.0, ["round6/item1"], range(201, 297)),
]


def find(dirs, job):
    f = [OUT / d / job for d in dirs if (OUT / d / job / "result.npz").exists()]
    assert len(f) == 1, (job, f)
    return f[0]


bg = pr._onset_bg(L, 0.05)
tw = L.twin(bg)
base = cs.Cosmology(omega_m=float(tw.om0), sigma8=0.811)
zi = 1 / sim.A_INIT - 1
fcore = lambda r, box: cs.Gravity(sim.cosmo_for(bg, r, base), n=16, box=box, a_init=sim.A_INIT,
                                  steps=pr.STEPS).pm.growth(sim.A_INIT)[1]

print("# E_nl(k, z) for B1 = [P_B1/P_A]/L_B1(z) - 1, per realisation, mean, SE (ddof 1), in %. Bins with centre k <= 1.")
rows = []
for lab, n, box, dirs, seeds in CONF:
    X = [f"s{s}{p}" for s in seeds for p in "pm"]
    fb = {x: find(dirs, f"B1_nu+0.05_s8_{x}") for x in X}
    fa = {x: find(dirs, f"A_nu+0.05_s8_{x}") for x in X}
    for x in X:
        jb, ja = (json.loads((f[x] / "result.json").read_text()) for f in (fb, fa))
        assert (jb["n"], jb["box"]) == (ja["n"], ja["box"]) == (n, box), (lab, x)
    PB = [np.load(fb[x] / "result.npz") for x in X]
    PA = [np.load(fa[x] / "result.npz") for x in X]
    G = {r: L.solve(bg, r, [2.0, 0.0, zi], start=(sim.A_INIT, fcore(r, box))) for r in ("A", "B1")}
    Lz = {z: float(((G["B1"].D[i] / G["B1"].D[1]) / (G["A"].D[i] / G["A"].D[1])) ** 2) for i, z in enumerate(ZS)}
    pr.BOX = box
    es, com = pr.s8_scale(bg, "B1", tw, base), json.loads((fb[X[0]] / "result.json").read_text())["extra_scale"]
    k0, m0 = PA[0][f"pk_{ZS[0]}"][0], PA[0][f"pk_{ZS[0]}"][2]
    for f in PB + PA:
        for z in ZS:
            assert np.array_equal(f[f"pk_{z}"][0], k0) and np.array_equal(f[f"pk_{z}"][2], m0), (lab, z)
    s = (k0 > 0) & (k0 <= 1.0)
    print(f"# {lab}: n {len(X)}; seeds {seeds.start}-{seeds.stop - 1} x p,m; dirs {', '.join(dirs)}; bins {s.sum()} "
          f"(k {k0[s][0]:.4f}-{k0[s][-1]:.4f}); f_core A {fcore('A', box)!r} B1 {fcore('B1', box)!r}; "
          f"L_B1 z 2 {Lz['2.0000']:.5f}, z 0 {Lz['0.0000']:.5f}; s8_scale(B1) recomputed {es!r} vs committed "
          f"{X[0]} {com!r} ({'bitwise equal' if es == com else f'diff {es / com - 1:+.2e}'})")
    for z in ZS:
        v = np.array([b[f"pk_{z}"][1][s] / a[f"pk_{z}"][1][s] for b, a in zip(PB, PA)]) / Lz[z] - 1
        m, se = v.mean(0), v.std(0, ddof=1) / np.sqrt(v.shape[0])
        rows += [f"{lab} {float(z):g} {kk:.4f} {int(nm)} {100 * mm:+.3f} {100 * ss:.3f} {v.shape[0]}"
                 for kk, nm, mm, ss in zip(k0[s], m0[s], m, se)]
print("# config z k modes mean_pct se_pct n")
print("\n".join(rows))
