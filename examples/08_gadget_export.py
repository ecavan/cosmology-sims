"""Export a run as a Gadget-2 snapshot (format 1), read it back with a 30-line reader, and plot a thin slab of
particles (about 10 s). The snapshot can be used as initial conditions or read by Gadget tools (pynbody, yt).
Writes 08_gadget_export.png and snapshot_000."""
import struct
import matplotlib
matplotlib.use("Agg")
import numpy as np
import cosmology_sims as cs
from cosmology_sims.plotting import subplots

sim = cs.Gravity(cs.Cosmology(), n=64, box=128, seed=1, steps=100).run_to(z=0)
sim.save_gadget("snapshot_000")

with open("snapshot_000", "rb") as f:
    def block():
        (n,) = struct.unpack("<I", f.read(4)); d = f.read(n); f.read(4); return d
    head = block()
    npart = struct.unpack("<6I", head[:24]); time, z = struct.unpack("<dd", head[72:88]); box = struct.unpack("<d", head[128:136])[0]
    pos = np.frombuffer(block(), "<f4").reshape(-1, 3)
print(f"read {sum(npart)} particles at a = {time:.3f}, box {box:.0f} kpc/h")
s = pos[:, 2] < 10_000
fig, ax = subplots(height=6.6)
ax.plot(pos[s, 0] / 1000, pos[s, 1] / 1000, ",", alpha=0.6)
ax.set_xlabel("x [Mpc/h]"); ax.set_ylabel("y [Mpc/h]"); ax.set_title(f"Gadget-2 snapshot read back: {sum(npart)} particles\n(slab z < 10 Mpc/h), positions in kpc/h as Gadget expects")
fig.savefig("08_gadget_export.png")
print("wrote 08_gadget_export.png")
