# Regression gates for the paper 2 port (PORT_PLAN.md section 6)

Run 2026-12-19 on a Mac (arm64, macOS 26.6.2), rustc 1.98.0, Python 3.13.18, numpy 2.5.5, scipy 1.18.1. Everything
ran under `nice -n 15` on at most 3 cores (`symm --threads 3`, `flood_symm.py --workers 3`, `cargo -j 3`,
`RUST_TEST_THREADS=3`, BLAS/OMP threads 1). The binaries were built in this branch and the scripts are the vendored
copies in `paper2/python`. The drivers are small shell wrappers kept outside git (`~/p2port/gate_ac.sh`,
`~/p2port/gate_b.sh`, `~/p2port/partb.py`). Run outputs are in `~/p2port/runs`, not in git. Marks as fixed in
PORT_PLAN.md; nothing was adjusted.

| gate | result |
|---|---|
| a. C seed 4 | **PASS**: per-epoch CSV byte-identical; flood skill exact for both labels |
| b. A seed 31, part B | **PASS**: 19/19 deterministic columns equal |
| c. fifth force | **PASS**: fifth.rs 3/3; `--beta 0` CSV, chi and eps files byte-identical |
| d. test suites (local) | **PASS**: cargo test 87 passed, 0 failed (kz3d 31/31); pytest 65 passed, 1 skipped, 1 xfailed; examples 01-03 run |
| d. test suites (CI) | in the PR checks |

## Finding: the binary names collide (PORT_PLAN section 2 assumed they did not)

`crates/cli` also has binaries named `symm` and `pm`. cargo warns `output filename collision at target/release/symm`
(and `pm`), and `target/release/symm` is whichever package was built last. `maturin develop --release` left the
cli's `symm` there (ctime 18:29:35, the same bytes as `deps/symm-dc47dffb067700fe`). The cli's `symm` has no
`--dumpdens` and ignores unknown flags such as `--beta`.

All three gate runs used kz3d's `symm`: built at 17:26:31 by `cargo build --release -p kz3d`, sha256 `b6e4fe44…f7f226c`,
the same bytes as `deps/symm-ec55433b9d5fcf79`. The evidence is that every gate run wrote `dumps/dumps.txt` and its
density grids (12 files each in gate_a, gate_c and gate_b), which only kz3d's `symm` can do. Gate c's `--beta 0` run
also wrote dumps identical to gate a's (`shasum` of all 12 files equal).

Handled without editing vendored or core code:
- CI builds kz3d last (after `maturin develop`).
- Example 04 asserts that `dumps.txt` was written.
- `paper2/README.md` says to run `cargo build --release -p kz3d` before using `target/release/symm`.

A real fix renames one of the two sets of binaries. That means editing kz3d's Cargo.toml (vendored) or the cli
(core), so it is left for a decision; see the PR.

## d. Test suites (run first)

- `nice -n 15 cargo test --release -j 3` at the workspace root (RUST_TEST_THREADS=3): rc 0, 87 passed, 0 failed,
  1 ignored (`crates/fields` scalar.rs, as on main); 3 min 34 s. kz3d: checkpoint 1, cosmo 6, dumpdens 1, fifth 3,
  physics 10, pm 10 = **31/31**.
- `maturin develop --release` (CARGO_BUILD_JOBS=3), then `pytest -q tests`: **65 passed, 1 skipped, 1 xfailed** (60.5 s).
- Examples 01, 02, 03: rc 0 (2.4 s, 20.4 s, 59.1 s).
- Example 04 (new): rc 0, 22.9 s wall on one core (`symm --threads 1`, 1 worker): z = -0.117, broken 0.409,
  2 predicted domains, purity 0.9756, chance 0.6896 ± 0.0702 (sd of 200 shifts), skill 0.9213.

## a. C seed 4

