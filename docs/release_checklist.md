# Releasing v2.1.0: checklist (updated 2026-12-11)

## Done before the release

- [x] The instructor reviewed `STATUS.md`. Recorded FAILs are kept with their diagnoses.
- [x] Every module in the release passes its tests.
- [x] **Name.** PyPI has an active "CosmoSim", so on 2026-12-11 the package was renamed:
  - distribution `cosmology-sims`;
  - import `cosmology_sims`;
  - command `cosmology-sims`, alias `csims`.

  `cosmology-sims`, `cosmology_sims` and `csims` were checked on PyPI's JSON API on 2026-12-11: all three returned 404
  (no project). A name is only reserved by the first upload.
- [x] Eli switched on the Zenodo–GitHub integration (2026-12-11). `.zenodo.json` links this version to paper one's
  archive with `isNewVersionOf` 10.5281/zenodo.24347604.
- [x] Tags v1.0.0 and v1.0.1 are untouched; v1.0.1 keeps paper one's DOI 10.5281/zenodo.24347604. The local tag
  v2.0.0 (71f4b50) is not pushed; the release is v2.1.0.

## Release steps

- [x] Fresh-clone check of 198044c (the rename; cargo test, pytest, examples 01-15, D5), then `main` pushed.
- [x] CI (`ci.yml`) green on all four platforms on 7281b3e (macos-14 replaced by macos-15: GitHub no longer runs macos-14).
- [x] Tag v2.1.0 at 7281b3e, pushed.
- [x] GitHub release v2.1.0 created with the notes below; `release.yml` built and attached all four wheels and the sdist (PyPI job skipped: variable not set). Publishing it started two things:
  - `release.yml` builds abi3 wheels (Linux x86_64 / aarch64, macOS x86_64 / arm64) and the sdist, and attaches them to
    the release;
  - Zenodo archives the release and mints a version DOI.
- [x] Docs site live at https://ecavan.github.io/cosmology-sims/, linked at the top of the README.
- [x] Zenodo DOI 10.5281/zenodo.25109114 (v2.1.0) recorded in the README, the docs home and `CITATION.cff`.

## Waiting for Eli

- [ ] **PyPI (optional).** Until all three steps below are done, the publish job is skipped:
  1. add a trusted publisher on PyPI for the project `cosmology-sims` (repository ecavan/cosmology-sims, workflow
     `release.yml`, environment `pypi`);
  2. create the `pypi` environment on GitHub;
  3. set the repository variable `PYPI_TRUSTED_PUBLISHING` to `true`.
- [ ] Do not move or delete v1.0.0 or v1.0.1.

## Release notes (v2.1.0)

**cosmology-sims 2.1.0** is the first release of cosmology-sims as a general Python package with a Rust core.
- Install with `pip install cosmology-sims`, from the wheels attached to this release.
- Import with `import cosmology_sims as cs`.
- Run the command `cosmology-sims`, or its alias `csims`.

The name changed during development because PyPI has an active "CosmoSim"; see `docs/history.md`.

**Core (v2.0):**
- Particle-mesh gravity with Zel'dovich or 2LPT starts and tabulated / CAMB / CLASS input spectra.
- The symmetron, chameleon and dilaton on the evolving matter density; global cosmic strings.
- Modified gravity: generic Yukawa, linear f(R), screened Hu–Sawicki f(R), and nDGP with Vainshtein screening. f(R)
  and nDGP are checked against the e-MANTIS and nDGPemu emulators.
- Friends-of-friends haloes with the Watson 2013 and Sheth–Tormen mass functions; Gadget-2 snapshot export.
- Background cosmology: ΛCDM, w0wa and running vacuum.
- DESI DR2 BAO, SN Ia and compressed-CMB likelihoods with emcee.

**New in 2.1:**
- Your own physics:
  - G_eff(k, a) as a function or a table;
  - an expansion history E(a), with an optional matter factor m(a);
  - screened-field potentials;
  - background models to fit (`likelihoods.fit`, with AIC/BIC).
- Quintessence: `Cosmology(V=, dV=, phi_i=)`.
- Linear growth `cs.growth`, and f σ8 (Gold-2017) in the fit.
- Data and priors:
  - the Union3 and DES-SN5YR supernova sets (`sn=`);
  - optional SH0ES H0 and BBN ω_b priors (off by default);
  - citations listed in the fit and the report.
- Paired-and-fixed initial conditions (`fixed=`, `paired=`, `cs.run_paired`).
- COLA time stepping.
- Redshift-space P0 / P2 (`cs.rsd_multipoles`).
- Voids.
- Checkpoint and resume.
- The `cosmology-sims` command: demo, run, compare and estimate, plus the new / fit / simulate / report workflows.
- A docs site.

**Tests:** every module has a known-answer test (`STATUS.md`). The core reproduces the paper-two runs bitwise, and
the likelihoods reproduce v1.0.1's χ² bitwise.

**Recorded FAILs** (kept with their diagnoses in `STATUS.md`):
- **B2.2:** the FoF mass function at 256³ shows a 16-65 % excess over Sheth–Tormen above 1e14 M☉/h (mark 20 %).
- **B4.2:** MG growth vs the linear ODE at σ8 = 0.811. Nonlinear damping puts GR itself outside the 2 % mark.
- **B5.3:** the chameleon thin shell vs Khoury & Weltman 2004. m_∞R = 1.2 is outside the validity of their
  calculation; the cargo test is ignored.
- **C1b(i):** ΛCDM written as E(a) is not bitwise ΛCDM. Positions differ by ≤ 7e-5 Mpc/h. The replacement mark
  passes.
- **D2:** paired-and-fixed gives no further variance reduction for same-seed P_MG/P_GR ratios.
- **D2b:** paired-and-fixed's variance reduction falls to 2.8× at k = 0.099 (mark ≥ 3×), and one shell's mean is
  2.54 SE off (mark 2). The reduction in each k shell is listed in `docs/gravity.md`.
- **D4, first runs:** COLA from a 2LPT start against a Zel'dovich-start reference was off by 2.0 %. The first
  growth mark (0.1 %) was below this measurement's floor: COLA 0.17 %, PM 0.135 %.
- **E2c:** with the BBN prior, H0 = 68.545 ± 0.595 against the published 68.51 ± 0.58. The recorded check is Ω_m
  0.29772 against 0.2977.
- **E2a:** my stricter combined mark (Union3 median Ω_m 0.3567 against 0.356). The instructor's criterion passes.

**Not shipped:** cosmic chronometers (E2b), because the published CC-only fit was not reproduced.

Paper one's code remains at tag v1.0.1 (DOI 10.5281/zenodo.24347604). AI use: see `docs/ai_disclosure.md`.
