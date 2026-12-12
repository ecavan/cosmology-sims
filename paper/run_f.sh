#!/bin/bash
# Item F: eight fits, at most 4 at a time, one thread each (the paper-two floods use 5 cores).
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 COSMOLOGY_SIMS_THREADS=1
export COSMOLOGY_SIMS_DATA=${COSMOLOGY_SIMS_DATA:-$HOME/.cache/cosmosims/data}
PY=../.venv/bin/python
printf '%s\n' "cpl bao,sn,cmb 32 6000 1000" "cpl bao,sn 32 6000 1000" "cpl bao,cmb 32 6000 1000" "cpl bao 32 6000 1000" \
  "lcdm bao,sn,cmb 24 3000 500" "lcdm bao,sn 24 3000 500" "lcdm bao,cmb 24 3000 500" "lcdm bao 24 3000 500" |
  xargs -P 4 -L 1 bash -c 'echo "$(date +%T) start $0 $*"; /usr/bin/time -l nice -n 15 '"$PY"' f_likelihood.py "$0" "$@" > logs/f_$0_${1//,/+}.log 2>&1; echo "$(date +%T) end $0 $* rc=$?"'
echo "$(date +%T) F DONE"
