# Paper 3, Stage 0: linear theory

Branch `paper3-stage0` off `main` (c900d67). Code: `paper3/linear.py`; tests: `paper3/test_linear.py`;
tables: `paper3/stage0_tables.py` -> `paper3/out/`.

## Pass marks (fixed 2026-12-14, before any test was run)

| Test | What | Pass mark |
|---|---|---|
| L1 | nu = 0: A, B1, B2, C (both backgrounds) equal the LCDM solution | max rel. diff of D, f_delta, f_theta < 1e-10 |
| L2 | proposal's second-order ODEs (sec. 3.2) for A, B1, B2, integrated as written, vs this module's first-order (delta, theta) system; constant nu = 0.05 from a_init, no switch | max rel. diff of D(z), z in [0, 3], < 1e-6 |
| L3 | constant nu = 0.02 from a_init vs `cs.growth(model="rvm")`: A vs `rvm_growth="local"`, B1 vs `"homogeneous"` | max rel. diff of D(z)/D(0) and f(z), z in [0, 3], < 1e-3 |
| L4 | paper one's flipped best fit (switches 1.22, 2.16, velocity rate) vs the published curve `paper/fig_p1_growth_paper.csv` (both its velocity and its density f sigma8) | max rel. diff over its 403 z in [0, 2] < 1e-3 |
| L6 | (added 2026-12-14 after the user's ruling: B2 falls back to B1 where psi < 0) constant nu = -0.05 from a_init: B2 vs B1 | max rel. diff of D, f_delta, f_theta < 1e-10 |
| L7 | (added 2026-12-14 for Stage 1) `solve(start=(A_INIT, f))` with the default growing mode's f reproduces the default start, onset nu = 0.05, A/B1/B2 | max rel. diff of D < 1e-10 |
| L5 | C's own background, constant nu = 0.05 from a_init: the module (g from the history integral 1/g = 1 + int nu dlnE^2) vs an independent solve_ivp of dE^2/dlna = -3 Om a^-3 g with the algebraic g = 1/(1 + nu ln E^2) | max rel. diff of E(z) and g(z), z in [0, 3], < 1e-6 |

## Test results

Pass marks unchanged since they were fixed. Run on the Mac (`../cosmology-sims/.venv`, package 2.1.4 Python from
this branch, `_core` built from the v2.2-dev checkout, whose growth code is identical to `main`'s: `git diff main
v2.2-dev` touches no growth file).

First runs failed on code bugs, not physics, and the code was fixed. Each failure, in order:
1. L1-L3: `onset(z_on=inf)` raised 0.0 ** negative.
2. L5: 5.9e-6, from linear interpolation of the running-G table.
3. L1: 8.2e-10 > 1e-10, from round-off in the finite-difference dlnE/dlna. A tighter ODE tolerance did not help
   (6.6e-10).
4. L1, C: 0.10, because the running-G table ended at a_init, so the start-up derivative was clamped.
5. L1, C: 1.8e-5, then 5.6e-10, from interpolation and finite differences.

The final code uses the ODE's dense output and closed-form dlnE/dlna for every background except the flipped one,
whose E(z) comes from the package.

| Test | Result |
|---|---|
| L1 | **PASS**: 4.8e-11 (all readings, D, f_delta, f_theta) |
| L2 | **PASS**: A 1.7e-11, B1 1.3e-11, B2 3.9e-11 |
| L3 | **PASS**: A vs "local": D 3.9e-11, f 8.6e-11; B1 vs "homogeneous": D 1.9e-11, f 3.4e-11 |
| L4 | **PASS**: velocity f sigma8 1.09e-6, density f sigma8 1.66e-6 (403 z each), passed on the first run |
| L5 | **PASS**: E 1.0e-13, g 1.6e-14 |

All numbers are deterministic ODE outputs (n = 1, no sampling error) unless marked as posterior.

## Check of the growth equations in section 3.2

**Verdict: none of the three equations is wrong.** I re-derived each from the Newtonian continuity and Euler
equations with a source. The continuity equation is d(rho)/dt + 3H rho + div(rho v)/a = Q + dQ, and the created
matter carries momentum Q u. Results:

- **A** (dQ = Q delta, u = v): delta' = -theta and the Euler equation is unchanged. This gives the proposal's
  equation, and it is the package's `rvm_growth="local"`.
- **B1** (dQ = 0, u = v): delta' = -theta - psi delta, Euler unchanged. Eliminating theta gives the proposal's B1
  term for term. It is identical to paper one's appendix equation, `D'' + (2 + dlnH/dlna + psi) D' - (3/2 Om(a) -
  2 psi - psi' - psi dlnH/dlna) D = 0`, and to `growth_path_psi` in `likelihoods/fsigma8.py`. For constant nu,
  psi = 3 nu and psi' = 0 give `-(3/2 Om - 6 nu - 3 nu dlnE/dlna)`, which is `cs.growth`'s `"homogeneous"`
  equation exactly.
- **B2** (dQ = 0, u = 0): the Euler equation gains the momentum term -(Q/rho)(v - u) = -psi H v, i.e. -psi theta in theta'. Eliminating theta gives the
  proposal's B2 term for term, including the psi^2 in the source.
- f_theta = f_delta + psi holds for B1 and B2. It follows from the continuity equation alone.
- L2 checks the algebra numerically: the proposal's second-order equations, integrated as written, agree with the
  first-order (delta, theta) system to about 1e-11. L3 checks A and B1 against `cs.growth`, and L4 checks B1
  against paper one's published curve.

Points to fix or add before building on the equations:

1. **The psi' term matters a lot at the switches.** psi is piecewise constant, so psi' is a delta function. The
   Euler equation has no delta-function term, so theta stays continuous, and D' must jump by -dpsi D. This holds in
   B1 *and* B2. Paper one and the package impose the jump for B1. Leaving it out changes the flipped model's
   f sigma8 by +10 % at z = 0 to +30 % at z = 1.2, and by -26 to -31 % above z1 (package `growth_fs8` with
   `jumps=()` against `jumps`, paper one best fit). The onset at z_on is a switch too (psi goes from 0 to 3 nu),
   so the constant-nu runs need the same jump. `linear.py` integrates the first-order system, where psi' never
   appears and the jump is automatic.
2. **B2 with nu < 0 is unphysical as stated.** "Created at rest" with Q < 0 means removing mass that carries no
   momentum, so the fluid that remains speeds up: the drag becomes an anti-drag. Matter that is removed should leave
   with its own velocity, which is B1. So B2 is defined only for psi > 0, and in the negative phase it should fall
   back to B1. `linear.py` currently applies the formula as written, and the tables flag this.
3. **Growing mode at early onset.** If the exchange starts early, each reading has its own matter-era growing mode:
   A has f = 1 - 1.2 nu (not 1 - 3 nu), B1 has 1 - 3 nu exactly, and B2 has f = q - 3 nu with q the positive root
   of q (q + 1/2 + 3/2 nu) = 3/2 (1 - nu) (`solve` uses the general form). This does not matter with late onset, where every start is LCDM.
4. **Reading C is defined only for constant nu.** The proposal's G_eff = 1/[1 + nu ln E^2] does not cover the
   flipped model. I used 1/g = 1 + int nu dlnE^2 (from a = 1), which reduces to the proposal's form for constant
   nu. C's own background follows from the Raychaudhuri equation and the Bianchi identity with matter conserved and
   w = -1: dE^2/dlna = -3 Om a^-3 g. Neither has been checked against Bibiano & Croton (Stage 1, test 5). Before
   the onset, G is frozen at g(a_on), not G0, so C changes the early universe. The proposal's C does the same.
5. Section 3.1 is right: the E^2 formula re-derives exactly, and 1100^0.15 = 2.86.
6. **Not done:** I did not read Borges & Wands (2020) or Martinelli et al. (2019). I believe B1 is their "geodesic"
   case (energy transfer along the matter 4-velocity) and B2 the case of transfer along the vacuum's frame (Koyama,
   Maartens & Song 2009), but I have not checked this against the papers.

## Tables (Stage 0, item 2)

`out/stage0_table.csv` has one row per case, reading and z (z = 0, 0.25, 0.5, 0.75, 1, 1.5, 2, 3), with D, f_delta,
f_theta, psi, sigma8(z), f_theta sigma8(z), S8 and the lensing amplitude. Every quantity is given under both
normalisations:

- **fixed today:** sigma8(z=0) = 0.811 for every model.
- **fixed primordial:** the same initial amplitude as the LCDM twin, whose sigma8(0) = 0.811.

The cases:
- (Rerun 2026-12-14 with the user's rulings: B2 falls back to B1 where psi < 0; B readings dropped for constant
nu < 0; a second twin, `LCDM_twin_today`, matched to the model's Omega_m today, with ratio columns `*_over_twin` and
`*_over_twin_today`. C_own is the physical running-G model, built on this paper's extension 1/g = 1 + int nu dlnE^2,
which is not a published form (TODO: compare with Bibiano & Croton, Stage 1 test 5). C_exch_stress is a stress test
only.)

`flipped_P1`: paper one's best fit, B1 with the velocity rate: h = 0.6798, omega_b = 0.02222,
  omega_bc_star = 0.14153, nu = 0.0880, switches 1.22 and 2.16.
- `onset_nu±0.02/0.05_zon3`: constant nu after z_on = 3.

Each case has readings A, B1, B2, C_exch (running G on the exchange background, a phenomenological head-to-head),
C_own (running G on its own background) and LCDM_twin. The twin is flat LCDM with the model's early matter density,
so it has the same initial conditions; for the constant-nu cases its Omega_m is 0.31.

The lensing amplitude is the square root of the linear convergence power for sources at z_s = 1, with the shape of
P(k) ignored. It is given as a ratio to the twin at fixed sigma8 today, so it is a rough S8-like number, not a
likelihood.

Checks:
- B1 at the flipped best fit reproduces the package: f sigma8(0) = 0.4697 at sigma8 = 0.811.
- With sigma8 profiled, the B1 best fit reproduces paper one: sigma8 = 0.6755 and chi2_fs8 = 12.742.

## The three questions (item 3)

**Q1. Do lensing and RSD move in opposite directions between readings?** Not in general. The answer depends on the
pair of readings and on the normalisation, so the "opposite pull" cannot be a premise. Values are f_theta sigma8
at z = 0.5 and the lensing ratio (rerun with ruling 1):

| Pair | Case | Fixed sigma8 today: RSD / lensing | Fixed primordial: RSD / lensing |
|---|---|---|---|
| A -> B1 | flipped P1 | +14 % / +4.1 % (same) | +2.0 % / -6.9 % (**opposite**) |
| A -> B1 | nu = 0.05 | +11 % / +2.0 % (same) | -5.1 % / -12.7 % (same) |
| B1 -> B2 | flipped P1 | -4.6 % / +1.2 % (opposite, small) | -8.0 % / -2.4 % (same) |
| B1 -> B2 | nu = 0.05 | -4.1 % / +0.9 % (opposite, small) | -9.0 % / -4.3 % (same) |
| twin -> B1 | flipped P1 | +11 % / +11 % (same) | -16 % / -16 % (same) |
| twin -> B1 | nu = 0.05 | +10 % / +19 % (same) | -7.6 % / -0.02 % (lensing flat) |
| twin_today -> B1 | flipped P1 | +8.3 % / +0.5 % (lensing flat) | -20 % / -26 % (same) |
| twin_today -> B1 | nu = 0.05 | +6.1 % / +0.2 % (lensing flat) | -15 % / -20 % (same) |
| twin_today -> B1 | nu = 0.02 | +2.4 % / +0.1 % (lensing flat) | -6.4 % / -8.5 % (same) |

The overnight toy's f_theta of 0.54 against 0.52 is borne out in direction (B1 with nu = 0.05: f_theta(0) = 0.607
against 0.522). As suspected, though, sigma8 moves in the same direction at fixed amplitude, so f sigma8 and lensing
move together relative to LCDM.

