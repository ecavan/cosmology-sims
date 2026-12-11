"""B7.2 (instructor's ruling, 2026-12-08): screened Hu-Sawicki f(R) (n = 1, |f_R0| = 1e-5) against the e-MANTIS emulator
(Saez-Casares, Rasera & Li, MNRAS, doi:10.1093/mnras/stad3343; arXiv:2303.08899; Python package `emantis`, version printed below).
P_fR / P_GR at z = 0 from paired PM runs (same initial conditions), box 512 Mpc/h, np 256, seed 1, Zel'dovich start at
a = 0.02, 100 steps. Pass mark (fixed by the instructor before the run): within 3 % in every shell with
k <= 0.5 h/Mpc, restricted to the emulator's k range (k >= 0.0288 h/Mpc, its lowest bin)."""
import importlib.metadata as md
import sys, time
import numpy as np
import cosmology_sims as cs
from cosmology_sims import _core
from emantis import FofrBoost

n, box, fr0 = 256, 512.0, 1e-5
cosmo = cs.Cosmology()
d = _core.linear_field(n, box, 1)


def run(fofr):
    t = time.time()
    p = _core.Pm(d, box, cosmo.omega_m, 0.02, 14, 2)
    if fofr:
        p.set_hu_sawicki(fr0)
    p.run_to(1.0, 100)
    k, pk, _ = cs.power_spectrum(p.deposit(n, 3), box, 3)
    print(f"{'f(R)' if fofr else 'GR'}: {time.time() - t:.0f} s", flush=True)
    return k, pk


k, p_gr = run(False)
_, p_fr = run(True)
# the full spectra, for the gallery (example 12 plots this run against e-MANTIS)
np.savetxt(__file__.replace(".py", "_pk.csv"), np.column_stack([k, p_gr, p_fr]), delimiter=",",
           header="k [h/Mpc], P_GR, P_fR (|f_R0| = 1e-5); box 512, np 256, seed 1, z = 0", fmt="%.10e")
emu = FofrBoost(verbose=False)
sel = (k >= emu.kbins.min()) & (k <= 0.5)
b = np.asarray(emu.predict_boost(cosmo.omega_m, cosmo.sigma8, -np.log10(fr0), 1.0, k=k[sel]))
r = (p_fr / p_gr)[sel] / b
print(f"emantis {md.version('emantis')}")
for kk, sim, e, x in zip(k[sel][::4], (p_fr / p_gr)[sel][::4], b[::4], r[::4]):
    print(f"k = {kk:.3f}: P_fR/P_GR = {sim:.4f}, e-MANTIS = {e:.4f}, ratio = {x:.4f}")
worst = float(np.max(np.abs(r - 1)))
print(f"worst |sim / e-MANTIS - 1| for {k[sel].min():.4f} <= k <= 0.5: {worst:.4f}: B7.2 {'PASS' if worst < 0.03 else 'FAIL'}")
sys.exit(0 if worst < 0.03 else 1)
