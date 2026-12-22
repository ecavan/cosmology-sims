#!/bin/bash
# Round 2 step 1 (PREDICTIONS.md "Round 2"): split_conv.py jobs for the given seeds under round2_pool.py, detached.
#   bash round2_step1.sh "1 2" podA        (no rm, no mv; results in paper3/out/split_conv, logs in $P3_WORK/r2/logs)
: "${P3_WORK:?set P3_WORK to the output root}"; export P3_WORK
exec > /dev/null 2>&1 < /dev/null
cd "$(dirname "$0")"
PY=${PY:-python3}
L=$P3_WORK/r2/logs; mkdir -p $L
$PY - $1 > $L/step1_$2.jsonl <<'PYEOF'
import json, sys
import split_conv as sc
seeds = [int(x) for x in sys.argv[1:]]
# GB: Stage 2 benchmark, 5.8 + 0.26 per million created (nu+0.05 creates 15.5 M at split 4 by z = 0)
mem = lambda s: 1.15 * (5.8 + 0.26 * (s / 4) * 15.5) if s < 64 else 1.05 * (5.8 + 0.26 * 16 * 15.5)
spec = []
for j in sc.jobs(seeds):
    r, seed, ph, split = sc.parse(j)
    m, t = (mem(split), 36 if split == 64 else 8) if split else (mem(4) if r == "null" else 6.7, 8)
    spec.append(dict(job=j, cmd=[sys.executable, "split_conv.py", "job", j, "--threads", str(t)],
                     done=str(sc.OUT / j / "result.json"), threads=t, mem_gb=round(m, 1)))
spec.sort(key=lambda d: -d["mem_gb"])          # longest (split 64) first
print("\n".join(json.dumps(d) for d in spec))
PYEOF
$PY round2_pool.py $L/step1_$2.jsonl $L/step1_$2.log --min-free-gb 150
