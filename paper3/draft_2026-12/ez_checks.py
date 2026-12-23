"""Paper 3 draft: the checks on E(z) (rules in FIGURE_NOTES.md, "Rulings D1, D2 and the E(z) checks").
(a) linear L_X(z) = [D_X/D_A]^2 at fixed sigma8 today and E_nl = R/L - 1; (b) cross-check P_X/P_A over k <= 0.05 against
L_X; (c) linear [D_B1/D_A]^2 at z = 0 for the fa rows; (d) shot noise from the one-realisation rerun (rerun_weights.py,
$P3_WORK/out), only if its gate passes. Committed files only, plus (d)'s rerun outputs.
    python ez_checks.py > ez_checks.txt"""
import json
import os
import sys
from pathlib import Path

import numpy as np

os.environ["P3_BOX"] = "256"            # round 5 item 3's box (production.BOX enters s8_scale's f_core)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import cosmology_sims as cs  # noqa: E402
import linear as L  # noqa: E402
import production as pr  # noqa: E402
import sim  # noqa: E402

OUT = HERE.parent / "out"
RERUN = Path(os.environ.get("P3_WORK", "p3_work")) / "out"
ZS = ("2.0000", "1.0000", "0.5000", "0.0000")


def band(pm, pt, lo, hi):    # verbatim from score_production.py
    k, Pm, modes = pm
    s = (k > lo) & (k <= hi)
    return float(np.sum(modes[s] * Pm[s] / pt[1][s]) / np.sum(modes[s]))


def lsr(pk_m, pk_t, kmax):   # verbatim from score_production.py
    k, Pm, modes = pk_m
    s = (k > 0) & (k <= kmax)
    return float(np.sum(modes[s] * Pm[s] / pk_t[1][s]) / np.sum(modes[s]))


def mse(v):
    v = np.asarray(v, float)
    return v.mean(), v.std(ddof=1) / np.sqrt(v.size), v.size


DIRS = {"A": "round5/item3", "B1": "round5/item3", "B2": "round7/ref"}
X = [f"s{s}{p}" for s in range(101, 149) for p in "pm"]
path = lambda r, x: OUT / DIRS[r] / f"{r}_nu+0.05_s8_{x}"
PK = {r: [np.load(path(r, x) / "result.npz") for x in X] for r in ("A", "B1", "B2")}
PK = {r: [{z: f[f"pk_{z}"] for z in ZS} for f in v] for r, v in PK.items()}

# ------------------------------------------------------------------ (a) linear L_X(z), exactly s8_scale's inputs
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
print("## (a) linear L_X(z) = [(D_X(z)/D_X(0)) / (D_A(z)/D_A(0))]^2 (linear.solve, s8_scale's inputs; no k dependence)\n")
print("f_core (core IC growth rate at a_i = 1/50):", {r: fcore(r, pr.BOX) for r in G})
for r in ("A", "B1", "B2"):
    es = pr.s8_scale(bg, r, tw, base)
    com = json.loads((path(r, "s101p") / "result.json").read_text())["extra_scale"]
    print(f"s8_scale({r}) recomputed {es!r} vs committed s101p {com!r}: {'bitwise equal' if es == com else f'diff {es / com - 1:+.2e}'}")
print("\n| z | L_B1 | L_B2 |\n|---|---|---|")
for z in ZS:
    print(f"| {float(z):g} | {Lx['B1'][z]:.5f} | {Lx['B2'][z]:.5f} |")

R = {r: {z: np.array([band(PK[r][i][z], PK["A"][i][z], 0.5, 1.0) for i in range(len(X))]) for z in ZS} for r in Lx}
print("\n## (a') E(z) = R - 1 and E_nl(z) = R/L - 1, 0.5 < k <= 1, per realisation, mean ± SE (%)\n")
print("| z | E(B1) | E_nl(B1) | E(B2) | E_nl(B2) |\n|---|---|---|---|---|")
for z in ZS:
    c = []
    for r in Lx:
        for v in (R[r][z] - 1, R[r][z] / Lx[r][z] - 1):
            m, s, n = mse(v)
            c.append(f"{100 * m:+.3f} ± {100 * s:.3f} (n {n})")
    print(f"| {float(z):g} | " + " | ".join(c) + " |")

# ------------------------------------------------------------------ (b) cross-check, k <= 0.05
k0 = PK["A"][0]["0.0000"]
s = (k0[0] > 0) & (k0[0] <= 0.05)
print(f"\n## (b) cross-check C_X = P_X/P_A over 0 < k <= 0.05 (bins: k = {k0[0][s].round(4).tolist()}, modes "
      f"{k0[2][s].astype(int).tolist()}), mean ± SE, vs L_X\n")
