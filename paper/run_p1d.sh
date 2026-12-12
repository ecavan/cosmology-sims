#!/bin/bash
# Paper-one growth test: seeded reruns (fit(seed=1) now seeds emcee) of every chain the paper quotes, before tagging
# 2.1.4. lcdm, cpl, rvm, flipped with switches fixed at (1.22, 2.16), each on BAO+SN+CMB and +f sigma8 (velocity rate),
# plus flipped fixed + f sigma8 with the density rate. 9 chains in parallel, one core each, 32 x 8000, burn 1500.
# The earlier (unseeded) results are kept in p1_results/unseeded/. Logs in logs/p1d/.
cd "$(dirname "$0")"
export COSMOLOGY_SIMS_DATA=${COSMOLOGY_SIMS_DATA:-$HOME/.cache/cosmosims/data}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 COSMOLOGY_SIMS_THREADS=1
FIX=z1=1.22,z2=2.16
SPECS=("lcdm bao,sn,cmb homogeneous 32 8000 1500" "lcdm bao,sn,cmb,fsigma8 homogeneous 32 8000 1500"
       "cpl bao,sn,cmb homogeneous 32 8000 1500" "cpl bao,sn,cmb,fsigma8 homogeneous 32 8000 1500"
       "rvm bao,sn,cmb homogeneous:velocity 32 8000 1500" "rvm bao,sn,cmb,fsigma8 homogeneous:velocity 32 8000 1500"
       "flipped bao,sn,cmb homogeneous:velocity 32 8000 1500 $FIX"
       "flipped bao,sn,cmb,fsigma8 homogeneous:velocity 32 8000 1500 $FIX"
       "flipped bao,sn,cmb,fsigma8 homogeneous:density 32 8000 1500 $FIX")
for s in "${SPECS[@]}"; do
  set -- $s
  log=logs/p1d/${1}_${2//,/+}_${3//:/_}${7:+_fixed}.log
  ( echo "$(date '+%F %T') start $s"; nice -n 15 ../.venv/bin/python p1_growth_fit.py $s; echo "$(date '+%F %T') exit $?" ) > "$log" 2>&1 &
done
wait
echo "$(date '+%F %T') P1D FITS DONE" >> logs/p1d/done.log
