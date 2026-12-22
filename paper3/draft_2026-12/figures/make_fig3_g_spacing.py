"""Fig 3: g = P_B1p/P_B1 - 1 (0.5 < k <= 1, z = 0) against mesh spacing, round 6 (FIGURE_NOTES.md fig 3)."""
from style import *

SP = [2.0, 1.0, 0.5]
BOX = {2.0: 512, 1.0: 128, 0.5: 128}
STAGE7 = {2.0: 2.137, 1.0: 0.274, 0.5: 0.252}     # check values quoted in the task/STAGE7 text, compared to the file
gt = read("round6/g.txt")
g = {}
for sp, lab in zip(SP, ("2", "1", "0.5")):
    m, s, n = one(rf"\| {re.escape(lab)} \(.*?\) \| {MS} % \| .*? \| .*? \| (\d+) \|", gt)
    g[sp] = (float(m), float(s), int(n))
    show(f"g spacing {sp} (box {BOX[sp]})", *g[sp], " %")
    print(f"  STAGE7 text {STAGE7[sp]:+.3f} %: {'matches' if abs(g[sp][0] - STAGE7[sp]) < 5e-4 else 'MISMATCH'}")

fig, ax = plt.subplots(figsize=(W, 2.4))
ax.axhline(0, color=REF, lw=0.5)
for y, t in ((1.0, "1.0 %: 'numerical' if $|g|$ + 2 SE below"), (1.5, "1.5 %: 'persists' if $g$ $-$ 2 SE above")):
    ax.axhline(y, color=REF, lw=0.6, ls=":")
    ax.text(0.45, y + 0.04, t + " (spacing 0.5 only)", color=REF, fontsize=6.5, ha="left", va="bottom")
ax.errorbar(SP, [g[sp][0] for sp in SP], yerr=[g[sp][1] for sp in SP], fmt=VAR["B1p"]["marker"],
            color=VAR["B1p"]["color"], ms=4, lw=0.8, capsize=2)
for sp in SP:
    ax.annotate(f"{g[sp][0]:+.3f} %\n(n {g[sp][2]})", (sp, g[sp][0]), xytext=(0, 6) if sp < 2 else (-8, 0),
                textcoords="offset points", ha="center" if sp < 2 else "right", fontsize=6.5,
                va="bottom" if sp < 2 else "center")
ax.set_xscale("log", base=2); ax.set_xticks(SP); ax.minorticks_off()
ax.set_xticklabels([f"{sp:g}\n(box {BOX[sp]})" for sp in SP]); ax.set_xlim(0.42, 2.4)
ax.set_ylim(-0.2, 2.5)
ax.set_xlabel("PM mesh spacing [Mpc/$h$]"); ax.set_ylabel("$g=P_{B1p}/P_{B1}-1$ [%]")
fig.tight_layout(pad=0.3)
save(fig, "fig3_g_spacing")
