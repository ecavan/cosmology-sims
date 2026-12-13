"""Rerun validation tests B7.2 (screened f(R), |f_R0| = 1e-5, vs e-MANTIS) and B8.3 (nDGP, r_c H0 = 1, vs nDGPemu) with
their own scripts (validation/v2/b7_2_emantis.py, b8_3_ndgpemu.py), unmodified, and keep their spectra for the figure.

Each script is executed as written. One change to the environment only: the scripts pass 14 threads to `_core.Pm`;
this machine's rule is at most 10 cores, so `_core.Pm` is wrapped to cap the thread argument at 10 (the results do not
depend on the thread count: tests/test_api.py and the Rust thread-count test). Settings are the scripts' own: box
512 Mpc/h, 256^3 particles, seed 1, Zel'dovich start at a = 0.02, 100 PM steps to z = 0, paired GR run from the same
initial conditions.

Run in an environment with cosmology-sims, emantis 1.4.0 and nDGPemu (commit 8b55f30):
    python fig_validation_emulators_run.py      -> validation_emulators.csv, logs/validation/*.txt
"""
import csv
import sys
import time
from pathlib import Path

import numpy as np

import cosmology_sims
from cosmology_sims import _core

HERE = Path(__file__).parent
VAL = HERE.parent / "validation" / "v2"
MAX_THREADS = 10
_Pm = _core.Pm


def _capped_pm(d, box, om, a, threads, *rest, **kw):
    return _Pm(d, box, om, a, min(int(threads), MAX_THREADS), *rest, **kw)


_core.Pm = _capped_pm
(HERE / "logs" / "validation").mkdir(parents=True, exist_ok=True)
rows = []
for test, script, mg_key, model in [("B7.2", "b7_2_emantis.py", "p_fr", "f(R) |fR0| = 1e-5 vs e-MANTIS"),
                                    ("B8.3", "b8_3_ndgpemu.py", "p_dg", "nDGP rc H0 = 1 vs nDGPemu")]:
    path = VAL / script
    log = HERE / "logs" / "validation" / script.replace(".py", ".out.txt")
    g = {"__file__": str(path), "__name__": "__main__"}
    t0 = time.time()
    out, sys.stdout = sys.stdout, open(log, "w")
    try:
        exec(compile(path.read_text(), str(path), "exec"), g)
    except SystemExit:
        pass
    finally:
        sys.stdout.close()
        sys.stdout = out
    k, p_gr, p_mg, sel, b = g["k"], g["p_gr"], g[mg_key], g["sel"], g["b"]
    ratio = p_mg / p_gr
    emu = np.full_like(k, np.nan)
    emu[sel] = b
    worst = float(np.max(np.abs(ratio[sel] / b - 1)))
    print(f"{test}: {time.time() - t0:.0f} s, worst |sim/emu - 1| (emulator range, k <= 0.5) = {worst:.4f}; "
          f"cosmology-sims {cosmology_sims.__version__}", flush=True)
    rows += [[test, model, float(kk), float(pg), float(pm), float(r), float(e) if np.isfinite(e) else ""]
             for kk, pg, pm, r, e in zip(k, p_gr, p_mg, ratio, emu)]
with open(HERE / "validation_emulators.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["test", "model", "k_hMpc", "P_GR", "P_MG", "P_MG_over_P_GR", "emulator_boost"])
    w.writerows(rows)
