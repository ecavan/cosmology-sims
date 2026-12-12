# Paper-one growth test: running-vacuum linear growth

**Run:** 2026-12-12, cosmology-sims `main` after 2.1.3 (270ea05) plus this change, uncommitted during the fits (version
string still 2.1.3; no release). Machine: Apple M4 Pro, 14 cores, shared; each fit on one core at nice 15.

**Conventions:**
- Posterior numbers are mean ± sd of the chain, with n the number of samples.
- The Monte Carlo SE of each mean is in the JSON files (`p1_results/`).
- Δχ² = χ²_RVM − χ²_ΛCDM on the same data, so negative means RVM fits better. ΔAIC and ΔBIC are taken the same way,
  with BIC = χ² + k ln N.

## 1. How rvm growth was computed up to 2.1.3 (the ODE check)

Your reading is right, with two details: the likelihood's background includes radiation, and the two code paths start
the integration differently.

**`cs.growth` (and the simulations' linear limit).** The code is `python/cosmology_sims/growth.py` `_path`, which calls
Rust `growth_path`, then `gravity::mg::linear_growth_path` (`crates/gravity/src/mg.rs`), on the user-background branch:

  D'' + (2 + dlnE/dlna) D' − (3/2) Ω_m m(a)/(a³E²) D = 0   (' = d/dln a), with m(a) = a^(3ν),
  E² = (Ω_m a^(−3(1−ν)) + 1 − Ω_m − ν)/(1 − ν)   (`Cosmology.pm_background`, no radiation).

- dlnE/dlna is a centred finite difference (ε = 1e-5).
- The integrator is RK4 from a_init = 1e-3.
- The start is f = `growth_rate(bg, a_init)`, from the background's own growth table. That table solves the same ODE
  from a = 1e-4 with f = 1.
- In the matter era this equation's growing mode is f ≈ 1 − 1.2ν, not 1 − 3ν. Measured at z = 30: f = 0.98797 for
  ν = 0.01.

**f σ8 likelihood.** The code is `likelihoods/fit.py` `_builtin_model` calling `likelihoods/fsigma8.py`
`growth_fs8`. It solves the same equation by RK4 (3000 steps from a = 1e-3, starting at D = 1, D' = 1), but with:
- E(z) from the package's full background (`Background(model="rvm")`, with photons, N_eff = 3.044 and one 0.06 eV
  neutrino);
- Ω_m0 = Ω_b + Ω_c;
- m(a) = (A a^(3ν) − k Ω_r/a)/Ω_m0, with k = 4ν/(1 + 3ν) and A = Ω_c + Ω_b + kΩ_r. This is the CDM-plus-baryon
  density of that background, in which the vacuum exchanges energy with matter and radiation.

So both paths used D'' + (2 + dlnH/dlna) D' − 3/2 Ω_m m(a)/(a³E²) D = 0, with m = a^(3ν) up to a radiation term in the
likelihood. This is the "local" treatment: the new matter carries the existing density contrast, which is what the
simulations do (each particle's mass ∝ m(a)).

## 2. The homogeneous-decay equation (new default for rvm)

  D'' + (2 + dlnH/dlna + 3ν) D' − (3/2 Ω_m(a) − 6ν − 3ν dlnH/dlna) D = 0,   Ω_m(a) = Ω_m m(a)/(a³E²).

This is the Gómez-Valent & Solà form with the vacuum unperturbed and a matter source Ψ = 3νH. The general equation
δ'' + (2 + dlnH/dlna + Ψ/H) δ' − (3/2 Ω_m(a) − 2Ψ/H − Ψ'/H) δ = 0 reduces to the line above for Ψ = 3νH.

**Where it is implemented:**
- `cs.growth` and `linear_pk`: Rust `linear_growth_path_decay` (mg.rs); the Python argument `decay_nu`.
- f σ8 likelihood: `growth_fs8(..., decay_nu=ν)`.
- Starting point: f = 1 − 3ν, the exact matter-era growing mode of this equation. Without Λ, D ∝ a^(1−3ν) solves it
  identically; I checked the algebra and the residual is 0 at all orders in ν.

**How to select it:**
- `cs.growth(..., rvm_growth="homogeneous" | "local")` and `L.fit(..., rvm_growth=...)`.
- The default for model "rvm" is "homogeneous". `Cosmology.linear_pk` follows the `cs.growth` default.
- "local" is the equation of section 1, unchanged.
- The N-body treatment is not changed. `docs/custom_models.md` and `docs/likelihoods.md` now say that simulations use
  local (mass-proportional) decay and linear growth for rvm uses homogeneous decay by default.

