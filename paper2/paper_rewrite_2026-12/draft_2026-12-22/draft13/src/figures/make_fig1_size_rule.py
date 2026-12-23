"""Figure 1 of paper 2: critical radius of a spherical void, from results/pod_2026-12-05/sizerule_tables.md.
Same drawing as paper_rewrite_2026-12-04/scripts/paper_figs.py; TrueType fonts in the PDF, equation number of draft 12.
    python make_fig1_size_rule.py [sizerule_tables.md]"""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
table = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parents[4] / "results/pod_2026-12-05/sizerule_tables.md"
plt.rcParams.update({"pdf.fonttype": 42, "font.size": 8, "axes.labelsize": 8.5, "legend.fontsize": 7, "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.7, "lines.linewidth": 1.1,
    "lines.markersize": 4, "legend.frameon": False, "savefig.bbox": "tight", "savefig.pad_inches": 0.03, "mathtext.fontset": "dejavusans"})
lines = table.read_text().splitlines()
i = next(k for k, l in enumerate(lines) if l.startswith("| ε₀ |")) + 2
rows = [[c.strip() for c in l.strip("|").split("|")] for l in lines[i:] if l.startswith("|")]
assert len(rows) == 6
fig, ax = plt.subplots(figsize=(3.4, 2.5))
for i, r in enumerate(rows):
    cont, latt, lo, hi = float(r[2]), float(r[3].split()[0]), float(r[4]), float(r[5])
    ax.plot([lo - latt, hi - latt], [i, i], color="0.72", lw=5, solid_capstyle="butt", label="empty to filled" if i == 0 else None)
    ax.plot(cont - latt, i, "o", color="#0072B2", label="Eq. (2)" if i == 0 else None)
ax.axvline(0, color="#D55E00", lw=1, label="lattice threshold")
ax.set_yticks(range(len(rows)), [f"{r[0]}, {r[1]}" for r in rows]); ax.set_ylabel(r"$\epsilon_0,\ \epsilon_{\rm out}$")
ax.set_xlabel("radius $-$ lattice threshold (sites)"); ax.invert_yaxis(); ax.set_xlim(-0.3, 0.4)
ax.legend(loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=3, handlelength=1.4, columnspacing=1.2)
fig.savefig(HERE / "fig1_size_rule.pdf"); fig.savefig(HERE / "fig1_size_rule.png", dpi=300)
