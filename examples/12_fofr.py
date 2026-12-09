"""Hu-Sawicki f(R) (tests B7 in STATUS.md): P(k) of F5 (|f_R0| = 1e-5) and F6 (1e-6) relative to GR at z = 0,
64^3 particles in a 128 Mpc/h box from the same initial conditions (about 1 min). Writes 12_fofr.png."""
import matplotlib
matplotlib.use("Agg")
import importlib.util
import numpy as np
import cosmosims as cs
from cosmosims.plotting import log_ticks, subplots

cosmo = cs.Cosmology()
kw = dict(n=64, box=128, seed=1, steps=80)
gr = cs.Gravity(cosmo, **kw).run_to(z=0).power_spectrum()
fig, ax = subplots(height=4.8)
boost = {}
for fr0 in (1e-5, 1e-6):
    sim = cs.FofRGravity(cosmo, fr0, **kw).run_to(z=0)
    ps = sim.power_spectrum()
    line, = ax.semilogx(ps.k, ps.P / gr.P - 1, label=f"PM, |f_R0| = {fr0:g}")
    boost[fr0] = np.interp(0.5, ps.k, ps.P / gr.P) - 1
    if importlib.util.find_spec("emantis"):
        from emantis import FofrBoost
        kk = ps.k[(ps.k >= 0.03) & (ps.k <= 2)]
        ax.semilogx(kk, np.asarray(FofrBoost(verbose=False).predict_boost(cosmo.omega_m, cosmo.sigma8, -np.log10(fr0), 1.0, k=kk)) - 1, "--", color=line.get_color(), label=f"e-MANTIS, |f_R0| = {fr0:g}")
    st = sim.solver_stats()
    print(f"|f_R0| = {fr0:g}: P/P_GR - 1 at k = {ps.k[10]:.2f}: {ps.P[10] / gr.P[10] - 1:.3f}; "
          f"{len(st)} field solves, max Newton steps {max(s[1] for s in st)}")
ax.set_xlabel("k [h/Mpc]"); ax.set_ylabel("P_f(R) / P_GR - 1 at z = 0")
log_ticks(ax); ax.legend(fontsize=10)
ax.set_title(f"Screened f(R), 64^3 in 128 Mpc/h: +{100 * boost[1e-5]:.0f} % (F5), +{100 * boost[1e-6]:.0f} % (F6) at k = 0.5\n"
             "dashed: e-MANTIS; F6 exceeds it at k > 0.3 here (B7.2 tests F5 at 256^3)")
fig.savefig("12_fofr.png")
print("wrote 12_fofr.png")
