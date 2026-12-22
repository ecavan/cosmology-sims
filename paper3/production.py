"""Paper 3 production round (PRODUCTION_RUNBOOK.md; matrix of PREDICTIONS.md "Production setup assumed").

    python production.py list                                   # the job list and count
    python production.py job JOB_ID [--threads 8]               # one run (normally started by `run`)
    python production.py run --pod I --of N [--workers 10] [--threads 8] [--deadline ISO] [--est est.json] [--only ID,..]
    python production.py manifest                               # concatenate every job's manifest line

One job = one run, in its own process, writing OUT/<job_id>/: result.npz (spectra, stats), result.json (metadata
and the manifest line; written last: the job is done when it parses with status "done"). `run` skips done jobs, so a new
pod resumes where the last stopped; it starts no job whose estimated wall time would cross --deadline.
OUT = $P3_OUT or ~/p3/out/production. Snapshots (seed 1, phase +, z = 0) go to $P3_SNAP or OUT/../snapshots, never to
git. Round 2 (run_round2.sh): P3_SPLIT sets split, P3_VEL_SNAP=1 also saves positions, momenta and weights at z = 0.5
for every job and momenta at z = 0; P3_N only for smoke tests.

Job id: <reading>_<coupling>_<norm>_s<seed><p|m>
  reading  twin, A, B1, B2, C (uniform-G C, running_g_own), CBC (Bibiano & Croton's delta G, H1 only)
  coupling flipped (P1 fit), nu+0.02, nu+0.05, nu-0.02, nu-0.05 (z_on = 3), onset (their shared twin), H1
  norm     fa (fixed primordial amplitude) or s8 (P2: sigma8 today matched to the twin by extra_scale)
"""
from __future__ import annotations

import concurrent.futures as cf
import dataclasses
import datetime as dt
import json
import os
import resource
import socket
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = Path(os.environ.get("P3_OUT", Path.home() / "p3" / "out" / "production"))
P1 = dict(h=0.6798066036374708, omega_b=0.022215832739135306, omega_bc_star=0.14152664139680046,
          nu=0.08804406390111266, z1=1.22, z2=2.16)                 # stage1_tests.P1, the flipped P1 fit
SEEDS, PHASES = (1, 2, 3, 4), ("p", "m")
ONSET = ("nu+0.02", "nu+0.05", "nu-0.02", "nu-0.05")
BCOUP = ("flipped", "nu+0.02", "nu+0.05")
N, BOX, STEPS = int(os.environ.get("P3_N", 256)), float(os.environ.get("P3_BOX", 512.0)), 200   # P3_N, P3_BOX: round 4
AMP = float(os.environ.get("P3_AMP", 1.0))   # round 4 item 1: initial amplitude x AMP (sigma8 of the base, twin and model)
SPLIT = int(os.environ.get("P3_SPLIT", 4))                          # created particles per unit weight (round 2: P3_SPLIT)
SNAP = Path(os.environ.get("P3_SNAP", OUT.parent / "snapshots"))    # particle snapshots: never in git
VEL_SNAP = os.environ.get("P3_VEL_SNAP") == "1"
SUMW = os.environ.get("P3_SUMW") == "1"     # round 9 (shot noise): also store sum w and sum w^2 at z = 2, 1, 0.5, 0                      # round 2: positions, momenta, weights at z = 0.5 (all jobs)
H1 = dict(nu=-0.004, om=0.3175, h=0.6711, omega_b=0.049, ns=0.9624, sigma8=0.8344, box=1024.0)
# outputs: z = 2, 1, 0.5, 0 and neighbours at d ln a = 0.02 around 0.5 (central) and below 0 (one-sided)
A05 = 1 / 1.5
Z_OUT = sorted({2.0, 1.0, 0.5, 0.0, 1 / (A05 * np.exp(-0.02)) - 1, 1 / (A05 * np.exp(0.02)) - 1,
                1 / np.exp(-0.02) - 1, 1 / np.exp(-0.04) - 1}, reverse=True)


