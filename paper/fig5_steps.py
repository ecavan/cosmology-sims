"""Fig 5: P(k) error against step count. 128^3, box 256 Mpc/h, z = 0, seeds 1-3. Reference: PM with 400 steps, same seed.
For each method (PM, COLA) and step count (10, 20, 40, 80): max over k <= 0.5 h/Mpc of |P / P_ref - 1| per seed, then
mean +- SE over the 3 seeds. Writes fig5_steps.pdf/.png/.csv. Runs come from run_sim.py (stages/E.txt)."""
import csv
import json
from pathlib import Path

import numpy as np
import matplotlib
import matplotlib.ticker
matplotlib.use("Agg")
import matplotlib.pyplot as plt
# embedded TrueType (Type 42) fonts, not Type 3; STIX math so Greek letters extract as text
plt.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42, "mathtext.fontset": "stix"})

HERE = Path(__file__).parent
R = HERE / "out" / "runs"
SEEDS, STEPS, KMAX = (1, 2, 3), (10, 20, 40, 80), 0.5


def pk(tag):
    d = np.load(R / f"{tag}.npz")
    return d["k"], d["P"]


rows = []
fig, ax = plt.subplots(figsize=(5.2, 4.0))
for method, color in (("pm", "C0"), ("cola", "C3")):
    means, ses = [], []
    for st in STEPS:
        errs, walls = [], []
        for s in SEEDS:
            k, p = pk(f"e_{method}{st}_s{s}")
            kr, pr = pk(f"e_ref_s{s}")
            assert np.allclose(k, kr)
            sel = k <= KMAX
            errs.append(np.max(np.abs(p[sel] / pr[sel] - 1)))
            walls.append(json.loads((R / f"e_{method}{st}_s{s}.json").read_text())["wall_run_s"])
        errs = np.array(errs)
        m, se = errs.mean(), errs.std(ddof=1) / np.sqrt(len(errs))
        means.append(m); ses.append(se)
        rows.append([method, st, m, se, len(errs), *errs, np.mean(walls)])
    ax.errorbar(STEPS, means, yerr=ses, fmt="o-", color=color, capsize=3, label=method.upper())
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xticks(STEPS); ax.set_xticklabels([str(s) for s in STEPS])
ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
ax.axhline(0.01, color="0.6", ls=":", lw=1)
ax.set_xlabel("time steps"); ax.set_ylabel(r"max$_{k\leq0.5}\,|P/P_{\rm ref}-1|$")
ax.set_title(r"128$^3$, 256 Mpc/h, z = 0; reference PM-400 (3 seeds)", fontsize=9)
ax.legend()
fig.tight_layout()
for ext in ("pdf", "png"):
    fig.savefig(HERE / f"fig5_steps.{ext}", dpi=200)
with open(HERE / "fig5_steps.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["method", "steps", "max_err_mean", "max_err_se", "n_seeds", "err_s1", "err_s2", "err_s3",
                "wall_run_s_mean"])
    w.writerows(rows)
for r in rows:
    print(f"{r[0]:4s} {r[1]:3d} steps: max|dP/P| = {r[2]:.4f} +- {r[3]:.4f} (n = {r[4]}), wall {r[-1]:.1f} s")