Flags from the source repo's `scripts/pm_recipe256g.sh` for C (L_C 1, R_s 1, box 128, lseed 4, z_match -0.013,
pmsteps 200):

    make_density.py --n 256 --box 128 --seed 4 --smooth 0 --out glin_n256_box128_s4.f32
    symm --n 256 --np 256 --box 128 --lc 1 --zstar -0.3 --lseed 4 --noise 0 --cap 30 --density pm --deconv 2 \
      --pmsteps 200 --outs 0.25,0.1,0,-0.013 --smooth 1 --threads 3 --glin ... --save fields/lc1_rs1_box128_l4 \
      --dumpdens dumps/lc1_rs1_box128_l4 --dumpfrom 0.6 --dumpevery 4 > symm_lc1_rs1_box128_l4.csv      (1069 s)
    flood_symm.py --density-dumps dumps/... --n 256 --box 128 --lc 1 --zstar -0.3 --cap 30 --mode A --outs=-0.013 \
      --fields fields/... --tag n256_box128_lc1_zs-0.3_l4_noise0 --out flood_lc1_rs1_box128_l4.csv --workers 3 \
      --cache cache/lc1_rs1_box128_l4                                                                     (245 s)
    chance_baseline.py RUNS CSVDIR chance_C.csv       C       1 1 128 4 -0.013 200 1
    chance_baseline.py RUNS CSVDIR chance_control.csv control 1 1 128 4 -0.013 200 1

(i) `cmp symm_lc1_rs1_box128_l4.csv paper2/results/r256g/symm_lc1_rs1_box128_l4.csv`: identical. Both sha256
`b7b711c9a6ff3b61d6806ffc5fb01cf1ae3e0054e2249db805162d4a63df8146`. **PASS**

(ii) skill, exact float equality (seed 4, z -0.013):

| label | this run | committed | equal |
|---|---|---|---|
| C (vs `r256q/chance_C.csv`) | 0.3540751066609672 | 0.3540751066609672 | yes (all 17 columns equal) |
| control (vs `r256g/chance_control.csv`) | 0.3383451196198697 | 0.3383451196198697 | yes (all 17 columns equal) |

**PASS**. The flood CSV also equals `r256g/flood_lc1_rs1_box128_l4.csv` in every column except `flood_s`
(wall time: 237 s here against 639 s).

## b. A seed 31 (X3), part B

Flags from the source repo's `scripts/pm_recipe256s_x3.sh`, case A (L_C 2, R_s 2, box 256, outputs
0.25,0.1,0,-0.1,-0.117, pmsteps 206, dumpfrom 0.6, scored z -0.117). Part B as that driver ran it: `run16.py A 31 OUT A
x3`, which is `run12.part_b('A', 31, OUT)` with `run12.BEP['A'] = (RUNS, '-0.117', 'r256s/x3/chance_A.csv')`.
run16.py is left out (section 4), so `~/p2port/partb.py` makes the same assignment. It also sets `run12.RES` to this
branch's `paper2/results`, because the tables are there and not under run12's default `.../results/pm_recipe`.
`LS_THREADS=3`.

    make_density.py --n 256 --box 256 --seed 31 --smooth 0 --out glin_n256_box256_s31.f32
    symm --n 256 --np 256 --box 256 --lc 2 --zstar -0.3 --lseed 31 --noise 0 --cap 30 --density pm --deconv 2 \
      --pmsteps 206 --outs 0.25,0.1,0,-0.1,-0.117 --smooth 2 --threads 3 --glin ... --save ... --dumpdens ... \
      --dumpfrom 0.6 --dumpevery 4                                                                       (683 s)
    flood_symm.py ... --box 256 --lc 2 --mode A --outs=-0.117 --tag n256_box256_lc2_zs-0.3_l31_noise0 --workers 3 (442 s)
    partb.py RUNS OUT                                                                                     (65 s)

