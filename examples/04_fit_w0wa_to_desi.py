"""Fit w0wa (CPL) and LCDM to DESI DR2 BAO + Pantheon+ + the compressed CMB prior, then a short emcee run
(about 2 min; downloads the public data once, about 30 MB, to $COSMOSIMS_DATA or ~/.cache/cosmosims/data).
Writes 04_fit_w0wa_to_desi.png: the w0-wa posterior samples and the best-fit w(z)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from cosmosims import likelihoods as L

L.fetch_all()
d = L.load_data("pantheon+")
x_l, chi_l = L.best_fit("lcdm", d, restarts=1)
x_c, chi_c = L.best_fit("cpl", d, restarts=1)
print(f"LCDM chi2 = {chi_l:.2f}; w0wa chi2 = {chi_c:.2f} (w0 = {x_c[3]:.3f}, wa = {x_c[4]:.3f}); "
      f"delta chi2 = {chi_l - chi_c:.2f}")
chain, _, _ = L.sample("cpl", d, nwalkers=16, nsteps=400, burn=150, start=x_c)
fig, ax = plt.subplots(1, 2, figsize=(10, 4))
ax[0].plot(chain[:, 3], chain[:, 4], ",", alpha=0.3)
ax[0].plot(x_c[3], x_c[4], "r*", ms=10, label="best fit")
ax[0].axvline(-1, color="k", lw=0.5); ax[0].axhline(0, color="k", lw=0.5)
ax[0].set_xlabel("w0"); ax[0].set_ylabel("wa"); ax[0].legend()
z = np.linspace(0, 2.5, 200)
ax[1].plot(z, x_c[3] + x_c[4] * z / (1 + z), label="best-fit w0wa")
ax[1].axhline(-1, color="k", ls="--", lw=0.8, label="LCDM")
ax[1].set_xlabel("z"); ax[1].set_ylabel("w(z)"); ax[1].legend()
fig.savefig("04_fit_w0wa_to_desi.png", dpi=120, bbox_inches="tight")
print(f"w0 = {chain[:, 3].mean():.3f} +- {chain[:, 3].std():.3f}, wa = {chain[:, 4].mean():.3f} +- {chain[:, 4].std():.3f} "
      f"(short chain: indicative only)")
print("wrote 04_fit_w0wa_to_desi.png")
