"""Paper-one growth test, part 3 figure (velocity growth rate). Left: f sigma8(z) at the best fits to BAO + SN + CMB +
f sigma8 of LCDM, w0wa (cpl), RVM and the flipped RVM (switches fixed at z1 = 1.22, z2 = 2.16), homogeneous exchange,
fitted with the velocity rate f_theta = f_delta + psi (solid; continuous across the switches). Dashed: the density rate
f_delta = dlnD/dlna at the same parameters (it jumps at the switches). The 18 Gold-2017 points as published (the
likelihood multiplies each model value by that point's H d_A fiducial ratio; ratios in the CSV). Curves use exactly the
likelihood's inputs, captured from likelihoods.fit's own call.
Right: nu posterior of the flipped RVM (fixed switches) from BAO + SN + CMB, and with f sigma8 (velocity rate, solid;
density rate from Part 2, dashed).
Reads p1_results/*.json and out/chain_p1_*.npy. Writes fig_p1_growth3.pdf/.png/.csv."""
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


def load(tag):
    return json.loads((RES / f"{tag}.json").read_text())


def curve(model, p, g, z, rate="velocity"):
    got = {}
    orig = FS.chi2_fs8
    FS.chi2_fs8 = lambda e, om0, s8, matter=None, g_eff=None, **kw: got.update(e=e, om0=om0, s8=s8, matter=matter,
                                                                               kw=kw) or 0.0
    try:
        F._builtin_model(model, p, {"fsigma8"}, None, g, rate)
    finally:
        FS.chi2_fs8 = orig
    fs8 = FS.growth_fs8(got["e"], got["om0"], got["s8"], z, got["matter"], **got["kw"])
    fid = [lambda zz, o=o: np.sqrt(o * (1 + zz) ** 3 + 1 - o) for o in omf]
    ratio = FS._hda(got["e"], z_data) / np.array([FS._hda(f, np.array([zi]))[0] for f, zi in zip(fid, z_data)])
    return fs8, ratio


rows = []
zz = np.unique(np.concatenate([np.linspace(0.0, 2.0, 201), [1.2199, 1.2201]]))
fig, ax = plt.subplots(1, 2, figsize=(11, 4.4))
for model, tag, label, color in [
        ("lcdm", f"lcdm_{ALL}", "ΛCDM", "k"),
        ("cpl", f"cpl_{ALL}", "w0wa", "C2"),
        ("rvm", f"rvm_{ALL}_homogeneous_velocity", "RVM", "C0"),
        ("flipped", f"flipped_fixed_{ALL}_homogeneous_velocity", "flipped RVM (1.22, 2.16)", "C3")]:
    r = load(tag)
    p = {**r.get("fixed", {}), **{k: v for k, v in r["best"].items() if k not in ("Omega_m", "H0", "S8")}}
    fs8, ratio = curve(model, p, "homogeneous", zz)
    extra = f", ν = {p['nu_f']:.4f}" if "nu_f" in p else ""
    ax[0].plot(zz, fs8, "-", color=color,
               label=f"{label}{extra}, σ8 = {p['sigma8']:.3f}, χ²_fσ8 = {r['parts']['fsigma8']:.2f}")
    rows += [["curve_velocity", label, z, v, "", ""] for z, v in zip(zz, fs8)]
    rows += [["fid_ratio", label, z, v, "", ""] for z, v in zip(z_data, ratio)]
    if model in ("rvm", "flipped"):
        fd, _ = curve(model, p, "homogeneous", zz, "density")
        ax[0].plot(zz, fd, "--", color=color, lw=1, label=f"{label}: density rate, same parameters")
        rows += [["curve_density", label, z, v, "", ""] for z, v in zip(zz, fd)]
ax[0].errorbar(z_data, fs8_data, yerr=err, fmt="o", color="0.4", ms=4, capsize=2, label="Gold-2017 (18 points)")
rows += [["data", "Gold-2017", z, v, e, o] for z, v, e, o in zip(z_data, fs8_data, err, omf)]
ax[0].set_xlabel("z"); ax[0].set_ylabel(r"$f\sigma_8(z)$")
ax[0].set_title("best fits to BAO + SN + CMB + fσ8; solid: velocity rate (fitted), dashed: density rate", fontsize=8)
ax[0].legend(fontsize=6.5)

tags = [("flipped_fixed_bao+sn+cmb_homogeneous", "BAO + SN + CMB", "0.3", "-"),
        (f"flipped_fixed_{ALL}_homogeneous_velocity", "+ fσ8, velocity rate", "C3", "-"),
        (f"flipped_fixed_{ALL}_homogeneous", "+ fσ8, density rate (Part 2)", "C3", "--")]
chains = {}
for tag, *_ in tags:
    r = load(tag)
    chains[tag] = np.load(HERE / "out" / f"chain_p1_{tag}.npy")[:, list(r["posterior"]).index("nu_f")]
lo, hi = np.percentile(np.concatenate(list(chains.values())), [0.05, 99.95])
bins = np.linspace(min(lo, 0.0), hi, 61)
for tag, label, color, ls in tags:
    q = load(tag)["posterior"]["nu_f"]
    h, e = np.histogram(chains[tag], bins=bins, density=True)
    c = 0.5 * (e[1:] + e[:-1])
    ax[1].plot(c, h, ls, color=color, drawstyle="steps-mid", label=f"{label}: ν = {q['mean']:.4f} ± {q['sd']:.4f}")
    rows += [["nu_density", label, x, y, "", ""] for x, y in zip(c, h)]
ax[1].axvline(0.029, color="0.5", ls=":", lw=1, label="ν = 0.029 (quoted)")
ax[1].set_xlabel("ν"); ax[1].set_ylabel("posterior density")
ax[1].set_title("flipped RVM, switches fixed at (1.22, 2.16); 32 × 8000, burn 1500", fontsize=9)
ax[1].legend(fontsize=7)
fig.tight_layout()
for ext in ("pdf", "png"):
    fig.savefig(HERE / f"fig_p1_growth3.{ext}", dpi=200)
with open(HERE / "fig_p1_growth3.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["kind", "series", "x", "y", "err", "om_fid"])
    w.writerows(rows)
print("wrote fig_p1_growth3.pdf/.png/.csv")
