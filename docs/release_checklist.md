# Releasing v2.0.0: checklist (updated 2026-12-10)

## Done

- [x] Instructor's review of `STATUS.md`; recorded FAILs (B2.2, B4.2, B5.3) kept with their diagnoses.
- [x] Every module in the release passes its tests; `cosmosims.experimental` removed (release policy, docs/history.md).
- [x] Fresh-clone check (017c90f): `cargo test --release` 55 passed / 1 ignored (B5.3), pytest 9, examples 01-13,
      A1-A7, published ΛCDM, B4.3, B4.4, S1.
- [x] `v2` merged into `main` and `main` pushed. Tags v1.0.0 and v1.0.1 untouched (v1.0.1 keeps paper one's DOI
      10.5281/zenodo.24347604).
- [x] `cosmosims` checked on PyPI (2026-12-10): no project of that name (404 on the JSON API and the simple index).
      The name is only reserved by the first upload.
- [ ] CI (`ci.yml`) green on GitHub on main.
- [ ] Wheel workflow (`release.yml`): abi3 wheels for Linux x86_64 / aarch64 and macOS x86_64 / arm64, plus the sdist;
      attached to the GitHub release when it is published; also runnable by hand (build only).
- [ ] Docs site (`docs.yml`, mkdocs-material from `docs/`) on GitHub Pages, linked from the README.
- [x] Local tag `v2.0.0` at the release-cleanup commit 71f4b50 (version 2.0.0; not pushed). Local tag `v2.1.0` at the
      final commit (version 2.1.0; not pushed). Which one is released is the instructor's call.

## Waiting for Eli

- [ ] **Zenodo:** switch on the Zenodo–GitHub integration for this repository.
- [ ] Then: `git push origin v2.0.0` and create the GitHub release from that tag with the notes below
      (`gh release create v2.0.0 --notes-file ...`). Publishing it starts `release.yml` (wheels attached), and Zenodo
      archives it and mints a version DOI.
- [ ] Record that DOI in the README and `CITATION.cff` (follow-up commit). If the versions should be linked, add
      `isNewVersionOf` 10.5281/zenodo.24347604 to `.zenodo.json` before the release.
- [ ] **PyPI (optional):** add a trusted publisher on PyPI for `cosmosims` (repository ecavan/cosmology-sims,
      workflow `release.yml`, environment `pypi`), create the `pypi` environment on GitHub, and set the repository
      variable `PYPI_TRUSTED_PUBLISHING` to `true`. Until then the publish job is skipped.
- [ ] Do not move or delete v1.0.0 or v1.0.1.

## Release notes

> **cosmosims 2.0.0.** cosmology-sims becomes a general Python package with a Rust core: particle-mesh gravity with
> Zel'dovich or 2LPT starts and tabulated / CAMB / CLASS input spectra; the symmetron, chameleon and dilaton on the
> evolving matter density; global cosmic strings; modified gravity (generic Yukawa, linear f(R), screened Hu–Sawicki
> f(R), nDGP with Vainshtein screening); friends-of-friends haloes with Watson 2013 and Sheth–Tormen mass functions;
> Gadget-2 snapshot export; background cosmology (ΛCDM, w0wa, running vacuum); and DESI DR2 BAO, SN Ia and
> compressed-CMB likelihoods with emcee. Every module has a known-answer test (`STATUS.md`); f(R) and nDGP are
> checked against the e-MANTIS and nDGPemu emulators. The core reproduces the paper-two runs bitwise, and the
> likelihoods reproduce v1.0.1's χ² bitwise. Paper one's code remains at tag v1.0.1 (DOI 10.5281/zenodo.24347604).
> AI use: see `docs/ai_disclosure.md`.
