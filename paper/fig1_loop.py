"""Fig 1: the cosmology-sims loop, model -> growth -> simulation -> observables -> fit, with the function under each box.
Writes fig1_loop.pdf, fig1_loop.png and fig1_loop.csv (the boxes and their functions)."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
# embedded TrueType (Type 42) fonts, not Type 3; STIX math so Greek letters extract as text
plt.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42, "mathtext.fontset": "stix"})
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

import cosmology_sims as cs
import cosmology_sims.likelihoods as L

HERE = Path(__file__).parent
BOXES = [  # (title, functions)
    ("model", ["cs.Cosmology(E=..., V=...)", "Gravity(mg=...)", "cosmology-sims new"]),
    ("growth", ["cs.growth(cosmo, mg=...)", "D(k, z), f, f σ8"]),
    ("simulation", ["cs.Gravity(...).run_to(z)", "FofRGravity, NDGPGravity", "cs.Symmetron"]),
    ("observables", ["sim.power_spectrum()", "cs.find_halos, cs.find_voids", "cs.rsd_multipoles"]),
    ("fit", ["likelihoods.fit(model,", "data=[bao, sn, cmb,", "fsigma8])"]),
]
# every function named in the figure must exist in the installed package
for name in ("Cosmology", "growth", "Gravity", "FofRGravity", "NDGPGravity", "Symmetron", "find_halos", "find_voids",
             "rsd_multipoles"):
    assert hasattr(cs, name), name
assert hasattr(L, "fit")

fig, ax = plt.subplots(figsize=(11, 3.4))
ax.set_xlim(0, 11); ax.set_ylim(0, 3.4); ax.axis("off")
w, h, y0, gap = 1.9, 1.55, 1.25, 0.25
xs = [0.2 + i * (w + gap) for i in range(len(BOXES))]
for x, (title, funcs) in zip(xs, BOXES):
    ax.add_patch(FancyBboxPatch((x, y0), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc="#eef3fb", ec="#2b5c9e",
                                lw=1.4))
    ax.text(x + w / 2, y0 + h - 0.28, title, ha="center", va="center", fontsize=13, weight="bold", color="#1d3f6e")
    for j, f in enumerate(funcs):
        ax.text(x + w / 2, y0 + h - 0.62 - 0.27 * j, f, ha="center", va="center", fontsize=7.6, family="monospace")
for x in xs[:-1]:
    ax.add_patch(FancyArrowPatch((x + w + 0.02, y0 + h / 2), (x + w + gap - 0.02, y0 + h / 2), arrowstyle="-|>",
                                 mutation_scale=14, lw=1.4, color="#333333"))
# fit -> model: the loop closes (best fit back into a model)
ax.add_patch(FancyArrowPatch((xs[-1] + w / 2, y0 - 0.02), (xs[0] + w / 2, y0 - 0.02), connectionstyle="arc3,rad=-0.12",
                             arrowstyle="-|>", mutation_scale=14, lw=1.2, color="#777777", ls="--"))
ax.text((xs[0] + xs[-1] + w) / 2, 0.22, "best fit and Δχ², AIC, BIC vs ΛCDM back to the model (cosmology-sims report)",
        ha="center", fontsize=8.5, color="#555555")
fig.tight_layout()
for ext in ("pdf", "png"):
    fig.savefig(HERE / f"fig1_loop.{ext}", dpi=200)
with open(HERE / "fig1_loop.csv", "w", newline="") as fh:
    wr = csv.writer(fh); wr.writerow(["step", "box", "functions"])
    for i, (t, fs) in enumerate(BOXES, 1):
        wr.writerow([i, t, " | ".join(s.strip() for s in fs)])
print("wrote fig1_loop.pdf/.png/.csv")
