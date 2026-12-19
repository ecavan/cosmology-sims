# Port plan: paper 2 (symmetron domain predictor) into cosmology-sims

Branch `paper2-symmetron`, cut from `main` at c900d67 (v2.1.4 plus 5 commits: docs and figures only). Written and
pushed before any code is copied. Not touched: `main`, every tag, `v2.2-dev`, `paper3-stage0`. No tag, no release;
the work ends with a draft PR.

Source: ecavan/cosmology-research (private), branch `pm-gravity` at 0a2943e, folder `p2-kibble-zurek/`.

## 1. Layout

| target path | source | how |
|---|---|---|
| `crates/kz3d/` (Cargo.toml, README.md, src/, tests/) | `rust/kz3d/` | copied unchanged |
| `paper2/python/flood/*.py` | `python/flood/*.py` | copied unchanged (no `__pycache__`) |
| `paper2/python/walls/*.py` | `python/walls/*.py` | copied unchanged, except files left out under section 4 |
| `paper2/predictions/PREDICTIONS_*.md` | `results/pm_recipe/PREDICTIONS_*.md` | copied unchanged |
| `paper2/results/r256*/` | `results/pm_recipe/r256*/` | small tables only: `*.csv`, `*.json`, `*.md` other than run notes; no logs (`log/`, `*.log`, `*.err`, `run_log*.txt`, `mem_*`), no budgets or runbooks |
| `paper2/README.md` | new | what each script does and how to run it |
| `docs/symmetron_domains.md`, `mkdocs.yml` nav | new | the predictor and the skill score (one page) |
| `examples/04_symmetron_domains.py` | new | runnable example, 64^3, under a minute |
| `.github/workflows/ci.yml` | edit | also run example 04 |
| `Cargo.toml` (workspace) | edit | add `crates/kz3d` to `members` and `default-members` |

## 2. How kz3d builds beside the Rust core

- kz3d has no dependencies, and its Cargo.toml takes `edition.workspace` and `license.workspace`, which the
  cosmology-sims workspace defines (2021, MIT). Its package version stays 0.1.0.
- It joins the workspace as a member and a default member, so `cargo build --release` builds its binaries
  (`symm`, `pm`, `onevoid`, `voids` in `target/release/`) and `cargo test --release`, which CI already runs on all four
  runners, runs its 31 tests. No binary name collides with the core's (the CLI binary is `cosmology-sims`).
- The release profile is identical in both workspaces (opt-level 3, lto thin, codegen-units 1), so bitwise
  agreement with the research build is expected but is tested, not assumed (gate a).
- kz3d does not link to the core and the core does not link to kz3d; `cs.Symmetron` and the rest of the Python
  package are not changed.

## 3. Python entry points

Nothing is added to the `cosmology_sims` package. The vendored scripts are run as files, as in the research repo:

- `crates/kz3d` binary `symm`: the field run on particle-mesh density (`--density pm`), with `--save`, `--dumpdens`
  and `--beta` (fifth force).
- `paper2/python/walls/make_density.py`: the linear density field for `--glin`.
- `paper2/python/flood/flood_symm.py --density-dumps ... --mode A`: the flood-fill predictor.
- `paper2/python/walls/chance_baseline.py`: purity, chance purity (200 periodic shifts) and skill.
- `paper2/python/walls/run12.py B`: mode partition against flood fill (same-site and full coverage).

They need numpy and scipy only, as the CI venv already has.

## 4. Left out

- Every pod script, driver, runbook and budget file (`scripts/`, `*.sh`, `BUDGET*.md`, `PRODUCTION_RUNBOOK`-type
  files), every run log, and every file whose content names a pod, a pod hostname or a path under a pod home.
- REPORT_*, SUMMARY_*, DRAFT_* and paper folders (not requested).
- Anything from paper 3 or the wide-binaries work (none of it is on `main` or in the source folders).
- Before pushing, the branch is grepped for the pod names found in the source run logs, for `k8s`, `jupyter`,
  `/home/` and the research repo's pod roots; the result is reported in the PR.

**Files left out under this section (found before the copy).** Search: in the source folder, `grep -lE
'/home/|k8s|jupyter|cr7|venv-kz|pm256'` and `grep -lwFf PODS` over every file the section 1 rules would copy, where
PODS is the 81 pod names and pod-name fragments collected from the third field of every `results/**/run_log*.txt`
(`awk '{print $3}'`, pod ids such as the 5-character suffixes) and from every full pod hostname string in
the source folder. The `pm256` hits were read one by one.

