"""E4 (instructor 2026-12-11): redshift-space multipoles (cs.rsd_multipoles, plane-parallel) vs Kaiser (1987).
sigma8 / 10, 128^3 particles, 1024 Mpc/h, seed 1, deconv 3, z = 0 (and z = 1, reported). f from cs.growth at the
snapshot's z. For every shell with k < 0.05 h/Mpc: P0 / P_real and P2 / P_real against the Kaiser prediction
(1 + f mu^2)^2 averaged over the same Fourier modes (the low-k shells have few modes, so the continuum average
1 + 2f/3 + f^2/5, 4f/3 + 4f^2/7 is reported but is not the mark).
Mark (fixed by the instructor; mode averaging fixed by me before the run): within 2 % in every shell, P0 and P2, z = 0."""
import sys
import numpy as np
import cosmology_sims as cs

c = cs.Cosmology(sigma8=0.0811)
sim = cs.Gravity(c, n=128, box=1024.0, seed=1, steps=120, deconv=3)
ok = True
for z in (1.0, 0.0):
    sim.run_to(z=z)
    f = float(cs.growth(c, z=z).f_kf[0])
    r = cs.rsd_multipoles(sim, k_max=0.05)
    sel = r.k < 0.05
    k0, k2 = r.kaiser(f)
    e0 = np.abs(r.P0[sel] / r.P_real[sel] / k0[sel] - 1)
    e2 = np.abs(r.P2[sel] / r.P_real[sel] / k2[sel] - 1)
    c0, c2 = r.kaiser_continuum(f)
    print(f"z = {z}: f = {f:.4f}; worst |P0/Pr / Kaiser - 1| = {e0.max():.4f}, |P2/Pr / Kaiser - 1| = {e2.max():.4f} "
          f"({sel.sum()} shells); continuum Kaiser P0/Pr {c0:.4f}, P2/Pr {c2:.4f}; measured (mode-weighted mean over "
          f"shells) P0/Pr {np.average(r.P0[sel] / r.P_real[sel], weights=r.modes[sel]):.4f}, "
          f"P2/Pr {np.average(r.P2[sel] / r.P_real[sel], weights=r.modes[sel]):.4f}", flush=True)
    if z == 0.0:
        ok &= e0.max() < 0.02 and e2.max() < 0.02
print("E4", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
