"""Round-2 prep, item 1: is P2 (B1 above A at fixed sigma8, 0.5 < k <= 1 h/Mpc) physical or injection noise?

Production used split = 4 (production.SPLIT; STAGE2 "B1 and B2 (split = 4)"). This reruns, at production settings
(256^3, 512 Mpc/h, 200 steps from z = 49, fixed amplitude, nu = +0.05 onset at z_on = 3, s8 normalisation, seed 1,
both phases, the same z outputs as production):
(round 2: seeds 1-4, PREDICTIONS.md "Round 2" step 1; job names <r>_s<seed><p|m>[_split<x>])
    A_nu+0.05_s8_s<seed>{p,m}                 reading A
    B1_nu+0.05_s8_s<seed>{p,m}_split{4,16,64}  reading B1 with 4, 16, 64 created particles per unit of created weight
    twin_onset_fa_s<seed>{p,m}                LCDM twin
    null_s<seed>{p,m}                         the twin with the nu = +0.05 creation schedule injected massless (weight 0),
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


SEEDS = (1, 2, 3, 4)               # round 2 (PREDICTIONS.md "Round 2", step 1): 4 seeds x 2 phases


def jobs(seeds=SEEDS):
    out = []
    for s in seeds:
        for ph in ("p", "m"):
            out += [f"twin_s{s}{ph}", f"A_s{s}{ph}", f"null_s{s}{ph}"] + [f"B1_s{s}{ph}_split{x}" for x in SPLITS]
    return out


def parse(job):
    """'B1_s3m_split16' -> ('B1', 3, 'm', 16); split None for twin, A, null"""
    r, sp = job.split("_")[:2]
    return r, int(sp[1:-1]), sp[-1], int(job.split("split")[1]) if "split" in job else None


def run_job(job, threads):
    import production as pr
    import sim
    import cosmology_sims as cs
    t0, start = time.time(), dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    r, seed, ph, split = parse(job)
    pjob = {"twin": "twin_onset_fa", "null": "twin_onset_fa", "A": "A_nu+0.05_s8", "B1": "B1_nu+0.05_s8"}[r] + f"_s{seed}{ph}"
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
    """Step 1 numbers for STAGE3.md (PREDICTIONS.md "Round 2"): mean ± SE over realisations (seed x phase), with n."""
    load = lambda j: (json.loads((OUT / j / "result.json").read_text()), np.load(OUT / j / "result.npz"))
    have = lambda j: (OUT / j / "result.json").exists()
    reals = [f"s{s}{ph}" for s in SEEDS for ph in "pm"]

    def band(pm, pt, lo=0.5, hi=1.0):
        k, Pm, modes = pm
        s = (k > lo) & (k <= hi)
        return float(np.sum(modes[s] * Pm[s] / pt[1][s]) / np.sum(modes[s]))

    def ms(v):
        v = np.asarray(v, float)
        return v.mean(), (v.std(ddof=1) / np.sqrt(v.size) if v.size > 1 else float("nan")), v.size
    fmt = lambda v: "{:.5f} ± {:.5f} (n {})".format(*ms(v))
    z0 = "pk_0.0000"
    R = {}
    print("| split | R = P_B1/P_A, 0.5 < k <= 1, z = 0 | created particles z = 0, s1p | wall s median | peak RSS GB max |")
    print("|---|---|---|---|---|")
    for s in SPLITS:
        R[s], meta = {}, []
        for r in reals:
            b, a = f"B1_{r}_split{s}", f"A_{r}"
            if have(b) and have(a):
                mb = load(b)
                R[s][r] = band(mb[1][z0], load(a)[1][z0])
                meta.append(mb[0])
        if not R[s]:
            continue
        inj = meta[0]["stats"]["0.0000"]["injected"] if meta[0]["stats"] else float("nan")
        print(f"| {s} | {fmt(list(R[s].values()))} | {inj:.0f} | {np.median([m['wall_s'] for m in meta]):.0f} | "
              f"{max(m['peak_rss_gb'] for m in meta):.2f} |")
    conv = {}
    for s1, s2 in ((4, 16), (16, 64)):
        common = [r for r in reals if r in R.get(s1, {}) and r in R.get(s2, {})]
        if len(common) < 2:
            continue
        d = [R[s2][r] / R[s1][r] - 1 for r in common]
        m, se, n = ms(d)
        conv[(s1, s2)] = abs(m) + 2 * se < 0.003 if n == len(reals) else None
        print(f"\nR_{s2}/R_{s1} - 1 = {fmt(d)}; |mean| + 2 SE = {abs(m) + 2 * se:.5f}; "
              f"converged (J: |mean| + 2 SE < 0.003): {conv[(s1, s2)]}; literal |mean| < 0.003: {abs(m) < 0.003}"
              + ("" if n == len(reals) else f" (INCOMPLETE: {n} of {len(reals)})"))
    if conv.get((16, 64)) is not None:
        star = (4 if conv.get((4, 16)) else 16) if conv[(16, 64)] else "not established (>= 64)"
        print(f"\nS* = {star}")
    nv, eq = [], []
    for r in reals:
        if have(f"null_{r}") and have(f"twin_{r}"):
            n, t = load(f"null_{r}"), load(f"twin_{r}")
            nv.append(band(n[1][z0], t[1][z0]))
            eq.append(all(np.array_equal(n[1][kk], t[1][kk]) for kk in t[1].files))
    if nv:
        m, se, k = ms(nv)
        print(f"\nnull: P_null/P_twin, 0.5 < k <= 1, z = 0: {fmt(nv)}; excess {m - 1:+.2e}; noise (> +0.003): "
              f"{m - 1 > 0.003}; bitwise equal to the twin in {sum(eq)}/{len(eq)}")
    prod = HERE / "out" / "production"
    dd = []
    for r in reals:
        if have(f"B1_{r}_split4") and have(f"A_{r}") and (prod / f"B1_nu+0.05_s8_{r}" / "result.npz").exists():
            pb, pa = (np.load(prod / f"{x}_nu+0.05_s8_{r}" / "result.npz") for x in ("B1", "A"))
            dd.append(band(load(f"B1_{r}_split4")[1][z0], load(f"A_{r}")[1][z0]) / band(pb[z0], pa[z0]) - 1)
    if dd:
        print(f"\nsplit 4 here vs round-1 production, R ratio - 1: max |.| {max(map(abs, dd)):.1e} (n {len(dd)})")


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
