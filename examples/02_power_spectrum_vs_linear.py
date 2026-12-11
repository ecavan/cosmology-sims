"""Matter power spectrum of a 128^3, 512 Mpc/h run against linear theory (about 1 min).
Top: Eisenstein-Hu no-wiggle input (the default) at z = 1 and 0. Bottom (if camb or classy is installed): the same seed
run from a CAMB (or CLASS) linear spectrum; the ratio of the two runs' P(k) shows the BAO wiggles in the simulation,
free of cosmic variance (same white noise), against the input ratio. Writes 02_power_spectrum_vs_linear.png."""
import importlib.util
import matplotlib
matplotlib.use("Agg")
import cosmology_sims as cs
from cosmology_sims.plotting import log_ticks, subplots

cosmo = cs.Cosmology()
kw = dict(n=128, box=512, seed=2, steps=150)
boltz = next((m for m in ("camb", "classy") if importlib.util.find_spec(m)), None)
fig, axes = subplots(2 if boltz else 1, 1, height=4.0, squeeze=False)
a1 = axes[0, 0]
sim = cs.Gravity(cosmo, **kw)
for z in (1.0, 0.0):
    ps = sim.run_to(z=z).power_spectrum()
    line, = a1.loglog(ps.k, ps.P, label=f"PM, z = {z:g}")
    a1.loglog(ps.k, ps.linear(), "--", color=line.get_color(), label=f"linear, z = {z:g}")
a1.set_xlim(0.01, 1); a1.set_ylabel("P(k) [(Mpc/h)^3]"); a1.legend(fontsize=10, ncol=2); log_ticks(a1)
a1.set_title("Large scales follow linear theory; gravity adds power at k > 0.1")
if boltz:
    a2 = axes[1, 0]
    wig = cosmo.with_camb() if boltz == "camb" else cosmo.with_class()
    pw = cs.Gravity(wig, **kw).run_to(z=0).power_spectrum()
    a2.semilogx(pw.k, pw.P / ps.P, "o-", ms=3, label=f"PM ratio, z = 0 ({wig.pk_source} / EH no-wiggle)")
    a2.semilogx(pw.k, wig.linear_pk(pw.k) / cosmo.linear_pk(pw.k), "k--", label="input ratio (linear)")
    a2.set_xlim(0.01, 0.6); a2.set_ylim(0.85, 1.15); log_ticks(a2)
    a2.set_xlabel("k [h/Mpc]"); a2.set_ylabel("P / P_no-wiggle"); a2.legend(fontsize=10)
    a2.set_title("BAO wiggles survive to z = 0 on large scales and wash out by k ~ 0.3")
else:
    a1.set_xlabel("k [h/Mpc]")
    print("camb / classy not installed: BAO panel skipped (pip install camb)")
fig.savefig("02_power_spectrum_vs_linear.png")
print("wrote 02_power_spectrum_vs_linear.png")
