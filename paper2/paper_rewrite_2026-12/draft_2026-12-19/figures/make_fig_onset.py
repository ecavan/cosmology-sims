"""Onset figure (FIGURE_NOTES.md item 2): G_1 against ln(1/A) for the 28 FU14 landscapes, and an independent
recomputation of the pooled within-landscape slope and its bootstrap interval from the raw per-landscape CSVs
(r256n g4_*, r256l g2_*, r256m g3_*: the rows SUMMARY_256n uses), plus the same fit on SUMMARY_256n's 2-decimal table.
    python make_fig_onset.py      (run from this folder) -> fig_onset.pdf, fig_onset.png, prints the check
"""
import csv, math, os, re
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
RP = os.path.join(HERE, "..", "..", "..", "results", "pm_recipe")
AMPS = ["1e-2", "1e-4", "1e-8"]; X = np.array([math.log(1 / float(a)) for a in AMPS])
SETS = ["P1a", "P3a", "P1b", "P3b"]; SEEDS = range(4, 11)
OK = {"ok", "before onset", "a_1 <= a_c", ""}          # included statuses (g2 uses notes: '' ok, 'a_1 <= a_c' before)


def one(p):
    with open(p) as f:
        return next(csv.DictReader(f))


def g1(s, amp, l):
    """(G_1, included?) from the file FU14 uses for this (setting, amplitude, seed)"""
    if s in ("P1a", "P3a") or (s == "P3b" and amp == "1e-8"):
        r = one(f"{RP}/r256n/g4_{s}_a{amp}_l{l}.csv"); st = r["status"]
    elif amp == "1e-4":
        r = one(f"{RP}/r256l/g2_{s}_l{l}.csv"); st = r["note"]
    else:
        r = one(f"{RP}/r256m/g3_{s}_a{amp}_l{l}.csv"); st = r["status"]
    return float(r["G1"]), st in OK


def fe_slope(G):
    xc = X - X.mean()
    return sum(float(((g - g.mean()) * xc).sum()) for g in G) / (len(G) * float((xc * xc).sum()))


land = []
for s in SETS:
    for l in SEEDS:
        v = [g1(s, a, l) for a in AMPS]
        if all(ok for _, ok in v):
            land.append((s, l, np.array([g for g, _ in v])))
G = [g for *_, g in land]; n = len(G)
s0 = fe_slope(G)
rng = np.random.default_rng(14)
bs = [fe_slope([G[i] for i in rng.integers(0, n, n)]) for _ in range(2000)]
lo, hi = np.percentile(bs, [2.5, 97.5])
# the same fit on the 2-decimal per-landscape table printed in SUMMARY_256n
tab = re.findall(r"^\| (P\d[ab]) \| (\d+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| [\d.]+ \|$",
                 open(f"{RP}/SUMMARY_256n.md").read().split("Per landscape: G_1")[1].split("Notes")[0], re.M)
Gt = [np.array([float(a), float(b), float(c)]) for _, _, a, b, c in tab]
st = fe_slope(Gt)
print(f"raw CSVs: n {n}, s = {s0:.4f}, 95% bootstrap [{lo:.4f}, {hi:.4f}] (2000 resamples, default_rng(14)), SE {np.std(bs, ddof=1):.4f}")
print(f"SUMMARY_256n 2-dp table: n {len(Gt)}, s = {st:.4f}")
print(f"paper: 0.947 [0.783, 1.094]; match at 3 decimals: {f'{s0:.3f}' == '0.947' and f'{lo:.3f}' == '0.783' and f'{hi:.3f}' == '1.094'}")

# figure: one panel per setting (own fixed-effects slope, same estimator as SUMMARY_256n's "s (own fit)") and a
# fifth panel with all 28 landscapes and the pooled fit; slope-1 guide in each; shared axes; shared style (style.py)
import style as St
col = {"P1a": St.OI[0], "P3a": St.OI[4], "P1b": St.OI[2], "P3b": St.OI[6]}
mk = {"P1a": "o", "P3a": "s", "P1b": "^", "P3b": "D"}
lab = {"P1a": "P1a: $L_C=1$, $z_*=0.5$", "P3a": "P3a: $L_C=2$, $z_*=0.5$", "P1b": "P1b: $L_C=1$, $z_*=1.5$",
       "P3b": "P3b: $L_C=2$, $z_*=1.5$"}
fig, axs = plt.subplots(1, 5, figsize=(7.1, 2.5), sharex=True, sharey=True, gridspec_kw=dict(wspace=0.08))
fig.subplots_adjust(left=0.07, right=0.99, top=0.80, bottom=0.17)
xx = np.array([X[0] - 1.5, X[-1] + 1.5])
own = {}
for ax, s in zip(axs, SETS):
    Gs = [g for t, _, g in land if t == s]; own[s] = fe_slope(Gs)
    for g in Gs:
        ax.plot(X, g, "-", color=col[s], lw=0.6, alpha=0.8, marker=mk[s], ms=2.5, mfc="white", mew=0.7)
    c = np.mean([np.mean(g - own[s] * X) for g in Gs]); c1 = np.mean([np.mean(g - X) for g in Gs])
    ax.plot(xx, own[s] * xx + c, "k-", lw=1.2); ax.plot(xx, xx + c1, "k--", lw=0.8)
    ax.set_title(f"{lab[s]}\n$s={own[s]:.3f}$ (n {len(Gs)})", fontsize=6.5, loc="left")
ax = axs[4]
for t, _, g in land:
    ax.plot(X, g, "-", color=col[t], lw=0.5, alpha=0.7, marker=mk[t], ms=2, mfc="white", mew=0.6)
cbar = np.mean([np.mean(g - s0 * X) for g in G]); c1 = np.mean([np.mean(g - X) for g in G])
ax.plot(xx, s0 * xx + cbar, "k-", lw=1.2, label="fit"); ax.plot(xx, xx + c1, "k--", lw=0.8, label="slope 1")
ax.set_title(f"pooled, n {n}\n$s={s0:.3f}$ [{lo:.3f}, {hi:.3f}]", fontsize=6.5, loc="left")
ax.legend(frameon=False, fontsize=6, loc="upper left")
for a in axs:
    a.set_xticks(X); a.set_xticklabels([f"{v:.1f}" for v in X]); a.set_xlabel(r"$\ln(1/A)$", fontsize=7)
    a.tick_params(labelsize=6.5)
axs[0].set_ylabel(r"$G_1$")
print("own slopes: " + ", ".join(f"{k} {v:.3f}" for k, v in own.items()))
St.save(fig, "fig_onset")
