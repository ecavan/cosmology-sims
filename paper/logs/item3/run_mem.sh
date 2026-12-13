#!/bin/bash
# Item 3: peak-RSS probes, 256^3, PM-200 and COLA-20, 3 repeats each, one at a time, 8 threads. Usage: run_mem.sh LABEL
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1 COSMOLOGY_SIMS_THREADS=8
for r in 1 2 3; do for m in pm cola; do
  echo "$(date '+%T') start $m r$r load $(sysctl -n vm.loadavg)" >> logs/item3/$1.log
  nice -n 15 ../.venv/bin/python mem_probe.py $m 256 8 >> logs/item3/$1.jsonl 2>> logs/item3/$1.log
done; done
echo "$(date '+%T') DONE" >> logs/item3/$1.log
