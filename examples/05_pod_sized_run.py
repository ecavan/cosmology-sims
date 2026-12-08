"""A pod-sized run: symmetron walls on a 1024^3 particle mesh, box 512 Mpc/h, L_C = 1 (about 120 GB and 10 hours on
a 160 GB machine). Without --go it only prints the memory estimate and the plan (and writes a small PNG of the
estimate against grid size); with --go it runs.
    python3 05_pod_sized_run.py          # estimate only
    python3 05_pod_sized_run.py --go     # run (pod)"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import cosmosims as cs

N, BOX = 1024, 512.0
ns = [64, 128, 256, 512, 1024]
est = [cs.memory_estimate("symmetron", n, quiet=True) / 1e9 for n in ns]
cs.memory_estimate("symmetron", N)
fig, ax = plt.subplots(figsize=(5, 3.5))
ax.loglog(ns, est, "o-")
ax.set_xlabel("n (= np)"); ax.set_ylabel("estimated memory [GB]"); ax.set_title("symmetron on PM density")
fig.savefig("05_pod_sized_run.png", dpi=120, bbox_inches="tight")
print("wrote 05_pod_sized_run.png")
if "--go" not in sys.argv:
    print("estimate only; pass --go to run")
    sys.exit(0)
sim = cs.Gravity(cs.Cosmology(), n=N, box=BOX, seed=1, steps=211)
field = cs.Symmetron(sim, L_C=1.0, z_star=-0.3, smooth=0.25, z_end=-0.2)
for z in (0.25, 0.1, 0.0, -0.1, -0.2):
    print(z, field.run_to(z).measure(), flush=True)
field.save(f"05_pod_sized_run_z{-0.2}")
