"""Round-2 prep, item 1: is P2 (B1 above A at fixed sigma8, 0.5 < k <= 1 h/Mpc) physical or injection noise?

Production used split = 4 (production.SPLIT; STAGE2 "B1 and B2 (split = 4)"). This reruns, at production settings
(256^3, 512 Mpc/h, 200 steps from z = 49, fixed amplitude, nu = +0.05 onset at z_on = 3, s8 normalisation, seed 1,
both phases, the same z outputs as production):
    A_nu+0.05_s8_s1{p,m}                 reading A
    B1_nu+0.05_s8_s1{p,m}_split{4,16,64}  reading B1 with 4, 16, 64 created particles per unit of created weight
    twin_onset_fa_s1{p,m}                LCDM twin
    null_s1{p,m}                         the twin with the nu = +0.05 creation schedule injected massless (weight 0),
                                         split 4, compared with the twin

Reading, fixed before any of these runs (2026-12-17):
    R_s = mode-weighted P_B1/P_A over 0.5 < k <= 1 h/Mpc at z = 0, per phase (score_production.band).
    "converged" if |R_64 / R_16 - 1| < 0.003, the change paired per phase and then averaged over the two phases.
    Null: mode-weighted P_null/P_twin over the same band; any departure from 1 there is noise.
    Expected for the null before running: exactly 1. Injected weight-0 particles do not source gravity and do not
    deposit (S3b: bitwise), so this null cannot see the shot noise of *massive* injected particles; the split
    sequence is the test of that.

    python split_conv.py list | job JOB [--threads 7] | run [--threads 7]      (OUT = paper3/out/split_conv)
Each job runs in its own process; a job is done when OUT/<job>/result.json exists (written last).
"""
from __future__ import annotations

import datetime as dt
import json
import os
import resource
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = HERE / "out" / "split_conv"
SPLITS = (4, 16, 64)
RSS = 1 if sys.platform == "darwin" else 1024


def jobs():
    out = []
    for ph in ("p", "m"):          # cheap first, split 64 last
        out += [f"twin_s1{ph}", f"A_s1{ph}", f"null_s1{ph}", f"B1_s1{ph}_split4"]
    out += [f"B1_s1{ph}_split16" for ph in "pm"] + [f"B1_s1{ph}_split64" for ph in "pm"]
    return out


def run_job(job, threads):
    import production as pr
    import sim
    import cosmology_sims as cs
    t0, start = time.time(), dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    r, ph = job.split("_")[0], job.split("_")[1][-1]
    split = int(job.split("split")[1]) if "split" in job else None
    pjob = {"twin": "twin_onset_fa", "null": "twin_onset_fa", "A": "A_nu+0.05_s8", "B1": "B1_nu+0.05_s8"}[r] + f"_s1{ph}"
    bg, tw, kw, om0 = pr.setup(pjob)
    reading = kw.pop("reading", "A")
    if split is not None:
        kw["exchange_kw"] = dict(split=split)
    o = sim.run(bg if bg is not None else tw, reading, tw, threads=threads, **dict(kw, z_out=()))  # set-up only
    g, pm = o["gravity"], o["gravity"].pm
    del o
    if r == "null":
        bgx = pr._onset_bg(__import__("linear"), 0.05)
        pm.set_exchange(1, sim._sc(bgx.m), massless=True, split=4)
    res, stats = {}, {}
    for z in pr.Z_OUT:
        g.run_to(z)
        tag = f"{z:.4f}"
        k, P, modes = cs.power_spectrum(pm.deposit(kw["n"], 2), kw["box"], order=2, threads=g.threads)
        res[f"pk_{tag}"] = np.array([k, P, modes])
        st = pm.exchange_stats()
        if st is not None:
            stats[tag] = dict(st)
    d = OUT / job
    d.mkdir(parents=True, exist_ok=True)
    np.savez(d / "result.tmp.npz", **res)
    os.replace(d / "result.tmp.npz", d / "result.npz")
    head = subprocess.run(["git", "-C", str(HERE), "rev-parse", "--short=12", "HEAD"], capture_output=True, text=True).stdout.strip()
    meta = dict(job=job, production_job=pjob, split=split, extra_scale=kw.get("extra_scale", 1.0), threads=threads,
                git=cs.__git_hash__, paper3_head=head, host=os.uname().nodename, platform=sys.platform, start=start,
                wall_s=round(time.time() - t0, 1), peak_rss_gb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * RSS / 2**30, 3),
                stats=stats, status="done")
    (d / "result.tmp.json").write_text(json.dumps(meta, default=float))
    os.replace(d / "result.tmp.json", d / "result.json")
    print(json.dumps({k: meta[k] for k in ("job", "wall_s", "peak_rss_gb")}), flush=True)


