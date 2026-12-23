#!/bin/bash
# Round 8: pod-wide pool on SPEC (round2_pool.py), shared claims $P3_WORK/r8/claims, logs $P3_WORK/r8/logs, last start
# 01:58 UTC Dec 22, disk floor 20 GB. No scratch is written, so nothing is removed.   bash round8_pool.sh SPEC TAG
: "${P3_WORK:?set P3_WORK to the output root}"; export P3_WORK
PY=${PY:-python3}; C=$(cd "$(dirname "$0")" && pwd)
exec > /dev/null 2>&1 < /dev/null
L=$P3_WORK/r8/logs
KNOWN=(); for f in $L/*.jsonl; do KNOWN+=(--known "$f"); done
"$PY" "$C/round2_pool.py" "$1" $L/pool_$2.log --mem-frac 0.88 --cores 80 \
  --min-free-gb 20 --claims $P3_WORK/r8/claims --last-start 2026-12-22T01:58:00+00:00 --pod-wide "${KNOWN[@]}"
