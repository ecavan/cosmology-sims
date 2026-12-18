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

# ---- Fallback, decided after the frozen FML f(R)/nDGP runs aborted (not part of the frozen plan) ----
# FML runs every model with CIC assignment (window divided out); boosts are formed within FML from its own CIC GR run.
fb = {}
for model in ("gr", "fr", "ndgp"):
    for s in SEEDS:
        f, j = out / f"fml_{model}_s{s}_cic.npy", out / f"fml_{model}_s{s}_cic.json"
        if j.exists():
            meta["fmlcic", model, s] = json.loads(j.read_text())
        if f.exists():
            k, p, _ = power(np.load(f), BOX, N)
            fb[model, s] = {kt: at(k, p, kt) for kt in KS}
lines += ["", "# Fallback (decided after the failure, not frozen): FML with CIC assignment", "",
          "FML's exact f(R) and DGP solvers aborted at the first step with TSC assignment in this serial build",
          "(assertion in Interpolation/ParticleGridInterpolation.h:1035, 'Too few extra slices'), so the frozen boost",
          "marks have no FML data. Here FML runs GR, F5 and nDGP with CIC (window divided out) and its boost uses its",
          "own CIC GR run, so the assignment choice mostly cancels. The same numeric marks are applied for information.", "",
          "## FML CIC GR vs cosmology-sims GR (information only)", "", "| k (h/Mpc) | P_cs/P_FML,CIC |", "|---|---|"]
for kt in KS:
    v = [P["cs", "gr", s][kt] / fb["gr", s][kt] for s in SEEDS if ("cs", "gr", s) in P and ("gr", s) in fb]
    lines.append(f"| {kt} | {fmt(*ms(v), 5) if v else 'missing'} |")
    if v: rows.append(["gr", "P_cs/P_FMLcic", kt, *ms(v), *v])
for model, label in (("fr", "F5"), ("ndgp", "nDGP")):
    lines += ["", f"## {label} boost, FML CIC fallback", "", "| k (h/Mpc) | B cosmology-sims | B FML (CIC) | B_cs - B_FML (paired) | mark | within mark |",
              "|---|---|---|---|---|---|"]
    for kt in KS:
        ss = [s for s in SEEDS if ("cs", model, s) in P and ("cs", "gr", s) in P and (model, s) in fb and ("gr", s) in fb]
        if not ss:
            lines.append(f"| {kt} | missing | missing | | ≤ {MG_TOL[kt]} | no data |"); continue
        bc = [P["cs", model, s][kt] / P["cs", "gr", s][kt] for s in ss]
        bf = [fb[model, s][kt] / fb["gr", s][kt] for s in ss]
        d = [a - b for a, b in zip(bc, bf)]
        md, sd, n = ms(d)
        ok = abs(md) <= MG_TOL[kt] and n == 3
        lines.append(f"| {kt} | {fmt(*ms(bc))} | {fmt(*ms(bf))} | {fmt(md, sd, n)} | ≤ {MG_TOL[kt]} | {'yes' if ok else 'NO'} |")
        rows.append([model, "B_FMLcic", kt, *ms(bf), *bf]); rows.append([model, "B_cs-B_FMLcic", kt, md, sd, n, *d])
lines += ["", "## Cost with FML CIC fallback (information only)", "",
          "| model | cosmology-sims wall (s) | FML CIC wall (s) | ratio | cs peak RSS (MB) | FML CIC peak RSS (MB) | ratio |", "|---|---|---|---|---|---|---|"]
