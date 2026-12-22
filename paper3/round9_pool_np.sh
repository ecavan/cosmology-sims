#!/bin/bash
# Round 9 item B re-queue (after the 03:31 over-subscription): NOT pod-wide (the pod-wide count mistook 512^3 jobs for
# their 256^3 namesakes); own accounting plus --external for the jobs already running. Claims ~/p3/r9b/claims_b3.
#   bash round9_pool_np.sh SPEC TAG "PID:MEM:THREADS ..."      No scratch, nothing removed.
exec > /dev/null 2>&1 < /dev/null
L=$HOME/p3/r9b/logs; EXT=(); for e in $3; do EXT+=(--external "$e"); done
$HOME/venv-p3r3/bin/python $HOME/p3/r4/cs/paper3/round2_pool.py "$1" $L/pool_$2.log --mem-frac 0.88 --cores 80 \
  --min-free-gb 20 --claims $HOME/p3/r9b/claims_b3 --last-start 2026-12-22T14:33:00+00:00 "${EXT[@]}"
