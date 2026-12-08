#!/bin/bash
# A3 and A4: the new crates against kz3d at cosmology-research pm-gravity 566f633 (bitwise).
#   bash validation/v2/a3_a4_kz3d_equivalence.sh /path/to/cosmology-research WORKDIR
# A3: PM np = 64, box 64, 50 steps, seed-1 linear field: positions, momenta and P(k) (harness linking both
#     versions), and the `pm` binaries' P(k) CSVs. A4: `symm --density pm`, n = np = 64, CSV. The spec's
#     box 64 / L_C 1 has dx = 1 > 0.75 L_C, which symm refuses (both versions), so A4 also runs box 64 / L_C 1.5
#     and box 32 / L_C 1.
set -e
CR=$1 W=$2 HERE=$(cd "$(dirname "$0")" && pwd) ROOT=$(cd "$(dirname "$0")/../.." && pwd)
mkdir -p $W/kz566 $W/harness/src
git -C $CR archive 566f633 p2-kibble-zurek/rust/kz3d p2-kibble-zurek/python/walls | tar -x -C $W/kz566
printf '[workspace]\nresolver = "2"\nmembers = ["p2-kibble-zurek/rust/kz3d"]\n[workspace.package]\nedition = "2021"\nlicense = "MIT"\n[profile.release]\nopt-level = 3\nlto = "thin"\ncodegen-units = 1\n' > $W/kz566/Cargo.toml
(cd $W/kz566 && cargo build --release -q)
sed -e "s|KZ3D_PATH|$W/kz566/p2-kibble-zurek/rust/kz3d|" -e "s|../../../crates|$ROOT/crates|" $HERE/a3_harness/Cargo.toml.in > $W/harness/Cargo.toml
cp $HERE/a3_harness/src/main.rs $W/harness/src/
(cd $W/harness && cargo build --release -q)
(cd $ROOT && cargo build --release -q)
python3 $W/kz566/p2-kibble-zurek/python/walls/make_density.py --n 64 --box 64 --seed 1 --smooth 0 --out $W/g64.f32
python3 $W/kz566/p2-kibble-zurek/python/walls/make_density.py --n 64 --box 32 --seed 1 --smooth 0 --out $W/g32.f32
$W/harness/target/release/equiv $W/g64.f32
for v in old new; do
  B=$([ $v = old ] && echo $W/kz566/target/release || echo $ROOT/target/release)
  $B/pm --glin $W/g64.f32 --np 64 --box 64 --steps 50 --outs 1 --deconv 2 --threads 4 --out $W/pm_$v 2>/dev/null
done
for f in $W/pm_old_*.csv; do cmp $f ${f/pm_old/pm_new}; done && echo "A3 pm binaries: P(k) CSVs identical"
for cfg in "64 1.5 g64" "32 1 g32"; do
  set -- $cfg
  A="--n 64 --np 64 --box $1 --lc $2 --zstar -0.3 --lseed 1 --noise 0 --density pm --glin $W/$3.f32 --pmsteps 211 --deconv 2 --smooth 1 --outs 0.25,0.1,0,-0.1,-0.2 --threads 4"
  $W/kz566/target/release/symm $A > $W/old_$1.csv 2>/dev/null
  $ROOT/target/release/symm $A > $W/new_$1.csv 2>/dev/null
  cmp $W/old_$1.csv $W/new_$1.csv && echo "A4 box $1 L_C $2: CSV bitwise identical"
done
