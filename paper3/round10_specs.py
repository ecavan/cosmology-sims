"""Round 10 history-run job list (PREDICTIONS.md "Round 10"): histv2_<x> (B1's D(a)) and histB2v2_<x> (B2's D(a)),
256^3 / 256 Mpc/h, seeds 101-148 x 2 phases, 4 threads, 7.5 GB budget.   python round10_specs.py > r10_hist.jsonl"""
import json
import os
import sys
from pathlib import Path

W = os.environ["P3_WORK"]                       # output root of the runs
PY, HX = sys.executable, str(Path(__file__).resolve().parent / "round3_hist.py")
out = []
for s in range(101, 149):
    for p in "pm":
        for pre in ("histv2", "histB2v2"):
            j = f"{pre}_s{s}{p}"
            out.append(dict(job=j, cmd=["env", "P3_N=256", "P3_BOX=256", f"P3_OUT={W}/r10/out/hist", PY, HX, "job", j,
                                        "--threads", "4"], done=f"{W}/r10/out/hist/{j}/result.json", threads=4,
                            mem_gb=7.5, claim=f"r10_{j}", latest="2026-12-23T02:40:00+00:00"))
print("\n".join(json.dumps(d) for d in out))
