#!/bin/bash
# Round 9 item B re-queue (after the 03:31 over-subscription): NOT pod-wide (the pod-wide count mistook 512^3 jobs for
# their 256^3 namesakes); own accounting plus --external for the jobs already running. Claims $P3_WORK/r9b/claims_b3.
#   bash round9_pool_np.sh SPEC TAG "PID:MEM:THREADS ..."      No scratch, nothing removed.
: "${P3_WORK:?set P3_WORK to the output root}"; export P3_WORK
PY=${PY:-python3}; C=$(cd "$(dirname "$0")" && pwd)
exec > /dev/null 2>&1 < /dev/null
L=$P3_WORK/r9b/logs; EXT=(); for e in $3; do EXT+=(--external "$e"); done
"$PY" "$C/round2_pool.py" "$1" $L/pool_$2.log --mem-frac 0.88 --cores 80 \
  --min-free-gb 20 --claims $P3_WORK/r9b/claims_b3 --last-start 2026-12-22T14:33:00+00:00 "${EXT[@]}"
