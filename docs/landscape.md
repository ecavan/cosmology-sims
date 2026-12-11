# Landscape: cosmology-sims and related codes (checked 2026-12-08)

Sources:
- **Repositories:** licence and activity come from the GitHub API (`gh api repos/…`: `license.spdx_id`, `pushed_at`,
  latest release), or the GitLab API for Gadget-4, on 2026-12-08.
- **Physics:** each code's README or paper, linked below.
- **"not found":** the information was looked for and not verified. Nothing here is guessed.

## Summary table

| Code | Language / install | Hardware | Physics (relevant to us) | Licence | Activity |
|---|---|---|---|---|---|
| [CosmoLattice](https://github.com/cosmolattice/cosmolattice) | C++20, CMake; MPI/HDF5/FFTW optional ([README](https://github.com/cosmolattice/cosmolattice)) | laptop serial → OpenMP, CUDA/HIP via Kokkos, MPI ([site](https://cosmolattice.net)) | fully dynamic lattice fields in an expanding universe: scalars, U(1)/SU(2) gauge fields, defects, GWs ([site](https://cosmolattice.net); [v2 paper](https://arxiv.org/abs/2512.15627)). **No matter particles / N-body** | MIT | release v2.0.0 (2026-07-28); push 2026-10-29 |
| [pmwd](https://github.com/eelregit/pmwd) | Python/JAX, `pip install -e .` from a clone (not on PyPI) | GPU-oriented, CPU works ([paper](https://arxiv.org/abs/2211.09958)) | differentiable PM with adjoint, LPT ICs up to 3rd order; no MG, no halo finder found | BSD-3-Clause | no releases; push 2026-06-12 |
| [FastPM](https://github.com/fastpm/fastpm) | C + Lua, make with MPI/GSL/PFFT; conda binaries ([README](https://github.com/fastpm/fastpm)) | MPI, "hundred thousand MPI ranks" (README) | PM/COLA-like with exact linear growth, 2LPT, massive neutrinos ([paper](https://arxiv.org/abs/1603.00476)); FoF; Gadget conversion; no MG in README | GPL-3.0 | no releases; push 2025-03-24 |
| MG-GLAM | not public as far as found ([paper](https://arxiv.org/abs/2110.00328), [twin](https://arxiv.org/abs/2110.00566)) | OpenMP in a node | PM + multigrid, quasi-static f(R), symmetron, coupled quintessence, nDGP, K-mouflage; BDM haloes | not found | not found |
| ECOSMOG | RAMSES additions, Fortran 90 ([paper](https://arxiv.org/abs/1110.1379)); availability not found | MPI | AMR + multigrid, quasi-static Hu–Sawicki f(R) (tested case) | not found | not found |
| ISIS | RAMSES modification ([paper](https://arxiv.org/abs/1307.6748)); availability not found | MPI | symmetron and f(R) with nonlinear multigrid on AMR; **non-static version solves the full time-dependent scalar equation** ([1302.1774](https://arxiv.org/abs/1302.1774), [1504.07142](https://arxiv.org/abs/1504.07142)) | not found | not found |
| [MG-PICOLA](https://github.com/HAWinther/MG-PICOLA-PUBLIC) | C, make + FFTW3/GSL, mpirun ([README](https://github.com/HAWinther/MG-PICOLA-PUBLIC)) | MPI | COLA with scale-dependent 2LPT; f(R), nDGP, JBD, general m(a)/β(a), approximate screening; massive neutrinos; P(k) and RSD on the fly | GPL-2.0 per GitHub (README says GPLv3: inconsistent) | no releases; push 2022-01-12; README points to FML as successor |
| [RAMSES](https://github.com/ramses-organisation/ramses) | Fortran 90 + MPI, make ([docs](https://ramses-organisation.readthedocs.io)) | MPI | AMR gravity, hydro, MHD, RT; clump finder; ICs from MUSIC; MG only in forks | CeCILL v2.0 (README; GitHub: NOASSERTION) | release 2026.05 (2026-05-20); push 2026-12-01 |
| [Gadget-4](https://gitlab.mpcdf.mpg.de/vrs/gadget4) | C++, make + MPI/FFTW/GSL/HDF5 | hybrid MPI + shared memory ([paper](https://arxiv.org/abs/2010.03567)) | TreePM/FMM, SPH, 2LPT ICs, FoF/SUBFIND, merger trees; no MG | GPL-3.0-or-later | no tags; last commit 2026-11-09 |
| [JaxPM](https://github.com/DifferentiableUniverseInitiative/JaxPM) | Python/JAX, `pip install jaxpm` | GPU, multi-GPU via jaxDecomp | differentiable PM, LPT, lensing | MIT | release v0.1.6 (2025-06-29); push 2026-11-02 |
| [FML](https://github.com/HAWinther/FML) | C++17, make + FFTW/GSL (MPI, OpenMP, HDF5, Lua optional) | serial → MPI | PM/COLA with f(R), DGP, symmetron, dilaton, JBD, Galileons, Horndeski, coupled DE (quasi-static; exact multigrid or approximate screening), massive neutrinos, lightcones, halo/void finders, Boltzmann solver; Gadget/RAMSES I/O ([README](https://github.com/HAWinther/FML)) | GPL-3.0 | no GitHub release (tags); push 2026-12-08 |
| [Hi-COLA](https://github.com/Hi-COLACode/Hi-COLA) | Python front (`pip install hicola-frontend`) + C++17 back end from FML; conda `hi-cola` | serial, MPI optional | reduced-Horndeski Lagrangian in, screened fifth force out (Vainshtein, K-mouflage) ([paper](https://arxiv.org/abs/2209.01666)) | GPL-3.0 | release first_release (2023-04-18); push 2026-12-07 |

**Where cosmology-sims sits.**
- Among the public codes found, none evolves a **dynamic** (second order in time) scalar field on an **evolving N-body
  density**. ISIS's non-static version does, but its code is not public, and the other modified-gravity codes are
  quasi-static.
- CosmoLattice is fully dynamic but has no matter particles.
- cosmology-sims' closest neighbours for students and laptops are JaxPM, pmwd (Python, differentiable, GPU) and FML /
  Hi-COLA (broad modified-gravity sets, C++).

## a) What others have that cosmology-sims lacks

Ranked by usefulness to cosmology-sims' audience (laptop users, students, quick tests before cluster runs), with a rough
effort estimate.

| # | Feature | Who has it | Usefulness | Effort |
|---|---|---|---|---|
| 1 | COLA time stepping (accurate large scales in ~10–30 steps) | FastPM, MG-PICOLA, FML, Hi-COLA | high: 5–10× fewer steps on a laptop | medium (kick/drift factors; FastPM's exact-linear-growth variant is simplest) |
| 2 | On-the-fly power spectra, RSD multipoles, lightcones | FastPM, MG-PICOLA, FML | high (quick-test workflow) | low (P(k) exists; RSD/lightcone medium) |
| 3 | Massive neutrinos (linear response) | FastPM, MG-PICOLA, FML | medium–high (standard in current analyses) | medium |
| 4 | Broader modified-gravity catalogue (symmetron, JBD, Galileons, K-mouflage as quasi-static PM solvers) | FML, MG-GLAM, Hi-COLA | medium | medium per model (solvers exist: Newton–CG, Galileon BiCGSTAB) |
| 5 | Differentiable simulation / GPU | pmwd, JaxPM | medium (inference users) | high (a different architecture) |
| 6 | Subhaloes / merger trees | Gadget-4 | low–medium (PM resolution limits it) | high |
| 7 | AMR / tree gravity, hydro | RAMSES, Gadget-4 | low for this audience (that is what the big codes are for) | very high; not a goal |
| 8 | MPI clusters | FastPM, RAMSES, Gadget-4, FML, CosmoLattice | low (cosmology-sims targets one machine) | high |

## b) What cosmology-sims has that each lacks

- **CosmoLattice:** matter particles / PM gravity; fields on an evolving matter density; halo finding; likelihoods.
- **pmwd, JaxPM:**
  - modified gravity (Yukawa/linear f(R), screened Hu–Sawicki, nDGP), scalar fields, cosmic strings;
  - FoF haloes and Gadget export;
  - background cosmology with BAO/SN/CMB likelihoods.
- **FastPM:** modified gravity and scalar fields; likelihoods; a Python API (FastPM is C + Lua).
- **MG-GLAM, ECOSMOG, ISIS:**
  - public availability and a pip-installable package;
  - a dynamic symmetron with measured domain walls (except ISIS's non-public non-static version);
  - cosmic strings; likelihoods.
- **MG-PICOLA, FML, Hi-COLA:**
  - **fully dynamic** scalar fields on the PM density (they are quasi-static);
  - global strings;
  - a Python-first API with a published validation table;
  - BAO/SN/CMB likelihoods.
- **RAMSES, Gadget-4:** modified gravity; laptop-scale install (`maturin develop`, no MPI); scalar fields;
  likelihoods.
- **All of them:** the per-module known-answer table (`STATUS.md`), with fixed pass marks and recorded failures.

## c) Possible upstream contributions

| cosmology-sims piece | Candidate upstream | Maintainer (from their pages) | Contribution policy |
|---|---|---|---|
| Dynamic (non-quasi-static) scalar field on a PM density, with wall/domain measurements | FML ([repo](https://github.com/HAWinther/FML)) | Hans Winther | CONTRIBUTING.md: "Contributions are welcome!"; outside PRs merged |
| Same, as a particle coupling for lattice fields | CosmoLattice ([repo](https://github.com/cosmolattice/cosmolattice)) | Figueroa, Florio, Torrentí et al. | no CONTRIBUTING; merged PRs from core members only: ask first |
| Gadget-2 format-1 writer / FoF on positions | JaxPM ([repo](https://github.com/DifferentiableUniverseInitiative/JaxPM)) | F. Lanusse / Differentiable Universe Initiative | all-contributors; "Contributions of any kind welcome!" |
| Exact linear-response PM deconvolution (`deconv=3`, large-scale growth to 0.13 %) | FastPM ([repo](https://github.com/fastpm/fastpm)) or pmwd ([repo](https://github.com/eelregit/pmwd)) | Yu Feng (rainwoodman); Yin Li | outside PRs merged (FastPM); co-author PRs (pmwd) |

Each would need the maintainer's interest first: open an issue describing the piece and its test before writing a PR.

## d) Proposed v2.1 (max 6 items, each with its known-answer test)

1. **COLA stepping:** a Python option on `Gravity`.
   - Test: with 20 COLA steps, P(k, z = 0) agrees with the 200-step PM run within 1 % for k ≤ 0.5 h/Mpc.
   - Test: in the linear regime, the growth error is below 0.1 % (as for `deconv=3`).
2. **On-the-fly P(k) and lightcone output.**
   - Test: the P(k) saved during the run equals the post-hoc P(k) bitwise.
   - Test: for a lightcone shell, the particle count matches the comoving volume within Poisson errors.
3. **Massive neutrinos, linear response.**
   - Test: the large-scale suppression ΔP/P ≈ −8 f_ν at z = 0, against the linear prediction from CAMB/CLASS for the
     same cosmology, within 1 % for k < 0.1 h/Mpc.
4. **Symmetron as a quasi-static PM force** (alongside the dynamic one).
   - Test: in the quasi-static limit, the dynamic and quasi-static symmetron fields agree within 1 % on a static
     density.
   - Test: the large-scale limit matches the linear G_eff within 2 % (the pattern of B7.1/B8.2).
5. **RSD multipoles on the fly.**
   - Test: the Kaiser limit P₂/P₀ = (4f/3 + 4f²/7)/(1 + 2f/3 + f²/5) within 2 % at k < 0.05 h/Mpc, averaged over seeds.
6. **Upstream contribution of the dynamic scalar-field module** (after the maintainer's agreement).
   - Test: the same B6/B5.4-style known-answer tests pass inside the upstream code.
