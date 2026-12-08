"""B2.3 (instructor's ruling, 2026-12-08). FoF (b = 0.2) haloes of a 512^3, box 256 Mpc/h PM run at z = 0, seed 1.
(a) The particle mass against rho_crit Omega_m (L/N)^3 with rho_crit = 2.775e11 h^2 M_sun / Mpc^3 (the instructor's
    value): print both and their ratio.
(b) The mass function against Watson et al. 2013 eq. (12) (FoF fit): pass mark (fixed by the instructor before the run):
    within 20 % in every bin with centre mass <= 3e14 M_sun/h and >= 25 haloes. Bins of d log10 M = 0.25 starting at the
    larger of 100 particles and 1.8e12 M_sun/h (the lower end of the fit's stated validity range, their Sec. 4.4).
    Sheth & Tormen 1999 (delta_c from flat-LCDM spherical collapse) is reported beside it, not part of the mark."""
import sys, time
import numpy as np
import cosmosims as cs
from cosmosims.experimental.halos import sheth_tormen, watson13

t = time.time()
cosmo = cs.Cosmology()
n, box = 512, 256.0
sim = cs.Gravity(cosmo, n=n, box=box, seed=1, steps=200).run_to(z=0)
t_pm = time.time() - t
h = cs.find_halos(sim.positions(), box, b=0.2, min_members=20, omega_m=cosmo.omega_m)
t_fof = time.time() - t - t_pm
ref = 2.775e11 * cosmo.omega_m * (box / n) ** 3
print(f"(a) particle mass {h.particle_mass:.6e} M_sun/h; rho_crit Omega_m (L/N)^3 with rho_crit = 2.775e11: {ref:.6e}; "
      f"ratio {h.particle_mass / ref:.6f} (rho_crit used here: {h.particle_mass / (cosmo.omega_m * (box / n) ** 3):.6e})")
print(f"PM {t_pm:.0f} s, FoF {t_fof:.0f} s, {len(h.mass)} haloes with >= 20 members", flush=True)
lo = max(100 * h.particle_mass, 1.8e12)
edges = lo * 10 ** (0.25 * np.arange(0, 16))
dn, err, cnt = h.mass_function(edges)
mid = np.sqrt(edges[1:] * edges[:-1])
w, st = watson13(cosmo, mid), sheth_tormen(cosmo, mid)
ok, used = True, 0
for m, d, e, c, a, b in zip(mid, dn, err, cnt, w, st):
    if c == 0:
        continue
    marked = c >= 25 and m <= 3e14
    print(f"M = {m:.3e} (N ~ {m / h.particle_mass:7.0f}): {c:6d} haloes, n/n_Watson = {d / a:.3f} +- {e / a:.3f}, "
          f"n/n_ST = {d / b:.3f}" + ("" if marked else "   (not in the mark)"))
    if marked:
        used += 1
        ok &= abs(d / a - 1) < 0.2
print(f"{used} bins in the mark: B2.3 {'PASS' if ok and used else 'FAIL'}")
sys.exit(0 if ok and used else 1)
