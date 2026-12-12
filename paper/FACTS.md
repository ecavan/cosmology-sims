# Facts for the software paper (read from the code at bd3699b, v2.1.2)

Each answer gives the file it was read from.

- **Licence:** MIT.
  - `LICENSE` ("MIT License, Copyright (c) 2026 Elijah Cavan").
  - `pyproject.toml` (`license = { text = "MIT" }`).
- **Docs site:** https://ecavan.github.io/cosmology-sims/.
  - Set in `mkdocs.yml` (`site_url`).
  - Built from `docs/` by `.github/workflows/docs.yml` (mkdocs-material) and deployed to GitHub Pages on every push to
    main.
- **Wheel platforms built in CI** (`.github/workflows/release.yml`, matrix): abi3 wheels for four platforms, plus the
  sdist (`maturin sdist`).

  | OS | runner | target | wheel tag (from the v2.1.2 release assets) |
  |---|---|---|---|
  | Linux | `ubuntu-latest` | x86_64 | `manylinux2014_x86_64.manylinux_2_17_x86_64` |
  | Linux | `ubuntu-24.04-arm` | aarch64 | `manylinux2014_aarch64.manylinux_2_17_aarch64` |
  | macOS | `macos-15-intel` | x86_64 | `macosx_10_12_x86_64` |
  | macOS | `macos-15` | arm64 | `macosx_11_0_arm64` |

  Every wheel is `cp39-abi3`. No Windows wheel is built.

  `.github/workflows/ci.yml` runs cargo test, pytest, examples 01-03 and the README quickstart on the same four
  runners.
- **Supported Python versions:** `requires-python = ">=3.9"` (`pyproject.toml`).
  - The wheels are abi3 for CPython ≥ 3.9 (one wheel per platform covers every later 3.x).
  - CI tests only Python 3.12 (`ci.yml`, `setup-python` `python-version: "3.12"`).
  - The local checks used Python 3.13 (STATUS.md fresh-clone checks).
  - 3.9-3.11 and 3.14 are not tested.
- **Screened f(R)** (Hu-Sawicki n = 1, `cs.FofRGravity`): the quasi-static scalaron equation (Oyaizu 2008 form) is
  solved on the PM force mesh at every force calculation. It is not multigrid.
  - Newton iterations.
  - Each linear step uses Jacobi-preconditioned conjugate gradients (`ScalarLattice::newton_cg`).
  - Warm-started from the previous solution rescaled by the background.
  - Source: `crates/fields/src/fofr.rs` header and line 49 (`lat.newton_cg(&rho, tol, 40, 1e-6)`);
    `crates/fields/src/scalar.rs` `newton_cg` (lines 289-394).
- **nDGP** (`cs.NDGPGravity`): the brane-bending mode with Vainshtein screening (Winther et al. 2015 eqs. 15-17),
  solved on the force mesh with Newton steps. It is not multigrid.
  - Each linear solve is BiCGSTAB, right-preconditioned with the exact FFT inverse of the discrete Laplacian.
  - Backtracking on the residual norm.
  - Source: `crates/fields/src/ndgp.rs` header (lines 1-10) and lines 127-144.
- **Chameleon / dilaton** (`cs.ScreenedField`, not the PM-coupled gravity): red-black Newton-Gauss-Seidel relaxation,
  or the same Newton-CG (`crates/fields/src/scalar.rs` line 1 and line 227).
- **Halo finder:** friends-of-friends (Davis, Efstathiou, Frenk & White 1985).
  - Periodic.
  - Cell list plus union-find.
  - Linking length b × mean interparticle spacing.
  - Source: `crates/analysis/src/fof.rs` header; `python/cosmology_sims/halos.py` lines 1 and 32-35.
- **Mass functions:** Watson 2013 (FoF b = 0.2 universal fit) and Sheth-Tormen 1999 (`python/cosmology_sims/halos.py`).
- **Sampler in `fit`:** emcee's affine-invariant `EnsembleSampler`, started around the best fit, when `chain=True`.
  - The best fit itself comes from `scipy.optimize.minimize`, Nelder-Mead.
  - emcee is an optional dependency; matplotlib is required from 2.1.2.
  - Source: `python/cosmology_sims/likelihoods/fit.py` lines 280-356.
- **CMB likelihood:** yes, a compressed prior.
  - It is a Gaussian on (θ_*, ω_b, ω_bc) as in DESI DR2 Appendix A (arXiv:2503.14738).
  - It is not a full Planck likelihood.
  - Source: `python/cosmology_sims/likelihoods/fit.py` line 37 (`CITATIONS["cmb"]`); `likelihoods/__init__.py` line 1.

## Validation tests failed or open in STATUS.md

**Recorded FAILs**, kept with their diagnoses:

| test | what was tested | result |
|---|---|---|
| B2.2 | FoF mass function at 256³ vs Sheth-Tormen (mark 20 % per bin) | 16-65 % excess above 1e14 M☉/h in every seed |
| B4.2 | MG growth vs the linear ODE at σ8 = 0.811 (mark 2 %) | nonlinear damping puts GR itself outside 2 % |
| B5.3 | chameleon thin shell vs Khoury & Weltman 2004 (mark 15 %) | m_∞R = 1.2 is outside KW04's validity; the cargo test is `#[ignore]` |
| C1b(i) | ΛCDM passed as a user E(a) vs built-in ΛCDM, bitwise | positions differ by ≤ 7e-5 Mpc/h; pytest `xfail` |
| D2 | paired-and-fixed on same-seed P_MG/P_GR ratios (8 seeds, 128³) | no further variance reduction (0.7×; mark ≥ 3×) |
| D2b | paired-and-fixed, GR, per shell at k < 0.1 | reduction 2.8× at k = 0.099 (mark ≥ 3× in every shell); one shell's mean 2.54 SE off (mark 2) |
| D4, first runs | COLA from a 2LPT start vs a Zel'dovich-start reference | 2.0 % |
| D4 growth, first mark | linear growth error, mark 0.1 % | COLA 0.17 % against a PM floor of 0.135 % |
| E2c | BBN prior: H0 = 68.545 ± 0.595 vs the published 68.51 ± 0.58 (strict mark) | the recorded check, Ω_m 0.29772 vs 0.2977, passes |
| E2a, stricter mark | Union3 median Ω_m 0.3567 vs 0.356 | the instructor's criterion passes |

**Open or not shipped:**
- **B6.4:** the string-network ξ is still rising at the end of the 512³ run; a longer dynamic range is needed.
- **F6** (|f_R0| = 1e-6) is untested. In example 12 (64³) the PM F6 boost is about 3× e-MANTIS at k ~ 1.
- **E2b:** cosmic chronometers are not shipped; the published CC-only fit was not reproduced.

Observed while reading: the **Release** line under STATUS.md "Open items" still says PyPI publishing waits for trusted
publishing, and it names v2.1.0. In fact, 2.1.1 and 2.1.2 are on PyPI (https://pypi.org/project/cosmology-sims/). Not
edited tonight.
