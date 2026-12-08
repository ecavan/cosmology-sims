"""Matter power spectrum of a 128^3, 256 Mpc/h run against linear theory at z = 1 and z = 0 (about 1 min).
On large scales the two agree; on small scales gravity has added power. Writes 02_power_spectrum_vs_linear.png."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import cosmosims as cs

cosmo = cs.Cosmology()
sim = cs.Gravity(cosmo, n=128, box=256, seed=2, steps=150)
fig, ax = plt.subplots(figsize=(6, 4.5))
for z in (1.0, 0.0):
    ps = sim.run_to(z=z).power_spectrum()
    ax.loglog(ps.k, ps.P, label=f"particle mesh, z = {z:g}")
    ax.loglog(ps.k, ps.linear(), "--", color=ax.lines[-1].get_color(), alpha=0.7, label=f"linear, z = {z:g}")
    big = ps.k < 0.1
    print(f"z = {z:g}: P/P_lin for k < 0.1 h/Mpc: {(ps.P[big] / ps.linear()[big]).round(2)} "
          f"(modes per shell {ps.modes[big]}: one box, so the largest scales scatter by ~1/sqrt(modes))")
ax.set_xlabel("k [h/Mpc]"); ax.set_ylabel("P(k) [(Mpc/h)^3]"); ax.legend(fontsize=8)
fig.savefig("02_power_spectrum_vs_linear.png", dpi=120, bbox_inches="tight")
print("wrote 02_power_spectrum_vs_linear.png")