print("| z | C_B1 | L_B1 | C_B1/L_B1 - 1 (%) | C_B2 | L_B2 | C_B2/L_B2 - 1 (%) |\n|---|---|---|---|---|---|---|")
for z in ZS:
    c = []
    for r in Lx:
        v = np.array([lsr(PK[r][i][z], PK["A"][i][z], 0.05) for i in range(len(X))])
        m, se, n = mse(v)
        d = mse(v / Lx[r][z] - 1)
        c += [f"{m:.5f} ± {se:.5f} (n {n})", f"{Lx[r][z]:.5f}", f"{100 * d[0]:+.3f} ± {100 * d[1]:.3f}"]
    print(f"| {float(z):g} | " + " | ".join(c) + " |")

# ------------------------------------------------------------------ (c) fa: linear [D_B1(0)/D_A(0)]^2, same delta at a_i
print("\n## (c) fa rows: linear [D_B1(0)/D_A(0)]^2 (both start at delta = a_i on f_core; linear.py has no N)\n")
for box in (512.0, 256.0):
    g = {r: L.solve(bg, r, [zi, 0.0], start=(sim.A_INIT, fcore(r, box))) for r in ("A", "B1")}
    assert g["A"].D[0] == g["B1"].D[0]
    print(f"box {box:g}: [D_B1/D_A]^2 at z = 0 = {(g['B1'].D[1] / g['A'].D[1]) ** 2:.5f}")

# ------------------------------------------------------------------ (d) shot noise, gated
print("\n## (d) shot noise from the one-realisation rerun (s101p)\n")
W = {}
for r in ("A", "B1", "B2"):
    d = RERUN / f"{r}_nu+0.05_s8_s101p"
    if not (d / "weights.json").exists():
        print(f"{r}: rerun not present"); continue
    new, old = np.load(d / "result.npz")["pk_0.0000"], PK[r][0]["0.0000"]
    sb = (old[0] > 0.5) & (old[0] <= 1.0)
    pb = lambda p: float(np.sum(p[2][sb] * p[1][sb]) / np.sum(p[2][sb]))
    ok = pb(new) == pb(old)
    print(f"GATE {r}: band power rerun {pb(new)!r} committed {pb(old)!r} -> {'PASS' if ok else 'FAIL'}; "
          f"pk_0.0000 bitwise {np.array_equal(new, old)}; max |rel diff| of P {np.max(np.abs(new[1] / old[1] - 1)):.2e}; "
          f"band power rel diff {pb(new) / pb(old) - 1:+.2e}")
    W[r] = (ok, json.loads((d / "weights.json").read_text()))
if len(W) == 3 and all(ok for ok, _ in W.values()):
    V = 256.0 ** 3
    ps = {r: {z: V * w[z]["sum_w2"] / w[z]["sum_w"] ** 2 for z in ZS} for r, (_, w) in W.items()}
    print("\n| z | " + " | ".join(f"P_shot {r} ((Mpc/h)^3); particles; S_{r} = <P_shot/P> band (%)" for r in ps) + " |")
    print("|---|---|---|---|")
    for z in ZS:
        c = []
        for r in ps:
            m, se, n = mse([band((p[z][0], np.full_like(p[z][1], ps[r][z]), p[z][2]), p[z], 0.5, 1.0) for p in PK[r]])
            c.append(f"{ps[r][z]:.4f}; {W[r][1][z]['particles']}; {100 * m:.4f} ± {100 * se:.4f} (n {n})")
        print(f"| {float(z):g} | " + " | ".join(c) + " |")
    print("\n| z | E_nl(B1) no sub. | E_nl(B1) shot-subtracted | E_nl(B2) no sub. | E_nl(B2) shot-subtracted | (%) |")
    print("|---|---|---|---|---|---|")
    for z in ZS:
        c = []
        for r in Lx:
            sub = [band((pX[z][0], pX[z][1] - ps[r][z], pX[z][2]), (pA[z][0], pA[z][1] - ps["A"][z]), 0.5, 1.0)
                   for pX, pA in zip(PK[r], PK["A"])]
            for v in (R[r][z] / Lx[r][z] - 1, np.array(sub) / Lx[r][z] - 1):
                m, se, n = mse(v)
                c.append(f"{100 * m:+.3f} ± {100 * se:.3f} (n {n})")
        print(f"| {float(z):g} | " + " | ".join(c) + " | |")
else:
    print("Shot noise: not computed (rerun missing or gate FAILED; rule: weights not used).")
