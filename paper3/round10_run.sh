#!/bin/bash
# Round 10 driver (detached): gate (rerun round 7's B2_nu+0.05_s8_s101p, 4 threads), bitwise check of every saved
# P(k) against ~/p3/r7/out/ref; only if equal, the 192 history runs in a pool (20 lanes x 4 threads). Writes only
# ~/p3/r10 (results, logs, claims); no scratch; nothing removed.   bash round10_run.sh
exec > $HOME/p3/r10/logs/driver.log 2>&1 < /dev/null
set -x
PY=$HOME/venv-p3r3/bin/python; C=$HOME/p3/r4/cs/paper3
df -BG $HOME | tail -1
cd $C
env P3_N=256 P3_BOX=256 P3_SPLIT=4 P3_OUT=$HOME/p3/r10/out/gate P3_SNAP=$HOME/p3/r10/snap_gate OMP_NUM_THREADS=1 \
  $PY production.py job B2_nu+0.05_s8_s101p --threads 4 > $HOME/p3/r10/logs/gate_job.log 2>&1; echo "gate job rc $?"
$PY - > $HOME/p3/r10/logs/gate.txt <<'PYEOF'
import numpy as np
a = np.load("/home/elijahcavan/p3/r10/out/gate/B2_nu+0.05_s8_s101p/result.npz")
b = np.load("/home/elijahcavan/p3/r7/out/ref/B2_nu+0.05_s8_s101p/result.npz")
keys = sorted(k for k in b.files if k.startswith("pk_"))
same = all(np.array_equal(a[k], b[k]) for k in keys)
print(f"compared {len(keys)} P(k) arrays ({', '.join(keys)})")
print("GATE PASS" if same else "GATE FAIL")
PYEOF
cat $HOME/p3/r10/logs/gate.txt
grep -q "GATE PASS" $HOME/p3/r10/logs/gate.txt || { echo "gate failed: no history runs"; exit 0; }
$PY $C/round2_pool.py $HOME/p3/r10/logs/r10_hist.jsonl $HOME/p3/r10/logs/pool_hist.log --mem-frac 0.88 --cores 80 \
  --min-free-gb 20 --claims $HOME/p3/r10/claims --last-start 2026-12-23T02:40:00+00:00
df -BG $HOME | tail -1
echo DRIVER_DONE
