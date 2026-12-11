"""B8.3 (instructor's ruling, 2026-12-08): screened nDGP (r_c H0 = 1) against the nDGPemu emulator (Fiorini, Koyama &
Baker 2023, arXiv:2310.05786; github.com/BartolomeoF/nDGPemu, commit 8b55f30, package version printed below).
P_nDGP / P_GR at z = 0 from paired PM runs, box 512 Mpc/h, np 256, seed 1, Zel'dovich start at a = 0.02, 100 steps.
The emulator takes A_s: 2.0184e-9 gives sigma8 = 0.811 for this cosmology (CAMB 2.0.5, massless neutrinos).
Pass mark (fixed by the instructor before the run): within 3 % in every shell with k <= 0.5 h/Mpc, restricted to the
emulator's k range (k >= 0.01566 h/Mpc)."""
import importlib.metadata as md
import sys, time
import numpy as np
import cosmology_sims as cs
from cosmology_sims import _core
from nDGPemu import BoostPredictor

n, box, rc = 256, 512.0, 1.0
AS = 2.018377287135815e-09
cosmo = cs.Cosmology()
d = _core.linear_field(n, box, 1)


def run(ndgp):
    t = time.time()
    p = _core.Pm(d, box, cosmo.omega_m, 0.02, 14, 2)
    if ndgp:
        p.set_ndgp(rc)
    p.run_to(1.0, 100)
    k, pk, _ = cs.power_spectrum(p.deposit(n, 3), box, 3)
    print(f"{'nDGP' if ndgp else 'GR'}: {time.time() - t:.0f} s", flush=True)
    return k, pk


k, p_gr = run(False)
_, p_dg = run(True)
emu = BoostPredictor()
sel = (k >= emu.k_vals.min()) & (k <= 0.5)
b = np.asarray(emu.predict(rc, 0.0, {"Om": cosmo.omega_m, "Ob": cosmo.omega_b, "ns": cosmo.ns, "As": AS, "h": cosmo.h}, k_out=k[sel]))
r = (p_dg / p_gr)[sel] / b
print(f"nDGPemu {md.version('nDGPemu')}")
for kk, sim, e, x in zip(k[sel][::4], (p_dg / p_gr)[sel][::4], b[::4], r[::4]):
    print(f"k = {kk:.3f}: P_nDGP/P_GR = {sim:.4f}, nDGPemu = {e:.4f}, ratio = {x:.4f}")
worst = float(np.max(np.abs(r - 1)))
print(f"worst |sim / nDGPemu - 1| for {k[sel].min():.4f} <= k <= 0.5: {worst:.4f}: B8.3 {'PASS' if worst < 0.03 else 'FAIL'}")
sys.exit(0 if worst < 0.03 else 1)
