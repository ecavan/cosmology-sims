"""A global-string network from random initial conditions (Kibble mechanism) on a 96^3 lattice: string length
against time, and the strings in 3D at the end (about 30 s). Writes 11_cosmic_strings.png."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import cosmosims as cs

s = cs.Strings(96, dx=0.5, amp=0.1, seed=3)
ts, ls = [], []
for _ in range(20):
    s.evolve(2.0, damping=0.5)
    ts.append(s.t); ls.append(s.length())
print(f"string length at t = {ts[0]:.0f}: {ls[0]:.0f}; at t = {ts[-1]:.0f}: {ls[-1]:.0f} (lattice units)")
p = s.strings()
fig = plt.figure(figsize=(11, 4.5))
ax = fig.add_subplot(1, 2, 1)
ax.semilogy(ts, ls, "o-"); ax.set_xlabel("t [1/m]"); ax.set_ylabel("string length [1/m]")
ax3 = fig.add_subplot(1, 2, 2, projection="3d")
ax3.scatter(p[:, 1], p[:, 2], p[:, 3], s=0.5, c=p[:, 4], cmap="coolwarm")
ax3.set_title(f"strings at t = {s.t:.0f}")
fig.savefig("11_cosmic_strings.png", dpi=110, bbox_inches="tight")
print("wrote 11_cosmic_strings.png")
