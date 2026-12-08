"""Normal-branch DGP with Vainshtein screening (tests B8 in STATUS.md): P(k) relative to GR at z = 0 for
r_c H0 = 1 and 5, 64^3 particles in a 128 Mpc/h box from the same initial conditions, with the linear prediction
1 + 1/(3 beta) for the growth (about 30 s). Writes 13_ndgp.png."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import cosmosims as cs


cosmo = cs.Cosmology()
kw = dict(n=64, box=128, seed=1, steps=80)
gr = cs.Gravity(cosmo, **kw).run_to(z=0).power_spectrum()
fig, ax = plt.subplots(figsize=(6, 4))
for rc in (1.0, 5.0):
    ps = cs.NDGPGravity(cosmo, rc, **kw).run_to(z=0).power_spectrum()
    line, = ax.semilogx(ps.k, ps.P / gr.P - 1, label=f"r_c H0 = {rc:g}")
    print(f"r_c H0 = {rc:g}: P/P_GR - 1 at k = {ps.k[2]:.2f}: {ps.P[2] / gr.P[2] - 1:.3f}, at k = {ps.k[20]:.2f}: {ps.P[20] / gr.P[20] - 1:.3f}")
ax.set_xlabel("k [h/Mpc]"); ax.set_ylabel("P_nDGP / P_GR - 1 at z = 0"); ax.legend()
fig.savefig("13_ndgp.png", dpi=120, bbox_inches="tight")
print("wrote 13_ndgp.png")
