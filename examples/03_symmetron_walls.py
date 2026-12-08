"""Symmetron domain walls on a particle-mesh density: 64^3 in a 64 Mpc/h box, L_C = 2 Mpc/h, z_* = -0.3 (the
symmetry breaks in voids first and everywhere only in the future), run to z = -0.1 (about 30 s). In a box this
small the walls collapse soon after (by z = -0.2 for seeds 1-7); bigger boxes keep them longer.
Writes 03_symmetron_walls.png: the field chi in a slice, walls (sign changes in the broken region) in black, and the
boundary of the broken region (eps = 0) in grey."""
import matplotlib
matplotlib.use("Agg")
import cosmosims as cs

cosmo = cs.Cosmology()
sim = cs.Gravity(cosmo, n=64, box=64, seed=7, steps=211)
field = cs.Symmetron(sim, L_C=2, z_star=-0.3, smooth=1.0, z_end=-0.1)
for z in (0.1, 0.0, -0.1):
    m = field.run_to(z).measure()
    print(f"z = {z:5.2f}: broken {m['broken_frac']:.3f}, condensed pieces {int(m['pieces_condensed'])}, "
          f"domains {int(m['domains_condensed'])}, wall area per volume {m['wall_area_per_volume']:.4f} h/Mpc")
field.plot_slice(walls=True, path="03_symmetron_walls.png")
print("wrote 03_symmetron_walls.png")
