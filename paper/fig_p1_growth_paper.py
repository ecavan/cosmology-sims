"""Paper-one growth figure (paper version of fig_p1_growth3). Left: f sigma8(z), the 18 Gold-2017 points as published,
and the best fits to BAO + SN + CMB + f sigma8 of LCDM, w0wa, the minimal RVM and the flipped RVM (switches fixed at
z1 = 1.22, z2 = 2.16; homogeneous exchange, velocity growth rate), plus the flipped RVM's density growth rate at the same
parameters (dashed). Right: nu posterior of the flipped RVM at fixed switches without growth data, and with f sigma8
using the velocity and the density rate. Curves use exactly the likelihood's inputs (captured from likelihoods.fit's
own call). Okabe-Ito colours, each line also distinguished by style. Reads p1_results/*.json and out/chain_p1_*.npy.
Writes fig_p1_growth_paper.pdf/.png and fig_p1_growth_paper.csv."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import cosmology_sims.likelihoods.fit  # noqa: F401
from cosmology_sims.likelihoods import fsigma8 as FS

F = sys.modules["cosmology_sims.likelihoods.fit"]
HERE = Path(__file__).parent
RES = HERE / "p1_results"
ALL = "bao+sn+cmb+fsigma8"
OI = {"black": "#000000", "orange": "#E69F00", "sky": "#56B4E9", "green": "#009E73", "blue": "#0072B2",
      "vermillion": "#D55E00", "purple": "#CC79A7", "grey": "#7F7F7F"}
z_data, fs8_data, icov, omf = FS.gold2017()
err = np.sqrt(np.diag(np.linalg.inv(icov)))


def load(tag):
    return json.loads((RES / f"{tag}.json").read_text())


def curve(model, p, rate):
    got = {}
    orig = FS.chi2_fs8
    FS.chi2_fs8 = lambda e, om0, s8, matter=None, g_eff=None, **kw: got.update(e=e, om0=om0, s8=s8, matter=matter,
                                                                               kw=kw) or 0.0
    try:
        F._builtin_model(model, p, {"fsigma8"}, None, "homogeneous", rate)
    finally:
        FS.chi2_fs8 = orig
    return FS.growth_fs8(got["e"], got["om0"], got["s8"], zz, got["matter"], **got["kw"])


def best(tag):
    r = load(tag)
    return {**r.get("fixed", {}), **{k: v for k, v in r["best"].items() if k not in ("Omega_m", "H0", "S8")}}


plt.rcParams.update({"font.size": 10, "mathtext.fontset": "cm", "font.family": "serif", "legend.frameon": False})
rows = []
zz = np.unique(np.concatenate([np.linspace(0.0, 2.0, 401), [1.2199, 1.2201]]))
fig, ax = plt.subplots(1, 2, figsize=(9.6, 3.9))
lines = [("lcdm", f"lcdm_{ALL}", "velocity", r"$\Lambda$CDM", OI["black"], "-", 1.4),
         ("cpl", f"cpl_{ALL}", "velocity", r"$w_0w_a$CDM", OI["green"], (0, (6, 2)), 1.4),
         ("rvm", f"rvm_{ALL}_homogeneous_velocity", "velocity", r"minimal RVM", OI["blue"], (0, (1, 1.5)), 1.8),
         ("flipped", f"flipped_fixed_{ALL}_homogeneous_velocity", "velocity", r"flipped RVM", OI["vermillion"], "-", 2.0),
         ("flipped", f"flipped_fixed_{ALL}_homogeneous_velocity", "density",
          r"flipped RVM, density rate $f_\delta$", OI["vermillion"], (0, (3, 2, 1, 2)), 1.2)]
for model, tag, rate, label, color, ls, lw in lines:
    y = curve(model, best(tag), rate)
    ax[0].plot(zz, y, color=color, ls=ls, lw=lw, label=label)
    rows += [[label, rate, z, v, "", ""] for z, v in zip(zz, y)]
ax[0].errorbar(z_data, fs8_data, yerr=err, fmt="o", color=OI["grey"], mfc="white", ms=4, capsize=2, lw=1,
               label="Gold-2017")
rows += [["Gold-2017", "data", z, v, e, o] for z, v, e, o in zip(z_data, fs8_data, err, omf)]
ax[0].set_xlabel(r"$z$"); ax[0].set_ylabel(r"$f\sigma_8(z)$")
ax[0].set_xlim(0, 2); ax[0].set_ylim(0.18, 0.86)
ax[0].legend(fontsize=8, loc="upper center", ncol=2, handlelength=2.6, columnspacing=1.2)

tags = [("flipped_fixed_bao+sn+cmb_homogeneous", r"BAO + SN + CMB", OI["grey"], "-", 1.4),
        (f"flipped_fixed_{ALL}_homogeneous_velocity", r"$+\,f\sigma_8$, velocity rate $f_\theta$", OI["vermillion"], "-", 2.0),
        (f"flipped_fixed_{ALL}_homogeneous", r"$+\,f\sigma_8$, density rate $f_\delta$", OI["sky"], (0, (3, 2, 1, 2)), 1.4)]
chains = {t: np.load(HERE / "out" / f"chain_p1_{t}.npy")[:, list(load(t)["posterior"]).index("nu_f")] for t, *_ in tags}
lo, hi = np.percentile(np.concatenate(list(chains.values())), [0.05, 99.95])
bins = np.linspace(min(lo, 0.0), hi, 61)
for t, label, color, ls, lw in tags:
    h, e = np.histogram(chains[t], bins=bins, density=True)
    c = 0.5 * (e[1:] + e[:-1])
    ax[1].plot(c, h, color=color, ls=ls, lw=lw, drawstyle="steps-mid", label=label)
    rows += [[label, "nu_density", x, y, "", ""] for x, y in zip(c, h)]
ax[1].axvline(0, color=OI["grey"], lw=0.6)
ax[1].set_xlabel(r"$\nu$"); ax[1].set_ylabel(r"$P(\nu)$")
ax[1].legend(fontsize=8, loc="upper right")
fig.tight_layout()
for ext in ("pdf", "png"):
    fig.savefig(HERE / f"fig_p1_growth_paper.{ext}", dpi=300)
with open(HERE / "fig_p1_growth_paper.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["series", "kind", "x", "y", "err", "om_fid"])
    w.writerows(rows)
print("wrote fig_p1_growth_paper.pdf/.png/.csv")
