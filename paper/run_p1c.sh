#!/bin/bash
# Paper-one growth test, part 3: velocity growth rate (f_theta = f_delta + psi) with f sigma8: rvm, and flipped with
# switches fixed at (1.22, 2.16). 2 chains in parallel, one core each, 32 x 8000, burn 1500. Logs in logs/p1c/.
cd "$(dirname "$0")"
export COSMOLOGY_SIMS_DATA=${COSMOLOGY_SIMS_DATA:-$HOME/.cache/cosmosims/data}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 COSMOLOGY_SIMS_THREADS=1
( nice -n 15 ../.venv/bin/python p1_growth_fit.py rvm bao,sn,cmb,fsigma8 homogeneous:velocity 32 8000 1500; echo "exit $?" ) \
  > logs/p1c/rvm_fsigma8_velocity.log 2>&1 &
( nice -n 15 ../.venv/bin/python p1_growth_fit.py flipped bao,sn,cmb,fsigma8 homogeneous:velocity 32 8000 1500 z1=1.22,z2=2.16; echo "exit $?" ) \
  > logs/p1c/flipped_fixed_fsigma8_velocity.log 2>&1 &
wait
echo "$(date '+%F %T') P1C FITS DONE" >> logs/p1c/done.log
