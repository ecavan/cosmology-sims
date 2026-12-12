#!/bin/bash
# Paper-one growth fits: 6 chains in parallel, one core each, 32 walkers x 8000 steps, burn 1500. Logs in logs/p1/.
cd "$(dirname "$0")"
export COSMOLOGY_SIMS_DATA=${COSMOLOGY_SIMS_DATA:-$HOME/.cache/cosmosims/data}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 COSMOLOGY_SIMS_THREADS=1
# Parts 1-2 used the density growth rate (the only one then): "homogeneous:density" reproduces them.
SPECS=("lcdm bao,sn,cmb homogeneous" "lcdm bao,sn,cmb,fsigma8 homogeneous"
       "rvm bao,sn,cmb homogeneous:density" "rvm bao,sn,cmb,fsigma8 homogeneous:density"
       "rvm bao,sn,cmb local" "rvm bao,sn,cmb,fsigma8 local")
for s in "${SPECS[@]}"; do
  set -- $s
  log=logs/p1/${1}_${2//,/+}_${3%%:*}.log
  ( echo "$(date '+%F %T') start $s"; nice -n 15 ../.venv/bin/python p1_growth_fit.py $s 32 8000 1500; echo "$(date '+%F %T') exit $?" ) > "$log" 2>&1 &
done
wait
echo "$(date '+%F %T') P1 FITS DONE" >> logs/p1/done.log
