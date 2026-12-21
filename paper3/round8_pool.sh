#!/bin/bash
# Round 8: pod-wide pool on SPEC (round2_pool.py), shared claims ~/p3/r8/claims, logs ~/p3/r8/logs, last start
# 01:58 UTC Dec 22, disk floor 20 GB. No scratch is written, so nothing is removed.   bash round8_pool.sh SPEC TAG
exec > /dev/null 2>&1 < /dev/null
L=$HOME/p3/r8/logs
KNOWN=(); for f in $L/*.jsonl; do KNOWN+=(--known "$f"); done
$HOME/venv-p3r3/bin/python $HOME/p3/r4/cs/paper3/round2_pool.py "$1" $L/pool_$2.log --mem-frac 0.88 --cores 80 \
  --min-free-gb 20 --claims $HOME/p3/r8/claims --last-start 2026-12-22T01:58:00+00:00 --pod-wide "${KNOWN[@]}"
