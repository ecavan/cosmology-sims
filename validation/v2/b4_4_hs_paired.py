"""B4.4 (2026-12-08, polish): the ("hs", fr0) option of Gravity(mg=...), linearised Hu-Sawicki f(R) with its scale-
factor-dependent mass, tested exactly as B4.3: sigma8 / 10, paired runs, P_MG(k, a) / P_GR(k, a) against the linear-theory ratio per shell,
k < 0.05 h/Mpc, a = 0.1, 0.25, 0.5, |f_R0| = 1e-5 and 1e-6, deconv 2 and 3.
Box 1024 Mpc/h, np 128, seed 1, Zel'dovich start at a = 0.02, 120 steps to a = 0.5.
Pass mark (B4.3's, fixed before this run): within 0.5 % in every shell, all cases."""
import sys, time
import numpy as np
import cosmology_sims as cs
from cosmology_sims import _core
from cosmology_sims.modified_gravity import linear_growth

n, box, a0, outs = 128, 1024.0, 0.02, [0.1, 0.25, 0.5]
cosmo = cs.Cosmology(sigma8=0.0811)
kf = 2 * np.pi / box
f = np.fft.fftfreq(n, 1 / n)
m = np.sqrt(f[:, None, None] ** 2 + f[None, :, None] ** 2 + f[None, None, :] ** 2)
shell = np.round(m).astype(int).ravel(); kmode = (m * kf).ravel()
use = [s for s in range(1, n // 2) if s * kf < 0.05]
modes = lambda pm: np.abs(np.fft.fftn(pm.deposit(n, 3) - 1).ravel()) ** 2
kg = np.geomspace(kf * 0.5, kf * n, 400)
ok = True
for deconv in (2, 3):
    kw = dict(n=n, box=box, seed=1, a_init=a0, steps=round(120 * np.log(1 / a0) / np.log(0.5 / a0)), deconv=deconv)
    gr = cs.Gravity(cosmo, **kw); p0 = modes(gr.pm); pgr = {}
    for a in outs:
        gr.run_to(a=a); pgr[a] = modes(gr.pm)
    for name, mg in [("Hu-Sawicki lin fR0=1e-5", ("hs", 1e-5)), ("Hu-Sawicki lin fR0=1e-6", ("hs", 1e-6))]:
        t = time.time(); sim = cs.Gravity(cosmo, mg=mg, **kw); worst = 0.0
        for a in outs:
            sim.run_to(a=a); pa = modes(sim.pm)
            dm = np.interp(kmode, kg, np.array(linear_growth(cosmo, mg, kg, a0, a)))
            dg = np.interp(kmode, kg, np.array(_core.mg_linear_growth(cosmo.omega_m, "gr", list(kg), a0, a)))
            for s in use:
                sel = shell == s
                meas = pa[sel].sum() / pgr[a][sel].sum()
                pred = (dm[sel] ** 2 * p0[sel]).sum() / (dg[sel] ** 2 * p0[sel]).sum()
                worst = max(worst, abs(meas / pred - 1))
        ok &= worst < 0.005
        print(f"deconv {deconv}, {name:22s}: worst |(P_MG/P_GR) / linear - 1| = {worst:.5f} ({time.time() - t:.0f} s)", flush=True)
print("B4.4", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
