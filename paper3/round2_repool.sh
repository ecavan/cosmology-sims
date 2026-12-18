#!/bin/bash
# Round 2: restart a pod's pool on an existing spec while jobs of an earlier pool keep running.
#   bash round2_repool.sh SPEC LOG MEMFRAC "PID:MEM:THREADS ..." "JOB JOB ..."   (the listed running jobs are left out
#   of the new spec and counted through --external until their PID exits). No rm, no mv.
exec > /dev/null 2>&1 < /dev/null
cd "$(dirname "$0")"
PY=${PY:-$HOME/venv-p3r2/bin/python}
SPEC=$1; LOG=$2; FRAC=$3; EXT=(); for e in $4; do EXT+=(--external "$e"); done
NEW=${SPEC%.jsonl}_$(date -u +%H%M).jsonl
cp "$SPEC" "$NEW.all"
grep -v -F -f <(for j in $5; do echo "\"job\": \"$j\""; done) "$NEW.all" > "$NEW"
$PY round2_pool.py "$NEW" "$LOG" --mem-frac "$FRAC" --min-free-gb 150 "${EXT[@]}"