def jobs():
    out = []
    for s in SEEDS:
        for ph in PHASES:
            t = f"_s{s}{ph}"
            out += [f"twin_flipped_fa{t}", f"twin_onset_fa{t}", f"twin_H1_fa{t}", f"C_H1_fa{t}", f"CBC_H1_fa{t}"]
            for c in ("flipped",) + ONSET:
                out += [f"A_{c}_fa{t}", f"C_{c}_fa{t}"]
            for c in BCOUP:
                out += [f"{r}_{c}_fa{t}" for r in ("B1", "B2")] + [f"{r}_{c}_s8{t}" for r in ("A", "B1", "B2")]
    order = {"B1": 0, "B2": 0, "CBC": 1, "C": 1, "A": 2, "twin": 3}        # B first: it cannot resume
    return sorted(out, key=lambda j: (order[j.split("_")[0]], j))


def parse(job):
    r, c, norm, sp = job.split("_")
    return r, c, norm, int(sp[1:-1]), sp[-1] == "m"


def _onset_bg(L, nu):
    return L.onset(0.31 * (1 + 3.0) ** (3 * nu), nu, 3.0)          # stage1_tests.onset_bg


def setup(job):
    """(model background or None, twin background, run kwargs, Omega_m today of the run) for a job."""
    import linear as L
    import sim
    import cosmology_sims as cs
    r, c, norm, seed, flip = parse(job)
    kw = dict(n=N, box=BOX, steps=STEPS, seed=seed, paired=flip, z_out=())
    zi = 1 / sim.A_INIT - 1
    if c == "H1":
        tw = L.lcdm(H1["om"])
        kw.update(box=H1["box"], base=cs.Cosmology(h=H1["h"], omega_m=H1["om"], omega_b=H1["omega_b"], ns=H1["ns"],
                                                   sigma8=H1["sigma8"]))
        if r == "twin":
            return None, tw, dict(kw, mode_twin=True), tw.om0
        bgc = L.running_g_own(H1["om"], lambda a: H1["nu"] + 0 * np.asarray(a, float))
        start = None
        if r == "CBC":                                             # stage1_tests.s5b_v
            g_eff, t = L.bc_delta_g(bgc)
            x3 = np.log(L.A_INIT)
            start = (L.A_INIT, np.interp(x3, t["x"], np.gradient(t["delta"], t["x"])) / np.interp(x3, t["x"], t["delta"]))
            bgc = dataclasses.replace(bgc, g=g_eff)
        gb, gt = L.solve(bgc, "C", [zi, 0.0], start=start), L.solve(tw, "A", [zi, 0.0])
        return bgc, tw, dict(kw, reading="C", extra_scale=float(gb.D[0] / gt.D[0]), ic_f=float(gb.f_delta[0])), bgc.om0
    bg = L.flipped(**P1) if c in ("flipped",) else _onset_bg(L, float(c[2:])) if c != "onset" else _onset_bg(L, 0.02)
    tw = L.twin(bg)
    kw["base"] = cs.Cosmology(omega_m=float(tw.om0), sigma8=0.811 * AMP)
    if r == "twin":
        return None, tw, dict(kw, mode_twin=True), tw.om0
    if r == "C":                                                   # uniform-G C with ic_f (S7)
        bgc = L.running_g_own(tw.om0, bg.nu, bg.cuts)
        return bgc, tw, dict(kw, reading="C", ic_f=float(L.solve(bgc, "C", [zi]).f_delta[0])), bgc.om0
    if r in ("B1", "B2"):
        kw["exchange_kw"] = dict(split=SPLIT)
    if norm == "s8":
        kw["extra_scale"] = s8_scale(bg, "B1" if r == "B1p" else r, tw, kw["base"])   # B1p: B1's linear theory
    return bg, tw, dict(kw, reading=r), bg.om0


