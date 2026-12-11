"""B1 test 2: P(k) at z = 0 from 2LPT starts against Zel'dovich starts, for starts at z = 9, 19, 49.
Pass mark (fixed before the run): the difference D = max over shells k <= k_Nyquist / 2 of |P_2LPT / P_ZA - 1| shrinks
strictly as the start moves earlier. np = 128, box 256 Mpc/h, seed 1, steps of equal size in ln a (0.04).
Diagnostic (not a pass mark): each start against a 2LPT reference started at z = 99."""
import math, sys, time
import numpy as np
import cosmology_sims as cs

cosmo, n, box = cs.Cosmology(), 128, 256.0
kmax = math.pi * n / box / 2


def pk(a_init, lpt):
    steps = round(math.log(1 / a_init) / 0.04)
    t = time.time()
    ps = cs.Gravity(cosmo, n=n, box=box, seed=1, a_init=a_init, steps=steps, lpt=lpt).run_to(z=0).power_spectrum()
    return ps, time.time() - t


ref, _ = pk(0.01, 2)
sel = ref.k <= kmax
D, out = [], []
for a in (0.1, 0.05, 0.02):
    (za, t1), (l2, t2) = pk(a, 1), pk(a, 2)
    d = float(np.max(np.abs(l2.P[sel] / za.P[sel] - 1)))
    D.append(d)
    e_za = float(np.max(np.abs(za.P[sel] / ref.P[sel] - 1))); e_l2 = float(np.max(np.abs(l2.P[sel] / ref.P[sel] - 1)))
    print(f"start z = {1 / a - 1:4.0f}: max |P_2LPT/P_ZA - 1| = {d:.4f} (k <= {kmax:.3f}); vs 2LPT z=99 reference: "
          f"ZA {e_za:.4f}, 2LPT {e_l2:.4f}; {t1:.0f} s + {t2:.0f} s")
ok = D[0] > D[1] > D[2]
print("B1 convergence", "PASS" if ok else "FAIL", [round(x, 5) for x in D])
sys.exit(0 if ok else 1)
