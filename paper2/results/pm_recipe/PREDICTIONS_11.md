<!-- Redacted copy: machine names, IP addresses and home paths replaced (7 lines). sha256 of the original: 96111b321d8d738d626853a9e9e29b4e23b8bf72f8ec096dba76189be1f4eb22 -->
# Pre-registered rules for follow-up 11 (instructor 2026-12-13): does linear stability predict condensation and skill?

Committed and pushed **before any eigenvalue is computed on real data**. Analysis only: saved density grids and fields;
no new field runs. Mean ± SE (sample sd / sqrt(n)) with n everywhere. Pod: one new 96-core, 185 GB pod
(pod07) from 12:34 UTC; **hard limit 8 h, ends 20:34 UTC**.

## Operator and solver

- **Operator.** H(a) = -Lap / dx^2 + a^2 mu^2 eps(x, a), mu^2 = 1 / (2 L_C^2). This is the linearisation about chi = 0
  of symm's force (rust/kz3d/src/cosmo.rs force_into: inv dx^2 * lap - a^2 / (2 L_C^2) (eps chi + chi^3)).
  - Lattice units: Hl = -lap7 + V, V = dx^2 a^2 mu^2 eps = a^2 eps / 8 in every setting (dx = L_C / 2); lambda = lambda_l / dx^2.
- **Same stencil as the field solver:** periodic 7-point (sum of the six neighbours - 6 chi), as force_into. New code
  (python/walls/linstab.py hmul) because flood_symm.lowest_local's stencil is the same 7-point one but on a Dirichlet box.
- **Same eps as the field solver**, reused: flood_symm.DensityDumps.eps, the Python copy of Symmetron::eps_into.
  - It is built from symm --dumpdens grids, which are 1 + delta after the R_s smoothing that eps_into uses.
  - 1 + delta is linear in a between grids; eps = clip((a_*/a)^3 (1 + delta) - 1, -1, cap = 30), in f64.
- **Also reused:**
  - flood_symm.measured (condensed region cm) and cond_scan.job (broken and condensed fraction, rms, min eps);
  - chance_baseline.parts / purity / offsets / chance for the exploratory skill.
- **Solver.** scipy block LOBPCG on the whole periodic 256^3 box, with an exact-kinetic FFT preconditioner
  (-lap7 + s)^-1, s = max(0.05, -min V + 0.05). Lattice residual tolerance 1e-6 unless stated.
