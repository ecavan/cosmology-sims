"""B8 test 2: normal-branch DGP (r_c H0 = 1) with Vainshtein screening (the nDGP field solved on the mesh each step)
on large scales against the linear form G_eff / G = 1 + 1 / (3 beta(a)). Box 512 Mpc/h, np = 128, seed 1, Zel'dovich
start at a = 0.02, 100 steps to z = 0, same initial conditions.
Pass mark (fixed before the run): P_screened / P_linear within 2 % in every shell with k < 0.05 h/Mpc at z = 0.
GR is run too (not part of the mark)."""
import sys, time
import numpy as np
import cosmology_sims as cs
from cosmology_sims import _core

n, box, rc = 128, 512.0, 1.0
cosmo = cs.Cosmology()
d = _core.linear_field(n, box, 1)


def run(kind):
    t = time.time()
    p = _core.Pm(d, box, cosmo.omega_m, 0.02, 14, 2)
    if kind == "screened":
        p.set_ndgp(rc)
    elif kind == "linear":
        p.set_mod_gravity("dgp_linear", rc, cosmo.omega_m)
    p.run_to(1.0, 100)
    k, pk, m = cs.power_spectrum(p.deposit(n, 3), box, 3)
    st = p.ndgp_stats()
    extra = f"; nDGP solver: max Newton {max(s[1] for s in st)}, total Krylov {sum(s[2] for s in st)}, max residual {max(s[3] for s in st):.1e}" if st else ""
    print(f"{kind:9s}: {time.time() - t:.0f} s{extra}", flush=True)
    return k, pk


k, p_gr = run("gr")
_, p_lin = run("linear")
_, p_scr = run("screened")
sel = k < 0.05
r = p_scr / p_lin
for kk, a, b, c in zip(k[k < 0.3], (p_lin / p_gr)[k < 0.3], (p_scr / p_gr)[k < 0.3], r[k < 0.3]):
    print(f"k = {kk:.4f}: P_lin/P_GR = {a:.4f}  P_screened/P_GR = {b:.4f}  P_screened/P_lin = {c:.4f}")
worst = float(np.max(np.abs(r[sel] - 1)))
print(f"worst |P_screened/P_lin - 1| for k < 0.05: {worst:.4f}: B8.2 {'PASS' if worst < 0.02 else 'FAIL'}")
sys.exit(0 if worst < 0.02 else 1)
