"""Figures I (one per setting, 2 x 2) and J (A in one row, candidate lead): FIGURE_NOTES.md round 14. Seed 301, slice
a[128]: P(chi > 0) over 32 noise runs, block ids, flood labels, mode labels, from the pod's slice files
(r256ae/slice, 4ae0dd1).   python make_fig_IJ_blocks.py -> fig_I_blocks_{S,C,A,L}.pdf/.png, fig_J_lead_A.pdf/.png"""
import hashlib, os, re
import numpy as np
from scipy.ndimage import maximum_filter
import style as S
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, ListedColormap

D = os.path.join(S.P2, "results/pm_recipe/r256ae/slice")
SET = {"S": (64, "0.1"), "C": (128, "-0.013"), "A": (256, "-0.117"), "L": (512, "-0.2")}
PAL, BG, NEAR = [c for c in S.LAB if c != "#999999"], "#BBBBBB", 8


def colours(lab):
    """palette index per site (len(PAL) = none): labels within NEAR cells (Chebyshev, periodic) differ where possible"""
    ids, area = np.unique(lab[lab > 0], return_counts=True); ids = ids[np.argsort(-area, kind="stable")]
    n = lab.shape[0]; col, img, forced = {}, np.full(lab.shape, len(PAL)), 0
    for i in ids:
        for r in (NEAR, 6, 4, 2, 1):               # shrink the radius only if the palette runs out
            near = maximum_filter(lab == i, size=2 * r + 1, mode="wrap")
            used = {col[j] for j in np.unique(lab[near]) if j in col}
            free = [c for c in range(len(PAL)) if c not in used]
            if free:
                break
        forced += r < NEAR
        col[i] = free[len(col) % len(free)] if free else len(col) % len(PAL)
        img[lab == i] = col[i]
    touch = sum(col[u] == col[v] for ax in (0, 1) for u, v in
                set(zip(*(x[(lab > 0) & (np.roll(lab, -1, ax) > 0) & (lab != np.roll(lab, -1, ax))].tolist()
                          for x in (lab, np.roll(lab, -1, ax))))))
    return img, ids.size, forced, touch


def load(s):
    f = os.path.join(D, f"{s}_l301_iz128.npz")
    want = {l.split()[1]: l.split()[0] for l in open(os.path.join(D, "sha256.txt"))}
    assert hashlib.sha256(open(f, "rb").read()).hexdigest() == want[os.path.basename(f)]
    d = dict(np.load(f)); el = d["eligible"]
    n = int(re.search(rf"^{s} l301:.*eligible in slice (\d+)", open(os.path.join(D, "run_log.txt")).read(), re.M).group(1))
    assert el.sum() == n and np.array_equal(el, d["n_settled"] >= 28) and np.array_equal(el, d["block"] > 0)
    assert np.allclose(d["p_pos"][el], d["n_pos"][el] / d["n_settled"][el]) and np.isnan(d["p_pos"][~el]).all()
    return d


pm = LinearSegmentedColormap.from_list("pm", [S.MINUS, "#FFFFFF", S.PLUS]); pm.set_bad(BG)
lc = ListedColormap(PAL + [BG])


def draw(axs, s, d, fs):
    box = SET[s][0]; ext = (0, box, 0, box); x = (np.arange(256) + 0.5) * box / 256; el = d["eligible"].astype(float)
    im = axs[0].imshow(d["p_pos"], origin="lower", extent=ext, cmap=pm, vmin=0, vmax=1, interpolation="nearest")
    names = [r"(a) $P(\chi>0)$, 32 noise runs"]
    for a, k, t in zip(axs[1:], ("block", "flood", "mode"), ("(b) blocks", "(c) flood fill", "(d) mode partition")):
        img, n, forced, touch = colours(d[k])
        a.imshow(img, origin="lower", extent=ext, cmap=lc, vmin=-0.5, vmax=len(PAL) + 0.5, interpolation="nearest")
        names.append(t)
        print(f"{s} {k}: {n} labels in slice; {forced} coloured with a radius below {NEAR}; touching pairs of one colour: {touch}")
    for a, t in zip(axs, names):
        a.contour(x, x, el, levels=[0.5], colors="k", linewidths=0.35)
        a.set_title(t, fontsize=fs, loc="left", pad=3); a.tick_params(labelsize=fs - 1, length=2)
        a.set_xticks(np.linspace(0, box, 5)[::2]); a.set_yticks(np.linspace(0, box, 5)[::2])
    for a in axs:                                   # end tick labels inside the panel, so neighbours do not collide
        t = [k.label1 for k in a.xaxis.get_major_ticks()]; t[0].set_ha("left"); t[-1].set_ha("right")
    return im


for s, (box, z) in SET.items():
    d = load(s); p = d["p_pos"][d["eligible"]]
    print(f"{s} seed 301 z {z}: eligible {p.size} sites in slice; p {p.min():.3f}-{p.max():.3f}, median {np.median(p):.3f}; "
          f"p < 0.1 or > 0.9: {int(((p < .1) | (p > .9)).sum())}")
    fig, ax = plt.subplots(2, 2, figsize=(5.0, 4.75), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.10, right=0.86, bottom=0.09, top=0.92, wspace=0.08, hspace=0.16)
    im = draw(ax.ravel(), s, d, 7.5)
    for a in ax[1]: a.set_xlabel(r"$x$ [Mpc/$h$]")
    for a in ax[:, 0]: a.set_ylabel(r"$y$ [Mpc/$h$]")
    c = fig.colorbar(im, cax=fig.add_axes([0.885, 0.53, 0.02, 0.385])); c.set_label(r"$P(\chi>0)$", fontsize=7); c.ax.tick_params(labelsize=6)
    fig.suptitle(f"Setting {s}, seed 301, z = {z}", fontsize=8, x=0.10, ha="left", y=0.985)
    S.save(fig, f"fig_I_blocks_{s}"); plt.close(fig)
    if s == "A":
        fig, ax = plt.subplots(1, 4, figsize=(7.1, 2.05), sharey=True)
        fig.subplots_adjust(left=0.065, right=0.905, bottom=0.17, top=0.90, wspace=0.07)
        im = draw(ax, s, d, 7)
        for a in ax: a.set_xlabel(r"$x$ [Mpc/$h$]", fontsize=7, labelpad=1)
        ax[0].set_ylabel(r"$y$ [Mpc/$h$]", fontsize=7, labelpad=1)
        c = fig.colorbar(im, cax=fig.add_axes([0.918, 0.17, 0.012, 0.73])); c.set_label(r"$P(\chi>0)$, panel (a)", fontsize=6.5); c.ax.tick_params(labelsize=6)
        S.save(fig, "fig_J_lead_A"); plt.close(fig)
