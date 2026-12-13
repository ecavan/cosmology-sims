#!/bin/bash
# Item 3 after the changes: 256^3 PM-200 / COLA-20 x 3 (as before), 64^3 and 128^3 x 3 for the estimate fit, and the
# checkpoint cost (PM, 256^3, 10 steps + one checkpoint) with PyPI 2.1.4 (old code) and the new build, 3 repeats each.
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1 COSMOLOGY_SIMS_THREADS=8
OLD=/private/tmp/claude-501/-Users-elijahcavan-code-personal-cosmology-research/5cd05a2c-86a9-4683-be04-032032d98ceb/scratchpad/emu_venv/bin/python
for r in 1 2 3; do
  for m in pm cola; do
    for n in 64 128 256; do
      echo "$(date '+%T') start $m $n r$r load $(sysctl -n vm.loadavg)" >> logs/item3/after.log
      nice -n 15 ../.venv/bin/python mem_probe.py $m $n 8 >> logs/item3/after.jsonl 2>> logs/item3/after.log
    done
  done
  nice -n 15 ../.venv/bin/python mem_probe.py pm 256 8 10 ckpt >> logs/item3/ckpt_new.jsonl 2>> logs/item3/after.log
  nice -n 15 $OLD mem_probe.py pm 256 8 10 ckpt >> logs/item3/ckpt_old.jsonl 2>> logs/item3/after.log
done
echo "$(date '+%T') DONE" >> logs/item3/after.log
