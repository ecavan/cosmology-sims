"""Hu-Sawicki f(R) (EXPERIMENTAL, see STATUS.md B7): P(k) of F5 (|f_R0| = 1e-5) and F6 (1e-6) relative to GR at z = 0,
64^3 particles in a 128 Mpc/h box from the same initial conditions (about 1 min). Writes 12_fofr.png."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import cosmosims as cs
from cosmosims.experimental.fofr import FofRGravity

cosmo = cs.Cosmology()
kw = dict(n=64, box=128, seed=1, steps=80)
gr = cs.Gravity(cosmo, **kw).run_to(z=0).power_spectrum()
fig, ax = plt.subplots(figsize=(6, 4))
for fr0 in (1e-5, 1e-6):
    sim = FofRGravity(cosmo, fr0, **kw).run_to(z=0)
    ps = sim.power_spectrum()
    ax.semilogx(ps.k, ps.P / gr.P - 1, label=f"|f_R0| = {fr0:g}")
    st = sim.solver_stats()
    print(f"|f_R0| = {fr0:g}: P/P_GR - 1 at k = {ps.k[10]:.2f}: {ps.P[10] / gr.P[10] - 1:.3f}; "
          f"{len(st)} field solves, max Newton steps {max(s[1] for s in st)}")
ax.set_xlabel("k [h/Mpc]"); ax.set_ylabel("P_f(R) / P_GR - 1 at z = 0"); ax.legend()
fig.savefig("12_fofr.png", dpi=120, bbox_inches="tight")
print("wrote 12_fofr.png")