The cleanest result holds against both twins: **in B1 the lensing amplitude stays at LCDM's while RSD moves.**
- Against the same-early-matter twin at fixed primordial amplitude: lensing within 0.1 % for constant nu =
  ±0.02 and ±0.05.
- Against the same-Omega_m-today twin at fixed sigma8 today: lensing within 0.5 % for every case, including the
  flipped fit, while RSD moves by +2 % to +8 %.

Uniform creation adds smooth matter, which does not lens. Reading A does not do this: at fixed sigma8 today against
twin_today, lensing moves by -0.7 % to -3.4 % and RSD by -1.8 % to -5.0 %, in the same direction. The B1 signature
is "lensing at LCDM, RSD shifted", not two opposite shifts.

**Q2. How far apart are A, B1 and B2 in f sigma8 at z < 1?** Far apart: much more than 1 % and comparable to the
error on a single point. The table gives the maximum over z in [0.02, 1] of |f sigma8_X / f sigma8_Y - 1| at fixed
sigma8 today, with B2 following ruling 1. Posterior values come from 100 draws of paper one's chain (seed 0), as
median [quartiles], n = 100:

| Pair | Posterior | Best fit |
|---|---|---|
| A vs B1 | 12.7 % [8.8, 14.6] | 12.8 % |
| B2 vs B1 | 10.4 % [7.2, 12.0] | 10.5 % |
| A vs B2 | 13.5 % [9.4, 15.6] | |

