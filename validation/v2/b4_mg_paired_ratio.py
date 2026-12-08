"""B4 diagnostic (not the B4.2 mark): P_MG(k, a) / P_GR(k, a) from paired runs (same initial conditions) against the
linear prediction sum D_MG^2 |d0|^2 / sum D_GR^2 |d0|^2 per shell. Mode coupling and cosmic variance largely cancel in
the ratio, which isolates the modified force. Same setup as b4_mg_linear_growth.py (box 1024, np 128, a <= 0.5,
k < 0.05 h/Mpc); argument: deconv (default 3)."""
import sys
import numpy as np
import cosmosims as cs
from cosmosims import _core
from cosmosims.experimental.modified_gravity import ModifiedGravity

DECONV = int(sys.argv[1]) if len(sys.argv) > 1 else 3
n, box, a0, outs = 128, 1024.0, 0.02, [0.1, 0.25, 0.5]
cosmo = cs.Cosmology()
kf = 2 * np.pi / box
f = np.fft.fftfreq(n, 1 / n)
m = np.sqrt(f[:, None, None] ** 2 + f[None, :, None] ** 2 + f[None, None, :] ** 2)
shell = np.round(m).astype(int).ravel(); kmode = (m * kf).ravel()
use = [s for s in range(1, n // 2) if s * kf < 0.05]
kw = dict(n=n, box=box, seed=1, a_init=a0, steps=round(120 * np.log(1 / a0) / np.log(0.5 / a0)), deconv=DECONV)
modes = lambda pm: np.abs(np.fft.fftn(pm.deposit(n, 3) - 1).ravel()) ** 2
kg = np.geomspace(kf * 0.5, kf * n, 400)
gr = cs.Gravity(cosmo, **kw); p0 = modes(gr.pm)
pgr = {}
for a in outs:
    gr.run_to(a=a); pgr[a] = modes(gr.pm)
for name, mg in [("Yukawa beta=1 mu=0.05", ("yukawa", 1.0, 0.05)), ("linear f(R) m=0.05", ("fr", 0.05))]:
    sim = ModifiedGravity(cosmo, mg, **kw); worst = 0.0
    for a in outs:
        sim.run_to(a=a); pa = modes(sim.pm)
        dm = np.interp(kmode, kg, np.array(_core.mg_linear_growth(cosmo.omega_m, mg[0], list(kg), a0, a, *mg[1:])))
        dg = np.interp(kmode, kg, np.array(_core.mg_linear_growth(cosmo.omega_m, "gr", list(kg), a0, a)))
        for s in use:
            sel = shell == s
            meas = pa[sel].sum() / pgr[a][sel].sum()
            pred = (dm[sel] ** 2 * p0[sel]).sum() / (dg[sel] ** 2 * p0[sel]).sum()
            worst = max(worst, abs(meas / pred - 1))
    print(f"deconv {DECONV}, {name}: worst |(P_MG/P_GR) / linear - 1| over k < 0.05, a <= 0.5: {worst:.4f}", flush=True)
