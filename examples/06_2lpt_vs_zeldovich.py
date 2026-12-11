"""2LPT against Zel'dovich initial conditions: the same field started at z = 9 with each, run to z = 0, against a
2LPT start at z = 99 (about 1 min). A late Zel'dovich start loses small-scale power (transients); 2LPT removes most of
that. Writes 06_2lpt_vs_zeldovich.png."""
import math
import matplotlib
matplotlib.use("Agg")
import cosmology_sims as cs
from cosmology_sims.plotting import log_ticks, subplots

cosmo = cs.Cosmology()


def run(a_init, lpt):
    steps = round(math.log(1 / a_init) / 0.04)
    return cs.Gravity(cosmo, n=128, box=256, seed=1, a_init=a_init, steps=steps, lpt=lpt).run_to(z=0).power_spectrum()


ref = run(0.01, 2)
fig, ax = subplots(height=4.6)
for lpt, name in ((1, "Zel'dovich"), (2, "2LPT")):
    ps = run(0.1, lpt)
    ax.semilogx(ps.k, ps.P / ref.P, label=f"{name} start at z = 9")
ax.axhline(1, color="k", lw=0.5)
ax.set_xlabel("k [h/Mpc]"); ax.set_ylabel("P(k, z=0) / P(2LPT start at z = 99)"); ax.legend()
log_ticks(ax)
ax.set_title("A z = 9 2LPT start matches a z = 99 start;\nZel'dovich from z = 9 loses small-scale power")
fig.savefig("06_2lpt_vs_zeldovich.png")
print("wrote 06_2lpt_vs_zeldovich.png")
