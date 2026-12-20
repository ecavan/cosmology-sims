# Paper 2: symmetron domain predictor

Vendored, byte for byte, from the research repository (`p2-kibble-zurek/`, branch pm-gravity at 0a2943e); see
`PORT_PLAN.md` at the repository root for what was copied, what was left out and why, and `GATES.md` for the
regression gates against the paper's numbers. The method is described in `docs/symmetron_domains.md`.

**Use the submodule `cosmology_sims.kz`** (`python/cosmology_sims/kz/`): it carries byte-identical copies of the
scripts the chain needs (predictor, scores, part B, density field) and calls them through `make_density`,
`run_symm`, `flood`, `load_fields`, `score` and `mode_partition`; its 64³ example is `examples/16_kz_domains.py`.
This folder stays as the paper's record (and for the scripts the submodule does not cover). The scripts here need
numpy and scipy only and are run as files; `examples/04_symmetron_domains.py` runs the chain that way.

## The chain

```sh
cargo build --release -p kz3d                       # target/release/kz-symm (also kz-pm, onevoid, voids)
P=paper2/python
# 1. linear density field (little-endian f32, n^3)
python $P/walls/make_density.py --n 256 --box 128 --seed 4 --smooth 0 --out RUN/glin.f32
# 2. field run on the PM density; saves chi/eps at each output and the density grids for the predictor
target/release/kz-symm --n 256 --np 256 --box 128 --lc 1 --zstar -0.3 --lseed 4 --noise 0 --cap 30 \
  --density pm --deconv 2 --pmsteps 200 --outs 0.25,0.1,0,-0.013 --smooth 1 --threads 3 \
  --glin RUN/glin.f32 --save RUN/fields/TAG --dumpdens RUN/dumps/TAG --dumpfrom 0.6 --dumpevery 4 > symm_TAG.csv
# 3. flood-fill prediction (mode A) at the scored redshift; writes the label map to RUN/cache/TAG
python $P/flood/flood_symm.py --density-dumps RUN/dumps/TAG --n 256 --box 128 --lc 1 --zstar -0.3 --cap 30 \
  --mode A --outs=-0.013 --fields RUN/fields/TAG --tag n256_box128_lc1_zs-0.3_l4_noise0 --out flood_TAG.csv \
  --workers 3 --cache RUN/cache/TAG
# 4. purity, chance purity (200 shifts) and skill
python $P/walls/chance_baseline.py RUN DIR_WITH_flood_TAG.csv chance.csv C 1 1 128 4 -0.013 200 1
```

with `TAG = lc1_rs1_box128_l4` (`lc{L_C}_rs{R_s}_box{box}_l{seed}`). These are the flags of setting C, seed 4 (gate
a). The per-setting flags (L_C, R_s, box, outputs, pmsteps, scored z) are in the paper's settings table and in
`PREDICTIONS_16.md`.

## Scripts

`python/flood/`

| file | what |
|---|---|
| `flood_symm.py` | the flood-fill predictor for `symm` runs (mode A: eigenvalue onset; mode B: growth time) and its comparison with a saved field |
| `common.py` | periodic labelling, dilation, wall counts |
| `flood.py`, `pairs.py` | the earlier fixed-landscape predictor (`voids` runs) and its pair scores |
| `check_symm_field.py` | checks flood_symm's eps(x, a) and measured region against a saved `symm` run |
| `domsize.py`, `domvol.py` | domain-size and volume-weighted domain statistics |
| `merge6.py` | random-sign merge of predicted domains, implied wall area |
| `score_ckpt.py` | score a flood from a checkpoint |
| `test_*.py` | tests (pytest or `python3 test_x.py`) |

`python/walls/`

| file | what |
|---|---|
| `make_density.py` | linear density field (Eisenstein-Hu no-wiggle, Zel'dovich input for `symm --glin`) |
| `chance_baseline.py` | purity, chance purity from 200 periodic shifts, skill; `--selftest` |
| `run11.py` | condensation epoch, onset a_c, local negative-mode counts (`local_counts`) |
| `run12.py` | part B: mode partition vs flood fill (same-site and full coverage); parts A, Dg: growth clock |
| `linstab.py` | lowest eigenpairs of the linearised operator on the whole box |
| `cond_scan.py` | condensed fraction per epoch, scored epoch |
| `run17.py`, `run19x2.py` | the Christiansen, Hassani & Mota local criterion as a domain predictor |
| `basin_walls.py`, `domains_n90.py`, `match_breaking.py` | follow-ups 7-9 analyses on saved outputs |
| `recipe_*.py`, `pm_*.py`, `outlist_diag.py`, `csvdiff.py` | recipe scoring, PM validation, output-list diagnostic, CSV diff |
| `test_fu23_lattice.py`, `diag_fu23_test2.py` | lattice-factor test of part B and its diagnosis |
| `test_make_density.py` | tests for make_density |

## Known items

- kz3d's binaries `symm` and `pm` are built as `kz-symm` and `kz-pm` (they collided with `crates/cli`'s `symm` and
  `pm`; PORT_PLAN section 5). The paper's text and the pre-registrations call them `symm` and `pm`.

- `run11.py` and `run12.py` default their run roots to `~/pm256X/runs` (the layout the runs were made in), and
  `run12.py` reads chance CSVs from `RES = <repo>/paper2/results/pm_recipe` (here they are in `paper2/results/`).
  `cosmology_sims.kz.mode_partition` takes all three as arguments; to call `run12.part_b` directly, set
  `run12.BEP[setting]` and `run12.RES` first.
- The paper's mode-partition numbers were made with a copy of `run11.py` that capped the eigensolver at 512 modes per
  component; the vendored `run11.py` has no such cap (see `PORT_PLAN.md` section 4 and gate b).

## Folders

- `predictions/`: the pre-registrations that could be published (the rest name the machines they ran on; see
  `PORT_PLAN.md` section 4).
- `results/`: small result tables (`r256*/`: per-landscape CSVs, chance baselines, part B rows). No logs.