The Gold-2017 fractional errors at z < 1 are 16 % [13.6, 24.7], n = 17. But with sigma8 free, the readings are
almost degenerate with the amplitude:

| Reading | chi2_fs8 (sigma8 profiled, other parameters at the B1 best fit) | sigma8 |
|---|---|---|
| A | 13.30 | 0.760 |
| B1 | 12.74 | 0.675 |
| B2 | 11.66 | 0.726 |

The difference in chi2 is at most 1.6 across all 18 points. Current RSD data cannot separate the readings, but they
shift the inferred sigma8 by up to 0.085, which is about 2.2 times paper one's error of 0.038.

**Q3. What does reading B do in the negative-nu phase?**
- **Linear theory has no pathology.** Removal raises the density contrast. Between z2 and z1, delta grows by a
  factor of 1.515 in B1 and in B2 (B2 equals B1 there by ruling 1), against 1.396 in A.
- **The non-linear problem is real but small for the flipped best fit.** The phase removes 8.9 % of the mean
  matter density. I estimated how much space that would push negative with a lognormal cell PDF built from linear
  sigma(R), which is crude at sigma > 1; Stage 1 will measure it from the particles. For a 2 Mpc/h mesh cell
  (top-hat R = 1.24 Mpc/h), 0.24 % (at z2) to 2.0 % (at z1) of the volume would go negative. A cap at the local
  density would misplace 0.04 % to 0.5 % of the removed mass, or at most about 0.05 % of all matter. On 4 Mpc/h
  cells these are 0.27 % and 0.05 %.
