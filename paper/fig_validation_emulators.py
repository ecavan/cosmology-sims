"""Validation overlay: P/P_GR at z = 0 from cosmology-sims against emulators, from the reruns of B7.2 and B8.3
(fig_validation_emulators_run.py -> validation_emulators.csv). Left: screened Hu-Sawicki f(R), |f_R0| = 1e-5, against
e-MANTIS 1.4.0. Right: nDGP with Vainshtein screening, r_c H0 = 1, against nDGPemu 1.0.1. Upper panels: the ratio;
lower panels: 100 (sim / emulator - 1), with the +-2 % band and k = 0.5 h/Mpc marked. The emulator is drawn over its own
k range. Fonts: pdf.fonttype 42, mathtext stix. Box 512 Mpc/h, 256^3 particles, seed 1 (one realisation; the GR run shares its initial conditions), 100 PM
steps from a = 0.02. Writes fig_validation_emulators.pdf/.png/.csv."""
import csv
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
OI = {"black": "#000000", "orange": "#E69F00", "blue": "#0072B2", "vermillion": "#D55E00", "grey": "#7F7F7F"}
rows = list(csv.DictReader(open(HERE / "validation_emulators.csv")))
plt.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42, "mathtext.fontset": "stix", "font.family": "STIXGeneral",
                     "font.size": 10, "legend.frameon": False})
fig, ax = plt.subplots(2, 2, figsize=(9.6, 5.2), sharex="col", gridspec_kw={"height_ratios": [2.2, 1]},
                       layout="constrained")
out = []
for j, (test, mg, emu_name, label) in enumerate([
        ("B7.2", r"$f(R)$, $|f_{R0}| = 10^{-5}$", "e-MANTIS", r"$P_{f(R)}/P_{\rm GR}$"),
        ("B8.3", r"nDGP, $r_c H_0 = 1$", "nDGPemu", r"$P_{\rm nDGP}/P_{\rm GR}$")]):
    r = [x for x in rows if x["test"] == test]
    k = np.array([float(x["k_hMpc"]) for x in r])
    ratio = np.array([float(x["P_MG_over_P_GR"]) for x in r])
    emu = np.array([float(x["emulator_boost"]) if x["emulator_boost"] else np.nan for x in r])
    keep = k <= 1.5
    has = np.isfinite(emu)
    ax[0, j].plot(k[keep], ratio[keep], "-", color=OI["vermillion"], lw=1.6, label=f"cosmology-sims, {mg}")
    ax[0, j].plot(k[has], emu[has], "--", color=OI["blue"], lw=1.6, label=emu_name)
    ax[0, j].axhline(1, color=OI["grey"], lw=0.6)
    ax[0, j].set_ylabel(label)
    ax[0, j].legend(fontsize=8, loc="upper left")
    d = 100 * (ratio[has] / emu[has] - 1)
    ax[1, j].plot(k[has], d, "-", color=OI["black"], lw=1.2, marker="o", ms=2)
    ax[1, j].axhspan(-2, 2, color=OI["orange"], alpha=0.18, lw=0)
    for s in (-2, 2):
        ax[1, j].axhline(s, color=OI["orange"], ls=":", lw=1)
    ax[1, j].axvline(0.5, color=OI["grey"], ls="-.", lw=0.8)
    ax[1, j].set_xlabel(r"$k\ [h\,{\rm Mpc}^{-1}]$")
    ax[1, j].set_ylabel(r"$100\,(P/P_{\rm emu}-1)$")
    ax[1, j].set_xscale("log")
    ax[1, j].set_ylim(-4, 4)
    sel = has & (k <= 0.5)
    worst = float(np.max(np.abs(ratio[sel] / emu[sel] - 1)))
    kw = float(k[sel][np.argmax(np.abs(ratio[sel] / emu[sel] - 1))])
    print(f"{test}: max |sim/emu - 1| for {k[sel].min():.4f} <= k <= 0.5 = {100 * worst:.2f} % at k = {kw:.3f} "
          f"({sel.sum()} shells; one seed)")
    out += [[test, f"{kk:.6g}", f"{rr:.6g}", f"{ee:.6g}" if np.isfinite(ee) else "",
             f"{100 * (rr / ee - 1):.4f}" if np.isfinite(ee) else ""] for kk, rr, ee in zip(k[keep], ratio[keep], emu[keep])]
fig.align_ylabels(ax[:, 0]); fig.align_ylabels(ax[:, 1])
for ext in ("pdf", "png"):
    fig.savefig(HERE / f"fig_validation_emulators.{ext}", dpi=300)
with open(HERE / "fig_validation_emulators.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["test", "k_hMpc", "P_MG_over_P_GR", "emulator", "percent_difference"])
    w.writerows(out)
