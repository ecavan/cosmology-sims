"""Fig 2: E(nu) = B/A - 1 (0.5 < k <= 1, z = 0) against nu for B1 and B2, round 7 (FIGURE_NOTES.md fig 2)."""
import numpy as np
from style import *

t = read("round7/scores.txt").split("## Readings")[0]      # the E(nu) table only
n = int(one(r"## E\(nu\).*\(n (\d+)\)", t))
rows = re.findall(r"\| ([+-]0\.\d\d) \| " + MS + r" % \| " + MS + r" % \|", t)
assert len(rows) == 4, rows
E = {"B1": {}, "B2": {}}
for nu, m1, s1, m2, s2 in rows:
    E["B1"][float(nu)], E["B2"][float(nu)] = (float(m1), float(s1)), (float(m2), float(s2))
for v in E:
    for nu in sorted(E[v]):
        show(f"E({v}) nu {nu:+.2f}", *E[v][nu], n, " %")
assert E["B1"][-0.05] == E["B2"][-0.05]

fig, ax = plt.subplots(figsize=(W, 2.6))
ax.axhline(0, color=REF, lw=0.5); ax.axvline(0, color=REF, lw=0.5)
x = np.array([-0.05, 0.05])
for v, kw in (("B2", dict(mfc="none", ms=6.5, mew=0.9)), ("B1", dict(ms=4))):
    nus = sorted(E[v])
    ax.plot(x, E[v][0.05][0] * x / 0.05, "--", color=VAR[v]["color"], lw=0.7)
    ax.errorbar(nus, [E[v][u][0] for u in nus], yerr=[E[v][u][1] for u in nus], fmt=VAR[v]["marker"],
                color=VAR[v]["color"], lw=0.8, capsize=2, label=v, **kw)
ax.annotate("B1 = B2 (bitwise)", (-0.05, E["B1"][-0.05][0]), xytext=(-0.043, -9.5), fontsize=7,
            arrowprops=dict(arrowstyle="-", color=REF, lw=0.5))
ax.plot([], [], "--", color=REF, lw=0.7, label="$\\propto\\nu$ through $\\nu=+0.05$")
h, l = ax.get_legend_handles_labels()
ax.legend(h[::-1], l[::-1], frameon=False, loc="upper left")
ax.set_xlabel("coupling $\\nu$"); ax.set_ylabel("$E=B/A-1$ [%]")
ax.set_xlim(-0.056, 0.056)
fig.tight_layout(pad=0.3)
save(fig, "fig2_excess_nu")
