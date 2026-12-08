"""B4 test 2: scale-dependent linear growth in the particle mesh with G_eff(k, a), box 1024 Mpc/h, np = 128, seed 1,
Zel'dovich start at a = 0.02, 120 steps uniform in ln a to a = 0.5. For each shell (one fundamental wide) with
k < 0.05 h/Mpc: P(k, a) / P(k, a_init) from the particles (TSC deposit, same grid at both times) against the per-mode
prediction sum D(k_mode)^2 |delta_init|^2 / sum |delta_init|^2, D(k, a) / D(k, a_init) from the growth ODE solved per k.
Pass mark (fixed before the run): within 2 % in every such shell at a = 0.1, 0.25, 0.5, for
  Yukawa beta = 1, mu = 0.05 h/Mpc (physical), and the linear f(R) form with m = 0.05 h/Mpc.
GR (beta = 0) is run as a control and reported, not part of the mark."""
import sys, time
import numpy as np
import cosmosims as cs
from cosmosims import _core
from cosmosims.experimental.modified_gravity import ModifiedGravity

n, box, a0, outs = 128, 1024.0, 0.02, [0.1, 0.25, 0.5]
# force deconvolution: 2 (default; the original B4.2 run) or 3 (exact linear response, added after B4.2 failed)
DECONV = int(sys.argv[1]) if len(sys.argv) > 1 else 2
cosmo = cs.Cosmology()
kf = 2 * np.pi / box
f = np.fft.fftfreq(n, 1 / n)
m = np.sqrt(f[:, None, None] ** 2 + f[None, :, None] ** 2 + f[None, None, :] ** 2)
shell = np.round(m).astype(int).ravel()
kmode = (m * kf).ravel()
use = [s for s in range(1, n // 2) if s * kf < 0.05]


def modes(pm):
    return np.abs(np.fft.fftn(pm.deposit(n, 3) - 1).ravel()) ** 2


ok, rows = True, []
for name, kind, p1, p2, marked in [("GR control", "gr", 0, 0, False), ("Yukawa beta=1 mu=0.05", "yukawa", 1.0, 0.05, True),
                                    ("linear f(R) m=0.05", "fr", 0.05, 0, True)]:
    t = time.time()
    kw = dict(n=n, box=box, seed=1, a_init=a0, steps=round(120 * np.log(1 / a0) / np.log(0.5 / a0)), deconv=DECONV)
    sim = cs.Gravity(cosmo, **kw) if kind == "gr" else ModifiedGravity(cosmo, (kind, p1, p2), **kw)
    p0 = modes(sim.pm)
    kg = np.geomspace(kf * 0.5, kf * n, 400)
    worst = 0.0
    for a in outs:
        sim.run_to(a=a)
        pa = modes(sim.pm)
        dg = np.interp(kmode, kg, np.array(_core.mg_linear_growth(cosmo.omega_m, kind, list(kg), a0, a, p1, p2)))
        for s in use:
            sel = shell == s
            meas = pa[sel].sum() / p0[sel].sum()
            pred = (dg[sel] ** 2 * p0[sel]).sum() / p0[sel].sum()
            worst = max(worst, abs(meas / pred - 1))
            rows.append((name, a, s * kf, meas / pred - 1))
    print(f"{name:24s}: worst |meas/pred - 1| over k < 0.05, a <= 0.5: {worst:.4f}  ({time.time() - t:.0f} s)")
    if marked:
        ok &= worst < 0.02
for name, a, k, d in rows:
    if a == 0.5:
        print(f"  {name:24s} a = {a}: k = {k:.4f}  {d:+.4f}")
print("B4 linear growth", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
