"""Four laws of gravity from the same initial conditions with cs.compare: GR, a Yukawa fifth force (beta = 0.3,
range 1/mu = 20 Mpc/h), screened Hu-Sawicki f(R) (|f_R0| = 1e-5) and nDGP (r_c H0 = 1); 64^3 particles in a
128 Mpc/h box at z = 0 (about a minute). Top: density; middle: density relative to GR; bottom: P(k) / P_GR(k).
Also a user model: G_eff(k, a) / G written as a Python function (docs/custom_models.md), printed against the
built-in Yukawa. Writes 14_compare_models.png."""
import matplotlib
matplotlib.use("Agg")
import numpy as np
import cosmology_sims as cs

cosmo = cs.Cosmology()
kw = dict(n=64, box=128, seed=1, steps=60)
sims = [cs.Gravity(cosmo, **kw), cs.Gravity(cosmo, mg=("yukawa", 0.3, 0.05), **kw),
        cs.FofRGravity(cosmo, 1e-5, **kw), cs.NDGPGravity(cosmo, 1.0, **kw)]
labels = ["GR", "Yukawa (+30 %, range 20 Mpc/h)", "f(R) F5, screened", "nDGP, r_c H0 = 1"]
for s in sims:
    s.run_to(z=0)
cs.compare(sims, labels, path="14_compare_models.png")
for s, lab in zip(sims[1:], labels[1:]):
    r = s.power_spectrum().P / sims[0].power_spectrum().P
    k = sims[0].power_spectrum().k
    print(f"{lab:32s} P/P_GR at k = 0.1, 0.3, 1 h/Mpc:", [round(float(np.interp(x, k, r)), 3) for x in (0.1, 0.3, 1.0)])

# your own G_eff(k, a) / G: here the same Yukawa written by hand, so it must agree with the built-in one
mine = cs.Gravity(cosmo, mg=lambda k, a: 1 + 0.3 * (a * 0.05) ** 2 / (k**2 + (a * 0.05) ** 2), **kw).run_to(z=0)
d = np.abs(mine.power_spectrum().P / sims[1].power_spectrum().P - 1).max()
print(f"user-written Yukawa vs built-in: max |P ratio - 1| = {d:.1e}")
print("wrote 14_compare_models.png")
