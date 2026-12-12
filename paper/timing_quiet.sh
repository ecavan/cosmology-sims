#!/bin/bash
# Quiet-machine rerun of item G (stages/GQ.txt): waits until the 1-minute load average is below 2.0, checking every
# 5 minutes for up to 3 hours; if it never drops, writes that to REPORT_TIMING.md and stops. Then runs every line of
# GQ.txt one at a time, 8 threads, logs in logs/timing_quiet/. Touches no other process.
cd "$(dirname "$0")"
L=logs/timing_quiet
Q=$L/queue.log
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=../.venv/bin/python
load1() { sysctl -n vm.loadavg | awk '{print $2}'; }
echo "$(date '+%F %T') waiting for load < 2.0 (installed: $($PY -c 'import cosmology_sims as c; print(c.__version__)'))" >> $Q
ok=0
for i in $(seq 0 36); do   # 37 checks: t = 0, 5, ..., 180 min
  l=$(load1)
  echo "$(date '+%F %T') check $i: load1 $l" >> $Q
  if awk -v l="$l" 'BEGIN{exit !(l < 2.0)}'; then ok=1; break; fi
  [ $i -lt 36 ] && sleep 300
done
if [ $ok -ne 1 ]; then
  { echo "# Quiet-machine timing rerun: not run"; echo
    echo "The 1-minute load average never dropped below 2.0 in 3 hours of checks every 5 minutes"
    echo "($(head -2 $Q | tail -1 | cut -c1-19) to $(date '+%F %T')). Per the instructions, the rerun was not started."
    echo "Every check is in logs/timing_quiet/queue.log."; } > REPORT_TIMING.md
  echo "$(date '+%F %T') GAVE UP: load never below 2.0" >> $Q
  exit 0
fi
echo "$(date '+%F %T') load OK, start" >> $Q
while read -r line; do
  [ -z "$line" ] && continue
  set -- $line; tag=$1
  [ -f out/runs/$tag.json ] && { echo "$(date +%T) skip $tag" >> $Q; continue; }
  echo "$(date +%T) start $tag load1 $(load1)" >> $Q
  nice -n 15 $PY run_sim.py $line threads=8 > $L/run_$tag.log 2>&1; rc=$?
  echo "$(date +%T) $(tail -1 $L/run_$tag.log) rc=$rc load1 $(load1)" >> $Q
done < stages/GQ.txt
echo "$(date '+%F %T') TIMING QUIET DONE" >> $Q
