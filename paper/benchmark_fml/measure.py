"""Frozen analysis (PLAN.md): one estimator (pk.py) on both codes' z = 0 particles, ratios at k = 0.1, 0.3, 1 h/Mpc,
mean +- SE over seeds (SE = sample std / sqrt(n)), pass/fail per mark. Writes RESULTS.md and results.csv.
    python measure.py OUT"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

from pk import at, power

out = Path(sys.argv[1])
N, BOX, SEEDS, KS = 128, 256.0, (1, 2, 3), (0.1, 0.3, 1.0)
GR_TOL = {0.1: 0.005, 0.3: 0.005, 1.0: 0.01}       # |P_cs / P_FML - 1|, GR, mean over seeds
MG_TOL = {0.1: 0.01, 0.3: 0.01, 1.0: 0.02}         # |B_cs - B_FML|, B = P / P_GR (same code, same seed), mean over seeds
TIME_X, RSS_X = 2.0, 1.5                           # cosmology-sims process wall / FML <= 2; peak RSS / FML <= 1.5


def ms(v):
    v = np.asarray(v, float)
    return v.mean(), (v.std(ddof=1) / np.sqrt(len(v)) if len(v) > 1 else float("nan")), len(v)


def fmt(m, s, n, d=4):
    return f"{m:.{d}f} ± {s:.{d}f} (n={n})"


P, meta, missing = {}, {}, []
for code in ("cs", "fml"):
    for model in ("gr", "fr", "ndgp"):
        for s in SEEDS:
            f = out / f"{code}_{model}_s{s}.npy"
            j = out / f"{code}_{model}_s{s}.json"
            if j.exists():
                meta[code, model, s] = json.loads(j.read_text())
            if f.exists():
                k, p, _ = power(np.load(f), BOX, N)
                P[code, model, s] = {kt: at(k, p, kt) for kt in KS}
            else:
                missing.append(f.name)

rows, lines, fails = [], [], []
lines += ["## GR: P_cs / P_FML (same initial conditions)", "", "| k (h/Mpc) | P_cs/P_FML | mark | pass |", "|---|---|---|---|"]
for kt in KS:
    v = [P["cs", "gr", s][kt] / P["fml", "gr", s][kt] for s in SEEDS if ("cs", "gr", s) in P and ("fml", "gr", s) in P]
    if not v:
        lines.append(f"| {kt} | missing | ≤ {GR_TOL[kt]:.1%} | FAIL (no data) |"); fails.append(f"GR k={kt} no data"); continue
    m, se, n = ms(v)
    ok = abs(m - 1) <= GR_TOL[kt]
    fails += [] if ok else [f"GR k={kt}"]
    lines.append(f"| {kt} | {fmt(m, se, n, 5)} | ≤ {GR_TOL[kt]:.1%} | {'pass' if ok else 'FAIL'} |")
    rows.append(["gr", "P_cs/P_FML", kt, m, se, n, *v])

for model, label in (("fr", "f(R) F5, |f_R0| = 1e-5, n = 1"), ("ndgp", "nDGP, r_c H0 = 1")):
    lines += ["", f"## {label}: B = P/P_GR", "", "| k (h/Mpc) | B cosmology-sims | B FML | B_cs - B_FML (paired) | mark | pass |",
              "|---|---|---|---|---|---|"]
    for kt in KS:
        ok_seeds = [s for s in SEEDS if all((c, mm, s) in P for c in ("cs", "fml") for mm in ("gr", model))]
        if not ok_seeds:
            lines.append(f"| {kt} | missing | missing | | ≤ {MG_TOL[kt]} | FAIL (no data) |"); fails.append(f"{model} k={kt} no data"); continue
        bc = [P["cs", model, s][kt] / P["cs", "gr", s][kt] for s in ok_seeds]
        bf = [P["fml", model, s][kt] / P["fml", "gr", s][kt] for s in ok_seeds]
        d = [a - b for a, b in zip(bc, bf)]
        md, sd, n = ms(d)
        ok = abs(md) <= MG_TOL[kt] and n == 3
        fails += [] if ok else [f"{model} k={kt}"]
        lines.append(f"| {kt} | {fmt(*ms(bc))} | {fmt(*ms(bf))} | {fmt(md, sd, n)} | ≤ {MG_TOL[kt]} | {'pass' if ok else 'FAIL'} |")
        rows.append([model, "B_cs", kt, *ms(bc), *bc]); rows.append([model, "B_FML", kt, *ms(bf), *bf])
        rows.append([model, "B_cs-B_FML", kt, md, sd, n, *d])

lines += ["", "## Wall time and peak memory (whole process, 4 threads, one run at a time)", "",
          "| model | cosmology-sims wall (s) | FML wall (s) | ratio cs/FML | cs peak RSS (MB) | FML peak RSS (MB) | ratio | time mark ≤ 2 | memory mark ≤ 1.5 |",
          "|---|---|---|---|---|---|---|---|---|"]
for model in ("gr", "fr", "ndgp"):
    tc = [meta["cs", model, s]["process_wall_s"] for s in SEEDS if ("cs", model, s) in meta and "process_wall_s" in meta["cs", model, s]]
    tf = [meta["fml", model, s]["wall_total_s"] for s in SEEDS if ("fml", model, s) in meta and meta["fml", model, s].get("returncode") == 0]
    rc = [meta["cs", model, s]["process_maxrss_kB"] / 1024 for s in SEEDS if ("cs", model, s) in meta and meta["cs", model, s].get("process_maxrss_kB")]
    rf = [meta["fml", model, s]["maxrss_kB"] / 1024 for s in SEEDS if ("fml", model, s) in meta and meta["fml", model, s].get("maxrss_kB") and meta["fml", model, s].get("returncode") == 0]
    if not (tc and tf and rc and rf):
        lines.append(f"| {model} | missing | | | | | | FAIL (no data) | FAIL (no data) |"); fails += [f"{model} time no data"]; continue
    tr, mr = np.mean(tc) / np.mean(tf), np.mean(rc) / np.mean(rf)
    okt, okm = tr <= TIME_X, mr <= RSS_X
    fails += ([] if okt else [f"{model} wall time"]) + ([] if okm else [f"{model} memory"])
    lines.append(f"| {model} | {fmt(*ms(tc), 1)} | {fmt(*ms(tf), 1)} | {tr:.2f} | {fmt(*ms(rc), 0)} | {fmt(*ms(rf), 0)} | {mr:.2f} | {'pass' if okt else 'FAIL'} | {'pass' if okm else 'FAIL'} |")
    rows.append([model, "wall_cs_s", "", *ms(tc), *tc]); rows.append([model, "wall_fml_s", "", *ms(tf), *tf])
    rows.append([model, "rss_cs_MB", "", *ms(rc), *rc]); rows.append([model, "rss_fml_MB", "", *ms(rf), *rf])

head = ["# Benchmark results: cosmology-sims vs FML (see PLAN.md for the frozen settings and marks)", "",
        f"Failures: {', '.join(fails) if fails else 'none'}.", f"Missing particle files: {', '.join(missing) if missing else 'none'}.", ""]
(out / "RESULTS.md").write_text("\n".join(head + lines) + "\n")
with open(out / "results.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["model", "quantity", "k_hMpc", "mean", "se", "n", "s1", "s2", "s3"])
    w.writerows(rows)
print("\n".join(head + lines))
