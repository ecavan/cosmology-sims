# cosmology-sims v2 — status

Branch `v2` (local, not pushed). The tags v1.0.0 and v1.0.1 are untouched: they hold paper one's code (DOI).
Sources: crates/background is cosmo-bg from main (git mv). crates/gravity, analysis, fields and cli are copied from kz3d at
cosmology-research pm-gravity 566f633; the only edits are `use` paths and moving functions between crates.
Machine: Apple M-series laptop, 14 cores, 48 GB. Wall time and peak memory (max RSS, `/usr/bin/time -l`) are per test run.

## Part A: v2.0 equivalence tests

| Test | What | Pass mark | Result | Value | Wall | Peak mem |
|---|---|---|---|---|---|---|
| A1 | all Rust tests from cosmo-bg (18) and kz3d (27) in the new crates | all pass | **PASS** | 45 / 45 | 99 s (whole `cargo test --release`) | 0.31 GB |
| A2 | E(z), distances, w_eff, CPL fit vs cosmo-bg main, 200 z, 4 models | max rel diff < 1e-12 | **PASS** | worst 0 (bitwise: E, D_M, D_H, D_L, D_V, w_eff, CPL fit, r_d integral, z_drag; lcdm, cpl, rvm, flipped) | 0.9 s | 0.03 GB |
| A3 | PM np 64, box 64, 50 steps, seed 1: positions and P(k) vs kz3d `pm` | bitwise | **PASS** | positions, momenta, P(k) bitwise (786,432 coordinates, 32 shells); `pm` binaries' P(k) CSVs identical | 11.6 s | 0.05 GB |
| A4 | symm --density pm, n = np = 64, box 64, L_C 1: CSV vs kz3d `symm` | bitwise | **PASS** (with deviation) | box 64 / L_C 1 is refused by both versions (dx = 1 > 0.75 L_C, same panic). Ran box 64 / L_C 1.5 and box 32 / L_C 1 instead: CSVs bitwise identical | 36 s / 48 s | 0.04 GB |
| A5 | Rust linear field vs make_density.py, same seed: P(k) ratio per shell | within 1e-6 | **PASS** | worst \|ratio - 1\| 7.9e-10 (3 fields: 64³ and 128³, seeds 1 and 7, smoothing 0 and 2). **Not bitwise**: 0.03 % of the f32 values differ by one rounding step (FFT rounding; max \|diff\| 4.8e-7) | 1.5 s | 0.25 GB |
| A6 | likelihood chi^2 at paper-one best fits vs v1.0.1 | within 1e-8 | **PASS** | worst \|diff\| 0 (bitwise, BAO/SN/CMB parts, 4 models at results/flipped_fit_pantheon+.json). Both versions differ from the chi^2 stored in that file by 2-4e-8 (same in old and new; library versions) | 1.8 s | 0.22 GB |
| A7 | examples 01-04 in a clean venv after `maturin develop --release` | all run, write PNG | **PASS** | fresh uv venv (Python 3.13, numpy, scipy, matplotlib, emcee, maturin); all four exit 0 and write their PNG. 01: 6.4 s / 0.14 GB; 02: 31.6 s / 0.34 GB; 03: 11.6 s / 0.12 GB; 04: 56 s / 0.25 GB (includes a data download) | build 16.7 s | 0.34 GB |

**Part A: all seven PASS.** After the cleanup: `cargo test --release` 45/45, `pytest tests` 6/6, and
`validation/reproduce_published_lcdm.py` REPRODUCED (DESI DR2 Ω_m 0.2975 ± 0.0086, h·r_d 101.53 ± 0.74 against
101.54 ± 0.73 published; Pantheon+ Ω_m 0.3331 ± 0.0183 against 0.334 ± 0.018).

Layout done: crates/{background, gravity, analysis, fields, cli, py}, python/cosmosims, examples 01-05, tests,
validation, docs, and .github/workflows/ci.yml (written, not run). Removed with `git rm`, after checking each path is
identical to tag v1.0.1: chains_v2, results, out, boltzmann, lean, scripts, rust/cosmo-bg-py, python/p1, data. The
two data tables the likelihoods need (compressed CMB prior and CAMB early table, byte-identical to v1.0.1) moved into
the package (python/cosmosims/data). README, CITATION.cff and .zenodo.json now describe the package.

## Part B: new modules

Started after Part A passed. Each module has code, a known-answer test, an example and a docs page.

| Test | What | Pass mark | Result | Value | Wall | Peak mem |
|---|---|---|---|---|---|---|
| B1.1 | 2LPT: D2 from its ODE vs -(3/7) D1^2 Om(a)^(-1/143), a = 0.02-1, Om = 0.25/0.315/0.4 | within 1 % | **PASS** | worst 1.8e-4; D1 equals Background::growth to 3e-10 (`crates/gravity/tests/lpt2.rs`) | 2.5 s | 0.31 GB (cargo) |
| B1.2 | 2LPT: P(k, z=0) 2LPT vs Zel'dovich starts at z = 9, 19, 49 (np 128, box 256) | max over k <= k_Nyq/2 of the difference shrinks strictly | **PASS** | 10.3 % → 5.4 % → 2.2 %. Diagnostic: against a 2LPT z = 99 start, 2LPT from z = 9 is off by 0.7 %, Zel'dovich by 8.9 % (`validation/v2/b1_2lpt_convergence.py`) | 78 s | 0.39 GB |
| B1.3 | 2LPT off: GR unchanged | bitwise | **PASS** | A3 harness (positions, momenta, P(k)) and the symm CSV still bitwise equal to kz3d 566f633 | 2 s | 0.05 GB |

## Experimental (`cosmosims.experimental`)

None yet.

## Notes

- `crates/fields/src/lattice_src.rs`: an untracked scratch copy of kz3d's lib.rs, made while splitting it. It is excluded
  locally (`.git/info/exclude`) and not part of the build. It was left in place because the rules allow no rm outside
  `git rm`.

## Open questions

- Is `cosmosims` free on PyPI? Not checked; nothing is published.
- **Paper one's DOI number is not recorded anywhere in the repository.** The README points to tag v1.0.1 without the
  number. Please add it (I did not type one from memory).
- Python 3.14 (the Homebrew default) was not used for the tests. The venvs use 3.13 (uv). The wheel is abi3 (≥ 3.9).
