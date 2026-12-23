#!/bin/bash
# FU22 item 2 (PREDICTIONS_22): one landscape, one beta, in the gate's setup. symm (branch 8247524) with 51 outputs
# a = 0.40..0.65 (fields saved, dumps from 0.2 every 4), then a_1 scan, flood mode A at z = 0.5385, and chance
# (score.py: chance_baseline's functions, 200 shifts, label G5). Resumable. No rm, no mv.  it2_run.sh SEED BETA
set -u
S=$1 B=$2; H=$HOME/br22x/it2; D=$H/b$B/s$S; T=$H/res; mkdir -p $D/fields $D/dumps $D/cache $T/log
BIN=$HOME/br20/rungB/symm_8247524; PY=$HOME/venv-kz/bin/python; REPO=$HOME/pm256i/repo/p2-kibble-zurek
GL=$HOME/br22x/glin/glin_n128_box512_s$S.f32; ft=n128_box512_lc8_zs1_l${S}_noise0; z=0.5385
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ok() { NOW=$(date -u +%H%M); [ "$NOW" -ge 1318 ] && { echo "SKIP s$S b$B: past 13:18" >> $T/log/lane.log; return 1; }
  FREE=$(df -BG --output=avail $HOME | tail -1 | tr -dc 0-9); [ $FREE -ge 150 ] || { echo "SKIP s$S b$B: $FREE GB" >> $T/log/lane.log; return 1; }; }
OUTS=$(python3 -c "print(','.join(f'{round(1 / (0.40 + 0.005 * k) - 1, 4):g}' for k in range(51)))")
BETA=(); [ "$B" != 0 ] && BETA=(--beta $B)
if ! grep -q "^$z," $T/symm_s${S}_b$B.csv 2>/dev/null; then
  ok || exit 0; t0=$(date +%s)
  $BIN --n 128 --np 128 --box 512 --lc 8 --zstar 1 --lseed $S --noise 0 --amp 1e-4 --cap 30 --density pm --deconv 2 \
    --pmsteps 178 --outs $OUTS --smooth 0 --threads 8 --glin $GL --save $D/fields --dumpdens $D/dumps --dumpfrom 0.2 \
    --dumpevery 4 "${BETA[@]}" > $T/symm_s${S}_b$B.csv 2> $T/log/symm_s${S}_b$B.err
  echo "$(date -u +%T) end symm s$S b$B rc=$? wall $(( $(date +%s) - t0 )) s" >> $T/log/lane.log
fi
[ -s $T/a1_s${S}_b$B.csv ] || $PY $HOME/br22x/a1scan.py $REPO $D/fields $ft 128 "$OUTS" $T/a1_s${S}_b$B.csv >> $T/log/a1_s${S}_b$B.log 2>&1
if [ ! -s $T/chance_s${S}_b$B.csv ]; then
  ok || exit 0; t0=$(date +%s)
  $PY $REPO/python/flood/flood_symm.py --density-dumps $D/dumps --n 128 --box 512 --lc 8 --zstar 1 --cap 30 --da 0.005 \
    --mode A --outs=$z --fields $D/fields --tag $ft --out $T/flood_s${S}_b$B.csv --workers 4 --cache $D/cache >> $T/log/flood_s${S}_b$B.log 2>&1
  SCORE_WORKERS=1 $PY $HOME/br20/score.py $REPO $D $ft G5 $S 8 512 128 $z $T/chance_s${S}_b$B.csv 200 >> $T/log/chance_s${S}_b$B.log 2>&1
  echo "$(date -u +%T) end flood+chance s$S b$B rc=$? wall $(( $(date +%s) - t0 )) s" >> $T/log/lane.log
fi
