"""Fig 4: the symmetron on the simulated density. cs.Symmetron on a 256^3 PM run in a 256 Mpc/h box, L_C = 2 Mpc/h,
density smoothed with R_s = 2 Mpc/h, z_star = -0.3, run to z = -0.2 (run_sim.py d_symm). Left: the smoothed density
1 + delta on the same lattice, recovered from the field's eps = (a_*/a)^3 (1 + delta) - 1 (clamped at the cap 30).
Right: chi with walls (sign changes inside the broken region eps < 0) marked, drawn with the package's plot_walls.
Middle slice of the first axis. Writes fig4_symmetron.pdf/.png and fig4_symmetron.csv (the run's measure())."""
import csv
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
# embedded TrueType (Type 42) fonts, not Type 3; STIX math so Greek letters extract as text
plt.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42, "mathtext.fontset": "stix"})

from cosmology_sims.plotting import plot_slice, plot_walls

HERE = Path(__file__).parent
R = HERE / "out" / "runs"
d = np.load(R / "d_symm.npz")
info = json.loads((R / "d_symm.json").read_text())
chi, eps = d["chi_slice"][None], d["eps_slice"][None]   # (1, n, n): the helpers take the middle of the first axis
a = 1 / (1 + info["z"]); a_star = 1 / (1 + info["opt"]["z_star"])
one_plus_delta = (eps + 1) * (a / a_star) ** 3
box = info["box"]
fig, ax = plt.subplots(1, 2, figsize=(11, 4.8))
plot_slice(one_plus_delta, box, ax=ax[0], log=True, cmap="magma",
           title=f"log10(1 + δ), smoothed R_s = {info['opt']['smooth']:g} Mpc/h, z = {info['z']:.2f}")
plot_walls(chi, eps, box, ax=ax[1], title=f"χ and walls, L_C = {info['opt']['L_C']:g} Mpc/h, z = {info['z']:.2f}")
fig.tight_layout()
for ext in ("pdf", "png"):
    fig.savefig(HERE / f"fig4_symmetron.{ext}", dpi=200)
with open(HERE / "fig4_symmetron.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["quantity", "value"])
    w.writerows([[k, v] for k, v in info["measure"].items()])
    w.writerows([["z", info["z"]], ["wall_run_s", info["wall_run_s"]], ["maxrss_bytes", info["maxrss_bytes"]]])
print(json.dumps(info["measure"], indent=1))
