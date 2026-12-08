"""B2 test 2 (sanity check): FoF (b = 0.2) mass function of a 256^3, box 256 Mpc/h PM run at z = 0 against Sheth &
Tormen 1999 eq. (10). Pass mark (fixed before the run): |n_sim / n_ST - 1| < 20 % in every bin of width
d log10 N = 0.25 starting at N = 100 particles, among bins with at least 25 haloes (Poisson error <= 20 %).
A PM code with a 1 Mpc/h mesh under-resolves small haloes, so this is a sanity check, not a precision test."""
import sys, time
import numpy as np
import cosmosims as cs
from cosmosims.experimental.halos import find_halos, sheth_tormen

t = time.time()
cosmo = cs.Cosmology()
sim = cs.Gravity(cosmo, n=256, box=256, seed=1, steps=200).run_to(z=0)
t_run = time.time() - t
h = find_halos(sim.positions(), 256.0, b=0.2, min_members=20, omega_m=cosmo.omega_m)
t_fof = time.time() - t - t_run
edges_n = 100 * 10 ** (0.25 * np.arange(0, 20))
dn, err, cnt = h.mass_function(edges_n * h.particle_mass)
mid = np.sqrt(edges_n[1:] * edges_n[:-1]) * h.particle_mass
st = sheth_tormen(cosmo, mid)
ok, used = True, 0
print(f"PM run {t_run:.0f} s, FoF {t_fof:.1f} s; particle mass {h.particle_mass:.3e} M_sun/h; {len(h.mass)} haloes with >= 20 members")
for m, d, e, c, s in zip(mid, dn, err, cnt, st):
    if c == 0:
        continue
    r = d / s
    flag = c >= 25
    print(f"M = {m:.3e} (N ~ {m / h.particle_mass:6.0f}): {c:5d} haloes, n/n_ST = {r:.3f} +- {e / s:.3f}" + ("" if flag else "  (fewer than 25: not used)"))
    if flag:
        used += 1
        ok &= abs(r - 1) < 0.2
print(f"{used} bins used: B2 mass function {'PASS' if ok and used else 'FAIL'}")
sys.exit(0 if ok and used else 1)
