#!/bin/bash
# Item 3 after the changes (rerun: the first after-set broke when gravity.py gained ic_mode before the rebuild).
# 64/128/256^3 PM-200 and COLA-20 x 3, and the checkpoint cost (PM 256^3, 10 steps + one checkpoint) x 3, new build,
# ic_mode="legacy" (the same field as the before-set). One at a time, 8 threads.
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1 COSMOLOGY_SIMS_THREADS=8
for r in 1 2 3; do
  for m in pm cola; do for n in 64 128 256; do
    echo "$(date '+%T') start $m $n r$r load $(sysctl -n vm.loadavg)" >> logs/item3/after2.log
    nice -n 15 ../.venv/bin/python mem_probe.py $m $n 8 >> logs/item3/after2.jsonl 2>> logs/item3/after2.log
  done; done
  nice -n 15 ../.venv/bin/python mem_probe.py pm 256 8 10 ckpt >> logs/item3/ckpt_new2.jsonl 2>> logs/item3/after2.log
done
echo "$(date '+%T') DONE" >> logs/item3/after2.log
