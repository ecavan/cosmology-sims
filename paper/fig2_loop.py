"""Fig 2: the loop for one model, w0 = -0.85, wa = -0.6 (CPL), against LCDM with the same Omega_m = 0.315, h = 0.674.
Both models have the same primordial amplitude: LCDM sigma8 = 0.811 and the w0wa sigma8 scaled by the ratio of linear
growth from z = 50 to today (cs.growth), = 0.81565.
(a) H(z) / H_LCDM(z) (cs.Cosmology.E).
(b) f sigma8(z) (cs.growth(...).fsigma8, f at k = 0.1 h/Mpc), with the Gold-2017 points the package ships.
(c) P(k) ratio at z = 0 from PM-200 runs, 256^3 in a 512 Mpc/h box, seeds 1-3 (same seed for both): mean +- SE; the
    linear expectation (sigma8 ratio)^2.
(d) posterior in (w0, wa) from likelihoods.fit("cpl", data=["bao", "sn"]) (default SN set Pantheon+), emcee chain from
    item F (f_likelihood.py; out/chain_cpl_bao+sn.npy): 68 and 95 % regions.
Writes fig2_loop.pdf/.png and fig2_loop.csv (columns: panel, x, y, y_se, n)."""
import csv
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
# embedded TrueType (Type 42) fonts, not Type 3; STIX math so Greek letters extract as text
plt.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42, "mathtext.fontset": "stix"})

import cosmology_sims as cs
from cosmology_sims.likelihoods.fsigma8 import gold2017

HERE = Path(__file__).parent
R = HERE / "out" / "runs"
W0, WA, S8L = -0.85, -0.6, 0.811
lcdm = cs.Cosmology(sigma8=S8L)
g0 = cs.growth(cs.Cosmology(model="cpl", w0=W0, wa=WA), k=0.1, z=[0, 50]).D[0, 1]
gl = cs.growth(lcdm, k=0.1, z=[0, 50]).D[0, 1]
S8C = S8L * gl / g0
cpl = cs.Cosmology(model="cpl", w0=W0, wa=WA, sigma8=S8C)
rows = []
fig, ax = plt.subplots(2, 2, figsize=(9.5, 7.2))

# (a) H(z) ratio
z = np.linspace(0, 3, 121)
hr = cpl.E(z) / lcdm.E(z)
ax[0, 0].plot(z, hr, "C3")
ax[0, 0].axhline(1, color="0.5", lw=0.8)
ax[0, 0].set_xlabel("z"); ax[0, 0].set_ylabel(r"$H(z)/H_{\Lambda\rm CDM}(z)$")
ax[0, 0].set_title(r"(a) expansion, $w_0=-0.85$, $w_a=-0.6$", fontsize=10)
rows += [["a_H_ratio", float(a), float(b), "", ""] for a, b in zip(z[::10], hr[::10])]

# (b) f sigma8(z)
zz = np.linspace(0, 2, 41)
fl, fc = cs.growth(lcdm, k=0.1, z=zz).fsigma8, cs.growth(cpl, k=0.1, z=zz).fsigma8
zd, fd, icov, _ = gold2017()
ed = np.sqrt(np.diag(np.linalg.inv(icov)))
ax[0, 1].errorbar(zd, fd, yerr=ed, fmt="o", ms=3, color="0.4", capsize=2, label="Gold-2017 (18 points)")
ax[0, 1].plot(zz, fl, "k", label=r"$\Lambda$CDM")
ax[0, 1].plot(zz, fc, "C3", label="w0wa")
ax[0, 1].set_xlabel("z"); ax[0, 1].set_ylabel(r"$f\sigma_8(z)$"); ax[0, 1].legend(fontsize=8)
ax[0, 1].set_title(r"(b) growth, same primordial amplitude", fontsize=10)
rows += [["b_fs8_lcdm", float(a), float(b), "", ""] for a, b in zip(zz[::4], fl[::4])]
rows += [["b_fs8_w0wa", float(a), float(b), "", ""] for a, b in zip(zz[::4], fc[::4])]

