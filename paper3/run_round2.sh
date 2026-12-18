#!/usr/bin/env bash
# Paper 3, round 2 (REPORT_ROUND2_PREP.md): the RSD rerun of the B1 fixed-sigma8 jobs, whose P3 RSD number was
# invalidated (cs.rsd_multipoles ignored weights before f4d9cdd), with positions, momenta and weights saved at
# z = 0.5 so the RSD can be re-measured later. A's stored RSD numbers stand (A's weights are all 1).
#
#   bash paper3/run_round2.sh            one command, unattended: build, check, run in stages, commit + push each
#                                        stage to paper3-stage0, exit. Rerunning it resumes (done jobs are skipped).
# Environment (all optional):
#   PY          python with this branch built (default ~/venv-p3/bin/python; created if missing)
#   SPLIT       created particles per unit weight (default below: the value item 1 showed converged)
#   THREADS     threads per job (default 8); CORES caps the cores used (default: all found)
#   P3_SNAP     snapshot directory, must be outside the repo (default ~/p3/out/snapshots_round2)
#   SMOKE=1     64^3 smoke test: one job per coupling, results and snapshots to a scratch dir, no git commit or push
#   SKIP_BUILD=1  use the installed build as it is (only when it is known to be this branch's)
#   DEADLINE    ISO time after which no job starts (default: start + 11.5 h; pods stop at 12 h)
# No rm, no mv. Snapshots never enter git (results are small json/npz/log files only).
set -euo pipefail

SPLIT=${SPLIT:-4}                                        # S* = 4: converged 4->16->64 (STAGE3 step 1, n 8; REPORT_ROUND2_PREP.md)
THREADS=${THREADS:-8}
REPO=$(cd "$(dirname "$0")/.." && pwd)
PY=${PY:-$HOME/venv-p3/bin/python}
SMOKE=${SMOKE:-0}
COUPLINGS=(nu+0.05 flipped nu+0.02)                      # the stages, in this order
if [[ $SMOKE == 1 ]]; then
  export P3_N=64
  SCALE=0.015625                                          # (64/256)^3
  SCR=$(mktemp -d); export P3_OUT=${P3_OUT:-$SCR/round2} P3_SNAP=${P3_SNAP:-$SCR/snapshots}
  SEEDS=(1); PHASES=(p)
else
  SCALE=1
  export P3_OUT=$REPO/paper3/out/round2
  SEEDS=(1 2 3 4); PHASES=(p m)
