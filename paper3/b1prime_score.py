"""Score PREDICTIONS_B1PRIME.md G2, G3, 1c and 1d (written before the runs finished; see that file for the marks).
    python b1prime_score.py [gate|all]     B1p runs in out/b1prime, round 1 (twins, B1) in out/production
Prints markdown tables; for `gate` the last line is "GATE PASS" or "GATE FAIL ...".
"""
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

NEW, R1 = HERE / "out" / "b1prime", HERE / "out" / "production"
ZS = (2.0, 1.0, 0.5, 0.0)
bg = pr._onset_bg(L, 0.05)
tw = L.twin(bg)
base = cs.Cosmology(omega_m=float(tw.om0), sigma8=0.811)
fcore = lambda cosmo: cs.Gravity(cosmo, n=16, box=pr.BOX, a_init=sim.A_INIT, steps=pr.STEPS).pm.growth(sim.A_INIT)[1]
zz = list(ZS) + [1 / sim.A_INIT - 1]
gt = L.solve(tw, "A", zz, start=(sim.A_INIT, fcore(sim.cosmo_for(tw, "A", base, lcdm=True))))
gm = L.solve(bg, "B1", zz, start=(sim.A_INIT, fcore(sim.cosmo_for(bg, "B1", base))))
ODE = {z: float(((gm.D[i] / gm.D[-1]) / (gt.D[i] / gt.D[-1])) ** 2) for i, z in enumerate(ZS)}


def pk(d, job, z):
    return np.load(d / job / "result.npz")[f"pk_{z:.4f}"]


def meta(d, job):
    return json.loads((d / job / "result.json").read_text())


def band(m, t, lo, hi):
    s = (m[0] > lo) & (m[0] <= hi)
    return float(np.sum(m[2][s] * m[1][s] / t[1][s]) / np.sum(m[2][s]))


def ms(v):
    v = np.asarray(v, float)
    return v.mean(), (v.std(ddof=1) / np.sqrt(len(v)) if len(v) > 1 else float("nan")), len(v)


def g2(jobs):
    """max over saved epochs of |m_init sum(w) / (N0 m(a)) - 1|, and the misplaced (empty-cell) mass at z = 0."""
    print("\n## G2: mass schedule (mark <= 1e-6 at every saved epoch)\n")
    print("| job | max \\|M/M_target - 1\\| | epochs | misplaced at z = 0 (rho_m0 V) | / created mass | pass |\n|---|---|---|---|---|---|")
    ok = True
    for j in jobs:
        st = meta(NEW, j)["stats"]
        zof = {f"{z:.4f}": z for z in pr.Z_OUT}   # exact z of each tag (v1 used the 4-decimal tag: bug, reported)
        devs = [abs(s["m_init"] * s["total_weight"] / (s["n0"] * float(bg.m(1 / (1 + zof[t])))) - 1) for t, s in st.items()]
        s0 = st["0.0000"]
        created = float(bg.m(1.0)) - s0["m_init"]
        good = max(devs) <= 1e-6 and s0["particles"] == s0["n0"]
        ok &= good
        print(f"| {j} | {max(devs):.2e} | {len(devs)} | {s0['misplaced']:.3e} | {s0['misplaced'] / created:.2e} | {good} |")
    return ok


def g3():
    print("\n## G3: P_B1p/P_twin (k <= 0.05) / ODE - 1, fa, seed 1 (mark |mean| < 0.003 at every z)\n")
    print("| z | ODE | B1p s1p, s1m | B1p mean | pass | B1 round 1 (reference) mean |\n|---|---|---|---|---|---|")
    ok = True
    for z in ZS:
        dv = [band(pk(NEW, f"B1p_nu+0.05_fa_s1{x}", z), pk(R1, f"twin_onset_fa_s1{x}", z), 0, 0.05) / ODE[z] - 1 for x in "pm"]
        ref = [band(pk(R1, f"B1_nu+0.05_fa_s1{x}", z), pk(R1, f"twin_onset_fa_s1{x}", z), 0, 0.05) / ODE[z] - 1 for x in "pm"]
        good = abs(np.mean(dv)) < 0.003
        ok &= good
        print(f"| {z} | {ODE[z]:.5f} | {dv[0]:+.5f}, {dv[1]:+.5f} | {np.mean(dv):+.5f} | {good} | {np.mean(ref):+.5f} |")
    return ok


