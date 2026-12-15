"""One FML SimulationCode run per process, from the cosmology-sims initial conditions of the same seed.
    python run_fml.py MODEL N BOX SEED STEPS OUTDIR THREADS NBODY TEMPLATE
Writes the parameter file from FML's own template (SimulationCode/parameterfile.lua) with the overrides below, runs
NBODY under /usr/bin/time -v and writes OUTDIR/fml_MODEL_sSEED.npy (final positions, Mpc/h) and .json."""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

from gadget import read_positions

model, n, box, seed, steps, outdir, threads, nbody, template = sys.argv[1:10]
FORCE_DECONV = "false" if "nodeconv" in sys.argv[10:] else "true"   # TSC, window divided out as cosmology-sims deconv=2
# Fallback after the frozen runs failed (RESULTS.md): FML's exact f(R)/DGP solvers abort with TSC in this build, so
# `cic` runs FML with CIC assignment (window still divided out), GR included, to form boosts within FML
ASSIGN = "CIC" if "cic" in sys.argv[10:] else "TSC"
# Diagnostic after the fallback (RESULTS.md): `rel` uses FML's relative multigrid stopping rule (residual < 1e-5 x
# rms of the linear source) in place of its absolute default, which ran 0 V-cycles for about half the steps
REL = "rel" in sys.argv[10:]
n, box, seed, steps = int(n), float(box), int(seed), int(steps)
out = Path(outdir).resolve()
name = f"fml_{model}_s{seed}" + ("_nodeconv" if FORCE_DECONV == "false" else "") + ("_cic" if ASSIGN == "CIC" else "") + ("_rel" if REL else "")
run = out / name
run.mkdir(parents=True, exist_ok=True)

over = {
    "simulation_name": f'"{name}"', "simulation_boxsize": f"{box}", "simulation_use_cola": "false",
    "cosmology_model": '"LCDM"', "cosmology_OmegaCDM": f"{0.315 - 0.049}", "cosmology_Omegab": "0.049",
    "cosmology_h": "0.674", "cosmology_ns": "0.965", "cosmology_Neffective": "0.0", "cosmology_TCMB_kelvin": "1e-6",
    "gravity_model": {"gr": '"GR"', "fr": '"f(R)"', "ndgp": '"DGP"'}[model],
    "gravity_model_fofr_fofr0": "1e-5", "gravity_model_fofr_nfofr": "1.0", "gravity_model_fofr_exact_solution": "true",
    "gravity_model_dgp_rcH0overc": "1.0", "gravity_model_dgp_exact_solution": "true",
    "particle_Npart_1D": f"{n}", "output_redshifts": "{0.0}", "output_particles": "true",
    "output_fileformat": '"GADGET"', "output_folder": f'"{run}"', "timestep_nsteps": f"{{{steps}}}",
    "timestep_method": '"Quinn"', "timestep_algorithm": '"KDK"', "timestep_scalefactor_spacing": '"logarithmic"',
    "ic_random_field_type": '"read_particles"', "ic_reconstruct_gadgetfilepath": f'"{out / f"ics_s{seed}"}"',
    "ic_reconstruct_exact": "true", "ic_type_of_input": '"powerspectrum"',
    "ic_input_filename": f'"{Path(__file__).resolve().parent / "pk_lin_z0_cs.txt"}"', "ic_input_redshift": "0.0",
    "ic_sigma8_normalization": "false", "ic_initial_redshift": "49.0", "ic_nmesh": f"{n}", "force_nmesh": f"{n}",
    "force_density_assignment_method": f'"{ASSIGN}"', "force_deconvolve_window": FORCE_DECONV,
    "pofk": "false", "pofk_every_step": "false", "fof": "false", "lightcone": "false",
}
text = Path(template).read_text()
for key, val in over.items():
    pat = re.compile(rf"^(\s*){re.escape(key)}\s*=.*$", re.M)
    if not pat.search(text):
        raise SystemExit(f"{key} not in template")
    text = pat.sub(lambda m: f"{m.group(1)}{key} = {val}", text, count=1)
if REL:
    text += '\nmultigrid_convergence_criterion = "relative"\nmultigrid_solver_residual_convergence = 1e-5\n'
pfile = run / "params.lua"
pfile.write_text(text)
env = {"OMP_NUM_THREADS": threads, "PATH": "/usr/bin:/bin"}
t0 = time.perf_counter()
p = subprocess.run(["/usr/bin/time", "-v", nbody, str(pfile)], cwd=run, env=env, capture_output=True, text=True)
t1 = time.perf_counter()
(run / "stdout.txt").write_text(p.stdout)
(run / "stderr.txt").write_text(p.stderr)
rss = re.search(r"Maximum resident set size \(kbytes\): (\d+)", p.stderr)
res = {"code": "FML", "model": model, "n": n, "box": box, "seed": seed, "steps": steps, "threads": int(threads),
       "returncode": p.returncode, "wall_total_s": t1 - t0, "maxrss_kB": int(rss.group(1)) if rss else None}
snap = sorted(run.glob("snapshot_*_z0.000*/gadget_z0.000*"))
if p.returncode == 0 and snap:
    x, hdr = read_positions(str(snap[0]).rsplit(".", 1)[0] if str(snap[0]).split(".")[-1].isdigit() else str(snap[0]))
    np.save(out / f"{name}.npy", x)
    res["snapshot_a"] = hdr["a"]
    res["npart_read"] = int(len(x))
(out / f"{name}.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res))
