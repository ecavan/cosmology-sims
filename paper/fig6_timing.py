"""Fig 6: wall time and peak memory. PM-200 and COLA-20 (GR, box 256 Mpc/h, z = 0) at n = 64, 128, 256 (and 512 for
COLA-20 if run), screened f(R) (F5) and nDGP (r_c H0 = 1) PM-200 at n = 128; 3 repeats each, one process per run
(run_sim.py, stages/G2.txt). The f(R) and nDGP points are item C's three 128^3 runs (seeds 1-3), not repeats of one seed. Wall: the run_to call. Memory: the process's peak RSS (getrusage), against
cs.memory_estimate("gravity", n). Mean +- SE over the repeats. Writes fig6_timing.pdf/.png and fig6_timing.csv."""
import csv
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
R = HERE / "out" / "runs"
CONF = [("pm200", "PM-200 (GR)", "C0"), ("cola20", "COLA-20 (GR)", "C3"), ("fr", "screened f(R), PM-200", "C2"),
        ("ndgp", "nDGP, PM-200", "C1")]
rows = []
fig, ax = plt.subplots(1, 2, figsize=(10, 4.2))
for key, label, color in CONF:
    ns, tm, ts, mm, ms, est = [], [], [], [], [], []
    for n in (64, 128, 256, 512):
        # f(R) and nDGP timings are the item C runs at 128^3 (seeds 1-3; BUDGET.md revision), the rest are G's repeats
        js = sorted(R.glob(f"c128_{key}_s*.json")) if key in ("fr", "ndgp") and n == 128 else \
            sorted(R.glob(f"g_{key}_n{n}_r*.json"))
        if not js:
            continue
        d = [json.loads(p.read_text()) for p in js]
        w = np.array([x["wall_run_s"] for x in d]); m = np.array([x["maxrss_bytes"] for x in d]) / 1e9
        se = lambda v: v.std(ddof=1) / np.sqrt(len(v)) if len(v) > 1 else float("nan")
        load = np.array([x["loadavg_start"][0] for x in d])
        ns.append(n); tm.append(w.mean()); ts.append(se(w)); mm.append(m.mean()); ms.append(se(m))
        est.append(d[0]["memory_estimate_bytes"] / 1e9)
        rows.append([key, n, d[0]["opt"]["threads"], len(d), w.mean(), se(w), m.mean(), se(m), est[-1],
                     m.mean() / est[-1], load.mean(), *w])
    if not ns:
        continue
    ax[0].errorbar(ns, tm, yerr=ts, fmt="o-", color=color, capsize=3, label=label)
    ax[1].errorbar(ns, mm, yerr=ms, fmt="o-", color=color, capsize=3, label=label)
    if key == "pm200":
        nn = np.array([64, 128, 256, 512])
        ax[1].plot(nn, (0.15e9 + 82 * nn.astype(float) ** 3) / 1e9, "k--", lw=1, label="cs.memory_estimate (gravity)")
for a in ax:
    a.set_xscale("log", base=2); a.set_yscale("log"); a.set_xlabel("n (n³ particles, n³ mesh)")
    a.set_xticks([64, 128, 256, 512]); a.set_xticklabels(["64", "128", "256", "512"])
ax[0].set_ylabel("wall time of run_to [s]"); ax[1].set_ylabel("peak RSS [GB]")
thr = rows[0][2] if rows else "?"
ax[0].set_title(f"Apple M4 Pro (14 cores), {thr:g} threads, 3 repeats", fontsize=9)
ax[1].legend(fontsize=7.5); ax[0].legend(fontsize=7.5)
fig.tight_layout()
for ext in ("pdf", "png"):
    fig.savefig(HERE / f"fig6_timing.{ext}", dpi=200)
with open(HERE / "fig6_timing.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["config", "n", "threads", "repeats", "wall_mean_s", "wall_se_s", "rss_mean_GB", "rss_se_GB",
                "memory_estimate_GB", "rss_over_estimate", "loadavg_1min_mean", "wall_r1", "wall_r2", "wall_r3"])
    w.writerows(rows)
for r in rows:
    print(f"{r[0]:7s} n={r[1]:4d}: wall {r[4]:8.1f} +- {r[5]:.1f} s, RSS {r[6]:.3f} +- {r[7]:.3f} GB "
          f"(estimate {r[8]:.3f}, ratio {r[9]:.2f}), load {r[10]:.1f}, n = {r[3]}")
