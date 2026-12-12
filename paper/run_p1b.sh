#!/bin/bash
# Paper-one growth test, part 2: cpl and flipped (fixed switches z1 = 1.22, z2 = 2.16; and free), each without and
# with f sigma8, flipped in both growth options. 10 chains in parallel, one core each, 32 x 8000, burn 1500.
# lcdm and rvm are reused from part 1 (same settings). Logs in logs/p1b/.
cd "$(dirname "$0")"
export COSMOLOGY_SIMS_DATA=${COSMOLOGY_SIMS_DATA:-$HOME/.cache/cosmosims/data}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 COSMOLOGY_SIMS_THREADS=1
FIX=z1=1.22,z2=2.16
SPECS=("cpl bao,sn,cmb homogeneous" "cpl bao,sn,cmb,fsigma8 homogeneous")
for d in bao,sn,cmb bao,sn,cmb,fsigma8; do for g in homogeneous:density local; do   # Part 2 used the density rate (the only one then)
  SPECS+=("flipped $d $g 32 8000 1500 $FIX" "flipped $d $g")
done; done
for s in "${SPECS[@]}"; do
  set -- $s
  log=logs/p1b/${1}_${2//,/+}_${3%%:*}${7:+_fixed}.log
  [ $# -lt 4 ] && s="$s 32 8000 1500"
  ( echo "$(date '+%F %T') start $s"; nice -n 15 ../.venv/bin/python p1_growth_fit.py $s; echo "$(date '+%F %T') exit $?" ) > "$log" 2>&1 &
done
wait
echo "$(date '+%F %T') P1B FITS DONE" >> logs/p1b/done.log
