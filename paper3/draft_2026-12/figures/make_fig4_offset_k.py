"""Fig 4: s8 large-scale offset per k bin, P_s8/(A^2 P_fa(1x)) - 1, B1 and B2, round 5 item 2 (FIGURE_NOTES.md fig 4)."""
from style import *

t = read("round5/item2.txt")
DX = {"B1": -0.0008, "B2": +0.0008}               # plot-only horizontal offset, h/Mpc
off = {}
for v in ("B1", "B2"):
    blk = one(rf"## {v}:.*?\n(?:.*\n)*?.*s8 offset per k bin.*\n(.*)", t)
    n = int(one(rf"## {v}:.*\n\s*m = .*\(n (\d+)\)", t))
    off[v] = [(float(k), float(m), float(s), n) for k, m, s in re.findall(r"(\d\.\d+): " + MS, blk)]
    assert len(off[v]) == 8, off[v]
    for k, m, s, n in off[v]:
        show(f"{v} offset k {k:.4f}", m, s, n, " %")

fig, ax = plt.subplots(figsize=(W, 2.4))
ax.axhline(0, color=REF, lw=0.5)
ax.axvline(0.05, color=REF, lw=0.6, ls=":")
ax.text(0.0495, -1.47, "$k=0.05$", color=REF, fontsize=6.5, ha="right")
for v in off:
    k = [r[0] + DX[v] for r in off[v]]
    ax.errorbar(k, [r[1] for r in off[v]], yerr=[r[2] for r in off[v]], fmt=VAR[v]["marker"] + "-",
                color=VAR[v]["color"], ms=4, lw=0.8, capsize=2, label=v)
ax.legend(frameon=False, loc="upper right")
ax.set_xlim(0, 0.105); ax.set_ylim(-1.55, 0.15)
ax.set_xlabel("$k$ [$h$/Mpc]"); ax.set_ylabel("$P_{\\sigma_8}/(A^2P_{fa})-1$ [%], $z=0$")
fig.tight_layout(pad=0.3)
save(fig, "fig4_offset_k")