The comparison is against `paper2/results/r256s/x3/b_A_l31.csv`. The 19 deterministic columns are every column
except `t_s`, `same_mode_chance`, `same_mode_skill`, `full_mode_chance` and `full_mode_skill`. **19/19 are equal**
(string equality of the CSV fields), among them modes 105, thr -0.6, deep_sites 6615998, same_sites 1143863,
same_flood_skill 0.5758380002108303 and full_flood_skill 0.24823726875924984. **PASS**

Also equal: the symm CSV (`cmp`, identical to `r256s/x3/A/symm_lc2_rs2_box256_l31.csv`), and the flood CSV in every
column except `flood_s`.

The excluded columns, for the record (they depend on ARPACK's start vector; see below):

| column | this run | committed |
|---|---|---|
| same_mode_chance | 0.9830185521218529 | 0.983131097438341 |
| same_mode_skill | 0.7258484579869021 | 0.7240193839289538 |
| full_mode_chance | 0.8758691004888192 | 0.8760420261541975 |
| full_mode_skill | 0.5357695190384 | 0.5351219014441576 |

The run11 512-cap gap: the committed row was made with the pods' run11 copy, which caps the eigensolver at 512 modes
per component and uses ARPACK's random start vector. This port vendors pm-gravity's run11 (no cap, fixed v0). On A
seed 31 the difference does not reach the deterministic columns: the mode count is 105 in both. The mode-skill
columns differ by 0.0018 (same-site) and 0.0006 (full coverage). That is inside the 0.004-0.006 run-to-run spread
that the random start vector alone produced (paper, numerical methods). Seed 31 is one landscape (n = 1), so this
does not show the cap never matters.

## c. Fifth force

(i) `crates/kz3d/tests/fifth.rs`: 3 passed (in gate d's `cargo test --release`). **PASS**

(ii) Gate a's symm command repeated with `--beta 0` appended (same glin, separate fields and dumps folders; 925 s):
- the per-epoch CSV is identical to gate a's (`cmp`);
- the 8 saved fields (`chi_*.i8`, `eps_*.f32` at z 0.25, 0.1, 0, -0.013) are byte-identical, 8/8 `cmp`;
- the 12 density dump files are also identical.

**PASS**

## Pod-name grep (before push)

PODS (`~/p2port/podnames.txt`, outside git) holds 81 pod names and fragments. They come from the third field of
every `results/**/run_log*.txt` in the source folder and from every full pod hostname string there.

    $ git grep -c -w -F -f ~/p2port/podnames.txt
    paper/pod_results/paper_pod3/BUDGET_POD.md:3
    paper/pod_results/paper_pod3/REPORT_POD.md:1
    $ git grep -c -E 'k8s|jupyter|/home/|cr7|venv-kz'
    PORT_PLAN.md:6
    paper/pod_results/timing_512/REPORT_TIMING_512.md:2
    paper/pod_results/timing_512/out/report_stdout.txt:2
    paper/pod_results/timing_512/out/timing_log.txt:1
    $ git diff --name-only -z main HEAD | xargs -0 grep -l -w -F -f ~/p2port/podnames.txt
    (none; rc 1)
    $ git diff --name-only -z main HEAD | xargs -0 grep -l -E 'k8s|jupyter|/home/|cr7|venv-kz|elijahcavan'
    PORT_PLAN.md
    $ git log -p origin/paper2-symmetron..HEAD | grep -c -w -F -f ~/p2port/podnames.txt
    0

- The `paper/pod_results/` hits are files that are already on `main` (commit cba8b31, paper 1 pod results). This
  branch did not add or change them.
- The `PORT_PLAN.md` hits are the words `k8s`, `jupyter` and `/home/` in the description of this search (and
  `/home/<user>`); no pod is named.
- None of the files this branch adds or changes (3473 with this file) contains a pod name.
- A search of the added files for domain-like hostnames (`*.com`, `.net`, `.io`, `.internal`, `.corp`, `.local`,
  `.cloud`, `.ai`; `amzn`, `aws`, `ec2`, `gcp`, `azure`) found only `github.com` and `ecavan.github.io`, plus common
  words ("draws", "hostname" in PORT_PLAN's text).