**Approximation in the likelihood.** The likelihood uses Ψ = 3νH as specified. In its background (vacuum density
Ω_vac0 + ν(E² − 1), with radiation) the exact source is 3νH (1 + 4ρ_r/(3ρ_m)). The difference matters only where
radiation is not negligible: at the start (a = 1e-3, ρ_r/ρ_m ≈ 0.3) and well before the f σ8 redshifts (z ≤ 1.4). I
did not quantify it separately.

**Tests** (`tests/test_growth.py`, all pass):

| test | mark | result |
|---|---|---|
| (a) ν = 0 and ν = 1e-10 (the decay branch runs) reproduce ΛCDM D and f, z = 0-2 | 1e-8 | pass |
| (a) f σ8 χ² of rvm at ν = 0 and 1e-10 equals ΛCDM's | 1e-8 relative | pass |
| (b) f → 1 − 3ν at z = 30 and 50 (Ω_Λ negligible), ν = ±0.01 | 1e-3 | pass; measured \|f − (1 − 3ν)\| ≈ 5e-5 at z = 30 |
| (b) the local equation is not 1 − 3ν there (so (b) can fail) | > 0.01 | pass (0.988 vs 0.970 for ν = 0.01) |
| (b) likelihood integrator vs `cs.growth`, same no-radiation background, ν = ±0.01 | 1e-5 | pass; ≤ 5e-7 |
| (c) `rvm_growth="local"` reproduces the 2.1.3 numbers: D, f at z = 0, 0.5, 1, 2 for ν = ±0.01 | 1e-12 | pass |
| (c) local f σ8 χ² at two parameter points equals 2.1.3's (22.119975, 12.715745) | 1e-10 relative | pass |

The 2.1.3 reference numbers in (c) were computed with the 2.1.3 Python code (my edits stashed) on the 2.1.3 build,
before the Rust change.

**Full suite:** Rust 56 passed, 0 failed, 1 ignored (as before). Python 53 passed, 1 skipped, 1 xfailed (as before,
plus the 4 new tests).

**Size of the difference.** For the same σ8 today, f σ8(homogeneous)/f σ8(local) − 1 at z = 0, 0.5, 1 is:

| ν | z = 0 | z = 0.5 | z = 1 | D(0)/D(a = 1e-3), homogeneous/local − 1 |
|---|---|---|---|---|
| −5.05e-4 (the posterior mean) | +0.22 % | +0.09 % | +0.04 % | +0.64 % |
| +1e-3 | −0.43 % | −0.18 % | −0.08 % | −1.25 % |
| −0.01 | +4.3 % | +1.8 % | +0.7 % | +13.4 % |
| +0.01 | −4.3 % | −1.9 % | −0.8 % | −11.9 % |

(Ω_m = 0.297, `cs.growth`.)

## 3. The f σ8 compilation

**"Gold-2017"** (Nesseris, Pantazis & Perivolaropoulos 2017, PRD 96, 023542, arXiv:1703.10538), table
`tab:fs8-data-gold`. It was read from the arXiv source on 2026-12-10 into
`cosmology_sims/data/fsigma8_gold2017.csv`.

- **18 points**, z = 0.02-1.40, from 6dFGS+SNIa, SNIa+IRAS, 2MASS, SDSS velocities,
  SDSS-MGS, 2dFGRS, GAMA (2), SDSS-LRG-200 (2), BOSS-LOWZ, SDSS-CMASS, WiggleZ (3), VIPERS PDR-2 (2) and FastSound.
- **Errors** are independent, except the three WiggleZ points, which use the Blake et al. 2012 covariance.
- **Fiducial-cosmology correction applied**, as in that paper: each model value is multiplied by
  (H d_A)_model/(H d_A)_fiducial at the point's redshift. The fiducial is flat ΛCDM with that point's Ω_m (0.25-0.31,
  per point). Then χ² = V C⁻¹ V with V = f σ8_data − ratio · f σ8_model.
- **Checks:** the package reproduces that paper's ΛCDM χ² (11.8 at their best fit, 22.8 at Planck15; STATUS.md D1b).
- **Not used:** no newer compilation (e.g. DESI DR1 full-shape f σ8). σ8 is a free parameter with a flat prior
  [0.4, 1.3]; it is not tied to the CMB amplitude.

