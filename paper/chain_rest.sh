#!/bin/bash
# After C128 and D: G (PM-200 / COLA-20 timing; f(R) and nDGP timings come from C128), then the optional C 256^3
# (GR, Yukawa, linear f(R)), then COLA-20 at 512^3. Stops starting new stages after 06:45 (budget end 08:13).
cd "$(dirname "$0")"
until grep -q "QUEUE DONE" logs/queue_CD.log 2>/dev/null; do sleep 30; done
THREADS=8 bash queue.sh G2
for st in C256 G512; do
  [ "$(date +%H%M)" -gt 0645 ] && { echo "$(date +%T) budget: skip stage $st"; continue; }
  THREADS=8 bash queue.sh $st
done
echo "$(date +%T) REST DONE"
