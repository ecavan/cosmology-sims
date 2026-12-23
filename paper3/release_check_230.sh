#!/bin/bash
# Release check 2.3.0 (PREDICTIONS_REL230.md): build 4a97f4e3 in its own environment, then the two jobs at once.
exec > $HOME/p3/rel230/driver.log 2>&1 < /dev/null
set -eux
B=$HOME/p3/rel230
export RUSTUP_HOME=$HOME/p3/rustup CARGO_HOME=$HOME/p3/cargo
export PATH=$RUSTUP_HOME/toolchains/stable-aarch64-unknown-linux-gnu/bin:$PATH
git clone -q $HOME/p3/cosmology-sims $B/cs
cd $B/cs
git fetch -q $B/rel230.bundle _rel230
git checkout -q --detach 4a97f4e330c8c3ea30ca32fd086b26deef22c6de
git status -sb; git log -1 --oneline; rustc --version
python3 -m venv $B/venv
$B/venv/bin/pip install -q maturin==1.16.0 numpy==2.4.6 scipy==1.17.1 matplotlib==3.11.2
CARGO_BUILD_JOBS=16 $B/venv/bin/pip install -q .
cd $B/cs/paper3
$B/venv/bin/python -c "import cosmology_sims as c; print('BUILT', c.__version__, c.__git_hash__, c.__file__)"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 P3_N=256 P3_BOX=256 P3_SPLIT=4 P3_OUT=$B/out P3_SNAP=$B/snap
$B/venv/bin/python production.py job A_nu+0.05_s8_s101p --threads 8 > $B/A.log 2>&1 & a=$!
$B/venv/bin/python production.py job B1_nu+0.05_s8_s101p --threads 8 > $B/B1.log 2>&1 & b=$!
ra=0; wait $a || ra=$?; rb=0; wait $b || rb=$?
echo "JOBS_DONE A rc $ra B1 rc $rb"
