"""Paper 3 draft: rerun one realisation with production.run_job UNCHANGED, recording sum(w), sum(w^2) at each output.
Rules: FIGURE_NOTES.md, "Rulings D1, D2 and the E(z) checks". Only sim.run is wrapped: the Gravity object it returns
gets a run_to that calls the original, then reads pm.weights() (read-only). Run from paper3/draft_2026-12/:
    P3_N=256 P3_BOX=256 P3_OUT=~/p3local/out P3_SNAP=~/p3local/snap OMP_NUM_THREADS=1 \
        nice -n 15 python rerun_weights.py A_nu+0.05_s8_s101p [--threads 4]
Writes P3_OUT/<job>/result.{npz,json} (production's own) and P3_OUT/<job>/weights.json."""
import json
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import production as pr  # noqa: E402
import sim  # noqa: E402

job = sys.argv[1]
threads = int(sys.argv[sys.argv.index("--threads") + 1]) if "--threads" in sys.argv else 4
rec = {}
_run = sim.run


def run(*a, **kw):
    o = _run(*a, **kw)
    g = o["gravity"]
    run_to = g.run_to

    def rt(z, *a2, **k2):
        r = run_to(z, *a2, **k2)
        w = np.asarray(g.pm.weights(), np.float64)
        rec[f"{z:.4f}"] = dict(sum_w=float(w.sum()), sum_w2=float((w * w).sum()), particles=int(w.size))
        return r
    g.run_to = rt
    return o


sim.run = run
assert (pr.N, pr.BOX, pr.SPLIT) == (256, 256.0, 4), (pr.N, pr.BOX, pr.SPLIT)
pr.run_job(job, threads)
(pr.OUT / job / "weights.json").write_text(json.dumps(rec, indent=1))
print(json.dumps(rec))
