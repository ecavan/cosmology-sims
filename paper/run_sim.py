"""One simulation per process, with the installed package (import cosmology_sims as cs). Used by items C, D, E and G.
    python run_sim.py TAG MODEL N BOX SEED STEPS METHOD [key=value ...]
MODEL: gr | yukawa (beta=0.3, range=20 -> mu = 1/range h/Mpc) | linfr (linear Hu-Sawicki, fr0) | fr (screened
Hu-Sawicki, FofRGravity, fr0) | ndgp (NDGPGravity, rc=1) | cpl (w0, wa; sigma8=...).
Options: z=0 threads=8 fr0=1e-5 rc=1 beta=0.3 range=20 w0=-0.85 wa=-0.6 sigma8=0.811 pk=1 symm=0 (symmetron:
L_C=2 smooth=2 z_star=-0.3 z_end=-0.2).
Writes out/runs/TAG.npz (k, P, modes; for symm also the chi, eps and density slices) and out/runs/TAG.json (settings,
wall time of construction and run, peak RSS of this process, memory_estimate, solver stats summary)."""
import json
import os
import resource
import sys
import time
from pathlib import Path

import numpy as np

import cosmology_sims as cs

HERE = Path(__file__).parent
tag, model, n, box, seed, steps, method = sys.argv[1:8]
n, box, seed, steps = int(n), float(box), int(seed), int(steps)
opt = {"z": 0.0, "threads": 8, "fr0": 1e-5, "rc": 1.0, "beta": 0.3, "range": 20.0, "w0": -0.85, "wa": -0.6,
       "sigma8": 0.811, "pk": 1, "symm": 0, "L_C": 2.0, "smooth": 2.0, "z_star": -0.3, "z_end": -0.2}
for kv in sys.argv[8:]:
    k, v = kv.split("=")
    opt[k] = float(v)
th = int(opt["threads"])
out = HERE / "out" / "runs"
out.mkdir(parents=True, exist_ok=True)

load0 = os.getloadavg()
t0 = time.perf_counter()
kw = dict(n=n, box=box, seed=seed, steps=steps, method=method, threads=th)
if model == "cpl":
    cosmo = cs.Cosmology(model="cpl", w0=opt["w0"], wa=opt["wa"], sigma8=opt["sigma8"])
else:
    cosmo = cs.Cosmology(sigma8=opt["sigma8"])
if model == "gr" or model == "cpl":
    sim = cs.Gravity(cosmo, **kw)
elif model == "yukawa":
    sim = cs.Gravity(cosmo, mg=("yukawa", opt["beta"], 1.0 / opt["range"]), **kw)
elif model == "linfr":
    sim = cs.Gravity(cosmo, mg=("hs", opt["fr0"]), **kw)
elif model == "fr":
    sim = cs.FofRGravity(cosmo, opt["fr0"], **kw)
elif model == "ndgp":
    sim = cs.NDGPGravity(cosmo, opt["rc"], **kw)
else:
    raise SystemExit(f"unknown model {model}")
t1 = time.perf_counter()
res = {"tag": tag, "model": model, "n": n, "box": box, "seed": seed, "steps": steps, "method": method, "opt": opt,
       "cs_version": cs.__version__}
arrays = {}
if opt["symm"]:
    field = cs.Symmetron(sim, L_C=opt["L_C"], z_star=opt["z_star"], smooth=opt["smooth"], z_end=opt["z_end"])
    field.run_to(opt["z_end"])
    t2 = time.perf_counter()
    res["measure"] = {k: float(v) for k, v in field.measure().items()}
    res["z"] = field.z
    j = n // 2
    arrays["chi_slice"] = np.asarray(field.chi())[j].astype(np.float32)
    arrays["eps_slice"] = np.asarray(field.eps())[j].astype(np.float32)
    res["memory_estimate_bytes"] = cs.memory_estimate("symmetron", n, quiet=True)
else:
    sim.run_to(z=opt["z"])
    t2 = time.perf_counter()
    res["z"] = sim.z
    if opt["pk"]:
        ps = sim.power_spectrum()
        arrays.update(k=ps.k, P=ps.P, modes=ps.modes, P_lin=ps.linear())
    res["memory_estimate_bytes"] = cs.memory_estimate("gravity", n, quiet=True)
    if model in ("fr", "ndgp"):
        st = sim.solver_stats()
        res["solver_calls"] = len(st)
        res["solver_last"] = [float(x) for x in st[-1]] if len(st) else None
        res["solver_iters_total"] = int(sum(s[2] for s in st)) if len(st) else 0
res["wall_setup_s"] = t1 - t0
res["wall_run_s"] = t2 - t1
res["loadavg_start"], res["loadavg_end"] = load0, os.getloadavg()
res["maxrss_bytes"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss  # bytes on macOS
np.savez(out / f"{tag}.npz", **arrays)
(out / f"{tag}.json").write_text(json.dumps(res, indent=1, default=float))
print(f"{tag}: run {res['wall_run_s']:.1f} s, setup {res['wall_setup_s']:.1f} s, peak RSS {res['maxrss_bytes'] / 1e9:.2f} GB")
