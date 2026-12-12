#!/bin/bash
# Wait for the nDGP-128 budget timing to finish, then run stages C128 and D at 8 threads.
cd "$(dirname "$0")"
while pgrep -f "run_sim.py t_ndgp128" > /dev/null; do sleep 15; done
echo "$(date +%T) t_ndgp128 finished"
THREADS=8 bash queue.sh C128 D
