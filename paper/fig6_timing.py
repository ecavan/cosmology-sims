"""Fig 6: wall time and peak memory. PM-200 and COLA-20 (GR, box 256 Mpc/h, seed 1, z = 0) at n = 64, 128, 256 and
COLA-20 at 512, screened f(R) (F5) and nDGP (r_c H0 = 1) PM-200 at n = 128; 3 repeats each, one process per run
(run_sim.py). Wall: the run_to call. Memory: the process's peak RSS (getrusage), against cs.memory_estimate of the
matching kind (gravity, cola, fofr, ndgp; installed package). Mean +- SE over the repeats.

    python fig6_timing.py       quiet-machine rerun (stages/GQ.txt)  -> fig6_timing.pdf/.png/.csv
    python fig6_timing.py g     shared-machine runs of 2026-12-12 (stages/G2.txt; f(R) and nDGP are item C's seeds
                                1-3, not repeats of one seed)          -> fig6_timing_shared.pdf/.png/.csv
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import cosmology_sims as cs

HERE = Path(__file__).parent
R = HERE / "out" / "runs"
# "gq" (default): the quiet-machine rerun (timing_quiet.sh, stages/GQ.txt), every config 3 repeats of seed 1.
# "g": last night's shared-machine runs (stages/G2.txt; f(R) and nDGP from item C's seeds 1-3).
PREFIX = sys.argv[1] if len(sys.argv) > 1 else "gq"
CONF = [("pm200", "PM-200 (GR)", "C0"), ("cola20", "COLA-20 (GR)", "C3"), ("fr", "screened f(R), PM-200", "C2"),
        ("ndgp", "nDGP, PM-200", "C1")]
KIND = {"pm200": "gravity", "cola20": "cola", "fr": "fofr", "ndgp": "ndgp"}
rows = []
fig, ax = plt.subplots(1, 2, figsize=(10, 4.2))
for key, label, color in CONF:
    ns, tm, ts, mm, ms, est = [], [], [], [], [], []
    for n in (64, 128, 256, 512):
        # f(R) and nDGP timings are the item C runs at 128^3 (seeds 1-3; BUDGET.md revision), the rest are G's repeats
        if PREFIX == "g" and key in ("fr", "ndgp"):
            js = sorted(R.glob(f"c128_{key}_s*.json")) if n == 128 else []
        else:
            js = sorted(R.glob(f"{PREFIX}_{key}_n{n}_r*.json"))
        if not js:
            continue
        d = [json.loads(p.read_text()) for p in js]
        w = np.array([x["wall_run_s"] for x in d]); m = np.array([x["maxrss_bytes"] for x in d]) / 1e9
        se = lambda v: v.std(ddof=1) / np.sqrt(len(v)) if len(v) > 1 else float("nan")
        load = np.array([x["loadavg_start"][0] for x in d]); load_end = np.array([x["loadavg_end"][0] for x in d])
        ns.append(n); tm.append(w.mean()); ts.append(se(w)); mm.append(m.mean()); ms.append(se(m))
        est.append(cs.memory_estimate(KIND[key], n, quiet=True) / 1e9)
        rows.append([key, n, d[0]["opt"]["threads"], len(d), w.mean(), se(w), m.mean(), se(m), est[-1],
                     m.mean() / est[-1], load.mean(), load_end.mean(), load.max(), *w])
    if not ns:
        continue
    ax[0].errorbar(ns, tm, yerr=ts, fmt="o-", color=color, capsize=3, label=label)
    ax[1].errorbar(ns, mm, yerr=ms, fmt="o-", color=color, capsize=3, label=label)
    if key == "pm200":
        nn = np.array([64, 128, 256, 512])
        ax[1].plot(nn, (0.15e9 + 82 * nn.astype(float) ** 3) / 1e9, "k--", lw=1, label="cs.memory_estimate (gravity)")
    if key == "cola20":
        nn = np.array([64, 128, 256, 512])
        ax[1].plot(nn, [cs.memory_estimate("cola", int(x), quiet=True) / 1e9 for x in nn], ":", color=color, lw=1,
                   label="cs.memory_estimate (cola)")
for a in ax:
    a.set_xscale("log", base=2); a.set_yscale("log"); a.set_xlabel("n (n³ particles, n³ mesh)")
    a.set_xticks([64, 128, 256, 512]); a.set_xticklabels(["64", "128", "256", "512"])
ax[0].set_ylabel("wall time of run_to [s]"); ax[1].set_ylabel("peak RSS [GB]")
thr = rows[0][2] if rows else "?"
ax[0].set_title(f"Apple M4 Pro (14 cores), {thr:g} threads, 3 repeats"
                + (", quiet machine" if PREFIX == "gq" else ", shared machine"), fontsize=9)
ax[1].legend(fontsize=7.5); ax[0].legend(fontsize=7.5)
fig.tight_layout()
STEM = "fig6_timing" if PREFIX == "gq" else "fig6_timing_shared"
for ext in ("pdf", "png"):
    fig.savefig(HERE / f"{STEM}.{ext}", dpi=200)
with open(HERE / f"{STEM}.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["config", "n", "threads", "repeats", "wall_mean_s", "wall_se_s", "rss_mean_GB", "rss_se_GB",
                "memory_estimate_GB", "rss_over_estimate", "loadavg_1min_start_mean", "loadavg_1min_end_mean",
                "loadavg_1min_start_max", "wall_r1", "wall_r2", "wall_r3"])
    w.writerows(rows)
for r in rows:
    print(f"{r[0]:7s} n={r[1]:4d}: wall {r[4]:8.1f} +- {r[5]:.1f} s, RSS {r[6]:.3f} +- {r[7]:.3f} GB "
          f"(estimate {r[8]:.3f}, ratio {r[9]:.2f}), load {r[10]:.1f}, n = {r[3]}")
