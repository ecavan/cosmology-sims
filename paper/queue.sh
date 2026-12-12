#!/bin/bash
# Serial run queue for items E, C, D (and the optional C 256^3), 8 threads, one run at a time.
# Each line of the stage file: TAG MODEL N BOX SEED STEPS METHOD [opts]. Skips runs whose JSON already exists.
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=../.venv/bin/python
for stage in "$@"; do
  echo "$(date +%T) stage $stage start"
  while read -r line; do
    [ -z "$line" ] && continue
    set -- $line; tag=$1
    [ -f out/runs/$tag.json ] && { echo "$(date +%T) skip $tag"; continue; }
    nice -n 15 $PY run_sim.py $line threads=${THREADS:-8} > logs/run_$tag.log 2>&1; rc=$?
    echo "$(date +%T) $(tail -1 logs/run_$tag.log) rc=$rc"
  done < stages/$stage.txt
  echo "$(date +%T) stage $stage done"
done
echo "$(date +%T) QUEUE DONE $*"
