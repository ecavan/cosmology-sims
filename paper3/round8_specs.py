"""Round 8 job list (PREDICTIONS.md "Round 8"): gate and B1 = B2 check first, then item 1 (after the claim
'item1_gate_PASS', written only if round8_gate.py prints GATE PASS), then item 2. 4 threads per job; budgets 1.3 x
round 7's peaks. Writes JSON lines to stdout.   python round8_specs.py > r8_main.jsonl"""
import json
import os
import sys
from pathlib import Path

W = os.environ["P3_WORK"]                       # output root of the runs
PY, PR = sys.executable, str(Path(__file__).resolve().parent / "production.py")
X = [f"s{s}{p}" for s in range(101, 149) for p in "pm"]


def job(j, block, mem, claim, after=None):
    d = dict(job=j, cmd=["env", "P3_N=256", "P3_BOX=256", "P3_SPLIT=4", f"P3_OUT={W}/r8/out/{block}",
                         f"P3_SNAP={W}/r8/snap_{block}", PY, PR, "job", j, "--threads", "4"],
             done=f"{W}/r8/out/{block}/{j}/result.json", threads=4, mem_gb=mem, claim=claim)
    if after:
        d["after"] = after
    return d


out = []
for nu in ("-0.02", "-0.01"):
    out += [job(f"{r}_nu{nu}_fa_s101{p}", "gate", 7.6, f"g_{r}{nu}_s101{p}") for p in "pm" for r in ("A", "B1")]
    out += [job(f"{r}_nu{nu}_s8_s101{p}", "bitwise", 7.6, f"bw_{r}{nu}_s101{p}") for p in "pm" for r in ("B1", "B2")]
for nu in ("-0.02", "-0.01"):
    out += [job(f"{r}_nu{nu}_s8_{x}", "item1", 7.6, f"i1_{r}{nu}_{x}", after="item1_gate_PASS") for x in X for r in ("B1", "A")]
out += [job(f"{r}_nu+0.035_s8_{x}", "item2", {"A": 7.6, "B1": 12.7, "B2": 12.7}[r], f"i2_{r}_{x}") for x in X for r in ("B1", "B2", "A")]
print("\n".join(json.dumps(d) for d in out))