def c1():
    print("\n## 1c: P_B1p / P_B1 at z = 0, fa, seeds 1-2 x 2 phases (same model if mean +- 2 SE inside [0.995, 1.005])\n")
    print("| band | per realisation (s1p, s1m, s2p, s2m) | mean ± SE (n) | mean ± 2 SE | inside |\n|---|---|---|---|---|")
    verdict = True
    for name, lo, hi in (("k <= 0.05", 0, 0.05), ("0.5 < k <= 1", 0.5, 1.0)):
        r = [band(pk(NEW, f"B1p_nu+0.05_fa_{s}", 0.0), pk(R1, f"B1_nu+0.05_fa_{s}", 0.0), lo, hi) for s in ("s1p", "s1m", "s2p", "s2m")]
        m, e, n = ms(r)
        inside = m - 2 * e >= 0.995 and m + 2 * e <= 1.005
        verdict &= inside
        print(f"| {name} | {', '.join(f'{v:.5f}' for v in r)} | {m:.5f} ± {e:.5f} ({n}) | [{m - 2 * e:.5f}, {m + 2 * e:.5f}] | {inside} |")
    print(f"\n1c reading: {'same model' if verdict else 'discretisation-dependent'}")


def d1():
    print("\n## 1d: s8, seed 1: P/P_twin (k <= 0.05) / (extra_scale^2 x ODE) - 1 (no reading)\n")
    print("| z | B1p s1p, s1m | B1p mean | B1 round 1 s1p, s1m | B1 mean |\n|---|---|---|---|---|")
    for z in ZS:
        row = []
        for d, r in ((NEW, "B1p"), (R1, "B1")):
            v = []
            for x in "pm":
                j = f"{r}_nu+0.05_s8_s1{x}"
                exp = meta(d, j)["extra_scale"] ** 2 * ODE[z]
                v.append(band(pk(d, j, z), pk(R1, f"twin_onset_fa_s1{x}", z), 0, 0.05) / exp - 1)
            row.append(v)
        print(f"| {z} | {row[0][0]:+.5f}, {row[0][1]:+.5f} | {np.mean(row[0]):+.5f} | {row[1][0]:+.5f}, {row[1][1]:+.5f} | {np.mean(row[1]):+.5f} |")
    print("\nextra_scale: B1p " + ", ".join(f"{meta(NEW, f'B1p_nu+0.05_s8_s1{x}')['extra_scale']:.10f}" for x in "pm")
          + "; B1 " + ", ".join(f"{meta(R1, f'B1_nu+0.05_s8_s1{x}')['extra_scale']:.10f}" for x in "pm"))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "gate"
    gate_jobs = ["B1p_nu+0.05_fa_s1p", "B1p_nu+0.05_fa_s1m"]
    g1 = json.loads((NEW / "g1_null.json").read_text())["pass"]
    print(f"G1 (nu = 0 bitwise null): {'PASS' if g1 else 'FAIL'}")
    if what == "gate":
        a, b = g2(gate_jobs), g3()
        print(f"\nG2 {'PASS' if a else 'FAIL'}, G3 {'PASS' if b else 'FAIL'}")
        print("GATE PASS" if g1 and a and b else f"GATE FAIL (G1 {g1}, G2 {a}, G3 {b})")
    else:
        a = g2(gate_jobs + [f"B1p_nu+0.05_fa_s2{x}" for x in "pm"] + [f"B1p_nu+0.05_s8_s1{x}" for x in "pm"])
        print(f"\nG2 (all runs) {'PASS' if a else 'FAIL'}")
        c1()
        d1()
