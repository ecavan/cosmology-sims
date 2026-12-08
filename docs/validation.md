# Validation

`STATUS.md` (repository root) lists every test, its pass mark, the result, wall time and peak memory. The pass marks
were fixed before the tests were run.

- `cargo test --release`: physics tests of the crates (lattice thresholds, symmetron wall profile and energy,
  PM plane wave and linear growth, checkpoint resume bit for bit).
- `validation/v2/`: the v2 equivalence tests. A2 checks the background against cosmo-bg; A3 and A4 check PM and
  symm against kz3d bitwise; A5 checks the linear field against make_density.py; A6 checks the likelihoods
  against v1.0.1.
- `validation/compare_reference.py`: distances against astropy and CLASS.
- `validation/reproduce_published_lcdm.py`: the published DESI DR2 and Pantheon+ ΛCDM posteriors.
