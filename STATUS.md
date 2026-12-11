# cosmology-sims v2.0.0: status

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

No `cosmosims.experimental`. Examples 01-13 each write one PNG (`docs/gallery/`).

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

Last full check: a fresh clone of 017c90f (2026-12-09): A1-A7, published ΛCDM, B4.3, B4.4 and S1 all pass; pytest 9
passed. CI (`.github/workflows/ci.yml`: Linux x86_64 and aarch64, macOS Intel and Apple silicon) runs `cargo test`,
pytest and examples 01-03 on every push.

## Open items

- **B6.4: ξ is still rising at the end** of the 512³ string run (0.706 → 0.777 over the last five outputs; the last
  three inside Hiramatsu et al.'s 0.73-1.01). A longer dynamic range is needed (768³ needs about 55 GB here).
- **F6 (|f_R0| = 1e-6) is untested.** In example 12 (64³, 128 Mpc/h) the PM F6 boost is about 3× e-MANTIS at k ~ 1;
  F5 matches in the same figure up to k ~ 0.3. A test of F6 at B7.2's size is a candidate for v2.1.
- **Recorded FAILs** stay recorded with their diagnoses: B2.2, B4.2, B5.3.
- **Release:** tag v2.0.0 (local only) waits for Zenodo; PyPI publishing waits for trusted publishing
  ([docs/release_checklist.md](docs/release_checklist.md)).
- `crates/fields/src/lattice_src.rs`: an untracked scratch copy, excluded locally (`.git/info/exclude`), not part of
  the build.