- **Constant nu < 0 to z = 0 is a different story.** For nu = -0.05 (19 % removed), 28 % of the volume at 2 Mpc/h
  (7 % at R = 5 Mpc/h) would go negative by z = 0, and the cap misplaces 13 % of the removed mass. For nu = -0.02,
  the figures are 11 % and 4 %.
- **Recommendation:**
  - For the flipped model, use option 2: cap removal at the local density and report the misplaced mass. It should
    be well under 1 %, and if Stage 1 finds otherwise, that is a result in itself.
  - For constant nu < 0, use option 3: state that reading B is ill-defined for sustained decay. This is consistent
    with the proposal already running A and C only there.
  - In B2's negative phase, take the removed matter's velocity as the local one, i.e. B1, so there is no anti-drag.
- **The user ruled (2026-12-14) as recommended.** B2 falls back to B1 for psi < 0. The flipped model caps removal at
  the local density and reports the misplaced mass. Constant nu < 0 to today: B is ill-defined and only A and C are
  run.

## Headline (item 4)

The readings do **not** agree to 1 %. In f sigma8 at fixed sigma8 today they differ by 10 to 14 % at z < 1 for
paper one's coupling (posterior medians, n = 100), and in the lensing amplitude by up to 7 %. The "ambiguity does
not matter" outcome is excluded at the linear level.

The headline is narrower than "different predictions". The readings are nearly degenerate with sigma8 in current
RSD data (delta chi2 <= 1.6), and they move the inferred sigma8 and S8 by more than 2 sigma. The paper's case
therefore rests on two things:
- The linear signature that survives both twins: under B1, lensing stays at LCDM's within 0.5 % while f sigma8
  moves by 2 to 8 % (Q1).
- What linear theory cannot give and the simulations can: the shape of the non-linear P(k) ratio at fixed sigma8,
  f_theta - f_delta beyond linear scales, and halo abundances.

## Decisions (user rulings, 2026-12-14)

1. B2 falls back to B1 where psi < 0, which `linear.py` implements and L6 tests. The flipped model caps removal and
   reports the misplaced mass (Stage 1 code). Constant nu < 0 to today: A and C only.
2. C uses this paper's extension 1/g = 1 + int nu dlnE^2. It is labelled as ours, not a published form, with a TODO
   to check it against Bibiano & Croton. C_own is the physical C; C_exch is kept as a labelled stress test only.
3. The primary twin has the same early matter density (the same initial conditions). The secondary twin matches each
   model's Omega_m today. Both are reported.
