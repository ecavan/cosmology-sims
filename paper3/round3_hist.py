"""Round 3 (c): growth-history test (PREDICTIONS.md "Round 3" (c)). An LCDM run (the onset twin's background) whose
linear D(a) equals B1's (nu = +0.05 onset, s8) through a scale-independent growth source g(a) = G_eff/G, from B1 s8's
initial delta (same phases) and initial growth rate. B1's dD/dln a jumps at onset (z = 3: theta is continuous,
D' = -theta - psi D), which a growth source can only give as an impulse: the momenta are scaled by f_after/f_before at
a_on, and g(a) uses one-sided derivatives on each side. Velocities are LCDM's; only the growth history is matched.

    python round3_hist.py check                  # g(a) table and the 1e-4 check of linear.solve against B1's D(a)
    python round3_hist.py check [B2]
    python round3_hist.py job hist_s<seed><p|m> [--threads 8]     (histB2_s<seed><p|m>: B2's history, extra X8;
                                                                   P3_N=512 for extra X5)
Output: OUT/<job>/result.{npz,json} with P(k) at production's Z_OUT (OUT = $P3_OUT or $P3_WORK/r3/out/hist).
No package code is changed (reading C's mechanism: sim.run(..., "C", ...) with bg.g)."""
from __future__ import annotations

import dataclasses
import datetime as dt
import json
import os
import resource
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = Path(os.environ.get("P3_OUT", Path(os.environ.get("P3_WORK", "p3_work")) / "r3" / "out" / "hist"))


def background(reading="B1"):
    """(bgh, extra_scale, ic_f, worst relative D mismatch) for the history-matched LCDM run."""
    import linear as L
    import production as pr
    import sim
    bg, tw, kw, _ = pr.setup(f"{reading}_nu+0.05_s8_s1p")
    x_on = np.log(0.25)                                  # onset at z_on = 3: B1's D' jumps there (theta continuous,
    xs = (np.linspace(np.log(sim.A_INIT), x_on - 1e-9, 4001), np.linspace(x_on + 1e-9, 0.0, 4001))   # D' = -theta - psi D)
    f0 = float(L.solve(bg, reading, [1 / sim.A_INIT - 1]).f_delta[0])
    parts = []
    for xx in xs:                                        # one-sided derivatives on each side of the jump
        gb = L.solve(bg, reading, 1 / np.exp(xx) - 1, start=(sim.A_INIT, f0))
        dD = gb.f_delta * gb.D
        a = np.exp(xx)
        parts.append((xx, gb.D, gb.f_delta, (np.gradient(dD, xx) + (2 + tw.dlne(a)) * dD) / (1.5 * tw.om_a(a) * gb.D)))
    (x1, D1, f1, g1), (x2, D2, f2, g2) = parts
    jump = float(f2[0] / f1[-1])                         # momenta x jump at a_on: the impulsive part of the source
    x, D, fd, g = np.concatenate([x1, x2[1:]]), np.concatenate([D1, D2[1:]]), np.concatenate([f1, f2[1:]]), np.concatenate([g1, g2[1:]])
    zs = 1 / np.exp(x) - 1
    gfun = lambda aa: np.interp(np.log(np.clip(aa, np.exp(x[0]), 1.0)), x, g)
    bgh = dataclasses.replace(tw, g=gfun)
    # B's s8 initial delta. sim.run sets _delta0 = delta0 x ic_growth(tw)/ic_growth(bg) x extra and the core displaces
    # with its own D(a_init)/D(1) = ic_growth(bg), so B's start is delta0 x ic_growth(tw) x extra_B; the hist run's is
    # delta0 x ic_growth(tw) x extra (ic_growth(bgh) = ic_growth(tw)). Hence extra = extra_B. (Before 18:20 UTC on
    # 2026-12-18 this was extra_B x ic_growth(tw)/ic_growth(bg), 2.2 % too low in delta: the registered validity
    # check caught it; those runs are reported as invalid.)
    extra = float(kw["extra_scale"])
    ic_f = float(fd[0])
    # linear check with the jump: solve to a_on, scale theta by `jump`, continue (C has no psi term)
    lo = L.solve(bgh, "C", [3.0], start=(sim.A_INIT, ic_f))
    hi = L.solve(dataclasses.replace(bgh), "C", 1 / np.exp(x2[::400]) - 1, start=(0.25, float(lo.f_delta[0]) * jump))
    hi_D = hi.D * float(lo.D[0]) / 0.25                   # solve(start=(a0, f)) starts from delta = a0
    lo_all = L.solve(bgh, "C", 1 / np.exp(x1[::400]) - 1, start=(sim.A_INIT, ic_f))
    worst = float(max(np.max(np.abs(lo_all.D / D1[::400] - 1)), np.max(np.abs(hi_D / D2[::400] - 1))))
    return bgh, tw, kw, extra, ic_f, worst, (x, g, jump)


def check():
    bgh, tw, kw, extra, ic_f, worst, (x, g, jump) = background(sys.argv[2] if len(sys.argv) > 2 else "B1")
    print(json.dumps(dict(extra_scale=extra, ic_f=ic_f, momentum_jump_at_onset=jump, max_rel_D_mismatch=worst, g_min=float(g.min()), g_max=float(g.max()),
                          g_at_z0=float(g[-1]), g_at_zon=float(np.interp(np.log(0.25), x, g)))))
    assert worst < 1e-4, f"linear D mismatch {worst}"


def run_job(job, threads):
    import cosmology_sims as cs
    import production as pr
    import sim
    t0, start = time.time(), dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    seed, flip = int(job.split("_s")[1][:-1]), job.endswith("m")
    reading = "B2" if job.startswith("histB2") else "B1"   # extra X8: history of B2
    bgh, tw, kw, extra, ic_f, worst, (_, _, jump) = background(reading)
    assert worst < 1e-4
    o = sim.run(bgh, "C", tw, n=kw["n"], box=kw["box"], steps=kw["steps"], seed=seed, paired=flip, base=kw["base"],
                threads=threads, extra_scale=extra, ic_f=ic_f, z_out=())
    g, pm = o["gravity"], o["gravity"].pm
    g.run_to(3.0)                                        # onset: the impulsive part of the growth source
    pm.scale_momenta(jump)
    res = {}
    for z in pr.Z_OUT:
        g.run_to(z)
        k, P, modes = cs.power_spectrum(pm.deposit(kw["n"], 2), kw["box"], order=2, threads=g.threads)
        res[f"pk_{z:.4f}"] = np.array([k, P, modes])
    d = OUT / job
    d.mkdir(parents=True, exist_ok=True)
    np.savez(d / "result.npz", **res)
    meta = dict(job=job, reading=reading, n=kw["n"], seed=seed, flipped=flip, extra_scale=extra, ic_f=ic_f, momentum_jump=jump, max_rel_D_mismatch=worst, git=cs.__git_hash__,
                threads=threads, start=start, wall_s=round(time.time() - t0, 1),
                peak_rss_gb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20, 3), status="done")
    (d / "result.json").write_text(json.dumps(meta))      # last: the job is done when it parses
    print(json.dumps(meta), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "check":
        check()
    else:
        th = int(sys.argv[sys.argv.index("--threads") + 1]) if "--threads" in sys.argv else 8
        run_job(sys.argv[2], th)
