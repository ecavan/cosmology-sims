# cosmology-sims v2.1.0: status

Current state of `main`. The dated record (overnight run, instructor rulings, each fresh-clone check, the
follow-ups behind every ruling) is in [docs/history.md](docs/history.md), unchanged.
Tags v1.0.0 and v1.0.1 hold paper one's code (DOI 10.5281/zenodo.24347604) and are untouched.
Machine for the numbers below: Apple M-series laptop, 14 cores, 48 GB.

## What ships

| Area | API | Tests |
|---|---|---|
| Background cosmology | `cs.Cosmology` (ΛCDM, w0wa, running vacuum); input spectra: Eisenstein-Hu, tabulated, CAMB, CLASS | A2, S1 |
| Particle-mesh gravity | `cs.Gravity` (Zel'dovich or 2LPT starts), `cs.power_spectrum` | A3, B1 |
| Symmetron on the PM density; φ⁴ lattice | `cs.Symmetron`, `cs.Lattice` | A4 |
| Linear fields | `crates/fields`, `linfield` | A5 |
| Likelihoods | `cosmosims.likelihoods` (DESI DR2 BAO, SN Ia, compressed CMB; emcee) | A6, published ΛCDM |
| Haloes | `cs.find_halos`, `cosmosims.halos` (Watson 2013, Sheth-Tormen) | B2.1, B2.3 |
| Gadget-2 export | `Gravity.save_gadget` | B3 |
| Modified gravity, linear | `Gravity(mg=...)`: generic Yukawa, linear f(R), linearised Hu-Sawicki | B4.1, B4.3, B4.4 |
| Chameleon and dilaton | `cs.ScreenedField` | B5.1, B5.2, B5.4 |
| Global cosmic strings | `cs.Strings` | B6.1-B6.3 |
| Screened Hu-Sawicki f(R) | `cs.FofRGravity` | B7.1, B7.2 |
| nDGP with Vainshtein screening | `cs.NDGPGravity` | B8.1-B8.3 |
| Command line | `pm`, `symm`, `linfield` (`crates/cli`) | A1, A3, A4 |
| **v2.1:** your own G_eff(k, a) | `Gravity(mg=f)`, `mg=("table", k, a, G)` | C1a |
| **v2.1:** your own E(a); w0wa and running vacuum in the simulations | `Cosmology(E=f, matter=m)`, `model="cpl"`, `model="rvm"` | C1b |
| **v2.1:** your own screened potential | `ScreenedField(n, dx, "custom", (phi, dV, dA))` | C1c |
| **v2.1:** fit your own E(z) | `likelihoods.fit(factory, params, data=...)` | C1d |
| **v2.1:** comparison figure | `cs.compare(sims, labels)`, example 14 | C2 |
| **v2.1:** `cosmosims` command | `demo`, `run`, `compare`, `estimate` | C3, C5 |
| **v2.1:** long runs | `run_to(progress=, checkpoint_dir=, checkpoint_every=)`, `Gravity.resume(path)` | C4 |
| **2nd list:** linear growth for any model | `cs.growth(cosmo, k, z, mg=)`: D, f, f σ8 | D1a |
| **2nd list:** f σ8 data; fits to any data mix, built-in or own model | `likelihoods.fit(model, data=["bao", "sn", "cmb", "fsigma8"])`, Gold-2017 table in the package | D1b, D1c |
| **2nd list:** paired-and-fixed initial conditions | `Gravity(fixed=, paired=)`, `cs.run_paired` | D2 (FAIL, see below) |
| **2nd list:** voids | `cs.find_voids` (Padilla et al. 2005), size function, stacked profile; `cs.compare(voids=True)`; example 15 | D3 |
| **2nd list:** COLA | `Gravity(method="cola", steps=20)` | D4 (FAIL as run, see below) |
| **2nd list:** workflows | `cosmosims new / fit / simulate / report`; docs/tutorial.md | D5 |

No `cosmosims.experimental`. Examples 01-14 each write one PNG (`docs/gallery/`). Docs: [Write your own model](docs/custom_models.md), [Which model does what](docs/models.md).

## Tests

Each pass mark was fixed before its test ran. Details, diagnoses and the runs behind each ruling: docs/history.md.

| Test | What | Pass mark | Result |
|---|---|---|---|
| A1 | `cargo test --release` (all Rust tests) | all pass | **PASS**: 55 passed, 0 failed, 1 ignored (B5.3) |
| A2 | background vs cosmo-bg (v1.0.1) | rel. diff < 1e-12 | **PASS**: bitwise |
| A3 | PM vs kz3d `pm` | bitwise | **PASS** |
| A4 | `symm --density pm` vs kz3d `symm` | bitwise | **PASS** (box 64 / L_C 1.5 and box 32 / L_C 1; box 64 / L_C 1 is refused by both) |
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
| C1b(i) | ΛCDM passed as a user E(a) vs built-in ΛCDM | bitwise | **FAIL** (recorded; pytest `xfail`): a user E(a) takes its growth from the ODE, which agrees with ΛCDM's closed form to 2e-10 (D) and 7e-9 (f); kick/drift use the same E. Positions differ by up to 7e-5 Mpc/h (32³, 64 Mpc/h, z = 0). The instructor's spec asks both "growth from that E(a)" and bitwise ΛCDM; reported for a ruling |
| C1c | chameleon (n 1, λ 1, κ 1) given as tables of V′, A′ vs built-in, Gaussian bump on 32³ | 1e-6 | **PASS** (`tests/test_custom.py`) |
| C1d | `likelihoods.fit` with a user-written w0wa E(z) vs paper one's w0wa best fit (v1.0.1 results/flipped_fit_pantheon+.json), DESI DR2 + Pantheon+ + CMB | χ² within 0.02, Δχ² vs ΛCDM within 0.05, each parameter within ~0.3σ (fixed before the run) | **PASS**: parameters within 2e-6, χ² 1396.0985 (paper one 1396.0985), Δχ² 7.1671 (7.1671); ΔAIC −3.17 (`validation/v2/c1d_fit_user_w0wa.py`, 76 s with a short chain) |
| C2 | `cs.compare` writes the figure; refuses runs of different size | runs | **PASS** (`tests/test_cli.py`; example 14) |
| C3 | `cosmosims demo`, `run`, `compare`, `estimate` | run, write their files | **PASS** (`tests/test_cli.py`) |
| C4 | stop at z = 1 with a checkpoint, `Gravity.resume`, continue to z = 0: GR, Yukawa, user G_eff, f(R), nDGP | bitwise vs running on | **PASS**, all five (positions and momenta; the f(R) / nDGP solver fields are saved) |
| C5 | memory and time estimates vs measurements (gravity, 2 threads, 11 steps) | — | memory: measured 0.24 / 1.71 / 10.73 GB at 128³ / 256³ / 512³; estimate 0.15 GB + 82 B per particle (−10 % / +4 % at 256³ / 512³; 1024³ ≈ 88 GB; the old 150 GB added the start-up transient to the live set; the 112 GB measured at 1024³ is the symmetron run). Time from 64³ and 128³ probes: 61 s vs 64 s measured at 256³, 542 s vs 526 s at 512³ |

Fresh-clone check of the v2.1 commits (8b5c963, 2026-12-10): cargo test 56 passed / 1 ignored, pytest 24 passed +
1 xfailed, examples 01-14, A2-A6 (A3, A4 bitwise), published ΛCDM, B4.3, B4.4, S1, C1b, C1d all pass.
Last full check of v2.0: a fresh clone of 017c90f (2026-12-09): A1-A7, published ΛCDM, B4.3, B4.4 and S1 all pass; pytest 9
passed. CI (`.github/workflows/ci.yml`: Linux x86_64 and aarch64, macOS Intel and Apple silicon) runs `cargo test`,
pytest and examples 01-03 on every push.

### Second list (instructor 2026-12-10, night)

Marks fixed before the runs. Reference numbers only from sources opened (arXiv sources read directly).

| Test | What | Pass mark | Result |
|---|---|---|---|
| D1a | ΛCDM f(z) vs Ω_m(z)^0.55, z = 0-2; `cs.growth` vs `mg_linear_growth` (GR, Yukawa, linear f(R), linearised Hu-Sawicki) | 1 %; 1e-8 | **PASS**: 0.50 %; 6e-13 (`tests/test_growth.py`) |
| D1b | f σ8 likelihood: Gold-2017 (Nesseris, Pantazis & Perivolaropoulos 2017, PRD 96, 023542, arXiv:1703.10538, table "tab:fs8-data-gold", WiggleZ covariance eq. "wigglez", fiducial correction eq. "ratio"); their Sec. 3 quotes ΛCDM best fit χ² = 11.8, Ω_0m = 0.21, σ8 = 0.88 and Planck15 ΛCDM χ² = 22.8 | instructor: the χ² or best-fit σ8 within its rounding; mine (stricter, fixed before): χ² ± 0.05, Ω_0m ± 0.005, σ8 ± 0.005 | **PASS** on the instructor's mark (χ²): best fit χ² 11.766 → 11.8, Planck15 χ² 22.814 → 22.8, Ω_0m 0.2079 → 0.21. My stricter σ8 mark **FAIL**: 0.8852 vs 0.88 ± 0.005 (by 0.0002). Note: Sagredo, Nesseris & Sapone 2018 (arXiv:1806.10822) divide by the fiducial ratio where Gold-2017 multiplies; we follow Gold-2017 |
| D1c | `fit` with growth data off reproduces paper one's w0wa (built-in "cpl" and user E(z) paths) | as C1d | **PASS**: parameters within 1.0e-6 (built-in) and 2e-6 (user), Δχ² 7.167 (`validation/v2/d1c_growth_off.py`, `c1d_fit_user_w0wa.py`) |
| D2 | paired-and-fixed (Angulo & Pontzen 2016, MNRAS 462, L1, arXiv:1603.05253): fixed amplitudes give the input P(k) | 1e-6 per shell | **PASS**: 6e-14 (`tests/test_ics_cola.py`) |
| D2 | 8 seeds, 128³, 512 Mpc/h, GR vs linearised f(R) F5 from the same start; R = ΣP_MG / ΣP_GR over k < 0.2: scatter unpaired / paired; mean | ≥ 3×; within 1 SE | **FAIL**: scatter reduction 0.7× (std 3.6e-4 unpaired, 4.9e-4 paired); mean 0.96 SE (passes). Diagnosis: P_MG/P_GR from identical initial conditions already cancels the cosmic variance to 3.6e-4, so pairing has little left to remove; per shell it does reduce the scatter in the two largest-scale shells (6.1×, 3.8×) but not above k ≈ 0.04 (`validation/v2/d2_paired_fixed.py`, 22 min) |
| D3 | voids: 4 planted spherical voids (empty, R = 10-18 Mpc/h, 96³ in 192 Mpc/h, 5 % noise) | centres within 1 cell, radii within 5 % | **PASS**: centres within 0.5 cell, radii within 2.5 %; the same catalogue with 1, 3 and 8 threads (`tests/test_voids.py`). Algorithm: Padilla, Ceccarelli & Lambas 2005 (MNRAS 363, 977), Sec. 2.2: largest radius with Δ(<r) < −0.9 (default), overlapping smaller spheres removed; candidates are grid cells instead of their random points; voids under two cells dropped |
| D4 | COLA (Tassev, Zaldarriaga & Eisenstein 2013, JCAP 06, 036), 20 steps vs the 200-step PM run, k ≤ 0.5, 128³, 256 Mpc/h | 1 % | **FAIL as run**: I gave COLA a 2LPT start; against the Zel'dovich-start PM-200 reference that is 2.0 % (against a 2LPT PM-200: 0.26 %). Diagnostic run afterwards: `Gravity(method="cola", steps=20)` as specified (default Zel'dovich start, the reference's) 0.52 % (`validation/v2/d4_cola.out.txt`, `d4_cola_matched.out.txt`). Needs a ruling |
| D4 | linear-regime growth error, measured as for deconv = 3 (σ8/10, 128³, 1024 Mpc/h, k < 0.05, a ≤ 0.5) | 0.1 % | **FAIL**: COLA 0.17 %; the PM control in the same measurement 0.135 % (B4.2 follow-up: 0.13 %). The mark is below the floor of this measurement (mode coupling and the start's deposit), not a COLA defect |
| D4 | `method="pm"` unchanged | bitwise | **PASS** (A3 harness; default vs explicit "pm") |
| D5 | the data and simulation workflows end to end on the running vacuum (docs/tutorial.md): new, fit --chain (bao, sn, cmb, fsigma8), report, simulate --n 128 --box 256 --paired --field symmetron --lc 3, report | every step exits 0 and writes its files; < 900 s | **PASS** on the second run: 377 s (fit 212 s, simulate 161 s). The first run **FAILED** at `simulate` (a bug: `Symmetron.chi` is a method; fixed) in 445 s (`validation/v2/d5_workflows.run1.out.txt`, `d5_workflows.out.txt`). RVM + f σ8: ν = −0.00051 ± 0.0003, σ8 = 0.763 ± 0.026, Δχ² vs ΛCDM 2.30, ΔAIC −0.30, ΔBIC +5.08 (a short chain: 16 walkers × 400 steps) |

## Open items

- **B6.4: ξ is still rising at the end** of the 512³ string run (0.706 → 0.777 over the last five outputs; the last
  three inside Hiramatsu et al.'s 0.73-1.01). A longer dynamic range is needed (768³ needs about 55 GB here).
- **F6 (|f_R0| = 1e-6) is untested.** In example 12 (64³, 128 Mpc/h) the PM F6 boost is about 3× e-MANTIS at k ~ 1;
  F5 matches in the same figure up to k ~ 0.3. A test of F6 at B7.2's size is a candidate for v2.1.
- **Recorded FAILs** stay recorded with their diagnoses: B2.2, B4.2, B5.3, C1b(i) (needs a ruling: bitwise ΛCDM from a
  user E(a) conflicts with taking the growth from that E(a)).
- **Release:** tag v2.0.0 (local only) waits for Zenodo; PyPI publishing waits for trusted publishing
  ([docs/release_checklist.md](docs/release_checklist.md)).
- `crates/fields/src/lattice_src.rs`: an untracked scratch copy, excluded locally (`.git/info/exclude`), not part of
  the build.
