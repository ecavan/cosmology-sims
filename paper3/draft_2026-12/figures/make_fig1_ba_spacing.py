"""Fig 1: B/A over 0.5 < k <= 1, z = 0, against mesh spacing; round-6 ladder (FIGURE_NOTES.md fig 1)."""
from style import *

SP = [2.0, 1.0, 0.5]
BOX = {2.0: 512, 1.0: 128, 0.5: 128}
g = read("round6/g.txt")
d = {v: {} for v in ("B1", "B1p", "B2")}
for sp, lab in zip(SP, ("2", "1", "0.5")):
    row = one(rf"\| {re.escape(lab)} \(.*?\) \| .*? \| {MS} \| {MS} \| (\d+) \|", g)
    d["B1p"][sp] = (float(row[0]), float(row[1]), int(row[4]))
    d["B1"][sp] = (float(row[2]), float(row[3]), int(row[4]))
m, s, n = one(r"B2/A \(128\^3/128 Mpc/h\): " + MS + r" \(n (\d+)\)", read("round6/item1.txt"))
d["B2"][1.0] = (float(m), float(s), int(n))
m, s = one(r"\| B2 \| " + MS + r" \|", read("round6/item2_3.txt"))
d["B2"][0.5] = (float(m), float(s), int(one(r"R item 2 \(n (\d+)\)", read("round6/item2_3.txt"))))
m, s, n = one(r"B2/A at 256\^3 \(same realisations\) = " + MS + r" \(n (\d+)\)", read("round5/item1_4.txt"))
d["B2"][2.0] = (float(m), float(s), int(n))

for v in d:
    for sp in SP:
        show(f"{v}/A spacing {sp} (box {BOX[sp]})", *d[v][sp])
assert {sp: d["B1"][sp][2] for sp in SP} == {sp: d["B2"][sp][2] for sp in SP} == {2.0: 8, 1.0: 192, 0.5: 400}

fig, (a, b) = plt.subplots(2, 1, figsize=(W, 3.6), sharex=True, gridspec_kw=dict(hspace=0.08))
for ax, vs in ((a, ("B2",)), (b, ("B1", "B1p"))):
    for v in vs:
        y, e = [d[v][sp][0] for sp in SP], [d[v][sp][1] for sp in SP]
        ax.plot(SP, y, "-", color=VAR[v]["color"], lw=0.6)
        ax.errorbar(SP, y, yerr=e, fmt=VAR[v]["marker"], color=VAR[v]["color"], ms=4, lw=0.8, capsize=2, label=v)
    ax.legend(frameon=False, loc="upper left")
a.text(0.02, 0.06, "(a)", transform=a.transAxes); b.text(0.02, 0.06, "(b)", transform=b.transAxes)
a.set_ylabel("B/A"); b.set_ylabel("B/A")
b.set_xscale("log", base=2); b.set_xticks(SP); b.minorticks_off()
b.set_xticklabels([f"{sp:g}\n(box {BOX[sp]})" for sp in SP])
b.set_xlabel("PM mesh spacing [Mpc/$h$]")
for ax in (a, b):
    ax.set_xlim(0.42, 2.4)
fig.subplots_adjust(left=0.17, right=0.97, top=0.98, bottom=0.17)
save(fig, "fig1_ba_spacing")
