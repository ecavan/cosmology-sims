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


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["list", "job", "run"])
    ap.add_argument("job", nargs="?")
    ap.add_argument("--threads", type=int, default=7)
    a = ap.parse_args()
    if a.cmd == "list":
        print("\n".join(jobs()))
    elif a.cmd == "job":
        run_job(a.job, a.threads)
    else:
        run_all(a.threads)
