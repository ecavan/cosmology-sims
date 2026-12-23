"""Article E(nu) figure: fig 2 with round 8's nu = -0.02, -0.01, +0.035 added (FIGURE_NOTES.md, fig10_excess_nu7)."""
import numpy as np
from style import *

t = read("round7/scores.txt").split("## Readings")[0]      # the E(nu) table only
n = int(one(r"## E\(nu\).*\(n (\d+)\)", t))
rows = re.findall(r"\| ([+-]0\.\d\d) \| " + MS + r" % \| " + MS + r" % \|", t)
assert len(rows) == 4, rows
E = {"B1": {}, "B2": {}}
for nu, m1, s1, m2, s2 in rows:
    E["B1"][float(nu)], E["B2"][float(nu)] = (float(m1), float(s1)), (float(m2), float(s2))
t8 = read("round8/scores.txt")
for nu, m1, s1 in re.findall(r"\| (-0\.\d\d) \| " + MS + r" % \|", t8.split("## Item 2")[0]):
    E["B1"][float(nu)] = E["B2"][float(nu)] = (float(m1), float(s1))
for v in E:
    row = one(rf"\| {v} \| " + r" % \| ".join([MS] * 4) + r" % \|", t8.split("## Item 2")[1])
    assert [tuple(map(float, row[i:i + 2])) for i in (0, 2, 6)] == [E[v][u] for u in (0.01, 0.02, 0.05)]
    E[v][0.035] = (float(row[4]), float(row[5]))
assert all(len(E[v]) == 7 for v in E)
for v in E:
    for nu in sorted(E[v]):
        show(f"E({v}) nu {nu:+.3f}", *E[v][nu], n, " %")
assert E["B1"][-0.05] == E["B2"][-0.05]

fig, ax = plt.subplots(figsize=(W, 2.6))
ax.axhline(0, color=REF, lw=0.5); ax.axvline(0, color=REF, lw=0.5)
x = np.array([-0.05, 0.05])
for v, kw in (("B2", dict(mfc="none", ms=6.5, mew=0.9)), ("B1", dict(ms=4))):
    nus = sorted(E[v])
    ax.plot(x, E[v][0.05][0] * x / 0.05, "--", color=VAR[v]["color"], lw=0.7)
    ax.errorbar(nus, [E[v][u][0] for u in nus], yerr=[E[v][u][1] for u in nus], fmt=VAR[v]["marker"],
                color=VAR[v]["color"], lw=0.8, capsize=2, label=v, **kw)
ax.text(-0.0545, -8.2, "$\\nu<0$: B1 = B2", fontsize=7)
ax.plot([], [], "--", color=REF, lw=0.7, label="$\\propto\\nu$ through $\\nu=+0.05$")
h, l = ax.get_legend_handles_labels()
ax.legend(h[::-1], l[::-1], frameon=False, loc="upper left")
ax.set_xlabel("coupling $\\nu$"); ax.set_ylabel("$E=B/A-1$ [%]")
ax.set_xlim(-0.056, 0.056)
fig.tight_layout(pad=0.3)
save(fig, "fig10_excess_nu7")
