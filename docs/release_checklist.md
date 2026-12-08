# Making v2 public: checklist (prepared 2026-12-08; not done)

Nothing here has been carried out. `v2` is a local branch; nothing is pushed.

## Before merging

- [ ] Instructor's final review of `STATUS.md`. Every test has its number, pass mark and result. The recorded FAILs
      (B2.2, B4.2, B5.3) stay recorded with their diagnoses.
- [ ] Clean checkout: `cargo test --release` (54 passed, 1 ignored = B5.3), `pytest tests`, and
      `validation/reproduce_published_lcdm.py`.
- [ ] Examples 01–04 in a fresh venv after `maturin develop --release` (A7).
- [ ] Untracked leftovers stay out of git: `crates/fields/src/lattice_src.rs` (excluded locally) and old v1 directories
      (ignored).
- [ ] Decide whether the experimental modules (`cosmosims.experimental`: halo mass-function predictions, Hu–Sawicki
      f(R), nDGP) ship in 2.0 marked experimental or stay on the branch.
- [ ] Check that `cosmosims` is free on PyPI (not checked).
- [ ] Run the CI workflow once on GitHub; it is written but has never run.

## What goes to main

- Merge `v2` into `main` (fast-forward is not possible; use a merge commit). Tags v1.0.0 and v1.0.1 are untouched, and
  v1.0.1 keeps paper one's DOI 10.5281/zenodo.24347604.
- main will then contain the Cargo workspace (`crates/`), the Python package (`python/cosmosims`), `examples/`,
  `tests/`, `validation/`, `docs/`, `STATUS.md`, `README.md`, `CITATION.cff`, `.zenodo.json` and
  `.github/workflows/ci.yml`.
- Paper one's scripts, chains, CLASS patch, Lean proofs and results are no longer on main. They remain at tag v1.0.1.

## Release notes (draft)

> **cosmosims 2.0.0.** cosmology-sims becomes a general Python package with a Rust core. It provides particle-mesh
> gravity with Zel'dovich or 2LPT starts; the symmetron, chameleon and dilaton fields on the evolving matter density;
> global cosmic strings; scale-dependent modified gravity (Yukawa/MOG weak field, linear f(R)); friends-of-friends
> haloes; Gadget-2 snapshot export; background cosmology (ΛCDM, w0wa, running vacuum); and DESI DR2 BAO, SN Ia and
> compressed-CMB likelihoods with emcee. Experimental: Hu–Sawicki f(R) and nDGP with screening, and halo
> mass-function predictions. Every module has a known-answer test (`STATUS.md`). The core reproduces the code of the
> paper-two runs bitwise, and the likelihoods reproduce v1.0.1's χ² bitwise. Paper one's code remains at tag v1.0.1
> (DOI 10.5281/zenodo.24347604).

## Zenodo release

- [ ] Update `CITATION.cff` (version 2.0.0, date-released) and `.zenodo.json` (description, keywords, related
      identifier "isNewVersionOf" pointing to 10.5281/zenodo.24347604 if the instructor wants the versions linked).
- [ ] Tag `v2.0.0` on main and create the GitHub release with the notes above. The Zenodo–GitHub integration then
      archives it and mints a version DOI; record that DOI in the README and CITATION.cff in a follow-up commit.
- [ ] Do not move or delete v1.0.0 or v1.0.1.