fi
export P3_SNAP=${P3_SNAP:-$HOME/p3/out/snapshots_round2}
export P3_SPLIT=$SPLIT P3_VEL_SNAP=1 OMP_NUM_THREADS=1
LOG=$P3_OUT/round2.log
case "$(python3 -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' "$P3_SNAP")/" in
  "$(python3 -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' "$REPO")"/*) echo "REFUSE: P3_SNAP=$P3_SNAP is inside the repo"; exit 2;;
esac
mkdir -p "$P3_OUT" "$P3_SNAP"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$LOG"; }
cd "$REPO"
if [[ $SMOKE != 1 ]]; then
  [[ $(git branch --show-current) == paper3-stage0 ]] || { say "REFUSE: not on paper3-stage0"; exit 2; }
  git pull --ff-only -q origin paper3-stage0
fi

# ---- sizing: cores, memory, disk ---------------------------------------------------------------------------------
CORES=${CORES:-$(nproc 2>/dev/null || sysctl -n hw.ncpu)}             # CORES: use fewer than the machine has
if [[ -r /proc/meminfo ]]; then MEM_GB=$(awk '/MemAvailable/ {printf "%d", $2/1048576}' /proc/meminfo)
else MEM_GB=$(( $(sysctl -n hw.memsize) / 1073741824 )); fi
read -r WORKERS NEED_DISK JOBMEM EST_S < <(python3 paper3/round2_sizing.py "$SPLIT" "$SCALE" "$CORES" "$THREADS" "$MEM_GB" "${#SEEDS[@]}" "${#PHASES[@]}")
FREE_GB=$(df -Pk "$P3_SNAP" | awk 'NR==2 {printf "%d", $4/1048576}')
say "round 2: split $SPLIT, $CORES cores, ${MEM_GB} GB available, $WORKERS workers x $THREADS threads (est. ${JOBMEM} GB/job)"
DEADLINE=${DEADLINE:-$(python3 -c "import datetime as d; print((d.datetime.now(d.timezone.utc) + d.timedelta(hours=11.5)).isoformat(timespec='seconds'))")}
echo "{\"B1\": $EST_S}" > "$P3_OUT/est.json"
say "deadline $DEADLINE (no B job starts that would cross it at an estimated ${EST_S} s)"
say "disk: need ${NEED_DISK} GB for snapshots at $P3_SNAP, free ${FREE_GB} GB"
if (( $(python3 -c "print(int($FREE_GB < $NEED_DISK))") )); then say "REFUSE: free disk ${FREE_GB} GB < ${NEED_DISK} GB"; exit 3; fi

# ---- build and check ------------------------------------------------------------------------------------------
if [[ ! -x $PY ]]; then python3 -m venv "$(dirname "$(dirname "$PY")")"; fi
"$PY" -m pip -q install maturin numpy scipy pytest >>"$LOG" 2>&1
if [[ ${SKIP_BUILD:-0} != 1 ]]; then
  ( cd "$REPO" && "$(dirname "$PY")/maturin" develop --release -q >>"$LOG" 2>&1 ) || { say "REFUSE: build failed (see $LOG)"; exit 4; }
fi
"$PY" -c "import cosmology_sims as cs, inspect; assert 'w' in inspect.signature(cs.rsd._cic).parameters" \
  || { say "REFUSE: built package lacks the weighted rsd_multipoles"; exit 4; }
"$PY" -m pytest -q paper3/test_production.py paper3/test_weights.py >>"$LOG" 2>&1 || { say "REFUSE: tests failed (see $LOG)"; exit 4; }
say "build $(git rev-parse --short=12 HEAD), tests pass"

# ---- stages: one coupling each; commit and push after each ---------------------------------------------------
CRED=(); command -v gh >/dev/null && CRED=(-c credential.helper= -c 'credential.helper=!gh auth git-credential')
push() {
  [[ $SMOKE == 1 ]] && return 0
  git add -- "$P3_OUT"
  git -c user.name="Elijah Cavan" -c user.email="eli_cavan@live.ca" commit -q -m "paper3 round 2: $1

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01BuTSuEXSwXHKJVYSdzAYT5" || true
  for i in 1 2 3; do
    git pull --rebase -q origin paper3-stage0 && git "${CRED[@]}" push -q origin paper3-stage0 && return 0
    say "push attempt $i failed"; sleep 60
  done
  say "WARNING: push failed; results are committed locally and in $P3_OUT"
}
for c in "${COUPLINGS[@]}"; do
  only=""
  for s in "${SEEDS[@]}"; do for p in "${PHASES[@]}"; do only+="B1_${c}_s8_s${s}${p},"; done; done
  say "stage $c: ${only%,}"
  "$PY" paper3/production.py run --only "${only%,}" --workers "$WORKERS" --threads "$THREADS" --deadline "$DEADLINE" --est "$P3_OUT/est.json" >>"$LOG" 2>&1 || say "stage $c: pool exit $?"
  ok=$(find "$P3_OUT" -path "*/B1_${c}_s8_*/result.json" | wc -l | tr -d ' ')
  say "stage $c done: $ok result(s)"
  "$PY" paper3/production.py manifest > "$P3_OUT/manifest.jsonl"
  push "stage $c ($ok jobs, split $SPLIT)"
done
say "round 2 ALL DONE"
push "all stages done"