- `python/walls/` pod-specific drivers (wrappers whose only job is to point run11/run12 at pod run folders
  `~/pm256X/...`): `run13.py`, `run14.py`, `run15.py`, `run16.py`, `run22.py`, `run22c.py`, `run23.py`;
  `run19.py` (imports run14, so it cannot run without it).
- `python/walls/` with paths into a pod's repo checkout: `gate_fu23b.py` (`~/pm256z/repo`, `~/pm256s/x3`),
  `step1_fields_256e.py` (`~/pm256e/repo/...`, `~/pm256d/runs`, `~/pm256e/step1_fields.csv`).
- `results/pm_recipe/PREDICTIONS_{10,11,12,13,14,18,19,20,21,22,23,23b}.md`: name pods (pod ids, pod hostnames)
  and/or `/home/` or `k8s` paths. Kept: PREDICTIONS 2-9, 15, 16, 17 (7, 15, 16, 17 name `~/pm256X` run folders
  only, the same home-relative pod layout as the run11/run12 defaults below).
- `results/pm_recipe/r256o/m_P1a_*.csv`, `m_P3a_*.csv` (42 files): the `runs` column holds a `/home/<user>/pm256n/...`
  pod path.
- `results/pm_recipe/r256r/ITEM5_asevolution.md`: names pods.
- Not left out, listed with the known item below: `python/walls/chance_baseline.py`, whose docstring usage example
  is `~/pm256d/runs` (it is an entry point; no code path depends on it).

**Known item, not edited (vendor rule):** `run11.py` and `run12.py` set default run roots as `~/pm256X/runs`
(home-relative, the pod layout). They are defaults that a caller overrides (as gate a and b do); they are listed in the
PR, not changed.

**Known gap, reported, not fixed:** the paper's mode-partition numbers (X3, FU22, FU23) were made with a pods' copy
of `run11.py` that caps the eigensolver block at 512 modes per component (md5 9eeded4a…; PREDICTIONS_12 "at most 512
per component"). That copy is not in git; pm-gravity's `run11.py` (fb56c41) has no such cap. The port vendors
pm-gravity's file unchanged. Gate b tests whether the difference matters on A seed 31.

## 5. Edits needed to build (each listed with its reason; none yet)

None expected. Any that turn out to be needed are added here, with the reason, before the code is pushed.

## 6. Regression gates (marks fixed here; a fail is reported as a fail; nothing is adjusted to pass)

Gates run on the Mac (at most 7 of 14 cores, nice 15; `symm --threads 3`, where the pods used 8) with the binaries built in this branch and the vendored
scripts. Run outputs stay outside git.

- **a. C seed 4.** `symm` with the committed flags of r256g (L_C 1, R_s 1, box 128, seed 4, outputs 0.25, 0.1, 0,
  -0.013, pmsteps 200, dumps from a = 0.6 every 4th refresh); `flood_symm.py` mode A at z = -0.013.
  Pass if (i) the per-epoch CSV is byte-identical to `r256g/symm_lc1_rs1_box128_l4.csv`, and (ii) the flood skill
  from `chance_baseline.py` equals the committed value exactly: label "C" against `r256q/chance_C.csv` (seed 4,
  `skill` column, exact float equality), and label "control" against `r256g/chance_control.csv` the same way.
- **b. A seed 31.** `symm` with X3's flags (L_C 2, R_s 2, box 256, outputs 0.25, 0.1, 0, -0.1, -0.117, pmsteps 206),
  flood mode A at z = -0.117, then part B (`run12.py`). Pass if the 19 deterministic columns (all except `t_s` and the
  four mode-chance columns `same_mode_chance`, `same_mode_skill`, `full_mode_chance`, `full_mode_skill`, as in
  PREDICTIONS_23 item 1) equal `r256s/x3/b_A_l31.csv` exactly.
- **c. Fifth force.** (i) `crates/kz3d/tests/fifth.rs` passes (3 tests); (ii) gate a's run repeated with `--beta 0`
  gives a per-epoch CSV and saved `chi`/`eps` files byte-identical to gate a's run without the flag.
- **d. Test suites.** `cargo test --release` at the workspace root passes, including all 31 kz3d tests; `pytest -q
  tests` passes; examples 01-03 run. Locally on macOS (arm64), and in CI on the four runners of ci.yml.
