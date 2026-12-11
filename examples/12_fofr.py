"""Hu-Sawicki f(R) (test B7.2 in STATUS.md): P_fR / P_GR at z = 0 for |f_R0| = 1e-5 (F5) from the B7.2 run (paired PM
runs, 256^3 particles in a 512 Mpc/h box, seed 1), against the e-MANTIS emulator (Saez-Casares, Rasera & Li 2024,
MNRAS, doi:10.1093/mnras/stad3343) where the `emantis` package is installed. The run takes about 19 min, so the example
reads its spectra from validation/v2/b7_2_emantis_pk.csv (written by validation/v2/b7_2_emantis.py, which reruns it).
Writes 12_fofr.png."""
import matplotlib
matplotlib.use("Agg")
import importlib.util
from pathlib import Path
import numpy as np
import cosmology_sims as cs
from cosmology_sims.plotting import log_ticks, subplots

FR0 = 1e-5
csv = Path(__file__).resolve().parents[1] / "validation" / "v2" / "b7_2_emantis_pk.csv"
k, p_gr, p_fr = np.loadtxt(csv, delimiter=",", unpack=True)
cosmo = cs.Cosmology()
sel = (k > 0) & (k <= 1.0)
fig, ax = subplots(height=4.8)
ax.semilogx(k[sel], p_fr[sel] / p_gr[sel] - 1, color="C1", label="PM, 256^3 in 512 Mpc/h (B7.2 run)")
title = "Screened f(R), |f_R0| = 1e-5, z = 0"
if importlib.util.find_spec("emantis"):
    from emantis import FofrBoost
    emu = FofrBoost(verbose=False)
    ke = k[(k >= emu.kbins.min()) & (k <= 1.0)]
    b = np.asarray(emu.predict_boost(cosmo.omega_m, cosmo.sigma8, -np.log10(FR0), 1.0, k=ke))
    ax.semilogx(ke, b - 1, "--", color="C1", label="e-MANTIS 1.4")
    m = ke <= 0.5
    ratio = np.interp(ke[m], k, p_fr / p_gr) / b[m]
    worst = np.max(np.abs(ratio - 1))
    ax.axvline(0.5, color="0.6", lw=0.8)
    title += f"\nPM within {100 * worst:.1f} % of e-MANTIS for k <= 0.5 h/Mpc (B7.2 mark: 2 %)"
    print(f"worst |PM / e-MANTIS - 1| for {ke.min():.4f} <= k <= 0.5: {worst:.4f}")
ax.set_xlabel("k [h/Mpc]"); ax.set_ylabel("P_f(R) / P_GR - 1 at z = 0")
log_ticks(ax); ax.legend(fontsize=10)
ax.set_title(title)
fig.savefig("12_fofr.png")
print("wrote 12_fofr.png")
