# Regression gates for the paper 2 port (PORT_PLAN.md section 6), round 2

Round 2 reruns the gates with the renamed binaries (`kz-symm`, `kz-pm`) and through the `cosmology_sims.kz` submodule
(PORT_PLAN sections 5 and 7). Round 1's GATES.md (the same gates with kz3d's binary still called `symm` and the
vendored scripts run from `paper2/python`; all PASS) is in the history at 580d4a6. The marks are unchanged, and
nothing was adjusted to pass.

Run 2026-12-19 on a Mac (arm64, macOS 26.6.2), rustc 1.98.0, Python 3.13.18, numpy 2.5.5, scipy 1.18.1, at 40d8fa3
(the code; this file is the only later change). Everything ran under `nice -n 15` on at most 3 cores (`kz-symm
--threads 3`, flood `workers=3`, `cargo -j 3`, `RUST_TEST_THREADS=3`, `LS_THREADS=3`, BLAS/OMP threads 1). The
driver is `~/p2port2/gates.py` (outside git), and run outputs are in `~/p2port2/runs`.

**Binary used by all gate runs:** `target/release/kz-symm`, located by `kz.find_binary("kz-symm")`, sha256
`8bd446b812600fee32d705706465e4318acd5ec64b6c58e5f3ef9e76040bd58b`. It was built by `cargo build --release`
in this branch. Its bytes differ from round 1's `symm` (`b6e4fe44…`). The source is the same, and the binary
name is part of the output. The outputs below are identical.

| gate | result |
|---|---|
| a. C seed 4 | **PASS**: per-epoch CSV byte-identical; skill exact for C and control (15/15 columns each) |
| b. A seed 31, part B | **PASS**: 19/19 deterministic columns equal |
| c. fifth force | **PASS**: fifth.rs 3/3; `beta=0` CSV, 8/8 chi/eps files and 12/12 dumps byte-identical |
| d. test suites (local) | **PASS**: cargo test 87 passed, 0 failed, 1 ignored (kz3d 31/31); pytest 70 passed, 1 skipped, 1 xfailed; examples 01-04 and 16 run |
| d. test suites (CI) | 40d8fa3: all four runners pass, on both the push and the pull_request run (details in the PR) |

## Entry points used