## 4. Fits

**Settings:**
- emcee, 32 walkers × 8000 steps, burn 1500, so n = 208 000 samples each. `fit(seed=1)`.
- Data:
  - DESI DR2 BAO;
  - Pantheon+;
  - the compressed CMB (θ*, ω_b, ω_bc) from DESI DR2 App. A;
  - Gold-2017 f σ8.
- **Derived quantities:**
  - Ω_m = Ω_b + Ω_c + Ω_ν,massive, from the model's background. This is mean ± sd over a random subsample of n = 4000
    samples.
  - S8 = σ8 √(Ω_m/0.3), over the same subsample.
  - H0 = 100h, over all samples.
- Scripts: `p1_growth_fit.py` and `run_p1.sh`. Chains are in `out/` (not in git); JSON files are in `p1_results/`.
- Wall time: 28-33 min without f σ8 and 91-95 min with f σ8, on a machine at load 50-90.

### Posteriors (mean ± sd, n = 208 000; Ω_m and S8 over n = 4000)

| fit | growth | 10³ν | Ω_m | H0 | σ8 | S8 | τ_max | (N − burn)/τ_max |
|---|---|---|---|---|---|---|---|---|
| ΛCDM, BAO+SN+CMB | — | — | 0.3012 ± 0.0037 | 68.27 ± 0.29 | — | — | 36.5 | 178 |
| ΛCDM, BAO+SN+CMB+fσ8 | — | — | 0.3012 ± 0.0037 | 68.27 ± 0.29 | 0.760 ± 0.029 | 0.761 ± 0.029 | 49.2 | 132 |
| RVM, BAO+SN+CMB | homogeneous | −0.504 ± 0.333 | 0.2970 ± 0.0046 | 68.76 ± 0.44 | — | — | 44.8 | 145 |
| RVM, BAO+SN+CMB+fσ8 | **homogeneous** | −0.506 ± 0.334 | 0.2969 ± 0.0046 | 68.78 ± 0.43 | 0.762 ± 0.029 | 0.758 ± 0.029 | 57.3 | 114 |
| RVM, BAO+SN+CMB | local (old) | −0.505 ± 0.332 | 0.2971 ± 0.0045 | 68.75 ± 0.43 | — | — | 47.3 | 138 |
| RVM, BAO+SN+CMB+fσ8 | local (old) | −0.505 ± 0.332 | 0.2971 ± 0.0046 | 68.77 ± 0.43 | 0.763 ± 0.029 | 0.760 ± 0.029 | 55.5 | 117 |

Other parameters:

| fit | growth | h | 10² ω_b | ω_bc (ΛCDM) / ω_bc* (RVM) |
|---|---|---|---|---|
| ΛCDM, BAO+SN+CMB | — | 0.68275 ± 0.00291 | 2.236 ± 0.012 | 0.13975 ± 0.00062 |
| ΛCDM, +fσ8 | — | 0.68275 ± 0.00291 | 2.236 ± 0.012 | 0.13974 ± 0.00062 |
| RVM, BAO+SN+CMB | homogeneous | 0.68757 ± 0.00437 | 2.223 ± 0.015 | 0.14133 ± 0.00121 |
| RVM, +fσ8 | homogeneous | 0.68781 ± 0.00435 | 2.224 ± 0.014 | 0.14131 ± 0.00122 |
| RVM, BAO+SN+CMB | local | 0.68752 ± 0.00432 | 2.224 ± 0.015 | 0.14131 ± 0.00122 |
| RVM, +fσ8 | local | 0.68771 ± 0.00430 | 2.223 ± 0.015 | 0.14131 ± 0.00123 |

The Monte Carlo SE of every mean is ≤ 1.7 % of its sd. For example, ν has MC SE 5.5e-6 against sd 3.3e-4.

### Best-fit χ² by data set, and RVM vs ΛCDM

N = 1596 points without f σ8 and 1614 with it. k = 3 (ΛCDM) or 4 (RVM) parameters, plus σ8 when f σ8 is used.

