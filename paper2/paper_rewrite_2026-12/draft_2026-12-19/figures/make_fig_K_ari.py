"""Figure K (FIGURE_NOTES.md round 14): ARI skill against the noise blocks, every landscape one point.
r256ae/C28 (seeds 301-304) and C29 (307-312), b.<predictor>.ari_skill.   python make_fig_K_ari.py -> fig_K_ari.pdf/.png"""
import glob, json, os
import style as S
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

P = [("flood", "#0072B2", "flood fill"), ("mode", "#D55E00", "mode partition"), ("B1", "#009E73", "B1"), ("B2", "#CC79A7", "B2")]
rows = [(c, json.load(open(f))) for c in ("C28", "C29") for f in sorted(glob.glob(os.path.join(S.P2, f"results/pm_recipe/r256ae/{c}/c28_*.json")))]
assert len(rows) == 40
fig, ax = plt.subplots(figsize=(7.1, 2.9)); fig.subplots_adjust(left=0.075, right=0.99, bottom=0.12, top=0.86)
for i, s in enumerate("SCAL"):
    seeds = sorted(d["lseed"] for c, d in rows if d["setting"] == s)
    assert seeds == [301, 302, 303, 304, 307, 308, 309, 310, 311, 312]
    for j, (k, col, _) in enumerate(P):
        out = []
        for c, d in rows:
            if d["setting"] != s: continue
            x = i + (j - 1.5) * 0.21 + (seeds.index(d["lseed"]) - 4.5) * 0.015; y = d["b"][k]["ari_skill"]; out.append(f"{d['lseed']}:{y:.4f}")
            ax.plot(x, y, "o" if c == "C28" else "D", ms=3.6 if c == "C28" else 3.4, mew=0.8, mec=col, mfc=col if c == "C28" else "white")
        print(s, k, " ".join(out))
    if i: ax.axvline(i - 0.5, color="#BBBBBB", lw=0.5)
ax.axhline(0, color="k", lw=0.5); ax.set_xlim(-0.5, 3.5); ax.set_xticks(range(4)); ax.set_xticklabels([f"setting {s}" for s in "SCAL"])
ax.tick_params(axis="x", length=0); ax.set_ylabel("ARI skill against blocks")
h = [Line2D([], [], ls="", marker="s", ms=5, color=c, label=n) for _, c, n in P] + [
     Line2D([], [], ls="", marker="o", ms=4, color="k", label="seeds 301–304"), Line2D([], [], ls="", marker="D", ms=4, mec="k", mfc="white", label="seeds 307–312")]
fig.legend(handles=h, ncol=6, fontsize=7, frameon=False, loc="upper center", handletextpad=0.2, columnspacing=1.4)
S.save(fig, "fig_K_ari")