| step | gate a | gate b | gate c(ii) |
|---|---|---|---|
| linear density | `kz.make_density` | `kz.make_density` | (gate a's file) |
| field run | `kz.run_symm` (→ `kz-symm`) | `kz.run_symm` | `kz.run_symm(..., beta=0)` |
| flood fill | `kz.flood` | `kz.flood` | not part of the gate |
| fields | `kz.load_fields` | (read inside part B) | compared as files |
| skill | `kz.score` | not part of the gate | not part of the gate |
| part B | not part of the gate | `kz.mode_partition` | not part of the gate |

Not through the submodule: the comparisons themselves (`filecmp`, CSV field equality in the driver). Gate c(i)
and gate d are `cargo test` and `pytest`.

## The binary-name collision (round 1 finding): fixed

`cargo build --release` at the workspace root:
- before (580d4a6's tree, its own target dir): 4 warnings `output filename collision` (`target/release/pm`,
  `pm.dSYM`, `symm`, `symm.dSYM`; kz3d against `cosmology-sims-cli`), rc 0;
- after (40d8fa3): no `collision` line and no warning at all, rc 0. `cargo metadata` bin targets: kz3d `kz-pm,
  kz-symm, onevoid, voids`; cosmology-sims-cli `linfield, pm, symm` (cargo infers no second `symm`/`pm` from
  kz3d's `src/bin/`). `cargo test` and `maturin develop` logs also have no collision line.
- `git diff main -- crates/cli` is empty.

## d. Test suites

- `nice -n 15 cargo test --release -j 3` (RUST_TEST_THREADS=3): rc 0, 278 s, **87 passed, 0 failed, 1 ignored**.
  kz3d: checkpoint 1, cosmo 6, dumpdens 1, fifth 3, physics 10, pm 10 = 31/31 (checkpoint and dumpdens run
  `CARGO_BIN_EXE_kz-symm`).
- `maturin develop --release`, then `pytest -q tests`: **70 passed, 1 skipped, 1 xfailed** (118 s). The five new
  tests are in `tests/test_kz.py`: `import cosmology_sims` leaves no `cosmology_sims.kz*` in `sys.modules`;
  `git diff main -- python/cosmology_sims ':!python/cosmology_sims/kz'` is empty (skipped where no `main` ref
  exists, e.g. a shallow CI clone); the vendored files equal `paper2/python`'s byte for byte; `kz.score` leaves
  `sys.path` and the bare module names clean; `find_binary` errors clearly.
- Examples: 01 (3 s), 02 (26 s), 03 (68 s), 04 (23 s), 16 (23 s on one core): rc 0. Examples 04 and 16 print the same
  numbers: z = -0.117, broken 0.409, 2 predicted domains, purity 0.9756, chance 0.6896 ± 0.0702, skill 0.9213.

## a. C seed 4

Flags as round 1 (from the source repo's `scripts/pm_recipe256g.sh`, C: L_C 1, R_s 1, box 128, lseed 4, outputs
0.25, 0.1, 0, -0.013, pmsteps 200, dumps from a = 0.6 every 4th refresh), passed as keywords:

    kz.make_density(g, n=256, box=128, seed=4)
    kz.run_symm(csv, n=256, np=256, box=128, lc=1, zstar=-0.3, lseed=4, noise=0, cap=30, density='pm', deconv=2,
                pmsteps=200, outs='0.25,0.1,0,-0.013', smooth=1, threads=3, glin=g, save=..., dumpdens=...,
                dumpfrom=0.6, dumpevery=4)                                                          (929 s)
    dom = kz.flood(dumps, fields, cache, n=256, box=128, lc=1, outs=['-0.013'],
                   tag='n256_box128_lc1_zs-0.3_l4_noise0', out=..., workers=3)[-0.013]                (252 s)
    eps, chi = kz.load_fields(fields, tag, '-0.013', 256)
    kz.score(eps, chi, dom, lc=1, box=128, label=L, seed=4, z='-0.013')         for L in ('C', 'control')

(i) The CSV is identical to `paper2/results/r256g/symm_lc1_rs1_box128_l4.csv` (`filecmp`, sha256
`b7b711c9a6ff3b61d6806ffc5fb01cf1ae3e0054e2249db805162d4a63df8146`). **PASS**

(ii) skill, exact float equality:

| label | `kz.score` | committed | equal |
|---|---|---|---|
| C (vs `r256q/chance_C.csv`) | 0.3540751066609672 | 0.3540751066609672 | yes (15/15 shared columns equal) |
| control (vs `r256g/chance_control.csv`) | 0.3383451196198697 | 0.3383451196198697 | yes (15/15 shared columns equal) |

**PASS**. Every column of `chance_baseline.job` is shared except `rs` and `purity_flood_csv`, which `score` does
not return. The flood CSV equals `r256g/flood_lc1_rs1_box128_l4.csv` in every column except `flood_s` (wall time).

## b. A seed 31 (X3), part B

Flags as round 1 (from `scripts/pm_recipe256s_x3.sh`, case A: L_C 2, R_s 2, box 256, outputs 0.25, 0.1, 0, -0.1,
-0.117, pmsteps 206):

    kz.make_density(g, n=256, box=256, seed=31)
    kz.run_symm(csv, n=256, np=256, box=256, lc=2, ..., pmsteps=206, outs='0.25,0.1,0,-0.1,-0.117', smooth=2, ...)  (709 s)
    kz.flood(..., box=256, lc=2, outs=['-0.117'], tag='n256_box256_lc2_zs-0.3_l31_noise0', workers=3)             (456 s)
    kz.mode_partition('A', 31, out, runs=R, z='-0.117', chance_csv='paper2/results/r256s/x3/chance_A.csv')       (63 s)

`mode_partition` sets `run12.BEP['A']`, `run12.RES` and (via `part_b`) `run11.SET['A']` for the call only. This is
what round 1's `partb.py` did by hand. The symm CSV is identical to `r256s/x3/A/symm_lc2_rs2_box256_l31.csv`, and
the flood CSV equals the committed one except `flood_s`. Against `r256s/x3/b_A_l31.csv`, **19/19** deterministic
columns are equal (all except `t_s` and the four mode-chance columns), among them modes 105, thr -0.6, deep_sites
6615998, same_sites 1143863, same_flood_skill 0.5758380002108303, full_flood_skill 0.24823726875924984. **PASS**

The excluded columns are, for the record, identical to round 1's values. The vendored run11 has a fixed start
vector, so they repeat exactly from run to run. They differ from the committed row, which the pods' capped run11
copy produced (PORT_PLAN section 4):

| column | this run (= round 1) | committed |
|---|---|---|
| same_mode_chance | 0.9830185521218529 | 0.983131097438341 |
| same_mode_skill | 0.7258484579869021 | 0.7240193839289538 |
| full_mode_chance | 0.8758691004888192 | 0.8760420261541975 |
| full_mode_skill | 0.5357695190384 | 0.5351219014441576 |

## c. Fifth force

(i) `crates/kz3d/tests/fifth.rs`: 3 passed (in gate d). **PASS**

(ii) Gate a's `kz.run_symm` call repeated with `beta=0` (`--beta 0`; same glin, separate folders; 953 s): the
per-epoch CSV is identical to gate a's; the 8 saved fields (`chi_*.i8`, `eps_*.f32` at z 0.25, 0.1, 0, -0.013) are
8/8 identical; the 12 dump files are 12/12 identical. **PASS**

## Pod-name grep (before push)

Same lists as round 1 (`~/p2port/podnames.txt`, 81 names; outside git):
`git diff --name-only -z main HEAD | xargs -0 grep -l -w -F -f podnames.txt`: none (rc 1);
`git log -p origin/paper2-symmetron..HEAD | grep -c -w -F -f podnames.txt`: 0. The new files have no `k8s`,
`jupyter`, `/home/`, `cr7`, `venv-kz` or user-name hits. The vendored copies under `kz/_vendor` carry the same
`~/pm256X/runs` defaults and the docstring example that round 1 listed (PORT_PLAN section 4).