| fit | growth | best 10³ν | χ²_BAO | χ²_SN | χ²_CMB | χ²_fσ8 | χ² total | Δχ² | ΔAIC | ΔBIC |
|---|---|---|---|---|---|---|---|---|---|---|
| ΛCDM, BAO+SN+CMB | — | — | 11.808 | 1389.475 | 1.983 | — | 1403.266 | | | |
| ΛCDM, +fσ8 | — | — | 11.739 | 1389.500 | 2.028 | 12.716 | 1415.982 | | | |
| RVM, BAO+SN+CMB | homogeneous | −0.50 | 10.680 | 1390.345 | 0.014 | — | 1401.039 | −2.227 | −0.227 | +5.148 |
| RVM, +fσ8 | **homogeneous** | −0.50 | 10.643 | 1390.383 | 0.014 | 12.663 | 1413.703 | **−2.279** | **−0.279** | **+5.107** |
| RVM, BAO+SN+CMB | local | −0.50 | 10.680 | 1390.345 | 0.014 | — | 1401.039 | −2.227 | −0.227 | +5.148 |
| RVM, +fσ8 | local | −0.51 | 10.640 | 1390.387 | 0.013 | 12.640 | 1413.680 | −2.302 | −0.302 | +5.084 |

The best-fit χ² of ΛCDM is the same whichever RVM fit it is compared against, because it is the same deterministic
Nelder-Mead fit.

### Reading

- **The growth data do not move ν.** 10³ν = −0.504 ± 0.333 without f σ8 and −0.506 ± 0.334 with it (homogeneous).
  The shift is 0.006 sd. BAO + SN + CMB fix ν (−1.5σ from 0). At |ν| ≈ 5e-4 the two growth equations differ by
  ≤ 0.22 % in f σ8 (table in section 2). The data errors are 8-35 % of each point.
- **Homogeneous vs local, with f σ8:**
  - χ²_fσ8 at the best fit is 12.663 vs 12.640.
  - Δχ² is −2.279 vs −2.302.
  - ν shifts by 0.003 sd, below the Monte Carlo noise (the MC SE of 10³ν is 0.0055).
  - σ8 is 0.762 ± 0.029 vs 0.763 ± 0.029.
- **RVM vs ΛCDM, all data:**
  - Δχ² = −2.28 for one extra parameter.
  - ΔAIC = −0.28, which is no preference.
  - ΔBIC = +5.1, which favours ΛCDM.
  - Almost all of Δχ² comes from the compressed CMB (−2.01) and BAO (−1.10). SN costs +0.88 and f σ8 gives −0.05.
- **σ8 ≈ 0.76 ± 0.03** comes from the f σ8 points alone. The CMB here is compressed, without an amplitude, so σ8 is
  not tied to the primordial amplitude. Its value matches the Gold-2017 paper's preference for low growth (their
  ΛCDM best fit has σ8 = 0.88 at Ω_m = 0.21, which is a degeneracy, not a contradiction).

## 5. Figure

`fig_p1_growth.pdf`, `.png` and `.csv` (`fig_p1_growth.py`).

**Left panel:** f σ8(z) at the best fits of ΛCDM and RVM (both growth options) to BAO+SN+CMB+fσ8, with the 18
points.
- The points are plotted as published. The likelihood multiplies each model value by that point's fiducial ratio, and
  those ratios are in the CSV (`fid_ratio`).
- The curves use exactly the likelihood's inputs, captured from `fit`'s own call.

**Right panel:** the ν posterior without and with f σ8 (both growth options).

## 6. Unexpected things

- **`fit(seed=…)` does not seed emcee's sampler,** only the starting ball and the best-fit restarts. Two RVM
  BAO+SN+CMB chains that should be identical (growth does not enter without f σ8) differ by Monte Carlo noise: the
  means agree within 1.14 MC SE on every parameter, and the best fits are identical (χ² 1401.0387 both). Not
  changed; seeding `EnsembleSampler` via a `np.random.Generator` would make chains reproducible.
- **`cs.growth` and the likelihood use different backgrounds for rvm.** `cs.growth` has no radiation; the likelihood
  uses the full background with radiation and massive neutrinos. On the same background the two integrators agree to
  ≤ 5e-7 (test (b)). With `Cosmology.E` (with radiation) in the likelihood integrator they differ by up to 3.4e-4 at
  z ≤ 2.
- **The 30-minute repo poll** first looked for `results/pm_recipe/SUMMARY_256d.md` at the repo root. The file is at
  `p2-kibble-zurek/results/pm_recipe/`; fixed in the poll (not part of this repo).