def run_all(threads):
    OUT.mkdir(parents=True, exist_ok=True)
    for job in jobs():
        if (OUT / job / "result.json").exists():
            continue
        (OUT / job).mkdir(parents=True, exist_ok=True)
        with open(OUT / job / "job.log", "a") as f:
            rc = subprocess.call([sys.executable, __file__, "job", job, "--threads", str(threads)], stdout=f, stderr=subprocess.STDOUT)
        print(f"{dt.datetime.now().isoformat(timespec='seconds')} {job} rc={rc}", flush=True)


def report():
    """The numbers for REPORT_ROUND2_PREP.md (mean ± SE over the two phases, n = 2)."""
    load = lambda j: (json.loads((OUT / j / "result.json").read_text()), np.load(OUT / j / "result.npz"))
    have = lambda j: (OUT / j / "result.json").exists()

    def band(pm, pt, lo=0.5, hi=1.0):
        k, Pm, modes = pm
        s = (k > lo) & (k <= hi)
        return float(np.sum(modes[s] * Pm[s] / pt[1][s]) / np.sum(modes[s]))

    def mse(v):
        v = np.asarray(v, float)
        return f"{v.mean():.5f} ± {v.std(ddof=1) / np.sqrt(v.size) if v.size > 1 else float('nan'):.5f} (n {v.size})"
    z0 = "pk_0.0000"
    R = {}
    print("| split | R = B1/A, 0.5 < k <= 1, z = 0 | phase + | phase - | created particles z = 0 (+) | wall s (+, -) | peak RSS GB (+, -) |")
    print("|---|---|---|---|---|---|---|")
    for s in SPLITS:
        v, meta = [], []
        for ph in "pm":
            b, a = f"B1_s1{ph}_split{s}", f"A_s1{ph}"
            if have(b) and have(a):
                mb = load(b)
                v.append(band(mb[1][z0], load(a)[1][z0]))
                meta.append(mb[0])
        if not v:
            continue
        R[s] = v
        inj = int(meta[0]["stats"]["0.0000"]["injected"])
        print(f"| {s} | {mse(v)} | {v[0]:.5f} | {v[1] if len(v) > 1 else float('nan'):.5f} | {inj} | "
              f"{', '.join(str(m['wall_s']) for m in meta)} | {', '.join(str(m['peak_rss_gb']) for m in meta)} |")
    for s1, s2 in ((4, 16), (16, 64)):
        if s1 in R and s2 in R and len(R[s1]) == len(R[s2]):
            d = [b / a - 1 for a, b in zip(R[s1], R[s2])]
            print(f"\nR_{s2}/R_{s1} - 1: {mse(d)}; per phase {', '.join(f'{x:+.5f}' for x in d)}"
                  + (f"; converged (|mean| < 0.003): {abs(np.mean(d)) < 0.003}" if s2 == 64 else ""))
    for ph in "pm":
        if have(f"null_s1{ph}") and have(f"twin_s1{ph}"):
            n, t = load(f"null_s1{ph}"), load(f"twin_s1{ph}")
            dev = max(float(np.max(np.abs(n[1][kk][1] / t[1][kk][1] - 1))) for kk in t[1].files)
            same = all(np.array_equal(n[1][kk], t[1][kk]) for kk in t[1].files)
            print(f"\nnull {ph}: band 0.5-1 = {band(n[1][z0], t[1][z0]):.6f}; max |P_null/P_twin - 1| over all k, all z = {dev:.2e};"
                  f" bitwise equal: {same}; massless injected = {int(n[0]['stats']['0.0000']['injected'])}")
    prod = HERE / "out" / "production"
    for ph in "pm":
        if have(f"B1_s1{ph}_split4") and have(f"A_s1{ph}"):
            pb, pa = (np.load(prod / f"{r}_nu+0.05_s8_s1{ph}" / "result.npz") for r in ("B1", "A"))
            here, there = band(load(f"B1_s1{ph}_split4")[1][z0], load(f"A_s1{ph}")[1][z0]), band(pb[z0], pa[z0])
            print(f"\nsplit 4 here vs production (pods, aarch64), phase {ph}: {here:.6f} vs {there:.6f} ({here / there - 1:+.1e})")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["list", "job", "run", "report"])
    ap.add_argument("job", nargs="?")
    ap.add_argument("--threads", type=int, default=7)
    a = ap.parse_args()
    if a.cmd == "list":
        print("\n".join(jobs()))
    elif a.cmd == "job":
        run_job(a.job, a.threads)
    elif a.cmd == "run":
        run_all(a.threads)
    else:
        report()
