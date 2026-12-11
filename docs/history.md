# cosmology-sims v2: dated history

The dated record of the v2 work (overnight run, rulings, fresh-clone checks), moved here unchanged from the top of
`STATUS.md` on 2026-12-10. The current state is in [`STATUS.md`](https://github.com/ecavan/cosmology-sims/blob/main/STATUS.md).

---

# cosmology-sims v2 — status

Branch `v2` (local, not pushed). The tags v1.0.0 and v1.0.1 are untouched: they hold paper one's code (DOI).
Sources: crates/background is cosmo-bg from main (git mv). crates/gravity, analysis, fields and cli are copied from kz3d at
cosmology-research pm-gravity 566f633; the only edits are `use` paths and moving functions between crates.
Machine: Apple M-series laptop, 14 cores, 48 GB. Wall time and peak memory (max RSS, `/usr/bin/time -l`) are per test run.

## Summary (2026-12-08, end of the overnight run)

- **Part A (v2.0): all seven equivalence tests PASS.** Rerun on the final tree: A2 and A6 bitwise; A3 and A4 bitwise
  against kz3d 566f633 (after all Part B changes); examples 01-04 run in a fresh venv (2.9 s, 19 s, 8.5 s, 38 s).
  `cargo test --release`: 54 passed, 0 failed, 1 ignored (B5.3, a recorded FAIL). `pytest tests`: 8 passed.
  `validation/reproduce_published_lcdm.py`: REPRODUCED.
- **Part B:**
  - **Main API:** B1 2LPT (PASS), B3 Gadget-2 export (PASS), B6 cosmic strings (PASS).
  - **Experimental, a test failed:** B2 FoF haloes (mass function 25-50 % above Sheth-Tormen at high mass);
    B4 Yukawa / linear f(R) (growth 2.2 % / 3.7 % vs 2 %); B5 chameleon / dilaton (thin shell vs KW04).
  - **Experimental, a published-comparison test is PENDING:** B7 f(R) and B8 nDGP. Their own known-answer tests
    pass; Winther et al. 2015 has no tabulated ratios.
- Nothing pushed, nothing published, no pod runs, no paper edits. Tags v1.0.0 / v1.0.1 untouched.

Example run times (dev venv): 01 6 s, 02 32 s, 03 12 s, 04 56 s, 05 1 s (estimate only), 06 30 s, 07 35 s, 08 3 s,
09 57 s, 10 6 s, 11 3 s, 12 19 s, 13 62 s.

## Instructor fixes before release (2026-12-09, local commits only, not pushed)

1. **MOG label removed.** Example 09 and docs/modified_gravity.md applied Moffat & Rahvar 2013's galaxy-fit
   weak-field α, μ on cosmological scales (G_eff = 9.9 G on every PM scale). MOG's own structure-formation papers
   were read:
   - Moffat & Toth 2013, Galaxies 1, 65 (arXiv:1104.2957): G_eff(k, a) = G_N{1 + α[1 − (1 + μa/k) e^(−μa/k)]} (eq. 76)
     in the growth equation (eq. 77), but for a baryon-only universe with no CDM, α = 19, μ = 5 h/Mpc;
   - Moffat 2014 (arXiv:1409.0853): growth with G_N (eqs. 33, 36); a "phion" vector particle in place of CDM, with its
     own early background (eq. 31);
   - Jamali, Roshan & Amendola 2020, PLB 802, 135238 (arXiv:1811.04445): MOG's own background (dynamical G, no dark
     matter), a growth coupling that depends on it (eq. 42), and η ≈ 1.04 (eq. 36); slower growth than ΛCDM.
   None maps onto a G_eff(k, a) on our ΛCDM + CDM background, so nothing was implemented and no known-answer test
   was needed. The option is now a generic Yukawa force with user-chosen β, μ (code comment in `gravity::mg`, Python
   docstring, docs/modified_gravity.md with a "MOG cosmology is not covered" section citing the three papers,
   example 09 and its caption). No code path changed; B4.1/B4.3 still cover it.
