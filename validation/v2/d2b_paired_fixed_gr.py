"""D2 replacement (instructor's ruling 2026-12-11; the original D2 FAIL stays in history): paired-and-fixed initial
conditions (Angulo & Pontzen 2016, MNRAS 462, L1) vs ordinary Gaussian starts, GR only.
8 seeds, 128^3 particles, 512 Mpc/h, 100 steps, z = 0. For every shell with k < 0.1 h/Mpc: the standard deviation over
seeds of P(k, z = 0), fixed + paired (the pair average) vs Gaussian.
Marks (fixed by the instructor before the run): (1) at least 3x smaller with pairing in every shell; (2) the two
ensemble means agree within 2 SE of the Gaussian ensemble (SE = std / sqrt(8)) in every shell."""
import sys, time
import numpy as np
import cosmology_sims as cs

cosmo = cs.Cosmology()
kw = dict(n=128, box=512.0, steps=100)
t = time.time()
gauss, pair = [], []
for seed in range(1, 9):
    gauss.append(cs.Gravity(cosmo, seed=seed, **kw).run_to(z=0).power_spectrum().P)
    pair.append(cs.run_paired(cs.Gravity, cosmo=cosmo, seed=seed, **kw).power_spectrum().P)
    print(f"seed {seed} done ({time.time() - t:.0f} s)", flush=True)
k = cs.Gravity(cosmo, seed=1, **kw).run_to(z=0).power_spectrum().k
sel = k < 0.1
g, p = np.array(gauss)[:, sel], np.array(pair)[:, sel]
sg, sp = g.std(0, ddof=1), p.std(0, ddof=1)
se = sg / np.sqrt(len(g))
dm = np.abs(p.mean(0) - g.mean(0)) / se
ok = np.all(sg / sp >= 3) and np.all(dm <= 2)
for kk, r, d in zip(k[sel], sg / sp, dm):
    print(f"k = {kk:.4f}: scatter reduction {r:6.1f}x, |mean difference| = {d:.2f} SE")
print(f"worst: reduction {np.min(sg / sp):.1f}x (mark >= 3), mean difference {np.max(dm):.2f} SE (mark <= 2)")
print("D2b", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
