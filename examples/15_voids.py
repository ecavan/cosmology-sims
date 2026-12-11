"""Voids in GR, screened f(R) (|f_R0| = 1e-5) and nDGP (r_c H0 = 1) from the same initial conditions: spherical
underdensities (Padilla, Ceccarelli & Lambas 2005; cs.find_voids, Delta < -0.8 on the density smoothed over two cells),
their size function and stacked profile. 128^3 particles in 256 Mpc/h at z = 0 (a few minutes). Writes 15_voids.png."""
import matplotlib
matplotlib.use("Agg")
import numpy as np
import cosmology_sims as cs
from cosmology_sims.plotting import subplots

cosmo = cs.Cosmology()
kw = dict(n=128, box=256, seed=1, steps=60)
runs = {"GR": cs.Gravity(cosmo, **kw), "f(R) F5": cs.FofRGravity(cosmo, 1e-5, **kw), "nDGP r_c H0 = 1": cs.NDGPGravity(cosmo, 1.0, **kw)}
fig, ax = subplots(1, 2, height=4.2)
bins = np.geomspace(4, 30, 9)
rc = np.sqrt(bins[1:] * bins[:-1])
for (name, sim), col in zip(runs.items(), ["0.2", "#E69F00", "#D55E00"]):
    sim.run_to(z=0)
    v = cs.find_voids(sim, r_s=4.0, delta_v=-0.8)
    nf, err, cnt = v.size_function(bins)
    sel = cnt > 0
    ax[0].errorbar(rc[sel], nf[sel], err[sel], color=col, capsize=2, label=f"{name}: {len(v.R)} voids")
    r, prof = v.profile(sim.density(128))
    ax[1].plot(r, prof, color=col, label=name)
    print(f"{name:16s} {len(v.R):4d} voids, mean R {v.R.mean():.2f} Mpc/h, R > 10 Mpc/h: {(v.R > 10).sum()}")
ax[0].set_xscale("log"); ax[0].set_yscale("log")
ax[0].set_xlabel("void radius R (Mpc/h)"); ax[0].set_ylabel("dn/dlnR [(h/Mpc)^3]"); ax[0].legend(fontsize=8)
ax[0].set_title("Void size function")
ax[1].axhline(1, color="0.6", lw=0.8); ax[1].set_xlabel("r / R_void"); ax[1].set_ylabel("1 + delta (matter)")
ax[1].set_title("Stacked void profile"); ax[1].legend(fontsize=8)
fig.savefig("15_voids.png")
print("wrote 15_voids.png")
