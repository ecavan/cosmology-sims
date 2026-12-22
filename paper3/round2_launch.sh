#!/bin/bash
# Round 2: one pool per pod from round2_specs.py kinds, detached.
#   bash round2_launch.sh TAG "PID:MEM:THREADS ..." "KIND SEED.." ["KIND SEED.." ...]     No rm, no mv.
: "${P3_WORK:?set P3_WORK to the output root}"; export P3_WORK
exec > /dev/null 2>&1 < /dev/null
cd "$(dirname "$0")"
PY=${PY:-python3}
L=$P3_WORK/r2/logs; TAG=$1; EXT=(); for e in $2; do EXT+=(--external "$e"); done; shift 2
SPEC=$L/pool_${TAG}_$(date -u +%H%M).jsonl
for k in "$@"; do $PY round2_specs.py $k >> $SPEC; done
$PY round2_pool.py $SPEC $L/pool_$TAG.log --mem-frac 0.88 --min-free-gb 150 "${EXT[@]}"