for model in ("gr", "fr", "ndgp"):
    tc = [meta["cs", model, s]["process_wall_s"] for s in SEEDS if ("cs", model, s) in meta]
    rc = [meta["cs", model, s]["process_maxrss_kB"] / 1024 for s in SEEDS if ("cs", model, s) in meta]
    good = [meta["fmlcic", model, s] for s in SEEDS if ("fmlcic", model, s) in meta and meta["fmlcic", model, s].get("returncode") == 0]
    tf, rf = [g["wall_total_s"] for g in good], [g["maxrss_kB"] / 1024 for g in good]
    if not (tc and tf):
        lines.append(f"| {model} | missing | | | | | |"); continue
    lines.append(f"| {model} | {fmt(*ms(tc), 1)} | {fmt(*ms(tf), 1)} | {np.mean(tc)/np.mean(tf):.2f} | {fmt(*ms(rc), 0)} | {fmt(*ms(rf), 0)} | {np.mean(rc)/np.mean(rf):.2f} |")
    rows.append([model, "wall_fmlcic_s", "", *ms(tf), *tf]); rows.append([model, "rss_fmlcic_MB", "", *ms(rf), *rf])

# ---- Diagnostic (decided after the fallback): FML's relative multigrid stopping rule ----
# With its default absolute rule FML's DGP solver ran 0 V-cycles for the first ~100 steps (residual of the starting
# guess already below 1e-4), so its fifth force lagged. `rel`: residual < 1e-5 x rms(linear source).
rel = {}
for model in ("fr", "ndgp"):
    for s in SEEDS:
        f, j = out / f"fml_{model}_s{s}_cic_rel.npy", out / f"fml_{model}_s{s}_cic_rel.json"
        if j.exists():
            meta["fmlrel", model, s] = json.loads(j.read_text())
        if f.exists():
            k, p, _ = power(np.load(f), BOX, N)
            rel[model, s] = {kt: at(k, p, kt) for kt in KS}
lines += ["", "# Diagnostic (decided after the fallback, not frozen): FML CIC with its relative multigrid stopping rule", "",
          "With FML's default absolute stopping rule (rms residual < 1e-4 for DGP, 1e-7 for f(R)) the solver ran 0 V-cycles",
          "for about the first half of the steps (98 of 201 solves for nDGP, 110 for f(R)), so FML's fifth force lagged.",
          "FML's parameter file offers a relative rule (residual < eps x rms of the linear source); here eps = 1e-5. With it",
          "the nDGP solver runs 5-7 V-cycles every step. For f(R) it changed nothing (seed 1 identical to 4 decimals),",
          "so only nDGP was rerun for all seeds. Boosts use FML's CIC GR runs.", ""]
for model, label in (("ndgp", "nDGP"), ("fr", "F5 (seed 1 only)")):
    lines += [f"## {label} boost, FML CIC + relative stopping rule", "",
              "| k (h/Mpc) | B cosmology-sims | B FML (CIC, rel) | B_cs - B_FML (paired) | mark | within mark |", "|---|---|---|---|---|---|"]
    for kt in KS:
        ss = [s for s in SEEDS if ("cs", model, s) in P and ("cs", "gr", s) in P and (model, s) in rel and ("gr", s) in fb]
        if not ss:
            lines.append(f"| {kt} | missing | missing | | ≤ {MG_TOL[kt]} | no data |"); continue
        bc = [P["cs", model, s][kt] / P["cs", "gr", s][kt] for s in ss]
        bf = [rel[model, s][kt] / fb["gr", s][kt] for s in ss]
        d = [a - b for a, b in zip(bc, bf)]
        md, sd, n = ms(d)
        ok = abs(md) <= MG_TOL[kt]
        lines.append(f"| {kt} | {fmt(*ms(bc))} | {fmt(*ms(bf))} | {fmt(md, sd, n)} | ≤ {MG_TOL[kt]} | {'yes' if ok else 'NO'}{'' if n == 3 else ' (n<3)'} |")
        rows.append([model, "B_FMLcic_rel", kt, *ms(bf), *bf]); rows.append([model, "B_cs-B_FMLcic_rel", kt, md, sd, n, *d])
    lines.append("")
