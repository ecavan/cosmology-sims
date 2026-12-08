"""Scale-dependent modified gravity (EXPERIMENTAL, see STATUS.md B4): the same field run with GR, a Yukawa force
(beta = 1, mu = 0.05 h/Mpc) and the linear f(R) form (m = 0.05 h/Mpc) to z = 0; the ratio of power spectra to GR
against the linear prediction (about 1 min). Writes 09_modified_gravity.png."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import cosmosims as cs
from cosmosims.experimental.modified_gravity import ModifiedGravity, linear_growth

cosmo = cs.Cosmology()
kw = dict(n=128, box=512, seed=1, steps=150)
gr = cs.Gravity(cosmo, **kw).run_to(z=0).power_spectrum()
fig, ax = plt.subplots(figsize=(6, 4))
for mg, label in ((("yukawa", 1.0, 0.05), "Yukawa beta=1, mu=0.05"), (("fr", 0.05), "linear f(R), m=0.05")):
    ps = ModifiedGravity(cosmo, mg, **kw).run_to(z=0).power_spectrum()
    line, = ax.semilogx(ps.k, ps.P / gr.P, label=f"{label}: PM")
    lin = (np.array(linear_growth(cosmo, mg, ps.k, 0.02, 1.0)) / np.array(linear_growth(cosmo, ("yukawa", 0.0, 1.0), ps.k, 0.02, 1.0))) ** 2
    ax.semilogx(ps.k, lin, "--", color=line.get_color(), label=f"{label}: linear")
ax.set_xlabel("k [h/Mpc]"); ax.set_ylabel("P / P_GR at z = 0"); ax.legend(fontsize=8)
fig.savefig("09_modified_gravity.png", dpi=120, bbox_inches="tight")
print("wrote 09_modified_gravity.png")
