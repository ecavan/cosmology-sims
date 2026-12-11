"""Friends-of-friends haloes (b = 0.2) in a 128^3, 256 Mpc/h run at z = 0 against the Watson et al. 2013 FoF fit and
Sheth & Tormen 1999 (tests B2 in STATUS.md), about 30 s. Bins with fewer than 10 haloes are not plotted.
Writes 07_fof_halos.png."""
import matplotlib
matplotlib.use("Agg")
import numpy as np
import cosmology_sims as cs
from cosmology_sims.halos import sheth_tormen, watson13
from cosmology_sims.plotting import log_ticks, subplots

cosmo = cs.Cosmology()
sim = cs.Gravity(cosmo, n=128, box=256, seed=1, steps=150).run_to(z=0)
h = cs.find_halos(sim.positions(), 256.0, b=0.2, min_members=50)
print(f"{len(h.mass)} haloes with >= 50 particles; particle mass {h.particle_mass:.3e} M_sun/h; largest {h.mass.max():.2e}")
edges = h.particle_mass * 50 * 10 ** (0.2 * np.arange(15))
dn, err, cnt = h.mass_function(edges)
mid = np.sqrt(edges[1:] * edges[:-1])
ok = cnt >= 10
w, st = watson13(cosmo, mid), sheth_tormen(cosmo, mid)
fig, (a1, a2) = subplots(2, 1, height=3.6, sharex=True, gridspec_kw={"height_ratios": [2, 1]})
a1.errorbar(mid[ok], dn[ok], err[ok], fmt="o", color="k", label=f"FoF b = 0.2 (>= 10 haloes per bin)")
r = mid <= mid[ok].max() * 1.6
a1.loglog(mid[r], w[r], label="Watson et al. 2013 (FoF fit)")
a1.loglog(mid[r], st[r], "--", label="Sheth & Tormen 1999")
a1.set_ylabel("dn / dlnM [(h/Mpc)^3]"); a1.legend(fontsize=10)
a1.set_title("At 128^3 both fits agree within the scatter;\nat 512^3 Watson holds to 14 %, Sheth-Tormen not (STATUS B2)")
a2.errorbar(mid[ok], dn[ok] / w[ok], err[ok] / w[ok], fmt="o", label="/ Watson")
a2.plot(mid[ok], dn[ok] / st[ok], "s", mfc="none", label="/ Sheth-Tormen")
a2.axhline(1, color="k", lw=0.8); a2.set_ylim(0.5, 1.7); a2.set_xscale("log"); log_ticks(a2)
a2.set_xlabel("M [M_sun/h]"); a2.set_ylabel("measured / fit"); a2.legend(fontsize=10, ncol=2)
fig.savefig("07_fof_halos.png")
print("wrote 07_fof_halos.png")