def s8_scale(bg, r, tw, base):
    """extra_scale that makes the model's linear sigma8 today equal the twin's (same delta at a_init otherwise):
    [D_t(0)/D_t(a_init)] / [D_m(0)/D_m(a_init)], each from linear.solve started on the core's own IC growth rate."""
    import linear as L
    import sim
    import cosmology_sims as cs
    zi = 1 / sim.A_INIT - 1
    f = lambda cosmo: cs.Gravity(cosmo, n=16, box=BOX, a_init=sim.A_INIT, steps=STEPS).pm.growth(sim.A_INIT)[1]
    ft = f(sim.cosmo_for(tw, "A", base, lcdm=True))
    fm = f(sim.cosmo_for(bg, r, base))
    gt = L.solve(tw, "A", [zi, 0.0], start=(sim.A_INIT, ft))
    gm = L.solve(bg, r, [zi, 0.0], start=(sim.A_INIT, fm))
    return float((gt.D[1] / gt.D[0]) / (gm.D[1] / gm.D[0]))


def halo_masses(pm, box, n, om0):
    """FoF (b = 0.2 of the initial mean spacing box/n), masses = Omega_m0 rho_crit V x (group weight / total weight),
    >= 100 members counted in particles (cs.find_halos with weights). Returns (mass, members)."""
    import cosmology_sims as cs
    h = cs.find_halos(pm.positions(), box, 0.2, 100, om0, weights=pm.weights(), n_lattice=n)
    return h.mass, h.members


def run_job(job, threads):
    import sim
    import stats
    import cosmology_sims as cs
    t0, start = time.time(), dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    r, c, norm, seed, flip = parse(job)
    bg, tw, kw, om0 = setup(job)
    reading = kw.pop("reading", "A")
    box, n = kw["box"], kw["n"]
    o = sim.run(bg if bg is not None else tw, reading, tw, threads=threads, **kw)
    g, pm = o["gravity"], o["gravity"].pm
    e_of = (lambda a: float(tw.e(a))) if bg is None else (lambda a: float(bg.e(a)))
    res, meta = {}, dict(job=job, reading=r, coupling=c, norm=norm, seed=seed, flipped=flip, n=n, box=box,
                         steps=kw["steps"], om0_today=float(om0), extra_scale=kw.get("extra_scale", 1.0),
                         ic_f=kw.get("ic_f"), split=SPLIT if r in ("B1", "B2") else None, z_out=Z_OUT, stats={})
    for z in Z_OUT:
        g.run_to(z)
        tag = f"{z:.4f}"
        k, P, modes = cs.power_spectrum(pm.deposit(n, 2), box, order=2, threads=g.threads)
        res[f"pk_{tag}"] = np.array([k, P, modes])
        if SUMW and tag in ("2.0000", "1.0000", "0.5000", "0.0000"):   # output only: reads the weights, changes nothing
            w = np.asarray(pm.weights(), np.float64)
            res[f"sumw_{tag}"] = np.array([w.sum(), np.sum(w * w), float(w.size)])
        st = pm.exchange_stats()
        if st is not None:
            meta["stats"][tag] = dict(st)
        if tag in ("0.5000", "0.0000"):
            dk, tk = stats.fields_k(pm, n, box, 1 / (1 + z), e_of)
            res[f"tpi_{tag}"] = np.array(stats.spectra(dk, tk, n, box))   # k, P_dd, P_dt, P_tt, modes
            del dk, tk
        if tag == "0.5000" and VEL_SNAP:
            snap_save(job, "z0.5", pm)
        if tag == "0.5000":
            mp = cs.rsd_multipoles(g)
            res["rsd_0.5000"] = np.array([np.asarray(getattr(mp, f), float) for f in ("k", "P0", "P2", "P_real", "modes")])
        if tag == "0.0000":
            res["halo_mass"], res["halo_members"] = halo_masses(pm, box, n, om0)
            if seed == 1 and not flip:
                snap_save(job, "z0", pm, mom=VEL_SNAP, w=r in ("B1", "B2", "B1p"))
    d = OUT / job
    d.mkdir(parents=True, exist_ok=True)
    np.savez(d / "result.npz", **res)
    head = subprocess.run(["git", "-C", str(HERE), "rev-parse", "--short=12", "HEAD"], capture_output=True, text=True).stdout.strip()
    meta.update(git=cs.__git_hash__, paper3_head=head, host=socket.gethostname(), threads=threads, start=start,
                end=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), wall_s=round(time.time() - t0, 1),
                peak_rss_gb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20, 3), status="done")
    (d / "result.json").write_text(json.dumps(meta, default=float))    # last: the job is done when it parses
    print(json.dumps({k: meta[k] for k in ("job", "wall_s", "peak_rss_gb", "status")}), flush=True)


