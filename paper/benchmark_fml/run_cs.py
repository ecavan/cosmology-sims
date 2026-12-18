"""One cosmology-sims run per process.
    python run_cs.py MODEL N BOX SEED STEPS OUTDIR THREADS [ics]
MODEL: gr | fr (FofRGravity, |f_R0| = 1e-5, n = 1) | ndgp (NDGPGravity, r_c H0 = 1). PM, Zel'dovich start at a = 0.02,
default Cosmology() (h 0.674, Om 0.315, Ob 0.049, ns 0.965, sigma8 0.811, EH no-wiggle). With `ics` the initial
particles are also written as a Gadget-2 snapshot (OUTDIR/ics_sSEED) before the run, for FML.
Writes OUTDIR/cs_MODEL_sSEED.npy (final positions, Mpc/h) and .json (wall times, peak RSS)."""
import json
import resource
import sys
import time
from pathlib import Path

import numpy as np

import cosmology_sims as cs

model, n, box, seed, steps, outdir, threads = sys.argv[1:8]
n, box, seed, steps, threads = int(n), float(box), int(seed), int(steps), int(threads)
out = Path(outdir)
out.mkdir(parents=True, exist_ok=True)
t0 = time.perf_counter()
cosmo = cs.Cosmology()
kw = dict(n=n, box=box, seed=seed, steps=steps, method="pm", threads=threads, a_init=0.02, lpt=1)
sim = {"gr": lambda: cs.Gravity(cosmo, **kw), "fr": lambda: cs.FofRGravity(cosmo, 1e-5, **kw),
       "ndgp": lambda: cs.NDGPGravity(cosmo, 1.0, **kw)}[model]()
if "ics" in sys.argv[8:]:
    sim.save_gadget(out / f"ics_s{seed}.0")  # FML reads path.0, path.1, ...
    np.save(out / f"ics_s{seed}_cs_{model}.npy", np.asarray(sim.positions(), dtype=np.float64))
t1 = time.perf_counter()
sim.run_to(z=0.0)
t2 = time.perf_counter()
np.save(out / f"cs_{model}_s{seed}.npy", np.asarray(sim.positions(), dtype=np.float64))
res = {"code": "cosmology-sims", "version": cs.__version__, "model": model, "n": n, "box": box, "seed": seed,
       "steps": steps, "threads": threads, "z": sim.z, "wall_setup_s": t1 - t0, "wall_run_s": t2 - t1,
       "maxrss_self_kB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
if model in ("fr", "ndgp"):
    st = sim.solver_stats()
    res["solver_calls"] = len(st)
    res["solver_iters_total"] = int(sum(s[2] for s in st)) if len(st) else 0
(out / f"cs_{model}_s{seed}.json").write_text(json.dumps(res, indent=1, default=float))
print(json.dumps(res))
