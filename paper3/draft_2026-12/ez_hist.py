"""Paper 3 draft: fraction of E_nl reproduced by the growth-history runs, F(z) = mean E_nl,hist / mean E_nl,B1, in the
band 0.5 < k <= 1 and per k bin (rule in FIGURE_NOTES.md, "Fraction of E_nl reproduced by the growth-history runs").
E_nl,X = [P_X/P_A]/L_X(z) - 1; L_B1 as ez_configs.py (box 512), L_hist from round3_hist.background()'s B1 solve.
Committed files only.
    python ez_hist.py > ez_hist.txt"""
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
ZS = ("2.0000", "1.0000", "0.5000", "0.0000")
BOX = 512.0
SETS = [  # label, hist dir, hist prefix, A/B1 dirs, seeds (FIGURE_NOTES.md table)
    ("R4", "round4/item3", "hist4", ["round4/item3"], range(25, 33)),
    ("R3", "round3/hist_v2", "histv2", ["production", "round3/x2_s8"], range(1, 9)),
]


def band(pm, pt, lo, hi):    # verbatim from score_production.py
    k, Pm, modes = pm
    s = (k > lo) & (k <= hi)
    return float(np.sum(modes[s] * Pm[s] / pt[1][s]) / np.sum(modes[s]))


def find(dirs, job):
    f = [OUT / d / job for d in dirs if (OUT / d / job / "result.npz").exists()]
    assert len(f) == 1, (job, f)
    return f[0]


def frac(h, b):
    """F = mean(h)/mean(b) over axis 0, paired delta-method SE; mean, SE of h and b"""
    n = h.shape[0]
    F = h.mean(0) / b.mean(0)
    u = (h - F * b) / b.mean(0)
    se = lambda v: v.std(0, ddof=1) / np.sqrt(n)
    return F, se(u), h.mean(0), se(h), b.mean(0), se(b), n


# linear ratios
bg = pr._onset_bg(L, 0.05)
tw = L.twin(bg)
base = cs.Cosmology(omega_m=float(tw.om0), sigma8=0.811)
zi = 1 / sim.A_INIT - 1
fcore = lambda r: cs.Gravity(sim.cosmo_for(bg, r, base), n=16, box=BOX, a_init=sim.A_INIT,
                             steps=pr.STEPS).pm.growth(sim.A_INIT)[1]
zl = [2.0, 1.0, 0.5, 0.0, zi]
G = {r: L.solve(bg, r, zl, start=(sim.A_INIT, fcore(r))) for r in ("A", "B1")}
f0 = float(L.solve(bg, "B1", [zi]).f_delta[0])                      # round3_hist.background()'s start
G["hist"] = L.solve(bg, "B1", zl, start=(sim.A_INIT, f0))
Lx = {r: {z: float(((G[r].D[i] / G[r].D[3]) / (G["A"].D[i] / G["A"].D[3])) ** 2) for i, z in enumerate(ZS)}
      for r in ("B1", "hist")}
print("# F = mean(E_nl,hist)/mean(E_nl,B1), E_nl,X = [P_X/P_A]/L_X(z) - 1; SE paired delta method; E in %.")
print(f"# f_core A {fcore('A')!r} B1 {fcore('B1')!r}; f0 (hist start) {f0!r}")
for r in Lx:
    print(f"# L_{r}: " + ", ".join(f"z {float(z):g} {Lx[r][z]:.6f}" for z in ZS))

band_rows, k_rows = [], []
for lab, hd, hp, dirs, seeds in SETS:
    X = [f"s{s}{p}" for s in seeds for p in "pm"]
    fh = {x: OUT / hd / f"{hp}_{x}" for x in X}
    fb = {x: find(dirs, f"B1_nu+0.05_s8_{x}") for x in X}
    fa = {x: find(dirs, f"A_nu+0.05_s8_{x}") for x in X}
    for x in X:
        jh, jb, ja = (json.loads((f[x] / "result.json").read_text()) for f in (fh, fb, fa))
        assert (jb["n"], jb["box"]) == (ja["n"], ja["box"]) == (256, BOX) and jh["n"] == 256, (lab, x)
        assert jh["seed"] == jb["seed"] == ja["seed"] and jh["flipped"] == jb["flipped"] == ja["flipped"], (lab, x)
    P = {r: [np.load(f[x] / "result.npz") for x in X] for r, f in (("hist", fh), ("B1", fb), ("A", fa))}
    k0, m0 = P["A"][0]["pk_0.0000"][0], P["A"][0]["pk_0.0000"][2]
    for r in P:
        for f in P[r]:
            for z in ZS:
                assert np.array_equal(f[f"pk_{z}"][0], k0) and np.array_equal(f[f"pk_{z}"][2], m0), (lab, r, z)
    s = (k0 > 0) & (k0 <= 1.0)
    print(f"# {lab}: n {len(X)}; seeds {seeds.start}-{seeds.stop - 1} x p,m; hist {hd}/{hp}_*; A, B1 {', '.join(dirs)}; "
          f"bins {s.sum()} (k {k0[s][0]:.4f}-{k0[s][-1]:.4f})")
    for z in ZS:
        pz = {r: [f[f"pk_{z}"] for f in P[r]] for r in P}
        eb = np.array([band(b, a, 0.5, 1.0) for b, a in zip(pz["B1"], pz["A"])]) / Lx["B1"][z] - 1
        eh = np.array([band(h, a, 0.5, 1.0) for h, a in zip(pz["hist"], pz["A"])]) / Lx["hist"][z] - 1
        F, sF, mh, sh, mb, sb, n = frac(eh, eb)
        q = eh / eb
        band_rows.append(f"{lab} {float(z):g} {100 * mb:+.3f} {100 * sb:.3f} {100 * mh:+.3f} {100 * sh:.3f} "
                         f"{F:+.4f} {sF:.4f} {q.mean():+.4f} {q.std(ddof=1) / np.sqrt(n):.4f} {n}")
        vb = np.array([b[1][s] / a[1][s] for b, a in zip(pz["B1"], pz["A"])]) / Lx["B1"][z] - 1
        vh = np.array([h[1][s] / a[1][s] for h, a in zip(pz["hist"], pz["A"])]) / Lx["hist"][z] - 1
        F, sF, mh, sh, mb, sb, n = frac(vh, vb)
        for kk, nm, a1, a2, a3, a4, a5, a6 in zip(k0[s], m0[s], mb, sb, mh, sh, F, sF):
            fs = f"{a5:+.4f} {a6:.4f}" if abs(a1) > 2 * a2 else "masked masked"
            k_rows.append(f"{lab} {float(z):g} {kk:.4f} {int(nm)} {100 * a1:+.3f} {100 * a2:.3f} {100 * a3:+.3f} "
                          f"{100 * a4:.3f} {fs} {n}")
print("# BAND 0.5 < k <= 1: set z Enl_B1_pct se Enl_hist_pct se F se_F mean_per_real_ratio se n")
print("\n".join("BAND " + r for r in band_rows))
print("# K: set z k modes Enl_B1_pct se Enl_hist_pct se F se_F n (F masked where |E_nl,B1| <= 2 SE)")
print("\n".join(k_rows))