2. **Gallery 12 shows B7.2.** `validation/v2/b7_2_emantis.py` now also writes `b7_2_emantis_pk.csv` (k, P_GR, P_fR).
   It was rerun (19 min, 3.4 GB): every printed line identical to the 12-08 run, worst 1.32 %. Example 12 plots that
   run against e-MANTIS 1.4.0 (within 1.3 % for k ≤ 0.5; above the tested range PM / e-MANTIS reaches at most 1.022
   at k ≈ 0.97). The 64³ F6 discrepancy is an open item below and in docs/fofr.md, not in the gallery. (The
   script's docstring and exit code use 3 %, the ruling in this file 2 %; the result passes both.)
3. **Gallery 11 at 512³** (B6.4 below; example 11 reads the run's output, `--live N` runs a small one). ξ does not
   reach Hiramatsu et al.'s band as a plateau: it is still rising at the end (open item below). Nothing was tuned.

### Fresh-clone check of 017c90f (2026-12-09, not pushed)

`git clone` of the local tree at 017c90f, fresh uv venv (Python 3.13, numpy, scipy, matplotlib, emcee, pytest, camb
2.0.5, emantis 1.4.0, pynbody 2.8.0), `maturin develop --release` (11 s):
- **Rust:** `cargo test --release` (A1): 55 passed, 0 failed, 1 ignored (B5.3); 52 s; 0.34 GB.
- **Python:** `pytest tests`: 9 passed (the pynbody reader check skips without pynbody; it was added and rerun).
- **Examples 01-13:** all exit 0 and write 13 PNGs. Wall times 2.8, 38, 57, 38, 0.5, 30, 21, 2.0, 57, 2.9, 0.5, 1.9 and
  61 s; peak RSS ≤ 0.65 GB. Examples 11 and 12 now read the saved B6.4 / B7.2 runs (their own runs: 25 and 19 min).
  `docs/gallery/` holds the PNGs from this run (04 differs from the last set: its MCMC has no fixed seed).
- **Equivalence and validation:** A2 worst 0 (against `cosmo_bg` built from v1.0.1's `rust/cosmo-bg-py`); A3
  positions, momenta and P(k) bitwise and the `pm` binaries' CSVs identical; A4 symm CSVs bitwise (box 64 / L_C 1.5,
  box 32 / L_C 1); A5 PASS, worst 7.9e-10; A6 worst 0, PASS; published LCDM REPRODUCED; B4.3 PASS (deconv 3: Yukawa
  0.056 %, f(R) 0.082 %); B4.4 PASS; S1 PASS.

## Polish pass: fresh-clone check of main at 012b944 (2026-12-08, not pushed)

The check ran in a fresh uv venv (Python 3.13, with camb and emantis so the optional panels run); `maturin develop`
took 11 s.
- **Rust:** `cargo test --release` 55 passed (the B5 dilaton phi_min regression test is new), 0 failed, 1 ignored
  (B5.3); 51 s.
- **Python:** `pytest` 9 passed.
- **Examples 01-13:** all exit 0 and write 13 PNGs. Wall times: 2.8, 38, 56, 38, 0.5, 30, 21, 2.0, 57, 2.9, 36, 23 and
  61 s. Peak RSS ≤ 0.65 GB, except 11 (192^3 strings) at 4.2 GB.
- **A1-A7:** A2 worst 0; A3 and A4 bitwise against kz3d 566f633; A5 PASS; A6 worst 0; published LCDM REPRODUCED.
- **Validation:** B4.3 PASS, B4.4 PASS, S1 (input spectra) PASS.
- **Gallery:** `docs/gallery/` holds the PNGs from this run.

## Input spectra (polish item 2, 2026-12-08)

| Test | What | Pass mark | Result | Value | Wall | Peak mem |
|---|---|---|---|---|---|---|
| S1 | initial P(k) of runs started from a tabulated CAMB spectrum (with BAO; `Cosmology().with_camb()`), Gravity n 256, box 512, seeds 1-4, vs the table averaged over the same modes | within 1 % in every shell whose cosmic-variance error is <= 0.25 % | **PASS** | worst 0.58 % over the 49 marked shells (k = 0.98-1.57 h/Mpc: only those are quiet enough at this size). Extra checks, not the mark: (i) same seed, CAMB-table field vs EH field, the white noise cancels, and the measured power ratio equals the table ratio in all 128 shells to 6.7e-16, BAO wiggles included; (ii) an EH table reproduces the built-in EH field to 3e-8. Default EH path bitwise unchanged (linfield outputs, two seeds, smoothed and not, identical before and after) (`validation/v2/pk_table_input.py`) | 6 s | <1 GB |

Tables are interpolated linearly in (ln k, ln P), with the end slopes continued. CAMB (2.0.5) and CLASS (classy 3.4.5)
spectra are rescaled to the Cosmology's sigma8, and the two agree to 0.1 %.

## Release-tree check (instructor item 2, 2026-12-08)

Fresh `git clone` of `v2` at 157c2bc, fresh uv venv (Python 3.13), `maturin develop --release` (10.7 s):
- **Tree:** no `cosmosims.experimental`.
- **Rust:** `cargo test --release` (= A1): 54 passed, 0 failed, 1 ignored (B5.3, a recorded FAIL); 54 s; 0.36 GB.
- **Python:** `pytest tests`: 9 passed, 7 s.
- **Examples 01-13:** all exit 0 and write 13 PNGs. Wall times: 2.8, 19, 8.0, 38, 0.5, 30, 21, 2.0, 57, 2.6, 3.1, 22
  and 61 s. Peak RSS ≤ 0.62 GB. Examples 01-04 in this fresh venv are A7.
- **Equivalence and validation:**
  - A2: worst 0, PASS.
  - A3: positions, momenta and P(k) bitwise against kz3d 566f633.
  - A4: symm CSVs bitwise (box 64 / L_C 1.5 and box 32 / L_C 1).
  - A5: PASS.
  - A6: worst 0, PASS.
  - `reproduce_published_lcdm.py`: REPRODUCED.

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
| B2.1 | FoF (b = 0.2): exact membership on Plummer spheres (5 x 1500 particles + 3000 background, one sphere across the periodic corner) | partition equal to brute-force O(N^2) FoF, exactly | **PASS** | identical at ll = 0.15, 0.3, 0.6 (`crates/analysis/tests/fof.rs`). An extra check I added (the core within 1.5 scale radii stays in one group) failed at ll = 0.15 as first written. The expectation was wrong: the mean spacing there is ~0.38 > ll. It now applies to r < 0.5 and ll >= 0.3 and passes | 3 s | 0.33 GB (cargo) |
| B2.2 | FoF mass function, 256^3, box 256, z = 0, seed 1, vs Sheth & Tormen 1999 eq. (10) (a = 0.707, p = 0.3 and delta_c = 1.68647 read from the paper; A = 0.32218 from the normalisation integral) | within 20 % in every bin (d log10 N = 0.25 from N = 100) with >= 25 haloes | **FAIL** | n/n_ST = 0.88, 0.96, 1.05, 1.12, 1.27, 1.26, 1.45, 1.49 for N ~ 133 ... 7500 (37,919 haloes >= 20 particles). Above ~1e14 M_sun/h, 25-50 % too many haloes. Diagnostic, seed 2: 0.88, 0.91, 1.03, 1.18, 1.15, 1.34, 1.31, 1.90, the same trend, so not one-seed variance. Cause not found (candidates: FoF over-linking of PM haloes; the Omega = 1 delta_c; the fit itself at high mass) | 229 s (PM 215 s, FoF 14 s) | ~2.5 GB |
| B2.2 (follow-up, 2026-12-08) | the Sheth-Tormen prediction cross-checked against colossus (`sheth99`, same cosmology, EH spectrum) | — | prediction correct | agrees within 0.2 % from 1e13 to 1e15 M_sun/h after one fix: d ln nu / d ln M used np.gradient, which is one-sided at the ends of the mass array (3-4 % off in the first and last bins). Now a centred difference per mass. The 25-50 % excess is on the simulation side; resolution test below | | |
| B2.2 (rerun, 2026-12-08) | the same test with the corrected prediction (centred derivative; delta_c from flat-LCDM spherical collapse, 1.67598, as ST99 Sec. 2 define it; the Omega = 1 value 1.68647 is reproduced to 7e-6), seeds 1, 3, 4; plus a 512^3 resolution diagnostic | 20 % in every bin with >= 25 haloes | **still FAIL** | n/n_ST at 1.2e14 / 2.1e14 / 3.7e14 M_sun/h: seed 1 1.26 / 1.24 / 1.42; seed 3 1.16 / 1.46 / 1.47; seed 4 1.21 / 1.22 / 1.65 (low-mass bins 0.88-1.13). 512^3 in the same box (8x lighter particles, half the softening; this run predates the delta_c change, so its massive bins may be a few percent high): 1.07-1.17 up to 1.2e14, 1.36 / 1.38 at 2-4e14. The excess is systematic (all seeds), barely changes with resolution, and the prediction matches colossus. Remaining candidates: how FoF (b = 0.2) assigns mass to PM haloes compared with the GIF haloes ST was fitted to, or the accuracy of the ST fit itself. The instructor's spec also allows Tinker (an SO mass function); I have not switched after this result. Needs a ruling | 4 x 4 min; 512^3: 45 min, 22.5 GB | |
| B2 (instructor's ruling 2026-12-08) | FoF finder exact (B2.1) | — | **moved to the main API** | `cs.find_halos`, `cs.Halos` (`cosmosims/halos.py`). The mass-function predictions (Sheth-Tormen, Watson 2013, delta_c) stay in `cosmosims.experimental.halos` | | |
| B2.3 (a) | particle mass vs rho_crit Omega_m (L/N)^3, rho_crit = 2.775e11 h^2 M_sun/Mpc^3, 512^3 box 256 | equal | **PASS** | 1.092800e10 vs 1.092656e10 M_sun/h, ratio 1.000132: the 4-digit rounding of rho_crit (the code uses 3 H0^2 / 8 pi G = 2.775366e11) | | |
| B2.3 (b) | FoF mass function, 512^3, box 256, z = 0, seed 1, vs Watson et al. 2013 eq. (12) | within 20 % for M <= 3e14 M_sun/h, >= 25 haloes per bin (bins from max(100 particles, 1.8e12)) | **PASS** | n/n_Watson = 0.92, 0.96, 1.03, 1.11, 1.11, 1.12, 1.08, 1.09, 1.14 (2.4e12 ... 2.4e14); Sheth-Tormen in the same run: 0.89 ... 1.31 (`validation/v2/b2_3_watson_512.py`, output beside it). **The mass-function helper ships in `cosmosims.halos`**; the Sheth-Tormen excess is stated in docs/halos.md | 47.5 min (PM 42, FoF 5) | 22.5 GB |
| B4.1 | Yukawa beta = 0 vs GR (np 32, 30 steps) | bitwise | **PASS** | positions and momenta bitwise; beta = 1 differs (`crates/gravity/tests/mg.rs`). The GR path is still bitwise equal to kz3d (A3 harness, symm CSV) after moving `self.a = a1` before the force calculation | 3 s | 0.32 GB (cargo) |
| B4.2 | P(k, a)/P_init vs per-k linear growth ODE, box 1024, np 128, k < 0.05 h/Mpc, a = 0.1, 0.25, 0.5; Yukawa beta = 1, mu = 0.05 h/Mpc and f(R) m = 0.05 h/Mpc | within 2 % in every shell | **FAIL** | Yukawa 2.17 %, f(R) 3.72 % (GR control, unmarked: 1.85 %); worst shell k = 0.037 at a = 0.5 in all three. Diagnostic with sigma8 / 10: GR 1.25 %, Yukawa 1.25 %, f(R) 1.46 %. The G_eff implementation tracks GR; the excess is mode coupling at the test amplitude plus the PM's ~1 % large-scale growth deficit (`validation/v2/b4_mg_linear_growth.py`) | 52 s | ~1 GB |
| B4.2 (follow-up, 2026-12-08) | the same test after a PM fix: `deconv = 3`, an exact linear-response deconvolution (opt-in; the default 2 is unchanged and still bitwise equal to kz3d) | within 2 % | **still FAIL as specified** | sigma8 = 0.811, deconv 3: GR control 2.26 %, Yukawa 2.44 %, f(R) 7.30 %. The same test at sigma8 / 10, deconv 3: GR 0.13 %, Yukawa 0.19 %, f(R) 0.22 %, all well inside the mark. Diagnosis: at a = 0.5 and k up to 0.049, nonlinear (one-loop) damping, about -k^2 sigma_v^2 = -3.0 %, plus realisation scatter of +-1 %, puts **GR itself** outside 2 %. No correct code can pass B4.2 at this amplitude, and the old deconv 2 passed GR only because its own -1.25 % deficit partly cancelled the damping. Paired diagnostic P_MG/P_GR vs linear (`validation/v2/b4_mg_paired_ratio.py`): Yukawa 0.9 %, f(R) 5.2 % at full amplitude (f(R) enhances growth by up to 4/3, so its nonlinear corrections differ from GR's); at sigma8 / 10, 0.06 % and 0.08 %. **Needs the instructor's ruling** (e.g. run B4.2 at lower amplitude or in paired form); the module stays experimental until then | 50 s per run | ~1 GB |
| B4.3 (instructor's ruling 2026-12-08) | sigma8 / 10, paired P_MG/P_GR vs the linear-theory ratio, k < 0.05 h/Mpc, a = 0.1, 0.25, 0.5; Yukawa (beta 1, mu 0.05) and f(R) (m 0.05); deconv 2 and 3 | within 0.5 % in every shell | **PASS** | deconv 2: Yukawa 0.065 %, f(R) 0.214 %; deconv 3: Yukawa 0.056 %, f(R) 0.082 % (`validation/v2/b4_3_paired_low_amplitude.py`). B4.2 stays FAIL with its diagnosis (test amplitude; accepted as the instructor's design error). **Modified gravity moved to the main API: `Gravity(..., mg=...)`** | 96 s | 0.69 GB |
| B4.4 (polish, 2026-12-08) | the new `mg=("hs", fr0)` option (linearised Hu-Sawicki, scale-factor-dependent mass), tested as B4.3: sigma8 / 10, paired P_MG/P_GR vs linear ratio, k < 0.05, a <= 0.5, \|f_R0\| = 1e-5 and 1e-6, deconv 2 and 3 | within 0.5 % in every shell (B4.3's mark) | **PASS** | worst 0.004 %. A weak test on its own: at k < 0.05 and a <= 0.5 the Hu-Sawicki enhancement is itself only a few percent; the screened version is tested by B7.1/B7.2 (`validation/v2/b4_4_hs_paired.py`) | 98 s | 0.7 GB |
| B3 | Gadget-2 format-1 snapshot: write, read back with a reader from the user's guide (Table 4) and with pynbody 2.8 | positions, velocities, IDs, header bitwise | **PASS** | both readers bitwise equal (`tests/test_gadget.py`) | 1 s | 0.12 GB |
| B8.1 | nDGP Vainshtein: top hat R = 10 cells, r_V = 3R, 128^3, vs the spherical solution (equation integrated once, as Winther et al. 2015 eqs. 18-19) | psi' within 5 % for 0.5R <= r <= 2.5R | **PASS** | worst 1.4 % where screening reduces the gradient to 0.32-0.75 of its linear value; 6 Newton steps, 84 Krylov, residual 1e-11 (`crates/fields/tests/ndgp.rs`) | 12 s | 0.32 GB |
| B8.2 | nDGP r_c H0 = 1, screened (solved on the mesh each step), vs the linear form 1 + 1/(3 beta(a)); box 512, np 128, z = 0 | within 2 % for k < 0.05 h/Mpc | **PASS** | worst 0.22 % (nDGP/GR = +14 % on these scales; screening pulls it down by 0.4 % at k = 0.1). Solver <= 3 Newton steps, residual <= 2e-15 (`validation/v2/b8_ndgp_large_scale.py`, output beside it) | 234 s | 0.50 GB |
| B8.3 | nDGP P/P_GR vs Winther et al. 2015 | within the inter-code scatter | **PENDING** | ratios only in figures, no table | | |
| B8.3 (instructor's ruling 2026-12-08) | nDGP r_c H0 = 1 vs the nDGPemu emulator 1.0.1 (arXiv:2310.05786, commit 8b55f30; A_s = 2.018e-9 for sigma8 = 0.811 from CAMB 2.0.5), P_nDGP/P_GR at z = 0, box 512, np 256 | 2 % at every k <= 0.5 h/Mpc in the emulator's range (>= 0.0157) | **PASS** | worst 0.83 % (`validation/v2/b8_3_ndgpemu.py`, output beside it). **nDGP ships: `cs.NDGPGravity`** | 3196 s | |
| B7.1 | Hu-Sawicki f(R) n = 1, \|f_R0\| = 1e-4, screened (f_R solved on the mesh each step), vs B4's linear form with the background scalaron mass; box 512, np 128, z = 0 | P_screened / P_linear within 2 % for k < 0.05 h/Mpc | **PASS** | worst 0.29 %; screening then lowers the enhancement gradually (P_screened / P_lin = 0.985 at k = 0.2; f(R)/GR = +28 % there). Solver: <= 4 Newton steps per force, residual <= 4e-13 (`validation/v2/b7_fofr_large_scale.py`, output beside it). GR path still bitwise equal to kz3d after adding the source hook | 116 s (GR + linear + screened) | 0.44 GB |
| B7.2 | P_fR / P_GR at z = 0 for \|f_R0\| = 1e-5, 1e-6 vs the code comparison of Winther et al. 2015 (arXiv:1506.06384) | within the inter-code scatter | **PENDING** | the ratios appear only in their Fig. 3, with no table. The text gives the scatter (<1 % for k <~ 7 h/Mpc at z = 0) but not values to compare against. I did not read numbers off the figure | | |
| B7.2 (instructor's ruling 2026-12-08) | screened Hu-Sawicki \|f_R0\| = 1e-5 vs the e-MANTIS emulator 1.4.0 (doi:10.1093/mnras/stad3343), P_fR/P_GR at z = 0, box 512, np 256, paired runs | \|ours - ref\| <= max(2 %, 2 x reading uncertainty) = 2 % at every k <= 0.5 h/Mpc in the emulator's range (>= 0.0385) | **PASS** | worst 1.32 % relative (absolute difference in the ratio 0.013, at k = 0.48); ours is slightly above the emulator at k > 0.2 (`validation/v2/b7_2_emantis.py`, output beside it). **f(R) ships: `cs.FofRGravity`** | 1121 s | |
| B6.1 | global string: 2D lattice relaxation (dx = 0.1/m) vs radial ODE (shooting) | within 1e-3 for 0.5 <= mr <= 8 | **PASS** | 2.0e-4 (`crates/fields/tests/strings.rs`) | 2.6 s (all B6) | 0.33 GB |
| B6.2 | plaquette winding finder on an analytic two-string field (string along x, anti-string along z) | exact | **PASS** | 48 / 48 plaquettes, signs exact, no extras | | |
| B6.3 | winding conserved: 4 periodic strings (+ - - +), 1 % noise, 64^3, damped evolution to t = 20/m | every z-plane keeps one string of the right sign per quadrant at t = 0, 5, 10, 15, 20 | **PASS** | conserved at all outputs | | |
| B6.4 (instructor item 3, 2026-12-09) | the radiation-era network of example 11 at 512^3 (the largest size that runs comfortably: 16 GB peak), same parameters (dx 1, lam 2, eta 1, amp 0.1, seed 3, tau 4 → 256), vs Hiramatsu et al. 2011's xi = 0.87 +- 0.14 | comparison (criterion fixed before the run: all of the last five outputs inside 0.73-1.01) | **not reached** | xi ~ 0.53 at t = 25-45, then rising steadily: last five outputs 0.706, 0.728, 0.746, 0.768, 0.777 (t = 104-128). The last three are inside the band, but xi is still rising, not a plateau (192^3: ~0.56). Open item (`validation/v2/b6_4_strings_512.py`, output beside it) | 1490 s | 16.2 GB |
| B5.1 | chameleon and dilaton: uniform density relaxes to the analytic phi_min, quasi-static (Newton-CG) and dynamic (damped leapfrog) | within 1e-4 | **PASS** | worst 2.4e-15 (`crates/fields/tests/scalar.rs`) | 45 s (all B5) | 0.32 GB |
| B5.2 | small-amplitude response to a Gaussian bump (128^3, sigma 5 cells, m dx 0.15) vs the continuum Yukawa solution with mass m(rho) | within 1 % | **PASS** | chameleon 0.361 %, dilaton 0.364 % | | |
| B5.3 | chameleon thin shell, sphere R = 24 cells, rho_c/rho_inf = 14, m_inf R = 1.2, Delta R/R = 0.073, vs Khoury & Weltman 2004 eqs. (27)-(28) (read from arXiv:astro-ph/0309411) | within 15 % (stated before the run as ~2 Delta R/R) | **FAIL** | lattice / KW04 = 0.62-0.65 near the surface (worst \|ratio - 1\| 0.39 over r in [R+3, 3R]). Diagnostic: a radial ODE solve (scipy solve_bvp; it hit its node limit and reported no convergence) gives 0.638 against the lattice's 0.640 at r = 27.5. The solver agrees with the ODE; KW04's matching assumes m_inf R << 1, and this setup has 1.2. The test is `#[ignore]`d so that `cargo test` stays green; it still fails with `cargo test -- --ignored` | | |
| B5.3 (follow-up, 2026-12-08) | when does KW04 eq. (27) hold? Radial ODE scan (`validation/v2/b5_kw04_validity_scan.py`) | — | **still FAIL; needs a ruling** | exact / KW04 at r = 1.25R ... 3R: m_inf R = 1.2: 0.58-0.63; 0.5: 0.72-0.79; 0.2: 0.84-0.89 (Delta R/R = 0.07) and 0.87-0.92 (0.03); 0.1: 0.90-0.93 and 0.93-0.96. A 15 % match needs m_inf R <~ 0.2 with Delta R/R <~ 0.03. On a periodic lattice that means R ~ 100 cells (a resolved shell) and a box many Compton lengths wide: far beyond the <= 256^3 test size. The solver agrees with the exact ODE (0.3 %), so a feasible replacement would be lattice vs exact spherical solution; not run as a pass mark without the instructor's ruling | 3 min | — |
| B5.4 (instructor's ruling 2026-12-08) | the B5.3 sphere (R = 24, contrast 14, m_inf = 0.05) on the lattice vs the exact radial ODE; ODE converged (residual < 1e-12; dr = 0.05 and 0.025 agree to 1e-4) | within 2 % for r in [R+3, 3R] | **PASS** | worst 0.18 %; ODE resolutions agree to 1.0e-6; lattice 256^3 (at 128^3 the periodic images would dominate near r = 3R), 5 Newton steps, residual 3.5e-15 (`validation/v2/b5_4_lattice_vs_ode.py`). B5.3 stays FAIL with its diagnosis. **Chameleon/dilaton moved to the main API: `cs.ScreenedField`** | 106 s | ~3 GB |

## Release policy (instructor, 2026-12-08)

A module ships in v2.0 only if its tests pass; a module that does not pass would leave the tree for a branch
`dev-<module>`. After the rulings every module passes (B2.3, B4.3, B5.4, B7.2, B8.3). `cosmosims.experimental` has been
removed (its code moved into the main API, in git history before the removal), and no `dev-` branch was needed.
Recorded FAILs stay recorded with their diagnoses: B2.2 (PM haloes vs Sheth-Tormen), B4.2 (test amplitude),
B5.3 (KW04 outside its validity).

## Notes

- `crates/fields/src/lattice_src.rs`: an untracked scratch copy of kz3d's lib.rs, made while splitting it. It is excluded
  locally (`.git/info/exclude`) and not part of the build. It was left in place because the rules allow no rm outside
  `git rm`.

## Prepared, not done (instructor item 6)

- `docs/release_checklist.md`: steps for making v2 public (merge to main, release notes, Zenodo).
- `docs/ai_disclosure.md`: draft AI-usage paragraph (tools, nature of help, human review and decisions).

## Open items found during the gallery polish (2026-12-08)

- **Strings at 512³ (B6.4, 2026-12-09): ξ is still rising at the end** (0.706 → 0.777 over the last five outputs; the
  last three inside Hiramatsu et al.'s 0.73-1.01). Whether it levels off inside the band needs a longer dynamic range
  than 512³ gives here (a 768³ run would need about 55 GB on this machine).

- **F6 (|f_R0| = 1e-6) vs e-MANTIS: not tested, and the small run disagrees.** In example 12 (64^3, 128 Mpc/h, 2 Mpc/h
  cells), the PM F6 boost is about 3x the emulator's at k ~ 1 (0.08 against 0.027). F5 matches it in the same figure up
  to k ~ 0.3. B7.2 tested F5 only (256^3, 512 Mpc/h, within 1.32 %). Possible causes, not checked: unresolved
  screening of small haloes at this cell size, or the small box. A test of F6 at B7.2's size is a candidate for v2.1.

## Open questions

- Is `cosmosims` free on PyPI? Not checked; nothing is published.
- Paper one's DOI: 10.5281/zenodo.24347604 (given by the instructor 2026-12-08), now in the README.
- Python 3.14 (the Homebrew default) was not used for the tests. The venvs use 3.13 (uv). The wheel is abi3 (≥ 3.9).

**Rename (2026-12-11, v2.1.0):** PyPI already has an active "CosmoSim", so the package is now distributed as `cosmology-sims`, imported as `cosmology_sims` (`import cosmology_sims as cs`), with the command `cosmology-sims` (alias `csims`); the text above keeps the old name as written.