- **Hubble friction is ignored in the criterion.** The field obeys chi'' + 2 (a'/a) chi' + H chi = 0 (conformal
  time). The friction term only slows growth: a negative eigenvalue of H can be delayed by friction but not prevented
  from condensing. So lambda_0 < 0 is the instability criterion here, and onset by H alone can only come early,
  never late, relative to an exact treatment.

**Tests, all passing before real data** (python/walls/linstab.py --selftest):
1. eps = const: lambda_0 = a^2 mu^2 eps; observed differences 8e-16 and 1e-15 (required 1e-8).
2. Spherical well with a known ground state, to 1%:
   - (a) A square well (R = 20 sites, depth 0.03, n = 128) gives -1.58223e-2 against the continuum level of the
     equal-volume well, -1.58118e-2: 0.07%. A shallower well (R 24, depth 0.01, decay length 20 sites) came out 1.4% low
     because of its periodic images, so the test uses a well whose images are about 11 decay lengths away.
   - (b) A harmonic well c r^2 - 0.05, c = 1e-4: -2.00188e-2 against 3 sqrt(c) - 0.05 = -2.0e-2: 0.09%.
   - The stencil matches an explicit sparse matrix.
3. On one small landscape, agreement with a shift-invert solve to 1e-6. Run after this commit, since it uses real
   data: a 32^3 periodic crop of seed 4's eps from C (r256e) at its measured condensation epoch, the lowest 16
   eigenvalues against scipy eigsh shift-invert on the explicit sparse matrix.

## Landscapes

10 settings, seeds 4-10, one run each (the run with the most saved field epochs):

| setting | L_C | R_s | box | z_star | run (fields + density grids) |
|---|---|---|---|---|---|
| S | 0.5 | 0.5 | 64 | -0.3 | ~/runs_p2/pm256f (fields z 0.25, 0.1, 0, -0.1, -0.2) |
| C | 1 | 1 | 128 | -0.3 | ~/runs_p2/pm256e (z 0.25 ... -0.4, 7 epochs) |
| A | 2 | 2 | 256 | -0.3 | ~/runs_p2/pm256e (7 epochs) |
| L | 4 | 4 | 512 | -0.3 | ~/runs_p2/pm256f (5 epochs) |
| P2a | 1 | 2 | 128 | -0.3 | ~/runs_p2/pm256i/P2a (z 0.25, 0.1, 0, -0.1, -0.112) |
| P2b, P1a, P1b, P3a, P3b | (follow-up 9) | | | | ~/runs_p2/pm256j (follow-up 10: every 0.02 a_star) |

## a. Onset

- **Measured condensation epoch a_m:** the first saved field epoch whose condensed fraction exceeds 0.01. The
  saved-epoch spacing there is d = a_m - (previous saved field epoch). If the first saved epoch is already above 0.01,
  the landscape is **censored**.
- **a_c, by bisection over the saved density grids:**
  - If lambda_0 < 0 at the grid bracket of a_m, bisect over grid indices between the first grid and a_m for the
    adjacent pair with lambda_0 >= 0 then < 0.
  - Otherwise search later grids, up to the last grid, the same way.
  - Then refine within the pair by 6 bisections in a, with eps linear in a between the grids as symm uses it.
  - lambda_0 < 0 already at the first grid: a_c is **before the data** (censored).
  - lambda_0 >= 0 at every grid: **no onset**.
- **Lag** = (a_m - a_c) / d, in saved-epoch spacings.
- **"onset predicted"** if 0 <= lag <= 3 (a_c precedes a_m by at most 3 spacings) in **at least 80% of all
  landscapes analysed**. Censored, no-onset and before-the-data landscapes are in the denominator and count as not
  meeting it. Otherwise **"onset not predicted"**, with the distribution of the lag (per setting and pooled; lag < 0
  means a_c after a_m) and the counts of each exception.

## b. At a_m

- **N_u:** the number of negative eigenvalues among the lowest 64.
  - Solved with block size 8, then 24, then 72 (8 guard vectors), until fewer than all of the block are negative.
  - Reported as ">= 64" if all lowest 64 are negative.
- **v90:** for the lowest mode, the smallest share of all sites that holds 90% of sum psi^2.
- Also: lambda_0 (physical units, (h/Mpc)^2) and the residual norms.

## c. Table, per landscape

Skill and validity at the setting's scored epoch:

| setting | scored epoch (follow-up) | chance CSV |
|---|---|---|
| S | z 0.1 (8) | r256g/chance_S.csv |
| C | z -0.013 (7) | r256g/chance_control.csv |
| A | z -0.117 (7) | r256g/chance_A.csv |
| L | z -0.2 (8) | r256f/chance_L_r256f.csv |
| P2a | z -0.112 (9) | r256i/P2a |
| P2b, P1a, P1b, P3a, P3b | (10, reference) | r256j |

Validity is as in follow-up 7. The table also gives, at a_m: broken fraction, condensed fraction, density rms and
min eps; plus a_c, a_m, d, lag, N_u, v90 and lambda_0.

## "local versus global" (fixed now)

- Setting means:
  - mean skill = mean over valid landscapes at the scored epoch (a setting with no valid landscape is dropped and
    reported);
  - mean v90 = mean over the landscapes with a solve at a_m.
- **"supported"** if, over the settings, the Spearman rank correlation between mean skill and mean v90 is **<= -0.6**
  AND every setting with mean skill < 0.1 has a larger mean v90 than every setting with mean skill > 0.3.
- Otherwise **"not supported"**. Both parts are reported separately.

## Exploratory (labelled as such; no reading)

For C (r256g, z -0.013), A (r256g, z -0.117) and P2a (z -0.112), at the scored epoch with its saved field:
- take the lowest 64 modes there;
- label each site by the negative mode with the largest |psi| at it;
- score that partition as a predicted domain map with chance_baseline's purity and 200-shift chance;
- report it beside the flood recipe's skill for the same landscapes.

## Budget and cuts (time one solve first)

- **Timing:** on one landscape (C seed 4), one lambda_0 solve and one N_u solve (block 72) are timed.
- **Projection:** per landscape = 12 lambda_0 solves + 1 N_u solve; landscapes run concurrently up to the memory limit.
- **Cut rule:** if a + b + c on all 70 landscapes projects beyond 5.5 h, seeds are cut, the same for every setting
  and from the end (keep 4, 5, ...), to the largest m that fits, minimum 3.
  - If m = 3 does not fit, the onset (a) runs on m = 3 and N_u (b) on fewer, stated in BUDGET_11.md before the runs.
  - The exploratory part runs last, only if time remains, and is dropped first.
- **Time guards:** nothing new starts after 19:30 UTC; results are copied off and pushed by 20:15 UTC.
- **Storage:** home is persistent Lustre, so nothing large needs copying off. CSVs go in the repo.

SUMMARY_256k.md contains:
- the tests;
- the per-landscape table;
- the onset reading with the lag distribution;
- N_u and v90 per setting;
- the local-versus-global reading with both parts;
- the exploratory table, labelled.
