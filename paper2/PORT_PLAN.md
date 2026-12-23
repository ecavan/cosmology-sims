> Plan of the first port of this code (branch `paper2-symmetron`), kept as a record. The file layout and the list of files left out are no longer current: see README.md. Machine names and home paths are redacted.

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
  `~/runs_p2/pm256X/...`): `run13.py`, `run14.py`, `run15.py`, `run16.py`, `run22.py`, `run22c.py`, `run23.py`;
  `run19.py` (imports run14, so it cannot run without it).
- `python/walls/` with paths into a pod's repo checkout: `gate_fu23b.py` (`~/runs_p2/pm256z/repo`, `~/runs_p2/pm256s/x3`),
  `step1_fields_256e.py` (`~/runs_p2/pm256e/repo/...`, `~/runs_p2/pm256d/runs`, `~/runs_p2/pm256e/step1_fields.csv`).
- **Round 3:** PREDICTIONS_19 and PREDICTIONS_23 (cited by the gates and the paper) are now included as redacted copies:
  pod names replaced by "pod 1" ... "pod 5" (one mapping for both files; PREDICTIONS_23's own "pod 5" stays pod 5),
  one header line saying so, with the sha256 of each unredacted file. Nothing else changed (1 and 2 lines differ).
  Pod-home run folders such as `~/runs_p2/pm256z` and `~/runs_p2/cr7/symm_dump` are left as written (not pod names).
- `results/pm_recipe/PREDICTIONS_{10,11,12,13,14,18,19,20,21,22,23,23b}.md`: name pods (pod ids, pod hostnames)
  and/or `/home/` or `k8s` paths. Kept: PREDICTIONS 2-9, 15, 16, 17 (7, 15, 16, 17 name `~/runs_p2/pm256X` run folders
  only, the same home-relative pod layout as the run11/run12 defaults below).
- `results/pm_recipe/r256o/m_P1a_*.csv`, `m_P3a_*.csv` (42 files): the `runs` column holds a `/home/<user>/pm256n/...`
  pod path.
- `results/pm_recipe/r256r/ITEM5_asevolution.md`: names pods.
- Not left out, listed with the known item below: `python/walls/chance_baseline.py`, whose docstring usage example
  is `~/runs_p2/pm256d/runs` (it is an entry point; no code path depends on it).

**Known item, not edited (vendor rule):** `run11.py` and `run12.py` set default run roots as `~/runs_p2/pm256X/runs`
(home-relative, the pod layout). They are defaults that a caller overrides (as gate a and b do); they are listed in the
PR, not changed.

**Known gap, reported, not fixed:** the paper's mode-partition numbers (X3, FU22, FU23) were made with a pods' copy
of `run11.py` that caps the eigensolver block at 512 modes per component (md5 9eeded4a…; PREDICTIONS_12 "at most 512
per component"). That copy is not in git; pm-gravity's `run11.py` (fb56c41) has no such cap. The port vendors
pm-gravity's file unchanged. Gate b tests whether the difference matters on A seed 31.

## 5. Edits needed to build (each listed with its reason)

Round 1: none. Round 2 (binary rename and the `cosmology_sims.kz` submodule, section 7), listed before they are made:

1. `crates/kz3d/Cargo.toml` (vendored manifest): add two `[[bin]]` entries, `name = "kz-symm", path =
   "src/bin/symm.rs"` and `name = "kz-pm", path = "src/bin/pm.rs"`. Reason: kz3d's `symm` and `pm` collide with
   `crates/cli`'s binaries of the same names (round 1 finding: cargo's "output filename collision" warning, and the
   ubuntu-24.04-arm push-run failure on 580d4a6). `onevoid` and `voids` do not collide and keep their names. No
   Rust source under `src/` changes. If cargo still infers a `symm`/`pm` target from `src/bin/` beside the explicit
   ones, that is reported, not worked around.
2. `crates/kz3d/tests/dumpdens.rs` line 20 and `crates/kz3d/tests/checkpoint.rs` line 18: `env!("CARGO_BIN_EXE_symm")`
   becomes `env!("CARGO_BIN_EXE_kz-symm")`, nothing else. Reason: cargo names that variable after the binary target;
   with the target renamed, `CARGO_BIN_EXE_symm` is not set and the two tests no longer compile.
3. Vendored `.py` files: **none**. The submodule carries byte-identical copies and loads them so that their bare
   imports resolve without leaving `common`, `flood_symm`, ... on `sys.path` or in `sys.modules`. The pod run-root
   defaults (`run11.SET`, `run12.BEP`, `run12.RES`) are not edited: `kz.mode_partition` takes explicit paths, sets
   those entries for the duration of the call and puts them back afterwards (`part_b` itself overwrites
   `run11.SET[setting]`; that is put back too).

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

## 7. The `cosmology_sims.kz` submodule (round 2; written before any file is copied)

Paper 2's code becomes a submodule of the Python package that the core never imports: `import cosmology_sims` does
not load it (a test checks `sys.modules`), and `cs.Symmetron` and every other core file stay as on `main` (a test
checks that `git diff main -- python/cosmology_sims` outside `kz/` is empty). It needs numpy and scipy only.

    python/cosmology_sims/kz/
      __init__.py                       the public names below and the loader for the vendored files
      _vendor/flood/common.py           \  byte-identical copies of paper2/python/flood/
      _vendor/flood/flood_symm.py       /
      _vendor/walls/chance_baseline.py  \
      _vendor/walls/cond_scan.py         |
      _vendor/walls/linstab.py           |  byte-identical copies of paper2/python/walls/
      _vendor/walls/make_density.py      |  (run12 imports run11, chance_baseline, linstab; run11 imports cond_scan)
      _vendor/walls/run11.py             |
      _vendor/walls/run12.py            /

How the vendored files are loaded:
- `make_density.py` and `flood_symm.py` are run as scripts (`sys.executable <file> ...`), as the paper ran them, so
  their own `sys.path.insert` happens in the child process only.
- The scorers and part B are loaded in process on first use, under the names `cosmology_sims.kz._vendor.<file>`, in
  dependency order, inside a context manager that (a) puts the already-loaded copies into `sys.modules` under their
  bare names (`common`, `flood_symm`, `cond_scan`, `linstab`, `chance_baseline`, `run11`, `run12`), so that `import
  flood_symm` and `from common import ...` find them, and (b) on exit restores `sys.path` and removes (or restores)
  those bare names. The same context wraps every call into vendored code, so the function-level imports
  (`run11.local_counts`, `run12.unstable_volume`: `from common import ...`) resolve at call time as well.

Public names (`cosmology_sims.kz`):

| name | signature | what |
|---|---|---|
| `find_binary` | `find_binary(name) -> str` | path of `kz-symm` or `kz-pm`: env `COSMOLOGY_SIMS_KZ_SYMM` / `COSMOLOGY_SIMS_KZ_PM`, then `PATH`, then `<repo>/target/release`; `FileNotFoundError` naming all three |
| `run_symm` | `run_symm(csv=None, **flags) -> subprocess.CompletedProcess` | run `kz-symm` with `--key value` per keyword (`True`: bare flag); the per-epoch CSV (stdout) goes to `csv` |
| `run_pm` | `run_pm(csv=None, **flags) -> subprocess.CompletedProcess` | the same for `kz-pm` |
| `make_density` | `make_density(out, *, n, box, seed, smooth=0.0) -> str` | linear density field for `--glin` (vendored `make_density.py`) |
| `flood` | `flood(dumps, fields, cache, *, n, box, lc, outs, tag, zstar=-0.3, cap=30.0, mode='A', out=None, workers=1) -> dict` | the flood-fill predictor (vendored `flood_symm.py --density-dumps`); returns `{z: label map}` read back from `cache` |
| `load_fields` | `load_fields(fields, tag, z, n) -> (eps, chi)` | one saved `kz-symm` output as float64 arrays |
| `score` | `score(eps, chi, dom, *, lc, box, label, seed, z, nshift=200) -> dict` | purity, chance purity (periodic shifts), skill, z-score and the other columns of `chance_baseline.job`, from the vendored `parts`/`purity`/`offsets`/`chance`/`stats`, with the same shift seed and minimum shift |
| `mode_partition` | `mode_partition(setting, seed, out, *, runs, z, chance_csv) -> dict` | part B (vendored `run12.part_b`, 256³ named settings) with explicit run folder, scored z and chance CSV; writes `out/b_{setting}_l{seed}.csv`, returns its row |
| (round 4) `mode_partition(..., save_mode=None)` | | with `save_mode`, `KZ_SAVE_MODE` is set for the call only: part B also saves its full-coverage map |
| (round 4) `offsets`, `measured_domains`, `b1`, `b2`, `ari`, `ari_skill` | as vendored `score24.py` (and `chance_baseline.offsets` with `score`'s seed) | B1/B2 baselines, measured domains, ARI and ARI skill (section 8) |

Example: `examples/16_kz_domains.py` (64³, under a minute, in CI; 05 is taken by `05_large_run.py`), using only these
names. Docs: `docs/symmetron_domains.md` is updated to describe them. `paper2/` and `examples/04_symmetron_domains.py`
stay in place (nothing is deleted); `paper2/README.md` points to the submodule. Gates a and b (section 6) are rerun
through `make_density`, `run_symm`, `flood`, `load_fields`, `score` and `mode_partition`.

## 8. Round 4: `symm --saveat`, part B's saved mode map, B1/B2 and the ARI scorer (written before any change)

Source: ecavan/cosmology-research `pm-gravity` at **5a551e8**, every file taken with `git show 5a551e8:<path>`
(vendor, do not rewrite). Not brought in: anything named "boundary" (score24.py at 5a551e8 has no boundary score;
checked), anything from PREDICTIONS_25, pod scripts and drivers (`scripts/fu24_*.sh`, among them
`fu24_saveat_gate.sh`), runbooks, budgets, PREDICTIONS_24 itself (it names pods and pod-home paths), paper 3 and
wide binaries.

Commits brought in (the only ones touching these files between the round 1 source 0a2943e and 5a551e8):
19c5d5b (`symm --saveat`), 545af46 (score24.py, test_score24.py; chance_baseline `N` from `KZ_N`, default 256),
7b221ac (score24.py item 2 only), 65d38ee (run12.part_b `KZ_SAVE_MODE`; score24.py `1b`).

| # | file | change | reason |
|---|---|---|---|
| 1 | `crates/kz3d/src/bin/symm.rs` | replaced by 5a551e8's `rust/kz3d/src/bin/symm.rs` (sha256 `b9ef1066…`; 19c5d5b's 9-line diff, nothing else differs) | `--saveat Z1,..` (with `--save`, chi/eps written only at the listed outputs; asserts each is in `--outs`) |
| 2 | `paper2/python/walls/run12.py` | replaced by 5a551e8's (sha256 `780d3338…`; 65d38ee's 3 added lines only) | `KZ_SAVE_MODE=<dir>`: part B saves its full-coverage map (`grown`) to `<dir>/mode_<setting>_l<seed>_z<z>.npy`; unset = unchanged |
| 3 | `paper2/python/walls/chance_baseline.py` | replaced by 5a551e8's (sha256 `44f85adb…`; 545af46's one line, `N` from `KZ_N`, default 256) | score24 and run12 import it at 5a551e8; keeps every vendored file at one source commit; default unchanged |
| 4 | `paper2/python/walls/score24.py` (new) | 5a551e8's (sha256 `c48f6b86…`) | B1, B2, measured domains, ARI and ARI skill |
| 5 | `paper2/python/walls/test_score24.py` (new) | 5a551e8's (sha256 `a7f2e748…`) | its own unit test (ARI identity/permutation/0.5714/independence, measured domains, B1/B2 two wells) |
| 6 | `python/cosmology_sims/kz/_vendor/walls/{run12,chance_baseline,score24}.py` | byte-identical copies of 2-4 | the submodule loads `_vendor` (section 7); `test_vendored_files_are_the_papers` checks them |
| 7 | `python/cosmology_sims/kz/__init__.py` | `("score24", "walls")` appended to `_FILES` (loaded after run12, which it imports); new thin wrappers `ari`, `ari_skill`, `measured_domains`, `b1`, `b2`, `offsets`; `mode_partition(..., save_mode=None)` sets `KZ_SAVE_MODE` for the call only and puts the environment back | expose the new functions as the earlier ones are; no vendored code changes |
| 8 | `tests/test_kz.py` | new tests: `b1`, `b2`, `ari`/`ari_skill`, `mode_partition(save_mode=...)` (env set during part B, restored after), `kz-symm --saveat` (small run with and without), and the vendored `test_score24.py` run as a script; `BARE` gains `score24` | one pytest per new wrapper; pass marks in GATES.md round 4, written before running |
| 9 | `docs/symmetron_domains.md`, section 7 table here | the new names and `--saveat` | docs |
| 10 | `GATES.md` | round 4 marks first, then results | gates |

