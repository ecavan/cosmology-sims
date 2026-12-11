"""C1b (v2.1, instructor 2026-12-10): a w0wa background in the particle mesh against its linear growth ODE, as B4.3.
sigma8 / 10, paired runs (same seed): P_w0wa(k, a) / P_LCDM(k, a) against the linear ratio
[D_w(a) / D_w(a0)]^2 P_w(a0) / ([D_L(a) / D_L(a0)]^2 P_L(a0)) per shell, k < 0.05 h/Mpc, a = 0.25, 0.5, 1; deconv 2 and 3.
D from the growth ODE of each background (gravity::cosmo::BgExt for w0wa; the closed form for LCDM).
w0 = -0.75, wa = -0.8. Box 1024 Mpc/h, np 128, seed 1, Zel'dovich start at a = 0.02, 120 steps per ln(25).
Pass mark (fixed by the instructor before the run): within 0.5 % in every shell, all cases.
Unmarked diagnostic: the same for the running vacuum, nu = 0.02 (matter diluting as a^-3(1 - nu))."""
import sys, time
import numpy as np
import cosmology_sims as cs

n, box, a0, outs = 128, 1024.0, 0.02, [0.25, 0.5, 1.0]
lcdm = cs.Cosmology(sigma8=0.0811)
cases = [("w0wa w0=-0.75 wa=-0.8", cs.Cosmology(sigma8=0.0811, model="cpl", w0=-0.75, wa=-0.8), True),
         ("running vacuum nu=0.02", cs.Cosmology(sigma8=0.0811, model="rvm", nu=0.02), False)]
kf = 2 * np.pi / box
f = np.fft.fftfreq(n, 1 / n)
m = np.sqrt(f[:, None, None] ** 2 + f[None, :, None] ** 2 + f[None, None, :] ** 2)
shell = np.round(m).astype(int).ravel()
use = [s for s in range(1, n // 2) if s * kf < 0.05]
modes = lambda pm: np.abs(np.fft.fftn(pm.deposit(n, 3) - 1).ravel()) ** 2
ok = True
for deconv in (2, 3):
    kw = dict(n=n, box=box, seed=1, a_init=a0, steps=round(120 * np.log(1 / a0) / np.log(0.5 / a0)), deconv=deconv)
    ref = cs.Gravity(lcdm, **kw); r0 = modes(ref.pm); pref = {}
    for a in outs:
        ref.run_to(a=a); pref[a] = modes(ref.pm)
    for name, cosmo, marked in cases:
        t = time.time(); sim = cs.Gravity(cosmo, **kw); s0 = modes(sim.pm); worst = 0.0
        for a in outs:
            sim.run_to(a=a); pa = modes(sim.pm)
            gw = (sim.growth(a) / sim.growth(a0)) ** 2
            gl = (ref.growth(a) / ref.growth(a0)) ** 2
            for s in use:
                sel = shell == s
                meas = pa[sel].sum() / pref[a][sel].sum()
                pred = gw * s0[sel].sum() / (gl * r0[sel].sum())
                worst = max(worst, abs(meas / pred - 1))
        if marked:
            ok &= worst < 0.005
        print(f"deconv {deconv}, {name:24s}: worst |(P/P_LCDM) / linear - 1| = {worst:.5f}"
              f"{'' if marked else ' (unmarked)'} ({time.time() - t:.0f} s)", flush=True)
print("C1b", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
