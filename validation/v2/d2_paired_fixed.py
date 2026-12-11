"""D2 (instructor 2026-12-10, second list): paired-and-fixed initial conditions (Angulo & Pontzen 2016, MNRAS 462, L1,
arXiv:1603.05253) reduce the scatter of P_MG / P_GR without biasing it.
GR vs linearised Hu-Sawicki f(R) F5 (mg=("hs", 1e-5)), the same initial conditions within each realisation; 128^3
particles, 512 Mpc/h, 100 steps, z = 0, seeds 1-8. Statistic per realisation: R = sum P_MG / sum P_GR over the shells
with k < 0.2 h/Mpc (for a pair, the two runs summed). Unpaired: Gaussian initial conditions. Paired: fixed amplitudes,
the run and its phase-flipped partner.
Marks (fixed before the run): (1) std(R_unpaired) / std(R_paired) >= 3; (2) |mean R_paired - mean R_unpaired| <=
std(R_unpaired) / sqrt(8)."""
import sys, time
import numpy as np
import cosmology_sims as cs

cosmo = cs.Cosmology()
kw = dict(n=128, box=512.0, steps=100)
mg = ("hs", 1e-5)


def sums(**k):
    pg = cs.Gravity(cosmo, **kw, **k).run_to(z=0).power_spectrum()
    pm = cs.Gravity(cosmo, mg=mg, **kw, **k).run_to(z=0).power_spectrum()
    sel = pg.k < 0.2
    return (pm.P[sel] * pm.modes[sel]).sum(), (pg.P[sel] * pg.modes[sel]).sum(), pm.P[sel] / pg.P[sel]


t = time.time()
unp, par, shell_u, shell_p = [], [], [], []
for seed in range(1, 9):
    m, g, s = sums(seed=seed)
    unp.append(m / g); shell_u.append(s)
    ma, ga, sa = sums(seed=seed, fixed=True)
    mb, gb, sb = sums(seed=seed, fixed=True, paired=True)
    par.append((ma + mb) / (ga + gb)); shell_p.append(0.5 * (sa + sb))
    print(f"seed {seed}: R unpaired {unp[-1]:.6f}, paired {par[-1]:.6f} ({time.time() - t:.0f} s)", flush=True)
unp, par = np.array(unp), np.array(par)
su, sp = unp.std(ddof=1), par.std(ddof=1)
se = su / np.sqrt(len(unp))
print(f"std unpaired {su:.2e}, paired {sp:.2e}: reduction {su / sp:.1f}x (mark >= 3)")
print(f"mean unpaired {unp.mean():.6f} +- {se:.2e}, paired {par.mean():.6f}: |diff| = {abs(par.mean() - unp.mean()):.2e} "
      f"({abs(par.mean() - unp.mean()) / se:.2f} SE; mark <= 1)")
print("per-shell scatter reduction (diagnostic):", np.round(np.std(shell_u, axis=0, ddof=1) / np.std(shell_p, axis=0, ddof=1), 1))
ok = su / sp >= 3 and abs(par.mean() - unp.mean()) <= se
print("D2", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
