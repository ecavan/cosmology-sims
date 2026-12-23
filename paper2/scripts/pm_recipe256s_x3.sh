#!/bin/bash
# Redacted copy: machine names, IP addresses and home paths replaced (2 lines). sha256 of the original: 088359b28c1b1f8c3418cd2ad10b2b995c9ee51141807f338043052472ace52e
# Follow-up 19 X3 (PREDICTIONS_19.md): item 3's recipe on NEW seeds 31-50 for a borderline setting (never pooled). From
# pm_recipe256p_v2.sh. Glin for seeds 31-50 generated first. Results in r256s/x3, runs in ~/runs_p2/pm256s/x3. Was v2: as pm_recipe256p.sh, but P2b uses follow-up 10's full output list (run folder P2b_full). pm_recipe256p_v2.sh SETTING LANES
# Seeds 11-30, LANES at a time: symm (the setting's original recipe, 3 threads) then flood mode A at the scored z
# (5 workers); then chance_baseline (200 shifts) and run16 (part B) per seed. Resumable. Runs in ~/runs_p2/pm256p/<setting>.
# Nothing new after 02:15 UTC 2026-12-16 or with < 100 GB free. No rm or mv.
exec > /dev/null 2>&1 < /dev/null
set -u
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 NUMBA_NUM_THREADS=1
s=$1 LANES=$2; SEEDS=$(seq -s, 31 50); RUNID=$1
case $s in
  S)   lc=0.5 rs=0.5 box=64  outs=0.25,0.1,0,-0.1,-0.2   ps=211 df=0.6 z=0.1;;
  C)   lc=1   rs=1   box=128 outs=0.25,0.1,0,-0.013      ps=200 df=0.6 z=-0.013;;
  A)   lc=2   rs=2   box=256 outs=0.25,0.1,0,-0.1,-0.117 ps=206 df=0.6 z=-0.117;;
  L)   lc=4   rs=4   box=512 outs=0.25,0.1,0,-0.1,-0.2   ps=211 df=0.6 z=-0.2;;
  P2a) lc=1   rs=2   box=128 outs=0.25,0.1,0,-0.1,-0.112 ps=206 df=0.3 z=-0.112;;
  P2b) lc=2   rs=1   box=256 outs=-0.054,-0.079,-0.103,-0.125,-0.146,-0.167,-0.186,-0.205,-0.222,-0.239,-0.255,-0.271,-0.286,-0.3,-0.314,-0.327,-0.34,-0.352,-0.364,-0.375,-0.386,-0.397,-0.407,-0.417,-0.426,-0.435,-0.444,-0.453,-0.462,-0.47,-0.478,-0.485,-0.493,-0.5,-0.507,-0.514,-0.521,-0.527,-0.533 ps=239 df=0.3 z=-0.054; RUNID=P2b_full;;  # follow-up 10's full output list (outputs change the trajectory slightly: follow-up 15 regen check)
esac
T=results/pm_recipe/r256s/x3; R=$HOME/pm256s/x3/$RUNID/runs; PY=$HOME/venv-kz/bin/python; B=$HOME/cr7/symm_dump
F=python/flood/flood_symm.py; LAST=$(date -d 2026-12-16T02:15:00Z +%s); mkdir -p $T/$RUNID/log $R/flood
log() { echo "$(date -u '+%F %T') $(hostname | tail -c 6) $*" >> $T/run_log_$s.txt; }
lane() {
  local l=$1 tag=lc${lc}_rs${rs}_box${box}_l$1 ft=n256_box${box}_lc${lc}_zs-0.3_l$1_noise0 t0 ck free
  grep -q ",$z," $T/$RUNID/flood_$tag.csv 2>/dev/null && return
  [ $(date +%s) -lt $LAST ] || { log "SKIP l$l: past 02:15"; return; }
  free=$(df -BG --output=avail $HOME | tail -1 | tr -dc 0-9); [ $free -ge 100 ] || { log "SKIP l$l: ${free} GB free"; return; }
  mkdir -p $R/dumps/$tag $R/fields/$tag $R/cache/$tag
  if ! grep -q "^$z," $T/$RUNID/symm_$tag.csv 2>/dev/null; then
    t0=$(date +%s)
    $B --n 256 --np 256 --box $box --lc $lc --zstar -0.3 --lseed $l --noise 0 --cap 30 \
      --density pm --deconv 2 --pmsteps $ps --outs $outs --smooth $rs --threads 3 \
      --glin $HOME/pm256s/x3/glin/glin_n256_box${box}_s$l.f32 --save $R/fields/$tag --dumpdens $R/dumps/$tag \
      --dumpfrom $df --dumpevery 4 > $T/$RUNID/symm_$tag.csv 2> $T/$RUNID/log/symm_$tag.err
    log "end symm l$l rc=$? wall $(( $(date +%s) - t0 )) s"
  fi
  ck=$(ls $R/flood/ck_${tag}_step*.npz 2>/dev/null | sort | tail -1); t0=$(date +%s)
  $PY $F --density-dumps $R/dumps/$tag --n 256 --box $box --lc $lc --zstar -0.3 --cap 30 \
    --mode A --outs=$z --fields $R/fields/$tag --tag $ft --out $T/$RUNID/flood_$tag.csv --workers 5 \
    --cache $R/cache/$tag --ckpt $R/flood/ck_$tag --ckpt_every 1800 ${ck:+--resume $ck} >> $T/$RUNID/log/flood_$tag.log 2>&1
  log "end flood l$l rc=$? wall $(( $(date +%s) - t0 )) s"
}
mkdir -p $HOME/pm256s/x3/glin
for l in $(seq 31 50); do g=$HOME/pm256s/x3/glin/glin_n256_box${box}_s$l.f32; [ -f $g ] || $PY python/walls/make_density.py --n 256 --box $box --seed $l --smooth 0 --out $g >> $T/$RUNID/glin.txt 2>&1; done
log "start: $s, lanes $LANES"
for l in $(seq 31 50); do
  while [ $(jobs -rp | wc -l) -ge $LANES ]; do sleep 20; done
  lane $l & sleep 2
done
wait
n=$(ls $T/$RUNID/flood_*.csv 2>/dev/null | wc -l)
[ $n -eq 20 ] || { log "$s: only $n/20 floods; chance and part B wait for the rest (not scored on a partial set)"; exit 0; }
$PY python/walls/chance_baseline.py $R $T/$RUNID $T/chance_$RUNID.csv $s $lc $rs $box $SEEDS $z 200 20 > $T/$RUNID/chance.log 2>&1
log "$s: chance rc=$?"
for l in $(seq 31 50); do
  while [ $(jobs -rp | wc -l) -ge 10 ]; do sleep 10; done
  ( [ -f $T/b_${s}_l$l.csv ] && exit 0; t0=$(date +%s); LS_THREADS=4 $PY python/walls/run16.py $s $l $T $RUNID x3 > $T/$RUNID/log/b_l$l.log 2>&1
    log "end B l$l rc=$? wall $(( $(date +%s) - t0 )) s" ) &
  sleep 1
done
wait
log "$s: ALL DONE"
