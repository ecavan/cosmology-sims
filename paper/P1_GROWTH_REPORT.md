# Paper-one growth test: running-vacuum linear growth

> **Note (2026-12-12, Part 4):** the posterior numbers in Parts 1-3 come from unseeded chains. The seeded reruns
> in Part 4 supersede them and are what tag v2.1.4 reproduces. The best fits and all χ²/Δχ²/ΔAIC/ΔBIC are
> unchanged.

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

---

# Part 2: the flipped RVM

**Run:** 2026-12-12, on `main` after 0c4a885 plus this change (uncommitted during the fits; version string 2.1.3; no
release).

**Conventions:**
- Every fit: emcee, 32 walkers × 8000 steps, burn 1500, so n = 208 000 samples.
- Posteriors are mean ± sd. Ω_m and S8 are over a random subsample of n = 4000.
- Δ values are model − reference on the same data (negative favours the model). BIC = χ² + k ln N.
- ΛCDM and RVM are reused from Part 1 (same settings, same data).

**Scripts:**
- `p1_growth_fit.py` (now takes fixed parameters) and `run_p1b.sh` (the 10 new fits).
- `p1b_growth_check.py` (step 5 and the velocity check).
- `fig_p1_growth2.py`.
- Outputs are in `p1_results/`, `p1b_growth_check.json` and `p1b_growth_check.csv`.

## P2.1 General homogeneous exchange

  D'' + (2 + dlnH/dlna + ψ) D' − (3/2 Ω_m(a) − 2ψ − ψ' − ψ dlnH/dlna) D = 0,   ψ = dln m/dln a = Ψ/H.

**Code:** `likelihoods/fsigma8.py`:
- `growth_path_psi(E, Ω_m0, m, psi, dpsi, jumps)`;
- `growth_fs8(..., psi=, dpsi=, jumps=)`;
- `psi_from_matter(m)`, which gives ψ and ψ′ by centred differences with steps 1e-5 and 1e-3 in ln a.

The integrator is the same RK4 as before, starting on the growing mode D' = 1 − ψ(a_init).

**Test, constant ν** (m = a^(3ν), ν = 0.01, −0.01, −5e-4): the general path reproduces the `decay_nu` path. With ψ, ψ′
from finite differences of m the largest difference is 1e-10 (mark 1e-8). With ψ = 3ν given directly it is 0.

The finite-difference ψ′ first used the same 1e-5 step as ψ. That gave 1.2e-8 (fail), from round-off in the nested
difference. Hence the larger 1e-3 step.

## P2.2 The switches: jump condition

**The model:** `background::flipped_matter_vacuum`. The matter density goes as a^(−3(1−ν)) for a ≥ a1, a^(−3(1+ν))
for a2 ≤ a < a1, and a^(−3) below a2. So ψ = 3ν, −3ν, 0 in those ranges. With a increasing, ψ jumps by −3ν at a2
and by +6ν at a1.

**Python port of m(a)** (`models.flipped_matter`): with the vacuum density from the same formula, it rebuilds the
Rust background's E² to 4e-16. This is tested to 1e-12.

**Jump condition:**
- Continuity, D' + θ + ψD = 0, with θ and D continuous, gives Δ(D') = −Δψ · D.
- The same follows from integrating the second-order equation across the switch. Its only delta-function term is
  +ψ′D, from −(… − ψ′)D, so ΔD' + Δψ·D = 0.
- H is continuous, and so is dlnH/dlna, because total energy is conserved (ρ̇_tot = −3H(ρ_m + 4/3 ρ_r)). The
  friction term ψD' is finite.
- **My derivation agrees with yours.** It is implemented explicitly: the grid is split at a2 and a1, and D' → D' − Δψ·D
  is applied there.

**Test: tanh switches of width w in ln a converge to the jump solution.** The smooth runs use n = 40 000 steps, the
jump run the likelihood's n = 3000. Maximum error over z = 0, 0.5 and 1:

| ν | w | max \|D_w/D_jump − 1\| | max \|f_w − f_jump\| |
|---|---|---|---|
| 0.029 | 0.08 | 2.7e-4 | 1.2e-2 |
| 0.029 | 0.04 | 4.1e-5 | 8.2e-4 |
| 0.029 | 0.02 | 1.5e-5 | 2.7e-5 |
| 0.029 | 0.01 | 3.6e-6 | 7.6e-6 |
| 0.029 | 0.005 | 8.0e-7 | 1.4e-6 |
| 0.074 | 0.04 | 9.6e-5 | 2.1e-3 |
| 0.074 | 0.02 | 3.6e-5 | 6.6e-5 |
| 0.074 | 0.01 | 8.9e-6 | 1.9e-5 |
| 0.074 | 0.005 | 2.2e-6 | 4.4e-6 |

- The error falls monotonically, roughly as w² below w = 0.04. The final agreement is ≤ 1e-5 (mark 1e-4).
- The test (`test_flipped_jump_is_the_limit_of_smooth_switches`, w = 0.04, 0.02, 0.01) also checks that dropping the
  jump gives an f error above 1e-2, so it can fail.

**Other tests:** at ν = 0 the flipped f σ8 equals ΛCDM's, in both growth options:
- To 1e-8 at n = 30 000.
- To 5e-6 through the likelihood at n = 3000. Splitting the grid moves the integrator's ~9e-7 discretisation error;
  both paths converge to each other, to 2e-9 at n = 30 000.