Rust test for `--saveat`: **none exists at 5a551e8** (19c5d5b changes symm.rs only; its byte-identity check was the
pod script `scripts/fu24_saveat_gate.sh` with its log in r256aa, both left out). No Rust test is written (vendor
rule). The check is the new pytest (item 8) and gate e below.

**Known item, not edited (vendor rule):** score24.py's `SETS` holds home-relative pod-layout run roots
(`~/runs_p2/pm256s/x3/...`, `~/runs_p2/pm256y/...`, `~/runs_p2/pm256z/...`), as run11/run12's defaults (section 4). They are used only by
its `score`/`score1b`/`--regress` entry points, which the wrappers do not call; listed in the PR, not changed.
Not wrapped (not requested): score24's `score`, `score1b`, `maps`, `--regress` (they read `SETS`).

Gates (section 6 a-d unchanged) plus, round 4:
- **e. `--saveat`.** Gate a's `kz-symm` call repeated with `saveat='-0.013'`. Pass if the per-epoch CSV is
  byte-identical to gate a's, the chi/eps files at z = -0.013 are byte-identical (2/2), no other field file is
  written, and the density dumps are byte-identical to gate a's.
- **f. Saved mode map.** Gate b's `kz.mode_partition` repeated with `save_mode=<dir>`. Pass if every column of the two
  rows is identical except `t_s`, and `run12.skill_on(dm, settled, sgn, saved_map, offsets)` gives the row's
  `full_mode_skill` exactly (PREDICTIONS_24 item 1b step 1 marks).
