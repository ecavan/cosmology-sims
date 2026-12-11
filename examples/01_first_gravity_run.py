"""A first particle-mesh run: 64^3 particles in a 128 Mpc/h box from z = 49 to z = 0 (about 10 s).
Writes 01_first_gravity_run.png (a density slice) and 01_first_gravity_run.{npz,json} (particles + settings)."""
import matplotlib
matplotlib.use("Agg")
import cosmology_sims as cs

cosmo = cs.Cosmology(h=0.674, omega_m=0.315, sigma8=0.811)
sim = cs.Gravity(cosmo, n=64, box=128, seed=1, steps=100).run_to(z=0)
print(f"ran to z = {sim.z:.3f}; {len(sim.positions())} particles")
sim.plot_slice(path="01_first_gravity_run.png",
               title="By z = 0 gravity has built filaments, knots and voids\nlog10(1 + delta), 64^3 particles, 128 Mpc/h")
npz, js = sim.save("01_first_gravity_run")
print("wrote 01_first_gravity_run.png,", npz, js)