**Suites:** Python 60 passed, 1 skipped, 1 xfailed (as before, plus 7 new tests). Rust is unchanged since Part 1 (56
passed, 1 ignored).

**Also added:** `fit(..., fixed={...})` holds parameters fixed (used for the switches).

## P2.3 An open modelling question, which changes the flipped result

In homogeneous decay, matter is created uniformly, so the density growth rate f_δ = dlnD/dlna and the velocity growth
rate f_θ = −θ/δ differ:

  f_θ = f_δ + ψ   (from D' + θ + ψD = 0).

- **Redshift-space distortions measure the velocity term**, i.e. f_θ σ8.
- **The likelihood uses f_δ** (`growth_fs8` returns σ8 D'/D(1)). This is the form used for the RVM in Part 1, where
  it hardly matters: |ψ| = 3|ν| ≈ 1.5e-3.
- **For the flipped model it matters:**
  - ψ = +3ν ≈ 0.15 below z1 and −0.15 between the switches.
  - f_δ σ8 jumps at z1 (by about 0.18 at the best fit; visible in the figure), while f_θ σ8 is continuous.
  - Fitting f_δ σ8 pushes σ8 up to compensate.
- **I did not change the likelihood.** Everything in the fits below uses f_δ, as implemented. The f_θ alternative is
  computed only as a check (σ8 re-profiled exactly at each best fit, `p1b_growth_check.py`).
- **This needs your decision** before any f σ8 result for the flipped model is quoted.

## P2.4 Fits

N = 1596 data points without f σ8 and 1614 with it. k is the number of free parameters.

**Convergence:**
- Fixed switches: converged, (N − burn)/τ = 110-138.
- **Free switches: NOT converged**, (N − burn)/τ = 13-14 (τ_max 450-504, in z1 and z2), against a working mark of 50.
  The free-switch posteriors below are therefore not reliable: they sit on the long ridge in (ν, z1, z2) described in
  paper one. Only the best-fit χ² values (Nelder-Mead, 4 restarts) are meaningful there, and those are minima of a
  ridge, not guaranteed global.

### Posteriors (mean ± sd; n = 208 000; Ω_m and S8 over n = 4000)

| fit | growth | ν | z1 | z2 | σ8 | S8 | Ω_m | H0 | (N−b)/τ |
|---|---|---|---|---|---|---|---|---|---|
| ΛCDM, B+S+C | — | — | — | — | — | — | 0.3012 ± 0.0037 | 68.27 ± 0.29 | 178 |
| ΛCDM, +fσ8 | — | — | — | — | 0.760 ± 0.029 | 0.761 ± 0.029 | 0.3012 ± 0.0037 | 68.27 ± 0.29 | 132 |
| w0wa, B+S+C | — | w0 −0.852 ± 0.055, wa −0.51 ± 0.22 | | | — | — | 0.3107 ± 0.0057 | 67.44 ± 0.59 | 101 |
| w0wa, +fσ8 | — | w0 −0.854 ± 0.055, wa −0.50 ± 0.22 | | | 0.755 ± 0.029 | 0.767 ± 0.029 | 0.3102 ± 0.0058 | 67.47 ± 0.59 | 87 |
| RVM, B+S+C | — | 10³ν −0.50 ± 0.33 | | | — | — | 0.2970 ± 0.0046 | 68.76 ± 0.44 | 145 |
| RVM, +fσ8 | homog. | 10³ν −0.51 ± 0.33 | | | 0.762 ± 0.029 | 0.758 ± 0.029 | 0.2969 ± 0.0046 | 68.78 ± 0.43 | 114 |
| flipped fixed, B+S+C | homog. | 0.0882 ± 0.0310 | 1.22 | 2.16 | — | — | 0.3465 ± 0.0176 | 67.97 ± 0.32 | 131 |
| flipped fixed, B+S+C | local | 0.0887 ± 0.0310 | 1.22 | 2.16 | — | — | 0.3465 ± 0.0177 | 67.96 ± 0.32 | 138 |
| flipped fixed, +fσ8 | **homog.** | **0.0514 ± 0.0169** | 1.22 | 2.16 | **0.917 ± 0.070** | **0.959 ± 0.085** | 0.3271 ± 0.0097 | 68.09 ± 0.30 | 110 |
| flipped fixed, +fσ8 | local | 0.0848 ± 0.0308 | 1.22 | 2.16 | 0.759 ± 0.029 | 0.814 ± 0.037 | 0.3444 ± 0.0169 | 67.99 ± 0.31 | 115 |
| flipped free, B+S+C | homog. | 0.055 ± 0.051 * | 2.1 ± 1.0 * | 4.5 ± 2.7 * | — | — | 0.337 ± 0.028 * | 67.85 ± 0.62 | **13** |
| flipped free, B+S+C | local | 0.054 ± 0.049 * | 2.1 ± 1.0 * | 4.4 ± 2.7 * | — | — | 0.337 ± 0.025 * | 67.83 ± 0.58 | **13** |
| flipped free, +fσ8 | homog. | 0.033 ± 0.020 * | 2.5 ± 0.9 * | 5.5 ± 2.5 * | 0.84 ± 0.07 * | 0.88 ± 0.09 * | 0.328 ± 0.018 * | 67.93 ± 0.54 | **14** |
| flipped free, +fσ8 | local | 0.047 ± 0.048 * | 2.2 ± 1.1 * | 4.8 ± 2.8 * | 0.755 ± 0.030 * | 0.79 ± 0.04 * | 0.330 ± 0.024 * | 67.98 ± 0.56 | **13** |

\* not converged. B+S+C = DESI DR2 BAO + Pantheon+ + compressed CMB.

All other parameters (h, ω_b, ω_bc or ω_bc*) are in the JSON files with their Monte Carlo SE. For the converged
fits the MC SE of each mean is ≤ 2 % of its sd.

### Best fits: χ² by data set and comparisons

| fit | growth | best fit | χ²_BAO | χ²_SN | χ²_CMB | χ²_fσ8 | χ² | k | vs ΛCDM Δχ² / ΔAIC / ΔBIC | vs w0wa Δχ² / ΔAIC / ΔBIC |
|---|---|---|---|---|---|---|---|---|---|---|
| ΛCDM, B+S+C | — | | 11.808 | 1389.475 | 1.983 | — | 1403.266 | 3 | 0 | +7.17 / +3.17 / −7.58 |
| w0wa, B+S+C | — | w0 −0.856, wa −0.486 | 9.203 | 1386.368 | 0.528 | — | 1396.098 | 5 | −7.17 / −3.17 / +7.58 | 0 |
| RVM, B+S+C | — | 10³ν −0.50 | 10.680 | 1390.345 | 0.014 | — | 1401.039 | 4 | −2.23 / −0.23 / +5.15 | +4.94 / +2.94 / −2.44 |
| flipped fixed, B+S+C | either | ν 0.0883 | 9.158 | 1386.043 | 0.017 | — | 1395.218 | 4 | −8.05 / −6.05 / −0.67 | −0.88 / −2.88 / −8.26 |
| flipped free, B+S+C | either | ν 0.121, z 1.10, 1.76 | 7.811 | 1385.998 | 0.216 | — | 1394.024 | 6 | −9.24 / −3.24 / +12.88 | −2.07 / −0.07 / +5.30 |
| ΛCDM, +fσ8 | — | σ8 0.759 | 11.739 | 1389.500 | 2.028 | 12.716 | 1415.982 | 4 | 0 | +6.96 / +2.96 / −7.81 |
| w0wa, +fσ8 | — | w0 −0.859, wa −0.481, σ8 0.756 | 9.233 | 1386.328 | 0.541 | 12.915 | 1409.018 | 6 | −6.96 / −2.96 / +7.81 | 0 |
| RVM, +fσ8 | homog. | 10³ν −0.50, σ8 0.762 | 10.643 | 1390.383 | 0.014 | 12.663 | 1413.703 | 5 | −2.28 / −0.28 / +5.11 | +4.69 / +2.69 / −2.70 |
| flipped fixed, +fσ8 | **homog.** | ν 0.0526, σ8 0.917 | 9.401 | 1386.903 | 0.238 | 12.017 | 1408.558 | 5 | −7.43 / −5.43 / −0.04 | −0.46 / −2.46 / −7.85 |
| flipped fixed, +fσ8 | local | ν 0.0842, σ8 0.760 | 9.117 | 1386.115 | 0.006 | 13.267 | 1408.505 | 5 | −7.48 / −5.48 / −0.09 | −0.51 / −2.51 / −7.90 |
| flipped free, +fσ8 | homog. | ν 0.074, z 1.40, 2.33, σ8 0.995 | 8.858 | 1385.949 | 0.245 | 12.240 | 1407.293 | 7 | −8.69 / −2.69 / +13.47 | −1.73 / +0.27 / +5.66 |
| flipped free, +fσ8 | local | ν 0.113, z 1.10, 1.78, σ8 0.756 | 7.992 | 1385.875 | 0.219 | 13.558 | 1407.644 | 7 | −8.34 / −2.34 / +13.82 | −1.38 / +0.63 / +6.01 |

Without f σ8, the two growth options have identical best fits (growth does not enter), as in Part 1.

### Velocity check at the best fits (σ8 re-profiled; f_θ = f_δ + ψ)

| best fit of | f_δ: σ8, χ²_fσ8 (= the fit) | f_θ: σ8, χ²_fσ8 |
|---|---|---|
| flipped fixed, +fσ8, homogeneous | 0.917, 12.017 | 0.708, 12.733 |
| flipped free, +fσ8, homogeneous | 0.995, 12.240 | 0.676, 12.872 |
| RVM, +fσ8, homogeneous | 0.762, 12.663 | 0.764, 12.648 |
| (ΛCDM, for reference) | 0.759, 12.716 | same |

The profile reproduces each fit's own χ²_fσ8 to ≤ 1e-7 (absolute).

### Reading (plainly)

**The growth data do not help the flipped model; at best they are neutral.**
- **Without growth data**, fixed switches beat ΛCDM by Δχ² = −8.05 (one extra parameter; ΔAIC −6.05, ΔBIC −0.67)
  and w0wa by −0.88 (one fewer parameter; ΔAIC −2.88).
- **Adding f σ8 shrinks the gain over ΛCDM** to −7.43 (homogeneous) or −7.48 (local), and the gain over w0wa to
  −0.46 / −0.51. So the 18 points cost the flipped model about 0.6 in χ² relative to ΛCDM, and 0.4 relative to w0wa.
- **χ²_fσ8 by option:**
  - Under **local** growth the flipped best fit has χ²_fσ8 = 13.27, against 12.72 for ΛCDM.
  - Under **homogeneous** growth with f_δ it has 12.02, which is better than ΛCDM. But it gets there only by
    raising σ8 to 0.917 ± 0.070 (S8 0.96 ± 0.08), against 0.76 ± 0.03 for every other model on the same points.
  - With the velocity definition the same best fit gives χ²_fσ8 = 12.73 at σ8 = 0.71, level with ΛCDM.
- **The f σ8 points pull ν down** with homogeneous growth: 0.0882 ± 0.0310 → 0.0514 ± 0.0169, a shift of 1.2σ of the
  data-free posterior. With local growth they barely move it (0.0848 ± 0.0308). Either way ν stays above 0 at ≥ 2.7σ
  with fixed switches, and above the quoted 0.029.
- **Free switches:** the best fits find narrower, earlier windows than (1.22, 2.16) without growth data, (1.10, 1.76)
  with ν = 0.12. They gain −1.2 in χ² for two more parameters: ΔAIC +2.8 and ΔBIC +13.6 against fixed switches. The
  chains did not converge, so their posteriors are not results.
- **RVM (constant ν)** stays at ν ≈ −5e-4 and is behind w0wa by Δχ² = +4.7 to +4.9 in every combination.

## P2.5 The quoted full-likelihood values, without fitting

The quoted values are ν = 0.029, z1 = 1.22, z2 = 2.16 (de Cruz Pérez et al., as quoted in paper one). The background
parameters are not quoted, so h, ω_b and ω_bc* are the BAO + SN + CMB best fit with ν and the switches held:
h = 0.68178, ω_b = 0.022309, ω_bc* = 0.14036, giving Ω_m = 0.3152. Its χ²_B+S+C = 1398.85 (BAO 10.15, SN 1387.89,
CMB 0.82), against 1403.27 for ΛCDM, so Δχ² = −4.41.

**f σ8 against the 18 points, σ8 free** (exact minimum; χ² is quadratic in σ8):

| growth | σ8 | χ²_fσ8 | Δχ²_fσ8 vs ΛCDM (σ8 free, its own B+S+C best fit) |
|---|---|---|---|
| homogeneous, f_δ (the likelihood) | 0.839 | 11.39 | −1.32 |
| homogeneous, f_θ (velocity) | 0.730 | 12.72 | +0.01 |
| local (old) | 0.760 | 12.87 | +0.16 |
| ΛCDM | 0.759 | 12.72 | 0 |

The curves are in `p1b_growth_check.csv`.

At the quoted values the growth data are neutral under the velocity and local definitions. The only gain (−1.3)
comes from the density definition with σ8 = 0.84, so it inherits the open question in P2.3.

## P2.6 Figure

`fig_p1_growth2.pdf`, `.png` and `.csv`.

**Left panel:** f σ8(z) (f = dlnD/dlna) at the best fits to B+S+C+fσ8 of ΛCDM, w0wa, RVM and the flipped RVM (fixed
switches, homogeneous), with the 18 points. The flipped curve's step at z1 = 1.22 is the D' jump. The jump at
z2 = 2.16 is off the plotted range.

**Right panel:** the flipped ν posterior (fixed switches) without f σ8, and with it in both growth options. The
quoted ν = 0.029 is marked.

## P2.7 What was not done

- **No f_θ option in the package.** Adding it, or switching the default, is your call (P2.3).
- **Free-switch chains not extended to convergence.** They would need about 4× more steps (τ ≈ 500 needs ≥ 25 000
  steps after burn-in for N/τ ≥ 50).
- **No generic ψ in Rust `cs.growth`.** The flipped background is not a simulation background (`pm_background` does
  not take it), so the general equation lives in the likelihood integrator only.
- **The no-f σ8 flipped fits were run for both growth options** as asked; they are identical up to emcee's unseeded
  noise, because growth does not enter.

---

# Part 3: velocity growth rate (ruling on P2.3)

**Ruling:** redshift-space distortions measure the velocity growth rate. Under homogeneous exchange the f σ8
likelihood therefore uses f_θ = −θ/δ = f_δ + ψ.

**Run:** 2026-12-12, on `main` after d4dc0c9 plus this change. Version string 2.1.3; no release.

**Conventions:** same as Parts 1-2.
- Every fit: emcee, 32 × 8000, burn 1500, so n = 208 000 samples.
- Posteriors are mean ± sd. Ω_m and S8 are over a random subsample of n = 4000.
- Δ values are model − reference.

## P3.1 Code and tests

**Code:**
- `growth_fs8`, `chi2_fs8` and `fit(..., growth_rate=)` take `growth_rate="velocity" | "density"`. **"velocity" is the
  default.** It returns σ8 D (f_δ + ψ)/D(1): f + 3ν for the RVM (`decay_nu` path), and f + ψ(a) on the general ψ path
  (flipped).
- With ψ = 0 the two rates coincide: ΛCDM, w0wa, `rvm_growth="local"`, and the flipped model's "local" option, where
  ψ does not enter.
- `cs.growth(..., growth_rate=)`: `Growth.f` is still dlnD/dlna. The new `Growth.f_theta` is f + ψ, with ψ = 3ν for
  rvm-homogeneous and 0 otherwise. `Growth.fsigma8` uses the chosen rate (default velocity).
- `likelihoods.fsigma8.growth_rates(...)` returns D, f_δ, f_θ and ψ at any z, with the values on each side of a switch.
- `p1_growth_fit.py` takes `homogeneous:velocity`. Velocity fits get the suffix `_velocity`; the Part 1-2 density
  results keep their names.

**Tests** (`tests/test_growth.py`; full Python suite 64 passed, 1 skipped, 1 xfailed, as before plus 4 new):

| test | mark | result |
|---|---|---|
| f_θ − f_δ = ψ at a_j e^(±1e-7), both switches, ν = 0.029 and 0.074; ψ takes each side's value (0 / −3ν / +3ν) | 1e-10 | pass; max 4e-17 |
| θ is continuous across each switch: D f_θ matches on both sides; D f_δ does not (so the check can fail) | 1e-5; > 0.02 | pass; ≤ 7.7e-8; f_δ jump 0.036-0.30 |
| ψ = 0 gives identical results (ΛCDM; flipped ν = 0, both options; rvm "local"; `cs.growth` local) | bitwise | pass |
| `cs.growth` rvm-homogeneous: f_θ − f = 3ν | 1e-12 | pass |
| density option reproduces the Part 2 χ²_fσ8 at three best fits (rvm; flipped fixed; flipped free) | 1e-8 relative | pass; the velocity default differs by > 1e-3 |

The Rust code is unchanged (56 passed, 1 ignored, from Part 1).

## P3.2 Refits with the velocity rate (with f σ8)

Both chains converged. The Part 2 density results and the reused fits are shown for comparison. N = 1614 points.

| fit | rate | ν | σ8 | S8 | Ω_m | H0 | (N−b)/τ |
|---|---|---|---|---|---|---|---|
| RVM, +fσ8 | **velocity** | 10³ν = −0.51 ± 0.33 | 0.763 ± 0.030 | 0.759 ± 0.029 | 0.2970 ± 0.0046 | 68.77 ± 0.43 | 109 |
| RVM, +fσ8 | density (Part 1) | 10³ν = −0.51 ± 0.33 | 0.762 ± 0.029 | 0.758 ± 0.029 | 0.2969 ± 0.0046 | 68.78 ± 0.43 | 114 |
| flipped fixed, +fσ8 | **velocity** | **0.0871 ± 0.0311** | **0.677 ± 0.038** | **0.726 ± 0.030** | 0.3462 ± 0.0176 | 67.99 ± 0.32 | 113 |
| flipped fixed, +fσ8 | density (Part 2) | 0.0514 ± 0.0169 | 0.917 ± 0.070 | 0.959 ± 0.085 | 0.3271 ± 0.0097 | 68.09 ± 0.30 | 110 |
| flipped fixed, B+S+C (no growth) | — | 0.0882 ± 0.0310 | — | — | 0.3465 ± 0.0176 | 67.97 ± 0.32 | 131 |

Other parameters (mean ± sd):
- **RVM, velocity:** h 0.68766 ± 0.00433; 10² ω_b 2.223 ± 0.015; ω_bc* 0.14132 ± 0.00122.
- **Flipped fixed, velocity:** h 0.67988 ± 0.00322; 10² ω_b 2.222 ± 0.013; ω_bc* 0.14149 ± 0.00089.
- The Monte Carlo SE of each mean is ≤ 2 % of its sd. For example, σ8 has MC SE 5.8e-4 (flipped).

### Best fits

| fit | rate | best fit | χ²_BAO | χ²_SN | χ²_CMB | χ²_fσ8 | χ² | k | vs ΛCDM Δχ² / ΔAIC / ΔBIC | vs w0wa Δχ² / ΔAIC / ΔBIC |
|---|---|---|---|---|---|---|---|---|---|---|
| ΛCDM, +fσ8 | — | σ8 0.759 | 11.739 | 1389.500 | 2.028 | 12.716 | 1415.982 | 4 | 0 | +6.96 / +2.96 / −7.81 |
| w0wa, +fσ8 | — | σ8 0.756 | 9.233 | 1386.328 | 0.541 | 12.915 | 1409.018 | 6 | −6.96 / −2.96 / +7.81 | 0 |
| RVM, +fσ8 | **velocity** | 10³ν −0.51, σ8 0.764 | 10.641 | 1390.386 | 0.013 | 12.648 | 1413.688 | 5 | −2.30 / −0.30 / +5.09 | +4.67 / +2.67 / −2.72 |
| flipped fixed, +fσ8 | **velocity** | ν 0.0880, σ8 0.675 | 9.154 | 1386.053 | 0.013 | 12.742 | 1407.962 | 5 | **−8.02 / −6.02 / −0.63** | **−1.06 / −3.06 / −8.44** |
| flipped fixed, +fσ8 | density (Part 2) | ν 0.0526, σ8 0.917 | 9.401 | 1386.903 | 0.238 | 12.017 | 1408.558 | 5 | −7.43 / −5.43 / −0.04 | −0.46 / −2.46 / −7.85 |
| flipped fixed, B+S+C | — | ν 0.0883 | 9.158 | 1386.043 | 0.017 | — | 1395.218 | 4 | −8.05 / −6.05 / −0.67 | −0.88 / −2.88 / −8.26 |

**Free switches (not rerun, per instruction):** the Part 2 free-switch chains did **not** converge, with
(N − burn)/τ = 13-14 against a mark of 50. Their posteriors are not results, and they were fitted with the density
rate only.

### Reading

**With the velocity rate the growth data are neutral for the flipped model.** They neither rescue it nor cut it down
relative to ΛCDM.
- **ν barely moves:** 0.0882 ± 0.0310 without f σ8, 0.0871 ± 0.0311 with it, a shift of 0.04 sd. The Part 2 pull to
  0.051 came from the density rate.
- **χ²_fσ8 = 12.742,** against 12.716 for ΛCDM, so the model pays 0.03 for the 18 points. It is 0.17 better than
  w0wa's 12.915.
- **The overall gain over ΛCDM is Δχ² = −8.02** (ΔAIC −6.02 for one extra parameter, ΔBIC −0.63). Without growth
  data it was −8.05.
- **Against w0wa** (one fewer parameter): Δχ² −1.06, ΔAIC −3.06, ΔBIC −8.44.
- **What hurts the model is σ8.** To fit the points with velocity growth it needs σ8 = 0.677 ± 0.038
  (S8 = 0.726 ± 0.030), against 0.759 ± 0.029 for ΛCDM on the same points. The model's growth from z ≈ 1.2 to 0 is
  faster (Ω_m = 0.346 today), so the same f σ8 needs a lower σ8. Whether that is a problem depends on the
  CMB-normalised σ8 of this model (P3.3).
- **The RVM is unaffected:** 3|ν| ≈ 1.5e-3. χ²_fσ8 is 12.648 (velocity) against 12.663 (density), and Δχ² vs ΛCDM
  is −2.30.

## P3.3 σ8 preferred by the growth data (no fitting), for comparison with a CMB-normalised value

**Method:** `p1c_sigma8.py`, output in `p1c_sigma8.json`.
- The background is drawn from the flipped fixed-switch posterior **without** growth data (B+S+C), n = 2000 random
  samples. The growth data therefore enter once.
- For each sample the f σ8 likelihood in σ8 is exactly Gaussian, because the model is linear in σ8 and the prior is
  flat. That gives σ8* = gC⁻¹d / gC⁻¹g with sd (gC⁻¹g)^(−1/2).
- The growth-data σ8 is the mixture over the background posterior (50 draws per sample).

| model, rate | σ8 from growth data | of which: statistical sd (mean) | of which: sd of σ8* over the background | S8 = σ8 √(Ω_m/0.3) | Ω_m |
|---|---|---|---|---|---|
| **flipped fixed (1.22, 2.16), velocity** | **0.675 ± 0.038** | 0.026 | 0.028 | **0.725 ± 0.030** | 0.347 ± 0.018 |
| flipped fixed, density (for the record) | 1.09 ± 0.16 | 0.042 | 0.149 | 1.17 ± 0.20 | 0.347 ± 0.018 |
| ΛCDM, reference | 0.759 ± 0.029 | 0.029 | 0.004 | 0.760 ± 0.029 | 0.301 ± 0.004 |

(n = 2000 background samples each.)

**Checks:**
- This agrees with the σ8 posterior of the velocity fit in P3.2, 0.677 ± 0.038, so the background shift caused by
  the growth data is negligible.
- **The flipped σ8 is uncertain mainly because of ν, not the data:** the background spread (0.028) is larger than the
  statistical one (0.026). Higher ν means faster late growth and a lower preferred σ8.

**For your comparison:** a CMB-normalised σ8 for this model above 0.675 + 2 × 0.038 = 0.75 would be in tension with
the growth data at more than 2σ. The value is for you to supply from the paper; I have not looked it up.

## P3.4 Figure

`fig_p1_growth3.pdf`, `.png` and `.csv` (`fig_p1_growth3.py`). The Part 2 figure stays as the record of the density
rate.

**Left panel:**
- Solid: f σ8 with the velocity rate at the velocity-rate best fits of ΛCDM, w0wa, RVM and flipped (fixed switches).
- Dashed: the density rate at the same parameters, for the two models with exchange. The flipped density curve jumps
  at z1 and sits far below the data, because its σ8 = 0.675 is fitted for the velocity rate.
- The 18 points are plotted as published; the fiducial ratios are in the CSV.

**Right panel:** the flipped ν posterior:
- without growth data;
- with f σ8, velocity rate (solid);
- with f σ8, density rate from Part 2 (dashed).

The quoted ν = 0.029 is marked.

---

# Reproducing Parts 1-3

**Code version.** Tag v2.1.4 contains everything the scripts below need. `run_p1.sh` and `run_p1b.sh` pass
`homogeneous:density`, because Parts 1-2 used the density rate and the package default is now velocity.

**What reproduces exactly and what does not:**
- The best fits are deterministic (Nelder-Mead from fixed starts and seeded restarts). Every χ² by data set, every
  Δχ² / ΔAIC / ΔBIC and every best-fit value regenerates exactly.
- The posteriors: from v2.1.4, `fit(seed=…)` also seeds emcee, so the Part 4 seeded chains (`run_p1d.sh`)
  regenerate exactly. The Parts 1-3 chains were unseeded and regenerate only up to Monte Carlo noise (Part 1 §6;
  table T2).
- The deterministic checks (tests, T3-T5, P2.5, P3.3) regenerate exactly.

| table / number in this report | script (in `paper/` unless noted) |
|---|---|
| Part 1 §2 tests; Part 2 P2.1-P2.2 tests; Part 3 P3.1 tests | `tests/test_growth.py` (repo root) |
| Part 1 §2 "size of the difference" (f σ8 ratio, D ratio) | `p1_growth_tables.py`, T3 |
| Part 1 §4 posteriors and best fits (ΛCDM, RVM; both growth options) | `run_p1.sh` → `p1_growth_fit.py` → `p1_results/*.json`; tabulated by `p1_growth_tables.py`, T1 |
| Part 1 §5 figure | `fig_p1_growth.py` |
| Part 1 §6 identical-best-fit / MC-noise comparison | `p1_growth_tables.py`, T2 |
| Part 2 P2.2 tanh convergence table | `p1_growth_tables.py`, T4 |
| Part 2 P2.2 integrator discretisation (9e-7, 2e-9) | `p1_growth_tables.py`, T5 |
| Part 2 P2.4 posteriors and best fits (w0wa, flipped fixed and free, both options), with Δ vs ΛCDM and vs w0wa | `run_p1b.sh` → `p1_growth_fit.py` → `p1_results/*.json`; `p1_growth_tables.py`, T1 |
| Part 2 P2.4 velocity check at the best fits; P2.5 quoted values (ν = 0.029) | `p1b_growth_check.py` → `p1b_growth_check.json`, `.csv` |
| Part 2 P2.6 figure | `fig_p1_growth2.py` |
| Part 3 P3.2 posteriors and best fits (velocity rate) | `run_p1c.sh` → `p1_growth_fit.py` → `p1_results/*_velocity.json`; `p1_growth_tables.py`, T1 |
| Part 3 P3.3 σ8 preferred by the growth data | `p1c_sigma8.py` → `p1c_sigma8.json` |
| Part 3 P3.4 figure | `fig_p1_growth3.py` |
| Paper figure | `fig_p1_growth_paper.py` → `fig_p1_growth_paper.pdf`, `.png`, `.csv` |
| Part 4 seeded reruns (the numbers the paper quotes) | `run_p1d.sh` → `p1_growth_fit.py` → `p1_results/*.json`; comparison with the earlier values `p1d_compare.py` → `p1d_compare.md` |

**Inputs and environment:**
- The chains (`out/chain_p1_*.npy`) are not in git. The figure scripts and T2 need them; rerun the `run_p1*.sh`
  scripts to make them.
- Data: `COSMOLOGY_SIMS_DATA` (the run scripts default to `~/.cache/cosmosims/data`; downloaded on first use).

---

# Part 4: seeded reruns for 2.1.4, the CMB comparison, and the free switches

**Rulings of 2026-12-12 (evening).**

## P4.1 Seeded reruns

- **Fix:** 2.1.4 makes `fit(seed=…)` seed emcee's own generator (STATUS D1g; same seed, identical chain, tested).
- **Rerun:** every chain the paper quotes, seed 1, 32 × 8000, burn 1500, n = 208 000 each (`run_p1d.sh`):
  - ΛCDM, w0wa, RVM and flipped with fixed switches (1.22, 2.16), each on B+S+C and on B+S+C + f σ8 with the
    velocity rate;
  - flipped fixed + f σ8 with the density rate.
- **The seeded values supersede the earlier ones** and are what the tag reproduces. The earlier (unseeded) results
  are kept in `p1_results/unseeded/`. The full comparison, every parameter at the precision quoted, is in
  `p1d_compare.md` (`p1d_compare.py`).

**Best fits did not change.** Every χ² by data set, every χ² total, every ΔAIC and every ΔBIC is identical to the
quoted precision in all 9 fits. Nelder-Mead is deterministic.

**Posteriors move by Monte Carlo noise.**
- 72 of the compared quoted digits changed, all posterior means or sds in their last quoted digit.
- The largest shift is 3.0 MC SE of one chain, which is 2.1σ for the difference of two independent chains, over
  about 60 means.
- (N − burn)/τ is 101-151 for B+S+C and 80-134 with f σ8, all converged (above 50).

Headline quantities (mean ± sd), with any change in a quoted digit flagged:

| fit | quantity | earlier (unseeded) | seeded 2.1.4 | changed? |
|---|---|---|---|---|
| ΛCDM, B+S+C | Ω_m | 0.3012 ± 0.0037 | 0.3012 ± 0.0037 |  |
| ΛCDM, B+S+C | H0 | 68.27 ± 0.29 | 68.27 ± 0.29 |  |
| ΛCDM, +fσ8 | σ8 | 0.759 ± 0.029 | 0.759 ± 0.029 |  |
| ΛCDM, +fσ8 | S8 | 0.761 ± 0.029 | 0.761 ± 0.029 |  |
| ΛCDM, +fσ8 | Ω_m | 0.3012 ± 0.0037 | 0.3012 ± 0.0037 |  |
| ΛCDM, +fσ8 | H0 | 68.27 ± 0.29 | 68.29 ± 0.29 | **yes** |
| w0wa, B+S+C | w0 | -0.852 ± 0.055 | -0.852 ± 0.055 |  |
| w0wa, B+S+C | wa | -0.51 ± 0.22 | -0.51 ± 0.22 |  |
| w0wa, B+S+C | Ω_m | 0.3107 ± 0.0057 | 0.3107 ± 0.0057 |  |
| w0wa, B+S+C | H0 | 67.44 ± 0.59 | 67.43 ± 0.58 | **yes** |
| w0wa, +fσ8 | w0 | -0.854 ± 0.055 | -0.855 ± 0.055 | **yes** |
| w0wa, +fσ8 | wa | -0.50 ± 0.22 | -0.50 ± 0.22 |  |
| w0wa, +fσ8 | σ8 | 0.755 ± 0.029 | 0.755 ± 0.029 |  |
| w0wa, +fσ8 | S8 | 0.767 ± 0.029 | 0.767 ± 0.029 |  |
| w0wa, +fσ8 | Ω_m | 0.3102 ± 0.0058 | 0.3104 ± 0.0057 | **yes** |
| w0wa, +fσ8 | H0 | 67.47 ± 0.59 | 67.47 ± 0.60 | **yes** |
| RVM, B+S+C | 10³ν | -0.50 ± 0.33 | -0.50 ± 0.33 |  |
| RVM, B+S+C | Ω_m | 0.2970 ± 0.0046 | 0.2971 ± 0.0046 | **yes** |
| RVM, B+S+C | H0 | 68.76 ± 0.44 | 68.76 ± 0.44 |  |
| RVM, +fσ8 (velocity) | 10³ν | -0.51 ± 0.33 | -0.52 ± 0.33 | **yes** |
| RVM, +fσ8 (velocity) | σ8 | 0.763 ± 0.030 | 0.764 ± 0.030 | **yes** |
| RVM, +fσ8 (velocity) | S8 | 0.759 ± 0.029 | 0.760 ± 0.029 | **yes** |
| RVM, +fσ8 (velocity) | Ω_m | 0.2970 ± 0.0046 | 0.2968 ± 0.0046 | **yes** |
| RVM, +fσ8 (velocity) | H0 | 68.77 ± 0.43 | 68.78 ± 0.43 | **yes** |
| flipped fixed, B+S+C | ν | 0.0882 ± 0.0310 | 0.0880 ± 0.0313 | **yes** |
| flipped fixed, B+S+C | Ω_m | 0.3465 ± 0.0175 | 0.3466 ± 0.0177 | **yes** |
| flipped fixed, B+S+C | H0 | 67.97 ± 0.32 | 67.97 ± 0.32 |  |
| flipped fixed, +fσ8 (velocity) | ν | 0.0871 ± 0.0311 | 0.0871 ± 0.0308 | **yes** |
| flipped fixed, +fσ8 (velocity) | σ8 | 0.677 ± 0.038 | 0.677 ± 0.038 |  |
| flipped fixed, +fσ8 (velocity) | S8 | 0.726 ± 0.030 | 0.724 ± 0.030 | **yes** |
| flipped fixed, +fσ8 (velocity) | Ω_m | 0.3462 ± 0.0176 | 0.3463 ± 0.0173 | **yes** |
| flipped fixed, +fσ8 (velocity) | H0 | 67.99 ± 0.32 | 67.98 ± 0.32 | **yes** |
| flipped fixed, +fσ8 (density) | ν | 0.0514 ± 0.0169 | 0.0519 ± 0.0172 | **yes** |
| flipped fixed, +fσ8 (density) | σ8 | 0.917 ± 0.070 | 0.920 ± 0.072 | **yes** |
| flipped fixed, +fσ8 (density) | S8 | 0.959 ± 0.085 | 0.959 ± 0.088 | **yes** |
| flipped fixed, +fσ8 (density) | Ω_m | 0.3271 ± 0.0097 | 0.3268 ± 0.0101 | **yes** |
| flipped fixed, +fσ8 (density) | H0 | 68.09 ± 0.30 | 68.09 ± 0.30 |  |

**Main results with seeding:**
- Flipped fixed + f σ8 (velocity): ν = 0.0871 ± 0.0308 and σ8 = 0.677 ± 0.038. S8 moves from 0.726 ± 0.030 to
  0.724 ± 0.030 (S8 is computed on a 4000-sample subsample, which carries more Monte Carlo noise than the chain
  means).
- RVM: 10³ν = −0.52 ± 0.33.
- The growth-data σ8 (`p1c_sigma8.py`, rerun on the seeded B+S+C chain, n = 2000 background samples) is
  0.675 ± 0.039, S8 0.725 ± 0.030 (earlier 0.675 ± 0.038, 0.725 ± 0.030). For ΛCDM it is 0.759 ± 0.029,
  S8 0.760 ± 0.029.
- The Δχ² values stand: flipped fixed + f σ8 (velocity) −8.02 vs ΛCDM and −1.06 vs w0wa; RVM −2.30 vs ΛCDM.

**Figures and derived files regenerated from the seeded results:** `fig_p1_growth_paper`, `fig_p1_growth`,
`fig_p1_growth2`, `fig_p1_growth3`, `p1c_sigma8.json`, `p1b_growth_check.json` and `p1_growth_tables.md`.
`fig_p1_growth.py` now passes the density rate explicitly, because Part 1 used it.

## P4.2 CMB-normalised amplitude vs the growth data (flipped RVM, switches (1.22, 2.16))

From paper one's full Planck chain at these switches (supplied with the ruling): **S8 = 0.776 ± 0.013** with
Ω_m = 0.351 ± 0.017, i.e. σ8 ≈ 0.72.

| | CMB-normalised S8 | growth-data S8 (velocity rate) | difference |
|---|---|---|---|
| flipped RVM (1.22, 2.16) | 0.776 ± 0.013 | 0.725 ± 0.030 (P4.1; the seeded fit gives 0.724 ± 0.030) | 1.6σ (1.5σ in the ruling's rounding) |
| ΛCDM | 0.810 ± 0.008 | 0.760 ± 0.029 | 1.7σ |

The differences are combined in quadrature, (0.776 − 0.725)/√(0.013² + 0.030²) = 1.56.

**Reading:** the growth data sit below the CMB amplitude by about the same amount in both models. The flipped RVM's
gap (1.6σ) is not larger than ΛCDM's (1.7σ), so the growth data do not count against the flipped model on amplitude.
They do not favour it either. No further action (ruling).

## P4.3 Free switches: dropped

Per the ruling, the free-switch flipped chains (Part 2: (N − burn)/τ = 13-14) are dropped and not extended. **The
paper quotes fixed switches (1.22, 2.16) only and states that the free-switch chains did not converge.** The Part 2
free-switch rows stay in this report as a record and are not results.
