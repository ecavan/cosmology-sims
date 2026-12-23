"""Round 9 item B job list (PREDICTIONS.md "Round 9", corrected 03:01 UTC): B1 and A, nu = +0.05 onset, s8, seeds
41-42 x 2 phases, at 512^3/256 Mpc/h (16 threads; B1 one per pod: block) and 256^3/256 Mpc/h (4 threads). Starts only
after item A's last production jobs have been claimed; latest starts keep every end before 14:33 UTC.
    python round9_specs_b.py > r9_b.jsonl"""
import json
import os
import sys
from pathlib import Path

W = os.environ["P3_WORK"]                       # output root of the runs
PY, PR = sys.executable, str(Path(__file__).resolve().parent / "production.py")
AFTER = ["p_A+0.07_s148m", "p_A-0.07_s148m"]
X = [f"s{s}{p}" for s in (41, 42) for p in "pm"]
out = []
for n, th, blk, spec in ((512, 16, "b512", {"B1": (101.0, "2026-12-22T11:55:00+00:00"), "A": (59.0, "2026-12-22T13:40:00+00:00")}),
                         (256, 4, "b256", {"B1": (12.7, "2026-12-22T14:05:00+00:00"), "A": (7.6, "2026-12-22T14:20:00+00:00")})):
    for r, (mem, latest) in spec.items():
        for x in X:
            j = f"{r}_nu+0.05_s8_{x}"
            d = dict(job=j, cmd=["env", f"P3_N={n}", "P3_BOX=256", "P3_SPLIT=4", f"P3_OUT={W}/r9b/out/{blk}",
                                 f"P3_SNAP={W}/r9b/snap_{blk}", PY, PR, "job", j, "--threads", str(th)],
                     done=f"{W}/r9b/out/{blk}/{j}/result.json", threads=th, mem_gb=mem, claim=f"{blk}_{r}_{x}",
                     after=AFTER, latest=latest)
            if n == 512 and r == "B1":
                d["block"] = True
            out.append(d)
print("\n".join(json.dumps(d) for d in out))
