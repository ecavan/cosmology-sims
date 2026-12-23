#!/bin/bash
# Round 2: a pool on this pod over SPEC files made by round2_specs.py, with shared claims ($P3_WORK/r2/claims), detached.
#   [POOL_ARGS="--pod-wide --known F"] bash round2_launch2.sh TAG MEMFRAC CORES "KIND ARGS.." ["KIND ARGS.." ...]     No rm, no mv.
: "${P3_WORK:?set P3_WORK to the output root}"; export P3_WORK
exec > /dev/null 2>&1 < /dev/null
cd "$(dirname "$0")"
PY=${PY:-python3}
L=$P3_WORK/r2/logs; TAG=$1; FRAC=$2; CORES=$3; shift 3
SPEC=$L/pool_${TAG}_$(date -u +%H%M).jsonl
for k in "$@"; do $PY round2_specs.py $k >> $SPEC; done
$PY round2_pool.py $SPEC $L/pool_$TAG.log --mem-frac "$FRAC" --cores "$CORES" --min-free-gb 150 --claims $P3_WORK/r2/claims $POOL_ARGS