# (c) P(k) ratio from the simulations
rat, k = [], None
for s in (1, 2, 3):
    a, b = np.load(R / f"d_cpl_s{s}.npz"), np.load(R / f"d_lcdm_s{s}.npz")
    k = a["k"]; rat.append(a["P"] / b["P"])
rat = np.array(rat)
m, se = rat.mean(0), rat.std(0, ddof=1) / np.sqrt(len(rat))
sel = k <= np.pi * 256 / 512
ax[1, 0].plot(k[sel], m[sel], "C3", label="PM-200, 256³, 512 Mpc/h")
ax[1, 0].fill_between(k[sel], (m - se)[sel], (m + se)[sel], color="C3", alpha=0.25, lw=0, label="±1 SE (3 seeds)")
ax[1, 0].axhline((S8C / S8L) ** 2, color="k", ls="--", lw=1, label=r"linear: $(\sigma_8^{w_0w_a}/\sigma_8^{\Lambda})^2$")
ax[1, 0].set_xscale("log"); ax[1, 0].set_xlabel("k [h/Mpc]"); ax[1, 0].set_ylabel(r"$P_{w_0w_a}/P_{\Lambda\rm CDM}$, z = 0")
ax[1, 0].legend(fontsize=8); ax[1, 0].set_title("(c) simulation", fontsize=10)
for kq in (0.05, 0.1, 0.3, 1.0):
    per = np.array([np.interp(np.log(kq), np.log(k), r) for r in rat])
    rows.append(["c_Pk_ratio", kq, float(per.mean()), float(per.std(ddof=1) / np.sqrt(len(per))), len(per)])

# (d) posterior in (w0, wa)
ch = np.load(HERE / "out" / "chain_cpl_bao+sn.npy")
info = json.loads((HERE / "f_results" / "cpl_bao+sn.json").read_text())
w0, wa = ch[:, 3], ch[:, 4]
H, xe, ye = np.histogram2d(w0, wa, bins=60, range=[[-1.3, -0.4], [-2.5, 1.5]])
Hs = np.sort(H.ravel())[::-1]; c = np.cumsum(Hs) / Hs.sum()
lev = [Hs[np.searchsorted(c, q)] for q in (0.95, 0.68)]
xc, yc = 0.5 * (xe[1:] + xe[:-1]), 0.5 * (ye[1:] + ye[:-1])
ax[1, 1].contourf(xc, yc, H.T, levels=[lev[0], lev[1], H.max()], colors=["#9ecae1", "#3182bd"])
ax[1, 1].plot(-1, 0, "k+", ms=10, label=r"$\Lambda$CDM")
ax[1, 1].plot(W0, WA, "C3*", ms=10, label="the model of (a)-(c)")
ax[1, 1].set_xlabel(r"$w_0$"); ax[1, 1].set_ylabel(r"$w_a$"); ax[1, 1].legend(fontsize=8, loc="lower left")
ax[1, 1].set_title(f"(d) fit(cpl, bao+sn): {info['nwalkers']} walkers × {info['nsteps']} steps, "
                   f"N/τ ≥ {info['steps_over_tau_min']:.0f}", fontsize=9)
for n in ("w0", "wa"):
    p = info["posterior"][n]
    rows.append([f"d_posterior_{n}", "", p["mean"], p["sd"], info["n_samples"]])
fig.tight_layout()
for ext in ("pdf", "png"):
    fig.savefig(HERE / f"fig2_loop.{ext}", dpi=200)
with open(HERE / "fig2_loop.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["panel", "x", "y", "y_se_or_sd", "n"]); w.writerows(rows)
print(f"sigma8 w0wa = {S8C:.5f}; P ratio rows:", [r for r in rows if r[0] == "c_Pk_ratio"])