good = [meta["fmlrel", "ndgp", s] for s in SEEDS if ("fmlrel", "ndgp", s) in meta and meta["fmlrel", "ndgp", s].get("returncode") == 0]
tc = [meta["cs", "ndgp", s]["process_wall_s"] for s in SEEDS if ("cs", "ndgp", s) in meta]
rc = [meta["cs", "ndgp", s]["process_maxrss_kB"] / 1024 for s in SEEDS if ("cs", "ndgp", s) in meta]
if good:
    tf, rf = [g["wall_total_s"] for g in good], [g["maxrss_kB"] / 1024 for g in good]
    lines += ["## nDGP cost with the relative rule (information only)", "",
              "| cosmology-sims wall (s) | FML CIC rel wall (s) | ratio | cs peak RSS (MB) | FML peak RSS (MB) | ratio |", "|---|---|---|---|---|---|",
              f"| {fmt(*ms(tc), 1)} | {fmt(*ms(tf), 1)} | {np.mean(tc)/np.mean(tf):.2f} | {fmt(*ms(rc), 0)} | {fmt(*ms(rf), 0)} | {np.mean(rc)/np.mean(rf):.2f} |"]
    rows.append(["ndgp", "wall_fmlcic_rel_s", "", *ms(tf), *tf]); rows.append(["ndgp", "rss_fmlcic_rel_MB", "", *ms(rf), *rf])

head = ["# Benchmark results: cosmology-sims vs FML (see PLAN.md for the frozen settings and marks)", "",
        "Machine: cloud VM, 4-core Intel Xeon @ 2.10 GHz, 15 GB RAM, Ubuntu 24.04.5 LTS; 4 threads, one run at a time.",
        "Codes: cosmology-sims 2.1.4 (PyPI); FML nbody at HAWinther/FML bb2bb02, serial OpenMP build.",
        "128^3 particles, box 256 Mpc/h, mesh 128, PM with 200 log-spaced KDK steps from z = 49, shared ICs, seeds 1-3.", "",
        "## Summary", "",
        "- GR: the two codes agree to 5e-6 in P(k) at all three k (rms particle offset 5e-4 Mpc/h). Pass.",
        "- Frozen MG comparison: FAIL (no data). FML's exact f(R) and DGP solvers abort at step 1 with TSC assignment.",
        "- Fallback, FML on CIC: F5 boosts agree within 0.005 (pass marks met). nDGP is 0.015 lower in FML at k = 0.1",
        "  and 0.3, outside the 0.01 mark.",
        "- Diagnostic: FML's default absolute stopping rule skipped the nDGP solve for the first ~100 steps. With FML's",
        "  relative rule the nDGP boosts agree within 0.004 at all k, and FML matches linear theory at k = 0.1 as",
        "  cosmology-sims does (linear D^2 boost from a = 0.02: 1.1433 here, 1.1437 from FML's own growth table).",
        "- Cost: cosmology-sims is 1.3x FML's GR wall time with the frozen settings (pass), 3.2x for F5 and 8.8x for nDGP",
        "  (vs FML CIC, relative rule), and uses 0.6-0.8x FML's peak memory.", "",
        "Incidents (not code results): the first pass of FML runs failed in 0.1 s because the driver was given a wrong",
        "template path (run_all.py arguments); they were rerun with the right path after all cosmology-sims runs, still",
        "one at a time. One diagnostic nDGP seed-1 run overlapped a duplicate copy for 10 minutes; it was discarded",
        "(kept as fml_ndgp_s1_cic_rel_contended) and rerun alone.", "",
        f"Failures: {', '.join(fails) if fails else 'none'}.", f"Missing particle files: {', '.join(missing) if missing else 'none'}.", ""]
(out / "RESULTS.md").write_text("\n".join(head + lines) + "\n")
with open(out / "results.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["model", "quantity", "k_hMpc", "mean", "se", "n", "s1", "s2", "s3"])
    w.writerows(rows)
print("\n".join(head + lines))
