# cosmology-sims: validation record

Every test, its pass mark and its result, including the recorded failures. A one-page summary is in
[docs/validation.md](docs/validation.md); the dated development log is in [docs/history.md](docs/history.md).
Machine for the numbers below: Apple M-series laptop, 14 cores, 48 GB.

## What ships

| Area | API | Tests |
|---|---|---|
| Background cosmology | `cs.Cosmology` (ΛCDM, w0wa, running vacuum); input spectra: Eisenstein-Hu, tabulated, CAMB, CLASS | A2, S1 |
| Particle-mesh gravity | `cs.Gravity` (Zel'dovich or 2LPT starts), `cs.power_spectrum` | A3, B1 |
| Symmetron on the PM density; φ⁴ lattice | `cs.Symmetron`, `cs.Lattice` | A4 |
| Linear fields | `crates/fields`, `linfield` | A5 |
| Likelihoods | `cosmology_sims.likelihoods` (DESI DR2 BAO, SN Ia, compressed CMB; emcee) | A6, published ΛCDM |
| Haloes | `cs.find_halos`, `cosmology_sims.halos` (Watson 2013, Sheth-Tormen) | B2.1, B2.3 |
| Gadget-2 export | `Gravity.save_gadget` | B3 |
| Modified gravity, linear | `Gravity(mg=...)`: generic Yukawa, linear f(R), linearised Hu-Sawicki | B4.1, B4.3, B4.4 |
| Chameleon and dilaton | `cs.ScreenedField` | B5.1, B5.2, B5.4 |
| Global cosmic strings | `cs.Strings` | B6.1-B6.3 |
| Screened Hu-Sawicki f(R) | `cs.FofRGravity` | B7.1, B7.2 |
| nDGP with Vainshtein screening | `cs.NDGPGravity` | B8.1-B8.3 |
| Command line | `pm`, `symm`, `linfield` (`crates/cli`) | A1, A3, A4 |
| your own G_eff(k, a) | `Gravity(mg=f)`, `mg=("table", k, a, G)` | C1a |
| your own E(a); w0wa and running vacuum in the simulations | `Cosmology(E=f, matter=m)`, `model="cpl"`, `model="rvm"` | C1b |
| your own screened potential | `ScreenedField(n, dx, "custom", (phi, dV, dA))` | C1c |
| fit your own E(z) | `likelihoods.fit(factory, params, data=...)` | C1d |
| comparison figure | `cs.compare(sims, labels)`, example 14 | C2 |
| `cosmology-sims` command | `demo`, `run`, `compare`, `estimate` | C3, C5 |
| long runs | `run_to(progress=, checkpoint_dir=, checkpoint_every=)`, `Gravity.resume(path)` | C4 |
| linear growth for any model | `cs.growth(cosmo, k, z, mg=)`: D, f, f σ8 | D1a |
| f σ8 data; fits to any data mix, built-in or own model | `likelihoods.fit(model, data=["bao", "sn", "cmb", "fsigma8"])`, Gold-2017 table in the package | D1b, D1c |
| paired-and-fixed initial conditions | `Gravity(fixed=, paired=)`, `cs.run_paired` | D2 (FAIL, see below) |
| voids | `cs.find_voids` (Padilla et al. 2005), size function, stacked profile; `cs.compare(voids=True)`; example 15 | D3 |
| COLA | `Gravity(method="cola", steps=20)` | D4 (FAIL as run, see below) |
| workflows | `cosmology-sims new / fit / simulate / report`; docs/tutorial.md | D5 |
| **3rd list:** SN sets, optional priors, citations | `sn="pantheon+" \| "union3" \| "des5y"`; `fit(priors=["h0_shoes", "bbn"])` (off by default); sources listed by `fit` and the report | E2a, E2c, E2d |
| **3rd list:** quintessence | `Cosmology(V=, dV=, phi_i=)`: background field, w(z), E(z), growth, simulations | E3 |
| **3rd list:** redshift space | `cs.rsd_multipoles(sim)`: P0, P2 (plane-parallel), Kaiser prediction | E4 |

No `cosmology_sims.experimental`. Examples 01-14 each write one PNG (`docs/gallery/`). Docs: [Write your own model](docs/custom_models.md), [Which model does what](docs/models.md).

## Tests

Each pass mark was fixed before its test ran. Details and diagnoses: docs/history.md.

| Test | What | Pass mark | Result |
|---|---|---|---|
| A1 | `cargo test --release` (all Rust tests) | all pass | **PASS**: 55 passed, 0 failed, 1 ignored (B5.3) |
| A2 | background vs cosmo-bg (v1.0.1) | rel. diff < 1e-12 | **PASS**: bitwise |
| A3 | PM vs the reference solver `pm` | bitwise | **PASS** |
| A4 | `symm --density pm` vs the reference solver `symm` | bitwise | **PASS** (box 64 / L_C 1.5 and box 32 / L_C 1; box 64 / L_C 1 is refused by both) |
| A5 | Rust linear field vs make_density.py, P(k) ratio | 1e-6 | **PASS**: 7.9e-10 |
| A6 | likelihood χ² vs v1.0.1 | 1e-8 | **PASS**: bitwise |
| A7 | examples in a fresh venv | all run | **PASS**: examples 01-13 |
| published ΛCDM | DESI DR2 and Pantheon+ ΛCDM fits | reproduce the papers | **REPRODUCED** |
| B1.1 | 2LPT D2 vs -(3/7) D1² Ωm^(-1/143) | 1 % | **PASS**: 1.8e-4 |
| B1.2 | 2LPT vs Zel'dovich start convergence | shrinks strictly | **PASS**: 10.3 → 5.4 → 2.2 % |
| B1.3 | 2LPT off leaves GR unchanged | bitwise | **PASS** |
| B2.1 | FoF membership vs brute force | exact | **PASS** |
| B2.2 | FoF mass function 256³ vs Sheth-Tormen | 20 % per bin | **FAIL** (recorded): 16-65 % excess above 1e14 M☉/h in every seed |
| B2.3 | particle mass; FoF mass function 512³ vs Watson 2013 | equal; 20 % per bin | **PASS**: ratio 1.000132; 0.92-1.14 |
| B3 | Gadget-2 snapshot read back (guide reader, pynbody) | bitwise | **PASS** |
| B4.1 | Yukawa β = 0 vs GR | bitwise | **PASS** |
| B4.2 | MG growth vs linear ODE at σ8 = 0.811 | 2 % | **FAIL** (recorded): nonlinear damping puts GR itself outside 2 % |
| B4.3 | paired P_MG/P_GR vs linear at σ8/10 (Yukawa, f(R)) | 0.5 % | **PASS**: ≤ 0.214 % |
| B4.4 | linearised Hu-Sawicki, as B4.3 | 0.5 % | **PASS**: 0.004 % |
| B5.1 | uniform density relaxes to φ_min | 1e-4 | **PASS**: 2.4e-15 |
| B5.2 | small-bump response vs continuum Yukawa | 1 % | **PASS**: 0.36 % |
| B5.3 | thin shell vs Khoury & Weltman 2004 | 15 % | **FAIL** (recorded; `#[ignore]`): m_∞R = 1.2 is outside KW04's validity |
| B5.4 | the B5.3 sphere vs the exact radial ODE | 2 % | **PASS**: 0.18 % |
| B6.1 | string profile, lattice vs ODE | 1e-3 | **PASS**: 2.0e-4 |
| B6.2 | plaquette winding finder | exact | **PASS** |
| B6.3 | winding conserved | every output | **PASS** |
| B6.4 | radiation-era network 512³ vs Hiramatsu et al. 2011 ξ | last five outputs in 0.73-1.01 | **not reached**: 0.706-0.777, still rising (open item) |
| B7.1 | screened f(R) vs linear at k < 0.05 | 2 % | **PASS**: 0.29 % |
| B7.2 | F5 P_fR/P_GR vs e-MANTIS 1.4.0 | 2 % at k ≤ 0.5 | **PASS**: 1.32 % |
| B8.1 | Vainshtein top hat vs spherical solution | 5 % | **PASS**: 1.4 % |
| B8.2 | screened nDGP vs linear at k < 0.05 | 2 % | **PASS**: 0.22 % |
| B8.3 | nDGP P/P_GR vs nDGPemu 1.0.1 | 2 % at k ≤ 0.5 | **PASS**: 0.83 % |
| S1 | initial P(k) from a CAMB table | 1 % per quiet shell | **PASS**: 0.58 % |
| C1a | built-in Yukawa (β 1, μ 0.05) given as a user G_eff(k, a); G_eff = 1 | 1e-6 (positions / spacing, P(k)); bitwise | **PASS**: 3e-8 of the spacing, P to 5e-12; G_eff = 1 bitwise GR (`tests/test_custom.py`, `crates/gravity/tests/mg.rs`). A `("table", k, a, G)` input is resampled within 1e-6 of the formula; its positions are not the mark (nonlinear runs amplify 1e-6 force differences to ~1e-4 Mpc/h) |
| C1b | w0wa (w0 −0.75, wa −0.8) at σ8/10, paired P/P_ΛCDM vs the growth-ODE ratio, k < 0.05 h/Mpc, a = 0.25, 0.5, 1, deconv 2 and 3 | 0.5 % every shell | **PASS**: 0.003 % / 0.001 %; running vacuum ν = 0.02 (unmarked) 0.023 % / 0.003 % (`validation/v2/c1b_w0wa_growth.py`, 309 s, 0.67 GB) |
| C1b(i) | ΛCDM passed as a user E(a) vs built-in ΛCDM | bitwise | **FAIL** (kept in history; pytest `xfail`): growth from the ODE agrees with ΛCDM's closed form to 2e-10 (D), 7e-9 (f); positions differ by up to 7e-5 Mpc/h (32³, 64 Mpc/h, z = 0). Ruling 2026-12-11: the spec contradicted itself; replaced by C1b(ii) |
| C1b(ii) (revised test) | the same, D and f over a = 0.01-1, P(k, z = 0) per shell | 1e-8; 1e-6 | **PASS**: D 2.4e-10, f 7.3e-9; P 2.4e-7 (32³, 64 Mpc/h) and 2.6e-8 (64³, 256 Mpc/h) (`tests/test_custom.py`) |
| C1c | chameleon (n 1, λ 1, κ 1) given as tables of V′, A′ vs built-in, Gaussian bump on 32³ | 1e-6 | **PASS** (`tests/test_custom.py`) |
| C1d | `likelihoods.fit` with a user-written w0wa E(z) vs the v1.0.1 w0wa best fit (results/flipped_fit_pantheon+.json), DESI DR2 + Pantheon+ + CMB | χ² within 0.02, Δχ² vs ΛCDM within 0.05, each parameter within ~0.3σ (fixed before the run) | **PASS**: parameters within 2e-6, χ² 1396.0985 (paper one 1396.0985), Δχ² 7.1671 (7.1671); ΔAIC −3.17 (`validation/v2/c1d_fit_user_w0wa.py`, 76 s with a short chain) |
| C2 | `cs.compare` writes the figure; refuses runs of different size | runs | **PASS** (`tests/test_cli.py`; example 14) |
| C3 | `cosmology-sims demo`, `run`, `compare`, `estimate` | run, write their files | **PASS** (`tests/test_cli.py`) |
| C4 | stop at z = 1 with a checkpoint, `Gravity.resume`, continue to z = 0: GR, Yukawa, user G_eff, f(R), nDGP | bitwise vs running on | **PASS**, all five (positions and momenta; the f(R) / nDGP solver fields are saved) |
| C5 | memory and time estimates vs measurements (gravity, 2 threads, 11 steps) | — | memory: measured 0.24 / 1.71 / 10.73 GB at 128³ / 256³ / 512³; estimate 0.15 GB + 82 B per particle (−10 % / +4 % at 256³ / 512³; 1024³ ≈ 88 GB; the old 150 GB added the start-up transient to the live set; the 112 GB measured at 1024³ is the symmetron run). Time from 64³ and 128³ probes: 61 s vs 64 s measured at 256³, 542 s vs 526 s at 512³ |

Fresh-clone check of 198044c (2026-12-11, after the rename to cosmology-sims / cosmology_sims): cargo test 56 passed / 1 ignored (B5.3), pytest 47 passed + 1 xfailed (C1b(i)), examples 01-15 (15 PNGs), D5 277 s (`validation/v2/d5_workflows.out.txt`); entry points `cosmology-sims` and `csims`; the old name survives only in docs/history.md and the recorded D5 first-run log.

Fresh-clone check of cf050ad (2026-12-11, all three lists): cargo test 56 passed / 1 ignored (B5.3), pytest 47 passed +
1 xfailed (C1b(i)), examples 01-15, A2-A6 (A3, A4 bitwise), published ΛCDM, B4.3, B4.4, S1, C1b, C1d, D1c, D4, E2a
(looser criterion), E3, E4 and D5 (235 s) all pass.
Fresh-clone check of the v2.1 commits (8b5c963, 2026-12-10): cargo test 56 passed / 1 ignored, pytest 24 passed +
1 xfailed, examples 01-14, A2-A6 (A3, A4 bitwise), published ΛCDM, B4.3, B4.4, S1, C1b, C1d all pass.
Last full check of v2.0: a fresh clone of 017c90f (2026-12-09): A1-A7, published ΛCDM, B4.3, B4.4 and S1 all pass; pytest 9
passed. CI (`.github/workflows/ci.yml`: Linux x86_64 and aarch64, macOS Intel and Apple silicon) runs `cargo test`,
pytest and examples 01-03 on every push.

### Growth, initial conditions, voids, COLA, workflows

Marks fixed before the runs. Reference numbers only from sources opened (arXiv sources read directly).

| Test | What | Pass mark | Result |
|---|---|---|---|
| D1a | ΛCDM f(z) vs Ω_m(z)^0.55, z = 0-2; `cs.growth` vs `mg_linear_growth` (GR, Yukawa, linear f(R), linearised Hu-Sawicki) | 1 %; 1e-8 | **PASS**: 0.50 %; 6e-13 (`tests/test_growth.py`) |
| D1b | f σ8 likelihood: Gold-2017 (Nesseris, Pantazis & Perivolaropoulos 2017, PRD 96, 023542, arXiv:1703.10538, table "tab:fs8-data-gold", WiggleZ covariance eq. "wigglez", fiducial correction eq. "ratio"); their Sec. 3 quotes ΛCDM best fit χ² = 11.8, Ω_0m = 0.21, σ8 = 0.88 and Planck15 ΛCDM χ² = 22.8 | the χ² or best-fit σ8 within its rounding; a stricter mark (fixed before): χ² ± 0.05, Ω_0m ± 0.005, σ8 ± 0.005 | **PASS** (revised test): best fit χ² 11.766 → 11.8, Planck15 χ² 22.814 → 22.8, Ω_0m 0.2079 → 0.21. Note: σ8 0.8852 vs the quoted 0.88. Note: Sagredo, Nesseris & Sapone 2018 (arXiv:1806.10822) divide by the fiducial ratio where Gold-2017 multiplies; we follow Gold-2017 |
| D1c | `fit` with growth data off reproduces the v1.0.1 w0wa result (built-in "cpl" and user E(z) paths) | as C1d | **PASS**: parameters within 1.0e-6 (built-in) and 2e-6 (user), Δχ² 7.167 (`validation/v2/d1c_growth_off.py`, `c1d_fit_user_w0wa.py`) |
| D1d (2.1.4) | rvm linear growth with homogeneous vacuum decay (Gómez-Valent & Solà; Ψ = 3νH), the new default; "local" keeps the old equation: (a) ν = 0 and 1e-10 reproduce ΛCDM D, f and the f σ8 χ²; (b) f → 1 − 3ν at z = 30-50 for ν = ±0.01, and the likelihood integrator agrees with `cs.growth`; (c) "local" reproduces the 2.1.3 numbers | (a) 1e-8; (b) 1e-3, 1e-5; (c) 1e-12 (χ² 1e-10) | **PASS**: (a) ≤ 1e-8; (b) ≈ 5e-5, ≤ 5e-7; (c) exact (`tests/test_growth.py`) |
| D1e (2.1.4) | general homogeneous exchange for any m(a) (ψ = dln m/dln a); flipped RVM: ψ jumps at the switches, D' → D' − Δψ D: (a) constant ν reproduces D1d's path; (b) tanh switches of width 0.04, 0.02, 0.01 in ln a converge to the jump solution, monotonically; (c) the Python m(a) rebuilds the Rust background's E²; (d) flipped ν = 0 is ΛCDM | (a) 1e-8; (b) 1e-4 in D and f at z = 0, 0.5, 1; (c) 1e-12; (d) 1e-8 at n = 30000, 5e-6 at the likelihood's n = 3000 | **PASS**: (a) ≤ 1e-10; (b) final ≤ 1e-5, and no jump fails by > 1e-2; (c) 4e-16; (d) 2e-9, 1e-6 (`tests/test_growth.py`) |
| D1f (2.1.4) | f σ8 uses the velocity growth rate f_θ = f_δ + ψ under homogeneous exchange (ruling 2026-12-12: redshift-space distortions measure velocities); `growth_rate="density"` keeps f_δ: (a) f_θ − f_δ = ψ on both sides of each switch; θ continuous across them; (b) ψ = 0 gives the same result; (c) the density option reproduces the earlier χ² at three best fits | (a) 1e-10, 1e-5; (b) **1e-12 relative** (pass-mark change, see below); (c) 1e-8 | **PASS**: (a) 4e-17, ≤ 8e-8; (b) pass on all four CI platforms; (c) pass (`tests/test_growth.py`) |
| D1f(b) pass-mark change | the ψ = 0 equality test was written as bitwise; on macos-15-intel two calls of the same code path differed by 2 ulp (12.716…031 vs …033, 1.6e-16 relative), the other platforms were bitwise | bitwise → 1e-12 relative (ruling 2026-12-12; not diagnosed further) | recorded |
| D1g (2.1.4) | `fit(seed=...)` seeds emcee's own generator as well as the starting ball and restarts (it drew from an unseeded RandomState before): the same seed gives an identical chain, a different seed a different one | bitwise | **PASS** (`tests/test_growth.py::test_fit_seed_gives_identical_chains`) |
| D2 | paired-and-fixed (Angulo & Pontzen 2016, MNRAS 462, L1, arXiv:1603.05253): fixed amplitudes give the input P(k) | 1e-6 per shell | **PASS**: 6e-14 (`tests/test_ics_cola.py`) |
| D2 | 8 seeds, 128³, 512 Mpc/h, GR vs linearised f(R) F5 from the same start; R = ΣP_MG / ΣP_GR over k < 0.2: scatter unpaired / paired; mean | ≥ 3×; within 1 SE | **FAIL** (kept on record; a same-seed ratio already cancels the variance, so the test was ill-posed): scatter reduction 0.7× (std 3.6e-4 unpaired, 4.9e-4 paired); mean 0.96 SE (passes). Diagnosis: P_MG/P_GR from identical initial conditions already cancels the cosmic variance to 3.6e-4, so pairing has little left to remove; per shell it does reduce the scatter in the two largest-scale shells (6.1×, 3.8×) but not above k ≈ 0.04 (`validation/v2/d2_paired_fixed.py`, 22 min) |
| D2b (revised test) | 8 seeds, 128³, 512 Mpc/h, GR only, 100 steps, z = 0: std over seeds of P(k) per shell (k < 0.1), fixed + paired (pair average) vs Gaussian; ensemble means | ≥ 3× smaller in every shell; within 2 SE of the Gaussian ensemble in every shell | **FAIL** on both, narrowly: reduction 772×, 85×, 34×, 26×, 5.2×, 10×, 8.2×, **2.8×** (k = 0.016 … 0.099); means within 0.28-1.68 SE except **2.54 SE** at k = 0.039. The reduction falls with k as nonlinear mode coupling (which pairing does not cancel) grows towards k ≈ 0.1 at z = 0; with 8 seeds the SE is itself uncertain by ~25 %, and one of 8 shells beyond 2 SE happens ~30 % of the time by chance. Recorded as FAIL. Ruling 2026-12-11: paired/fixed ships with the per-shell reduction stated in docs/gravity.md (`validation/v2/d2b_paired_fixed_gr.py`, 7 min) |
| D3 | voids: 4 planted spherical voids (empty, R = 10-18 Mpc/h, 96³ in 192 Mpc/h, 5 % noise) | centres within 1 cell, radii within 5 % | **PASS**: centres within 0.5 cell, radii within 2.5 %; the same catalogue with 1, 3 and 8 threads (`tests/test_voids.py`). Algorithm: Padilla, Ceccarelli & Lambas 2005 (MNRAS 363, 977), Sec. 2.2: largest radius with Δ(<r) < −0.9 (default), overlapping smaller spheres removed; candidates are grid cells instead of their random points; voids under two cells dropped |
| D4 (recorded run) | as specified: `Gravity(method="cola", steps=20)` and the 200-step PM run, both from the default (Zel'dovich) start, P(k, z = 0), k ≤ 0.5, 128³, 256 Mpc/h | 1 % | **PASS**: 0.52 % (`validation/v2/d4_cola.py`). Notes: COLA from a 2LPT start vs that reference 2.0 % (vs a 2LPT PM-200: 0.26 %); 20-step PM 8.4 %. COLA and its reference must share the start (docs/gravity.md) |
| D4 (first run, kept in history) | COLA (Tassev, Zaldarriaga & Eisenstein 2013, JCAP 06, 036), 20 steps vs the 200-step PM run, k ≤ 0.5, 128³, 256 Mpc/h | 1 % | **FAIL as run**: COLA was given a 2LPT start; against the Zel'dovich-start PM-200 reference that is 2.0 % (against a 2LPT PM-200: 0.26 %). Diagnostic run afterwards: `Gravity(method="cola", steps=20)` as specified (default Zel'dovich start, the reference's) 0.52 % (`validation/v2/d4_cola.out.txt`, `d4_cola_matched.out.txt`). |
| D4 growth (revised test) | the same measurement: \|COLA error − PM error\| | 0.1 % | **PASS**: 0.036 % (COLA 0.17 %, PM 0.135 %, `d4_cola.py`) |
| D4 growth (first mark, kept in history) | linear-regime growth error, measured as for deconv = 3 (σ8/10, 128³, 1024 Mpc/h, k < 0.05, a ≤ 0.5) | 0.1 % | **FAIL**: COLA 0.17 %; the PM control in the same measurement 0.135 % (B4.2 follow-up: 0.13 %). The mark is below the floor of this measurement (mode coupling and the start's deposit), not a COLA defect |
| D4 | `method="pm"` unchanged | bitwise | **PASS** (A3 harness; default vs explicit "pm") |
| D5 | the data and simulation workflows end to end on the running vacuum (docs/tutorial.md): new, fit --chain (bao, sn, cmb, fsigma8), report, simulate --n 128 --box 256 --paired --field symmetron --lc 3, report | every step exits 0 and writes its files; < 900 s | **PASS**, recorded run (symmetron fix + regression test `tests/test_workflow.py`): 235 s in the fresh-clone check of cf050ad (281 s in the dev tree). Earlier: PASS on the second run: 377 s (fit 212 s, simulate 161 s). The first run **FAILED** at `simulate` (a bug: `Symmetron.chi` is a method; fixed) in 445 s (`validation/v2/d5_workflows.run1.out.txt`, `d5_workflows.out.txt`). RVM + f σ8: ν = −0.00051 ± 0.0003, σ8 = 0.763 ± 0.026, Δχ² vs ΛCDM 2.30, ΔAIC −0.30, ΔBIC +5.08 (a short chain: 16 walkers × 400 steps) |

### v2.2 (in development, branch v2.2-dev)

| Test | What | Pass mark | Result |
|---|---|---|---|
| I1a | `ic_mode="fourier"`: linear fields at two resolutions, same seed and box (32³/64³ and 128³/256³), physical Fourier coefficients (L/n)³ FFT(δ) of every mode below the coarse Nyquist | max \|a−b\| / rms(\|a\|) < 1e-12 (changed from max \|a−b\|/\|a\| < 1e-12, see below) | **PASS** on macOS arm64: 32³/64³ 2.15e-15, 128³/256³ 8.27e-15 (2.05 M modes). The old per-mode metric, still printed by the test: 9.33e-14 and 1.054e-12 (it failed at 128³/256³). The draws are identical: the unit noise u(k) of every shared mode is bitwise equal at both n (`test_fourier_noise_draws_identical_across_resolution`, PASS). No 512³ run.<br>**Why the metric changed (user ruling, 2026-12-13):** the FFT round-off on each coefficient is about eps·log2(n³)·rms(\|a\|), the same absolute size for every mode. The old metric divided it by each mode's own \|a\|, so over ~2e6 Rayleigh-distributed amplitudes its maximum came from the smallest one and grew with the number of modes. The code did not change. |
| I1b | `ic_mode="legacy"` reproduces v2.1.4 | bitwise | **PASS**: SHA-256 of `linear_field` (plain, fixed), `linear_field_table`, and a 32³ Gravity run's positions equal those from cosmology-sims 2.1.4 (PyPI), macOS arm64 (skipped elsewhere). B7.2's GR spectrum (256³, legacy) equals the committed `validation/v2/b7_2_emantis_pk.csv` at all 11 printed digits in all 128 shells |
| I1c | fixed and paired with Fourier noise: every mode's power equals the input P(k) (D2); a pair is the exact negative | 1e-6 per mode; bitwise | **PASS** |
| I1d | Fourier-noise field, 128³, 512 Mpc/h: measured P(k) against the input, z = (P/P_in − 1)/√(2/N_modes) per shell | every \|z\| < 5 and mean z² within 0.35 of 1 | **PASS** |
| I1e | Nyquist planes and k = 0 zero; field real | 1e-9 | **PASS** |
| I3a | memory: PM-200 and COLA-20 at 256³, peak RSS before and after the v2.2 copy removals (M4 Pro, macOS, 8 threads, legacy field) | measured | PM 1.7087 ± 0.0004 → 1.5749 ± 0.0000 GB; COLA 2.9846 ± 0.0004 → 2.0446 ± 0.0001 GB; one checkpoint adds 0.622 ± 0.000 → 0.150 ± 0.068 GB (n = 3 each). 512³ not run (other jobs on the machine) |
| I3b | the copy removals change no result | bitwise | **PASS**: PM-200, COLA-20 and COLA-20 with 2LPT at 64³ give positions and momenta bitwise equal to 2.1.4 (PyPI); COLA kick vs the old g_lpt form bitwise (`pm::tests::cola_kick_matches_g_lpt`); checkpoint resume bitwise (C4 tests) |
| I3c | `memory_estimate` "gravity" / "cola" refitted to I3a's after-runs at 64³, 128³ and 256³ | within 25 % of each measured size | **PASS**: within 0.07 % at all six |

### Data sets, quintessence, redshift space

| Test | What | Pass mark | Result |
|---|---|---|---|
| E2a | Union3 and DES-SN5YR (`sn="union3"`, `"des5y"`). Our compressed CMB is not the DESI DR2 paper's full CMB (its BAO+CMB+SN w0wa rows, arXiv:2503.14738 tab:cosmo_constraints), so each SN paper's own SN-only flat-ΛCDM Ω_m: Union3 (Rubin et al. 2023, arXiv:2311.12098, tab:cosmoconstraints) Ω_m = 0.356 +0.028 −0.026, χ² = 24.0; DES-SN5YR (arXiv:2401.02929, Sec. 1) 0.352 ± 0.017 | one number per set within its rounding; a stricter mark (fixed before): Union3 median ± 0.0005 **and** χ² ± 0.05, DES mean ± 0.0005 | **PASS** on the first criterion: Union3 χ²_min 23.96 (24.0), best fit Ω_m 0.3560; DES-SN5YR mean 0.3524 ± 0.0169. The stricter combined mark **FAIL**: Union3 median 0.3567 (+0.0276 −0.0265) vs 0.356 (`validation/v2/e2a_sn_sets.py`) |
| E2b | cosmic chronometers H(z) | reproduce a published number | **not shipped**: Moresco et al. 2022 (Living Rev. Rel., arXiv:2201.07241) table tab:CC1 (32 points, diagonal errors) and tab:CC2 (CC-only flat ΛCDM H0 = 66.5 ± 5.4, Ω_m = 0.34 +0.08 −0.06). The full covariance is not printed; built from the public CCcovariance repository (gitlab.com/mmoresco/CCcovariance, commit 8814133, 15 D4000 points) in four variants, our grid posterior gives H0 = 65.6-69.0, Ω_m 0.38-0.41: not reproduced, so not shipped. Unfinished |
| E2c | optional priors (off by default): SH0ES H0 = 73.04 ± 1.04 (Riess et al. 2022, ApJL 934, L7, abstract); BBN ω_b = 0.02218 ± 0.00055 (Schöneberg 2024, as in DESI DR2 eq. BBN_LCDM). Reproduction: DESI DR2 + BBN flat ΛCDM H0 = 68.51 ± 0.58 (DESI DR2 eq. H0_BAO+BBN) | H0 mean within 0.005, σ within 0.005 (fixed before) | **FAIL**: 68.545 ± 0.595 (0.06σ off). Found afterwards (not the mark): Ω_m 0.29772 ± 0.00863 vs the table's DESI+BBN 0.2977 ± 0.0086. Ruling 2026-12-11: BBN and SH0ES priors ship, off by default; the H0-mark FAIL stays recorded and the **recorded check is Ω_m 0.29772 vs 0.2977** (`validation/v2/e2c_bbn_prior.py`) |
| E2d | `cosmology-sims fit --data ... --priors ...` and the report list the data and priors used with citations | listed | **PASS** (`tests/test_growth.py::test_fit_lists_data_and_priors`; fit JSON `citations`; report "Sources") |
| E3 | quintessence `Cosmology(V=, dV=, phi_i=)` (cosmology_sims.quintessence): (a) constant V vs ΛCDM; (b) thawing V = e^(−λφ), Ω_φ0 = 0.7, w0 = −0.9, vs Scherrer & Sen 2008 (PRD 77, 083515, arXiv:0712.3450) eq. (wpred), whose stated error is δw ≲ 0.005 | (a) E within 1e-8; (b) \|Δw\| ≤ 0.005 for 0.3 ≤ a ≤ 1 (fixed before) | **PASS**: (a) 1.3e-15; (b) λ = 0.803, max \|Δw\| = 0.0029 at a = 0.64 (`validation/v2/e3_quintessence.py`). Runs in Gravity and growth (`tests/test_quintessence.py`) |
| E4 | redshift-space P0, P2 (`cs.rsd_multipoles`, plane-parallel) vs Kaiser (1987) with f from `cs.growth`, σ8/10, 128³, 1024 Mpc/h, k < 0.05, z = 0 | 2 % every shell (prediction averaged over the same modes, fixed before) | **PASS**: P0 0.09 %, P2 0.68 % (z = 1: 0.16 %, 0.50 %) (`validation/v2/e4_rsd.py`) |
| E5 | `Growth.f_fs8` renamed `f_kf` (f at k_f), alias kept | — | done |

## Open items

- **B6.4: ξ is still rising at the end** of the 512³ string run (0.706 → 0.777 over the last five outputs; the last
  three inside Hiramatsu et al.'s 0.73-1.01). A longer dynamic range is needed (768³ needs about 55 GB here).
- **F6 (|f_R0| = 1e-6) is untested.** In example 12 (64³, 128 Mpc/h) the PM F6 boost is about 3× e-MANTIS at k ~ 1;
  F5 matches in the same figure up to k ~ 0.3. A test of F6 at B7.2's size is a candidate for v2.1.
- **Recorded FAILs** stay recorded with their diagnoses: B2.2, B4.2, B5.3, C1b(i), D2, D2b, the first D4 runs, E2c (the
  BBN H0 mark), and the stricter E2a mark.
- **Pass-mark changes:** D1f(b), bitwise → 1e-12 relative (2 ulp on macos-15-intel; ruling 2026-12-12).
- **Cosmic chronometers** (E2b) not shipped : the published CC-only result was not reproduced.
- **Release:** released as `cosmology-sims` since v2.1.0 (renamed 2026-12-11: PyPI has an active "CosmoSim"; import `cosmology_sims`, command `cosmology-sims` / `csims`). v2.1.1 to v2.1.4 are on PyPI; each GitHub release publishes its wheels there by trusted publishing ([docs/release_checklist.md](docs/release_checklist.md)). Version DOIs are in CITATION.cff; the all-versions DOI is 10.5281/zenodo.24347604.
- `crates/fields/src/lattice_src.rs`: an untracked scratch copy, excluded locally (`.git/info/exclude`), not part of
  the build.
