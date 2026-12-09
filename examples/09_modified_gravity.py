"""Scale-dependent modified gravity without screening (tests B4.1, B4.3, B4.4 in STATUS.md), about 1 min.
Top: the force law G_eff(k)/G today for the MOG weak-field limit with Moffat & Rahvar 2013's galaxy fit (alpha = 8.89,
mu = 0.042 kpc^-1; MNRAS 436, 1439, abstract and Sec. 4.1) and for linearised Hu-Sawicki f(R) with its scale-factor-
dependent scalaron mass (|f_R0| = 1e-5, 1e-6). MOG's Compton wavelength (24 kpc) is far below a PM cell, so on PM scales
it is just G -> (1 + alpha) G; its own cosmology is not modelled here, so it is not simulated.
Bottom: P(k)/P_GR at z = 0 from paired PM runs (128^3, 512 Mpc/h) for the two f(R) cases, against linear theory.
Writes 09_modified_gravity.png."""
import matplotlib
matplotlib.use("Agg")
import numpy as np
import cosmosims as cs
from cosmosims.modified_gravity import g_eff, linear_growth
from cosmosims.plotting import log_ticks, subplots

cosmo = cs.Cosmology()
H = cosmo.h
mog = ("yukawa", 8.89, 0.042 * 1000 / H)  # mu = 0.042 kpc^-1 = 42 Mpc^-1 = 42 / h h/Mpc (physical)
fig, (a1, a2) = subplots(2, 1, height=3.8)
k = np.geomspace(0.01, 10, 300)
a1.semilogx(k, g_eff(cosmo, mog, k, 1.0), color="C0", label="MOG weak field (Moffat & Rahvar 2013)")
COL = {1e-5: "C1", 1e-6: "C2"}
for fr0 in (1e-5, 1e-6):
    a1.semilogx(k, g_eff(cosmo, ("hs", fr0), k, 1.0), color=COL[fr0], label=f"Hu-Sawicki, linear, |f_R0| = {fr0:g}")
a1.set_yscale("log"); a1.set_ylabel("G_eff / G today"); a1.legend(fontsize=10); log_ticks(a1)
a1.set_title("MOG: 9.9 G on all PM scales. f(R): up to 4/3 G")
kw = dict(n=128, box=512, seed=1, steps=150)
gr = cs.Gravity(cosmo, **kw).run_to(z=0).power_spectrum()
for fr0 in (1e-5, 1e-6):
    ps = cs.Gravity(cosmo, mg=("hs", fr0), **kw).run_to(z=0).power_spectrum()
    line, = a2.semilogx(ps.k, ps.P / gr.P, color=COL[fr0], label=f"PM, |f_R0| = {fr0:g}")
    lin = (np.array(linear_growth(cosmo, ("hs", fr0), ps.k, 0.02, 1.0)) /
           np.array(linear_growth(cosmo, ("yukawa", 0.0, 1.0), ps.k, 0.02, 1.0))) ** 2
    a2.semilogx(ps.k, lin, "--", color=line.get_color(), label=f"linear theory, |f_R0| = {fr0:g}")
    print(f"|f_R0| = {fr0:g}: P/P_GR at k = 0.1: {np.interp(0.1, ps.k, ps.P / gr.P):.3f}, at k = 0.5: {np.interp(0.5, ps.k, ps.P / gr.P):.3f}")
a2.set_xlim(0.01, 1); a2.set_xlabel("k [h/Mpc]"); a2.set_ylabel("P / P_GR at z = 0"); a2.legend(fontsize=10, ncol=2); log_ticks(a2)
a2.set_title("f(R) raises small-scale power; PM matches linear theory at k < 0.05")
fig.savefig("09_modified_gravity.png")
print("wrote 09_modified_gravity.png")
