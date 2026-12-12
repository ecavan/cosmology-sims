"""Paper-one growth figure. Left: f sigma8(z) at the best fits to BAO + SN + CMB + f sigma8 of RVM (homogeneous vacuum
decay, the default; and the local option) and LCDM, with the 18 Gold-2017 points as published (the likelihood
multiplies each model value by that point's H d_A fiducial ratio; the ratios are in the CSV). The curves are computed
with exactly the likelihood's inputs (E(z), Omega_m0, m(a), nu), captured from likelihoods.fit's own call.
Right: posterior of nu from BAO + SN + CMB without and with f sigma8 (both growth options).
Reads p1_results/*.json and out/chain_p1_*.npy (p1_growth_fit.py). Writes fig_p1_growth.pdf/.png/.csv."""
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
z_data, fs8_data, icov, omf = FS.gold2017()
err = np.sqrt(np.diag(np.linalg.inv(icov)))


def curve(model, best, rvm_growth, z):
    """f sigma8(z) and the fiducial ratios at the data points, with the inputs the likelihood used at `best`."""
    got = {}
    orig = FS.chi2_fs8
    FS.chi2_fs8 = lambda e, om0, s8, matter=None, g_eff=None, decay_nu=0.0, **kw: got.update(
        e=e, om0=om0, s8=s8, matter=matter, decay_nu=decay_nu) or 0.0
    try:
        F._builtin_model(model, best, {"fsigma8"}, None, rvm_growth, "density")   # Part 1 used the density rate
    finally:
        FS.chi2_fs8 = orig
    fs8 = FS.growth_fs8(got["e"], got["om0"], got["s8"], z, got["matter"], decay_nu=got["decay_nu"], growth_rate="density")
    fid = [lambda zz, o=o: np.sqrt(o * (1 + zz) ** 3 + 1 - o) for o in omf]
    ratio = FS._hda(got["e"], z_data) / np.array([FS._hda(f, np.array([zi]))[0] for f, zi in zip(fid, z_data)])
    return fs8, ratio


def load(tag):
    return json.loads((RES / f"{tag}.json").read_text())


rows = []
zz = np.linspace(0.0, 2.0, 81)
fig, ax = plt.subplots(1, 2, figsize=(11, 4.4))
fits = [("lcdm", f"lcdm_{ALL}", "homogeneous", "ΛCDM", "k", "-"),
        ("rvm", f"rvm_{ALL}_homogeneous", "homogeneous", "RVM, homogeneous decay", "C3", "-"),
        ("rvm", f"rvm_{ALL}_local", "local", "RVM, local decay (old)", "C0", "--")]
for model, tag, g, label, color, ls in fits:
    r = load(tag)
    best = {k: v for k, v in r["best"].items() if k not in ("Omega_m", "H0", "S8")}
    fs8, ratio = curve(model, best, g, zz)
    nu = f", ν = {best['nu']:.5f}" if "nu" in best else ""
    ax[0].plot(zz, fs8, ls, color=color, label=f"{label}{nu}, χ²_fσ8 = {r['parts']['fsigma8']:.2f}")
    rows += [["curve", label, z, v, "", ""] for z, v in zip(zz, fs8)]
    rows += [["fid_ratio", label, z, v, "", ""] for z, v in zip(z_data, ratio)]
ax[0].errorbar(z_data, fs8_data, yerr=err, fmt="o", color="0.4", ms=4, capsize=2, label="Gold-2017 (18 points)")
rows += [["data", "Gold-2017", z, v, e, o] for z, v, e, o in zip(z_data, fs8_data, err, omf)]
ax[0].set_xlabel("z"); ax[0].set_ylabel(r"$f\sigma_8(z)$")
ax[0].set_title("best fits to BAO + SN + CMB + fσ8", fontsize=9)
ax[0].legend(fontsize=7)

NU_TAGS = [("rvm_bao+sn+cmb_homogeneous", "BAO + SN + CMB", "0.3", "-"),
                              (f"rvm_{ALL}_homogeneous", "+ fσ8, homogeneous decay", "C3", "-"),
                              (f"rvm_{ALL}_local", "+ fσ8, local decay (old)", "C0", "--")]
chains = {}
for tag, *_ in NU_TAGS:
    r = load(tag)
    chains[tag] = np.load(HERE / "out" / f"chain_p1_{tag}.npy")[:, list(r["posterior"]).index("nu")]  # params first
lo, hi = np.percentile(np.concatenate(list(chains.values())), [0.05, 99.95])
bins = np.linspace(lo, hi, 61)
for tag, label, color, ls in NU_TAGS:
    p = load(tag)["posterior"]["nu"]
    h, e = np.histogram(chains[tag], bins=bins, density=True)
    c = 0.5 * (e[1:] + e[:-1])
    ax[1].plot(1e3 * c, h / 1e3, ls, color=color, drawstyle="steps-mid",
               label=f"{label}: 10³ν = {1e3 * p['mean']:.3f} ± {1e3 * p['sd']:.3f}")
    rows += [["nu_density", label, x, y, "", ""] for x, y in zip(c, h)]
ax[1].axvline(0, color="0.6", lw=0.8)
ax[1].set_xlabel("10³ ν"); ax[1].set_ylabel("posterior density (per unit 10³ν)")
ax[1].set_title("RVM: ν, 32 walkers × 8000 steps (burn 1500)", fontsize=9)
ax[1].legend(fontsize=7)
fig.tight_layout()
for ext in ("pdf", "png"):
    fig.savefig(HERE / f"fig_p1_growth.{ext}", dpi=200)
with open(HERE / "fig_p1_growth.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["kind", "series", "x", "y", "err", "om_fid"])
    w.writerows(rows)
print("wrote fig_p1_growth.pdf/.png/.csv")