def snap_save(job, tag, pm, mom=True, w=True):
    SNAP.mkdir(parents=True, exist_ok=True)
    np.save(SNAP / f"{job}_{tag}_pos.npy", np.asarray(pm.positions(), np.float32))
    if mom:
        np.save(SNAP / f"{job}_{tag}_mom.npy", np.asarray(pm.momenta(), np.float32))
    if w:
        np.save(SNAP / f"{job}_{tag}_w.npy", np.asarray(pm.weights(), np.float32))


def done(job):
    try:
        return json.loads((OUT / job / "result.json").read_text()).get("status") == "done"
    except (OSError, ValueError):
        return False


def run_pool(a):
    todo = [j for i, j in enumerate(a.only or jobs()) if (a.only or i % a.of == a.pod) and not done(j)]
    est = json.loads(Path(a.est).read_text()) if a.est else {}
    deadline = dt.datetime.fromisoformat(a.deadline).timestamp() if a.deadline else None
    log = OUT / f"pool_pod{a.pod}.log"
    OUT.mkdir(parents=True, exist_ok=True)

    def say(msg):
        with open(log, "a") as f:
            f.write(f"{dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')} {msg}\n")

    def one(job):
        need = est.get(job.split("_")[0], 0.0)
        if deadline and time.time() + need > deadline:
            say(f"SKIP {job}: est {need:.0f} s would cross the deadline")
            return job, "skipped"
        say(f"start {job}")
        d = OUT / job
        d.mkdir(parents=True, exist_ok=True)
        with open(d / "job.log", "a") as f:
            rc = subprocess.call([sys.executable, __file__, "job", job, "--threads", str(a.threads)], stdout=f,
                                 stderr=subprocess.STDOUT, env=dict(os.environ, OMP_NUM_THREADS="1"))
        if rc != 0:
            (d / "failed.json").write_text(json.dumps(dict(job=job, rc=rc, status="failed",
                                                           end=dt.datetime.now(dt.timezone.utc).isoformat())))
        say(f"end {job} rc={rc}")
        return job, rc
    say(f"pool start: {len(todo)} jobs, workers {a.workers}, threads {a.threads}, deadline {a.deadline}")
    with cf.ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(one, todo))
    say("pool ALL DONE")


def manifest():
    for d in sorted(OUT.iterdir()):
        for f in ("result.json", "failed.json"):
            if (d / f).exists():
                m = json.loads((d / f).read_text())
                m.pop("stats", None), m.pop("z_out", None)
                print(json.dumps(m))


def _check():
    j = jobs()
    assert len(j) == len(set(j)) == 240, len(j)
    assert parse("B1_nu+0.05_s8_s3m") == ("B1", "nu+0.05", "s8", 3, True)
    assert sum(x.startswith("B") for x in j) == 2 * 3 * 2 * 8 and j[0].startswith("B")
    assert abs(Z_OUT[-1]) < 1e-12 and len(Z_OUT) == 8


if __name__ == "__main__":
    import argparse
    _check()
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["list", "job", "run", "manifest"])
    ap.add_argument("job", nargs="?")
    ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--pod", type=int, default=0)
    ap.add_argument("--of", type=int, default=1)
    ap.add_argument("--deadline")
    ap.add_argument("--est")
    ap.add_argument("--only", type=lambda s: s.split(","))
    a = ap.parse_args()
    if a.cmd == "list":
        j = jobs()
        print("\n".join(j))
        print(f"# {len(j)} jobs")
    elif a.cmd == "job":
        run_job(a.job, a.threads)
    elif a.cmd == "run":
        run_pool(a)
    else:
        manifest()
