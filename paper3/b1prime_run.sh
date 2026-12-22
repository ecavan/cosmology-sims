#!/bin/zsh
# PREDICTIONS_B1PRIME.md runs: production.py jobs, 2 at a time x 3 threads, nice 15. Usage: b1prime_run.sh JOB [JOB ...]
: "${P3_WORK:?set P3_WORK to the output root}"; export P3_WORK
cd "$(dirname "$0")"
export P3_OUT=$PWD/out/b1prime P3_SNAP=$P3_WORK/b1prime/snapshots OMP_NUM_THREADS=1
for j in "$@"; do
  mkdir -p out/b1prime/$j
  nice -n 15 ../.venv/bin/python production.py job $j --threads 3 > out/b1prime/$j/job.log 2>&1 &
done
wait
