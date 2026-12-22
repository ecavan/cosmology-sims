"""Round 9 item A job list (PREDICTIONS.md "Round 9"): gate (fa, seed 101 both phases) and the B1 = B2 check first,
then production per nu after its gate claim ('gate_PASS_+0.07' / 'gate_PASS_-0.07', written only if round9_gate.py
prints PASS for that nu). 4 threads per job; budgets 1.3 x measured peaks. Item B is not in this list (on hold).
Each job ends by its estimated wall before 14:33 UTC ('latest' start guards).   python round9_specs.py > r9_main.jsonl"""
import json
import os
import sys
from pathlib import Path

W = os.environ["P3_WORK"]                       # output root of the runs
PY, PR = sys.executable, str(Path(__file__).resolve().parent / "production.py")
X = [f"s{s}{p}" for s in range(101, 149) for p in "pm"]
MEM = {"A": 7.6, "B1": 14.3, "B2": 14.3}
LATEST = {"A": "2026-12-22T14:20:00+00:00", "B1": "2026-12-22T14:05:00+00:00", "B2": "2026-12-22T14:05:00+00:00"}


def job(j, block, r, claim, after=None):
    d = dict(job=j, cmd=["env", "P3_N=256", "P3_BOX=256", "P3_SPLIT=4", f"P3_OUT={W}/r9b/out/{block}",
                         f"P3_SNAP={W}/r9b/snap_{block}", PY, PR, "job", j, "--threads", "4"],
             done=f"{W}/r9b/out/{block}/{j}/result.json", threads=4, mem_gb=MEM[r], claim=claim, latest=LATEST[r])
    if after:
        d["after"] = after
    return d


VARS = {"+0.07": ("A", "B1", "B2"), "-0.07": ("A", "B1")}
out = [job(f"{r}_nu{nu}_fa_s101{p}", "gate", r, f"g_{r}{nu}_s101{p}") for nu, vs in VARS.items() for p in "pm" for r in vs]
out += [job(f"{r}_nu-0.07_s8_s101{p}", "bitwise", r, f"bw_{r}-0.07_s101{p}") for p in "pm" for r in ("B1", "B2")]
for nu, vs in VARS.items():
    out += [job(f"{r}_nu{nu}_s8_{x}", f"prod{nu}", r, f"p_{r}{nu}_{x}", after=f"gate_PASS_{nu}") for x in X for r in vs[::-1]]
print("\n".join(json.dumps(d) for d in out))
