#!/bin/bash
# Fallback after the frozen FML f(R)/nDGP runs aborted (see RESULTS.md): FML with CIC assignment, one run at a time
cd /home/user/cosmology-sims/paper/benchmark_fml
for s in 1 2 3; do for m in gr fr ndgp; do
  [ -f runs/fml_${m}_s${s}_cic.json ] && continue
  echo "$(date -u '+%F %T') start fml_${m}_s${s}_cic" >> runs/log.txt
  /home/user/venv/bin/python run_fml.py $m 128 256.0 $s 200 /home/user/cosmology-sims/paper/benchmark_fml/runs 4 /home/user/ext/FML/FML/SimulationCode/nbody /home/user/ext/FML/FML/SimulationCode/parameterfile.lua cic > /dev/null 2>&1
  echo "$(date -u '+%F %T') end fml_${m}_s${s}_cic" >> runs/log.txt
done; done
echo "$(date -u '+%F %T') FALLBACK DONE" >> runs/log.txt
