#!/bin/bash
cd /home/user/cosmology-sims/paper/benchmark_fml
for s in 1 2 3; do
  echo "$(date -u '+%F %T') start fml_ndgp_s${s}_cic_rel" >> runs/log.txt
  /home/user/venv/bin/python run_fml.py ndgp 128 256.0 $s 200 /home/user/cosmology-sims/paper/benchmark_fml/runs 4 /home/user/ext/FML/FML/SimulationCode/nbody /home/user/ext/FML/FML/SimulationCode/parameterfile.lua cic rel > /dev/null 2>&1
  echo "$(date -u '+%F %T') end fml_ndgp_s${s}_cic_rel" >> runs/log.txt
done
echo "$(date -u '+%F %T') REL3 DONE" >> runs/log.txt
