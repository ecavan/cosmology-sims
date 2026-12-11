"""Symmetron domain walls on a particle-mesh density: 128^3 in a 128 Mpc/h box, L_C = 2 Mpc/h, z_* = -0.3 (the symmetry
breaks in voids first; everywhere only in the future), run to z = -0.2 (about 1 min).
Writes 03_symmetron_walls.png: the field chi in the slice with most walls (red +, blue -), walls (chi = 0 inside the
broken region) as a black overlay, the edge of the broken region (eps = 0) in grey."""
import matplotlib
matplotlib.use("Agg")
import numpy as np
import cosmology_sims as cs
from cosmology_sims.plotting import subplots

cosmo = cs.Cosmology()
sim = cs.Gravity(cosmo, n=128, box=128, seed=1, steps=211)
field = cs.Symmetron(sim, L_C=2, z_star=-0.3, smooth=1.0, z_end=-0.2)
for z in (0.0, -0.1, -0.2):
    m = field.run_to(z).measure()
    print(f"z = {z:5.2f}: broken {m['broken_frac']:.3f}, condensed domains {int(m['domains_condensed'])}, "
          f"wall area per volume {m['wall_area_per_volume']:.4f} h/Mpc")
chi, eps = field.chi(), field.eps()
broken = eps < -0.1
walls = [((np.sign(chi[i]) != np.sign(np.roll(chi[i], 1, 0))) & broken[i]).sum() for i in range(chi.shape[0])]
i = int(np.argmax(walls))
fig, ax = subplots(height=6.4)
x = (np.arange(128) + 0.5) * sim.box / 128
im = ax.imshow(chi[i], origin="lower", extent=[0, sim.box, 0, sim.box], cmap="RdBu_r", vmin=-1, vmax=1)
ax.contour(x, x, np.where(eps[i] < 0, chi[i], np.nan), levels=[0], colors="k", linewidths=2.2)
ax.contour(x, x, eps[i], levels=[0], colors="0.45", linewidths=0.8)
fig.colorbar(im, ax=ax, shrink=0.8, label="chi = phi / phi_0")
ax.set_xlabel("x [Mpc/h]"); ax.set_ylabel("y [Mpc/h]")
ax.set_title(f"Voids break the symmetry with both signs:\n{int(m['domains_condensed'])} domains, walls (black) at z = -0.2")
fig.savefig("03_symmetron_walls.png")
print("wrote 03_symmetron_walls.png")
