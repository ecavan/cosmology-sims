"""Friends-of-friends haloes (b = 0.2) in a 128^3, 256 Mpc/h run at z = 0, and their mass function against Sheth &
Tormen 1999 (about 40 s). The finder is exact (B2.1); the mass function vs Sheth-Tormen is a recorded FAIL (B2.2, STATUS.md). Writes 07_fof_halos.png."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import cosmosims as cs
from cosmosims.experimental.halos import sheth_tormen

cosmo = cs.Cosmology()
sim = cs.Gravity(cosmo, n=128, box=256, seed=1, steps=150).run_to(z=0)
h = cs.find_halos(sim.positions(), 256.0, b=0.2, min_members=50)
print(f"{len(h.mass)} haloes with >= 50 particles; particle mass {h.particle_mass:.2e} M_sun/h; largest {h.mass.max():.2e}")
edges = h.particle_mass * 50 * 10 ** (0.25 * np.arange(12))
dn, err, cnt = h.mass_function(edges)
mid = np.sqrt(edges[1:] * edges[:-1])
fig, ax = plt.subplots(1, 2, figsize=(10, 4))
ok = cnt > 0
ax[0].errorbar(mid[ok], dn[ok], err[ok], fmt="o", label="FoF b = 0.2")
ax[0].loglog(mid, sheth_tormen(cosmo, mid), label="Sheth & Tormen 1999")
ax[0].set_xlabel("M [M_sun/h]"); ax[0].set_ylabel("dn/dlnM [(h/Mpc)^3]"); ax[0].legend()
sl = h.centre[:, 2] < 20
ax[1].scatter(h.centre[sl, 0], h.centre[sl, 1], s=h.members[sl] / 20, alpha=0.5)
ax[1].set_xlabel("x [Mpc/h]"); ax[1].set_ylabel("y [Mpc/h]"); ax[1].set_title("haloes with z < 20 Mpc/h")
fig.savefig("07_fof_halos.png", dpi=120, bbox_inches="tight")
print("wrote 07_fof_halos.png")
