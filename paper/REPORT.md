# Overnight report: figures, tables and facts for the cosmology-sims software paper

**Setup**
- **Repository:** cosmology-sims at bd3699b (v2.1.2). Every script uses the installed package
  (`import cosmology_sims as cs`, the repo's `.venv`, cosmology-sims 2.1.2). No physics code was changed.
- **Window:** 2026-12-12 00:13 → 08:13 (8 h). Budget and cuts: [BUDGET.md](BUDGET.md).
- **Machine:** MacBook Pro Mac16,7, Apple M4 Pro, 14 cores (10 performance + 4 efficiency), 48 GB RAM, macOS.
- **Load:** the paper-two run (pm_recipe256c.sh) logged ALL DONE at 00:18:40.

  Other jobs of Eli's ran all night and are not mine to stop:
  - bet-models `f81_close_distill.py`, `pytest`, `build_board`;
  - analysis `a128_chain_fills.py` shards (`--until 07:40`).

  The 1-minute load average was 8-30 during the night. Every run records its load average (`out/runs/*.json`).

**Conventions**
- Numbers are mean ± SE over n seeds or repeats unless stated.
- Posterior numbers are mean ± sd of the chain.
- Large outputs (chains, run arrays) are in `paper/out/` (gitignored). The small JSON summaries are in
  `paper/f_results/`.

**Timeline, cuts and slips**

| item | wall | status |
|---|---|---|
| A, B | 00:13-00:45 | done |
| F (8 fits) | 00:18-00:42 | done |
| E (27 runs) | 00:45-01:00 | done |
| C 128³ (15 runs) | 01:00-02:16 | done |
| D (7 runs) | 02:16-02:59 | done |
| G (18 runs) | 02:59-03:20 | done |
| optional C 256³ (9 runs) | 03:20-04:11 | done |
| G COLA-20 512³ (3 runs) | 04:11-04:32 | done |

- All runs finished by 04:32, 3 h 40 min inside the limit. No run failed (every rc = 0).
- **Cut:**
  - C at 256³ for screened f(R) and nDGP (about 10-20 h). C is reported at 128³, with GR, Yukawa and linear f(R) also
    at 256³.
  - PM-200 at 512³ (about 4 h).
- **Not met:** G's "nothing else running" (see G).
- **Slip 1, thread limit (≤ 10 cores):** from about 01:00 to 01:01 a 6-thread budget timing (`t_gr128b`) overlapped
  the first 8-thread C run and a 2-thread E run, about 16 threads for about 1 min.
- **Slip 2, my own bug:** the first Ω_m in `f_likelihood.py` passed ω_bc as ω_c. It was caught, fixed and recomputed
  from the saved chains (`derive`); see F.
- **Slip 3, overlap:** the light figure scripts for Figs 2 and 4 (1 thread, about 20 s) overlapped G's first 64³ runs.

---

## A. FACTS.md

Done; see [FACTS.md](FACTS.md). It covers, with file paths:
- the licence (MIT), docs site, wheel platforms and Python versions;
- the solvers for screened f(R) (Newton + Jacobi-preconditioned CG) and nDGP (Newton + BiCGSTAB with an FFT-Laplacian
  preconditioner). Neither is multigrid;
- the halo finder (FoF), the sampler (emcee after Nelder-Mead), and the CMB (a compressed Gaussian prior on
  θ_*, ω_b, ω_bc);
- the failed and open validation tests.

Found while reading: the STATUS.md "Release" line is stale. It still says PyPI waits for trusted publishing, but 2.1.1
and 2.1.2 are on PyPI. Not edited tonight.

## B. Fig 1, the loop diagram

`fig1_loop.py` → fig1_loop.pdf, .png and .csv. The boxes are model → growth → simulation → observables → fit, with a
dashed return arrow (fit → model). The script asserts that every function named in a box exists in the installed
package. Time: seconds.

## F. Likelihood recovery

**What ran**
- `f_likelihood.py`, through `run_f.sh`: `likelihoods.fit(model, data=..., chain=True, seed=1)` for ΛCDM and w0wa
  (`"cpl"`) on four data combinations, eight emcee chains.
- Chain sizes: 32 walkers × 6000 steps (1000 burn-in) for w0wa; 24 × 3000 (500 burn-in) for ΛCDM.
- Data: DESI DR2 BAO; Pantheon+ (the default SN set); the compressed CMB (θ_*, ω_b, ω_bc), DESI DR2 App. A.
- Wall time: 297-1125 s per chain, 4 at a time on one core each, 00:18 → 00:42.

**Comparison** with DESI DR2 (DESI Collaboration 2025, arXiv:2503.14738). Comparators were read from the arXiv TeX
source:
- table `tab:cosmo_constraints`: posterior means and 68 % intervals;
- table `tab:dchisq`: Δχ²_MAP of w0wa vs ΛCDM.

Ours: Ω_m includes massive neutrinos (Ω_b + Ω_c + Ω_ν,m from the package's Background); Δχ² = χ²_w0wa − χ²_ΛCDM at the
best fits (Nelder-Mead).

| model | data | chain (walkers × steps, burn) | ours: posterior mean ± sd | (N−burn)/τ_max | Δχ² vs ΛCDM (ours, best fit) | published (DESI DR2, arXiv:2503.14738) | published Δχ²_MAP |
|---|---|---|---|---|---|---|---|
| ΛCDM | bao | 24 × 3000, 500 | Ωm 0.2977 ± 0.0084, H0 68.65 ± 0.87 | 60 | — | DESI: Ωm 0.2975 ± 0.0086 | — |
| ΛCDM | bao+sn (Pantheon+) | 24 × 3000, 500 | Ωm 0.3050 ± 0.0078, H0 68.65 ± 0.88 | 45 | — | no ΛCDM DESI+Pantheon+ row in the table | — |
| ΛCDM | bao+cmb (compressed) | 24 × 3000, 500 | Ωm 0.2997 ± 0.0038, H0 68.38 ± 0.30 | 75 | — | no ΛCDM DESI+(θ*,ωb,ωbc) row (DESI+CMB uses the full CMB: Ωm 0.3027 ± 0.0036, H0 68.17 ± 0.28) | — |
| ΛCDM | bao+sn (Pantheon+)+cmb (compressed) | 24 × 3000, 500 | Ωm 0.3011 ± 0.0036, H0 68.28 ± 0.29 | 63 | — | no ΛCDM DESI+CMB+Pantheon+ row in the table | — |
| w0wa | bao | 32 × 6000, 1000 | Ωm 0.3559 ± 0.0285, H0 64.68 ± 2.12, w0 -0.450 ± 0.248, wa -1.764 ± 0.844 | 48 | -4.66 | DESI: Ωm 0.352 +0.041/−0.018, w0 −0.48 +0.35/−0.17, wa < −1.34 | −4.7 |
| w0wa | bao+sn (Pantheon+) | 32 × 6000, 1000 | Ωm 0.3079 ± 0.0122, H0 67.41 ± 1.46, w0 -0.878 ± 0.061, wa -0.340 ± 0.360 | 57 | -5.10 | DESI+Pantheon+: Ωm 0.298 +0.025/−0.011, w0 −0.888 +0.055/−0.064, wa −0.17 ± 0.46 | −4.9 |
| w0wa | bao+cmb (compressed) | 32 × 6000, 1000 | Ωm 0.3483 ± 0.0221, H0 64.03 ± 1.97, w0 -0.478 ± 0.219, wa -1.548 ± 0.632 | 67 | -6.65 | DESI+(θ*,ωb,ωbc)_CMB: Ωm 0.353 ± 0.022, H0 63.7 +1.7/−2.2, w0 −0.43 ± 0.22, wa −1.72 ± 0.64 | −8.0 |
| w0wa | bao+sn (Pantheon+)+cmb (compressed) | 32 × 6000, 1000 | Ωm 0.3107 ± 0.0058, H0 67.44 ± 0.60, w0 -0.853 ± 0.055, wa -0.507 ± 0.215 | 84 | -7.17 | DESI+CMB+Pantheon+ (full CMB, not compressed): Ωm 0.3114 ± 0.0057, H0 67.51 ± 0.59, w0 −0.838 ± 0.055, wa −0.62 +0.22/−0.19 | −10.7 |

**Reading**
- **Where the data are the same, the posterior means agree with DESI DR2 to well within one σ.**
  - BAO alone, ΛCDM: Ω_m 0.2977 ± 0.0084 vs 0.2975 ± 0.0086.
  - w0wa BAO+SN: w0 −0.878 ± 0.061 vs −0.888; wa −0.34 ± 0.36 vs −0.17 ± 0.46; Ω_m 0.308 ± 0.012 vs 0.298.
  - w0wa BAO + compressed CMB: w0 −0.48 ± 0.22 vs −0.43 ± 0.22; wa −1.55 ± 0.63 vs −1.72 ± 0.64; H0 64.0 ± 2.0 vs
    63.7.
  - Δχ² for w0wa vs ΛCDM agrees for BAO (−4.66 vs −4.7) and BAO+SN (−5.10 vs −4.9). It is smaller with the compressed
    CMB: −6.65 vs −8.0.
- **BAO+SN+CMB is not the same data.** DESI's row uses the full Planck+ACT likelihood; ours uses the compressed prior.
  Even so, w0 −0.853 ± 0.055 vs −0.838 ± 0.055, wa −0.51 ± 0.21 vs −0.62 (+0.22 −0.19), and Ω_m 0.3107 vs 0.3114.
  The Δχ² differs (−7.2 vs −10.7), as expected from the different CMB likelihood.
- **ΛCDM with SN, or with the compressed CMB, has no published DESI DR2 row.** No published reference value is given
  for those three ΛCDM rows (none is invented).
- **Caveat on H0 from BAO alone.** `fit` parameterises (h, ω_b, ω_bc) with a flat ω_b prior [0.0206, 0.0239] (the
  range of the CAMB early-universe table). That prior calibrates r_d, so BAO alone returns H0 = 68.6 ± 0.9. DESI quotes
  no H0 for BAO alone (it samples h r_d). The BAO-only and BAO+SN H0 values are therefore prior-driven and should not
  be quoted.
- **Convergence:** (N − burn)/τ_max is 45-84. Two chains are below emcee's guideline of 50: w0wa BAO (48) and ΛCDM
  BAO+SN (45). The MC standard errors of the means are ≤ 4 % of the posterior sd (`f_results/*.json`, `mc_se`).
- **My own error, fixed:** my first derived Ω_m passed ω_bc where the package expects ω_c, so it counted the baryons
  twice. Ω_m was then recomputed from the saved chains (`f_likelihood.py ... derive`). Each JSON carries a note. This
  was a bug in my script, not in the package.

---

## E. Fig 5: P(k) error against step count

**What ran:** `stages/E.txt` through `queue.sh`, then `fig5_steps.py` → fig5_steps.pdf, .png and .csv.
- 27 runs: 128³ particles in a 256 Mpc/h box, z = 0, seeds 1-3.
- The reference is PM-400 from the same seed.
- PM and COLA each at 10, 20, 40 and 80 steps.
- Every run starts from the default Zel'dovich start; COLA and the reference share it (STATUS.md D4).
- Wall time: 00:41 → 01:01 (20 min). Runs used 2 threads (alongside the item F chains), so the wall times below are not
  the timing measurement; that is item G.

| method | steps | max over k ≤ 0.5 of \|P/P_ref − 1\| (mean ± SE, n = 3) | per seed | wall per run (2 threads) |
|---|---|---|---|---|
| PM | 10 | 0.2625 ± 0.0112 | 0.2782, 0.2683, 0.2409 | 6.4 s |
| PM | 20 | 0.0770 ± 0.0071 | 0.0840, 0.0842, 0.0628 | 11.7 s |
| PM | 40 | 0.0153 ± 0.0010 | 0.0162, 0.0165, 0.0133 | 21.9 s |
| PM | 80 | 0.0034 ± 0.0001 | 0.0037, 0.0035, 0.0032 | 40.9 s |
| COLA | 10 | 0.0197 ± 0.0024 | 0.0241, 0.0191, 0.0159 | 6.7 s |
| COLA | 20 | 0.0048 ± 0.0004 | 0.0057, 0.0045, 0.0044 | 12.4 s |
| COLA | 40 | 0.0015 ± 0.0001 | 0.0017, 0.0014, 0.0013 | 22.2 s |
| COLA | 80 | 0.0003 ± 0.0000 | 0.0004, 0.0003, 0.0003 | 47.0 s |

**Reading**
- **COLA reaches 1 % at 20 steps** (0.48 % ± 0.04 %); PM needs between 40 and 80 steps (1.5 % at 40, 0.34 % at 80).
- **At a fixed step count, COLA's error is 6-16× smaller** than PM's (13× at 10 steps, 16× at 20, 10× at 40, 11× at
  80).
- **The reference is itself PM-400**, so the COLA-80 number (0.03 %) measures agreement with PM-400, not with the
  converged answer.
- **The 20-step COLA error (0.48 %) agrees with STATUS.md D4** (0.52 % against a 200-step PM reference at the same
  resolution and box).


## C. Fig 3: modified gravity

**Setup:** `fig3_gravity.py`, runs `stages/C128.txt`. PM-200 at 128³ (cut from 256³, see BUDGET.md), box 256 Mpc/h,
z = 0, seeds 1-3, the same seed for each model as for GR. 8 threads. Wall 01:00-02:16 (76 min, projected 100).

**Models:**
- Yukawa: β = 0.3, μ = 1/20 h/Mpc.
- Linear f(R): linearised Hu-Sawicki, |f_R0| = 1e-5.
- Screened f(R): F5.
- nDGP: r_c H0 = 1.

**P/P_GR at z = 0** (mean ± SE, n = 3 seeds; `fig3_gravity.csv`). The linear column is (D_MG/D_GR)² from `cs.growth`
(z = 49 → 0), computed as a check and not plotted:

| model | k = 0.1 | k = 0.3 | k = 1.0 | linear, k = 0.1 / 0.3 / 1.0 |
|---|---|---|---|---|
| Yukawa | 1.0263 ± 0.0014 | 1.0159 ± 0.0040 | 1.0130 ± 0.0017 | 1.0166 / 1.0019 / 1.0002 |
| linear f(R) | 1.0532 ± 0.0007 | 1.1655 ± 0.0027 | 1.2484 ± 0.0066 | 1.0661 / 1.2173 / 1.4162 |
| screened f(R) F5 | 1.0421 ± 0.0003 | 1.1127 ± 0.0013 | 1.1902 ± 0.0064 | none |
| nDGP r_c H0 = 1 | 1.1417 ± 0.0020 | 1.1688 ± 0.0074 | 1.1878 ± 0.0052 | none (`cs.growth` has no nDGP) |

**Wall time per run (run_to, 8 threads):**
- GR, Yukawa and linear f(R): 51-72 s.
- Screened f(R): 355 / 322 / 303 s.
- nDGP: 1021 / 1193 / 888 s.

The machine was shared, so the load varied.

**Solver statistics** (201 solver calls per run):
- **f(R):** 21 825-23 433 CG iterations in total. The last solve took 4-5 Newton steps and 297-375 CG iterations,
  with residual ≤ 1.3e-14.
- **nDGP:** 4 772-5 743 BiCGSTAB iterations in total. The last solve took 3 Newton steps and 31-36 iterations, with
  residual ≤ 2.5e-16.

**Reading:**
- **Screening works as expected.** Screened F5 stays below linear f(R) at every k, by 3.6 % at k = 0.3 and 5.8 % at
  k = 1.
- **nDGP:** the boost is nearly flat in k, 14-19 %.
- **Simulation vs linear theory:**
  - Linear f(R) sits below its linear-theory ratio at all three k. At k = 0.1 the gap is 1.3 %.
  - Yukawa sits above its linear ratio at k ≥ 0.3.
  - These are nonlinear effects. Nothing here checks them against a published simulation.
- **No published reference values.** I did not find a citable number for these exact settings (box 256, 128³, this
  cosmology), so none is quoted.

**Yukawa sign convention (not a bug, but a reader may trip on it).** The package's Yukawa is
G_eff/G = 1 + β (aμ)²/(k² + (aμ)²) (`crates/gravity/src/mg.rs:4-8`, `modified_gravity.py`). That is Newtonian inside
1/μ and G(1 + β) beyond it, so the boost is on large scales and fades at high k. This is the opposite of the f(R)-like
short-range fifth force a reader might assume from "range 20 Mpc/h". It is documented, and the run matches the
documented form.

**256³ check: GR, Yukawa and linear f(R) only (optional stage, 03:20-04:11, dashed in Fig 3).** The settings are
the same, but each n draws its own initial-condition realisation from the seed. So 128³ and 256³ differ in resolution
*and* in the few large-scale modes.

| model | k = 0.1 | k = 0.3 | k = 1.0 |
|---|---|---|---|
| Yukawa 256³ | 1.0200 ± 0.0005 | 1.0121 ± 0.0012 | 1.0112 ± 0.0015 |
| linear f(R) 256³ | 1.0553 ± 0.0006 | 1.1689 ± 0.0017 | 1.2595 ± 0.0103 |

- **Linear f(R):** 128³ and 256³ agree to ≤ 0.3 % for k ≤ 0.3. At k = 1 they agree to 0.9 % (about 1σ).
- **Above k ≈ 1:** the 128³ curve turns down early, because its Nyquist is 1.57 h/Mpc.
- **Yukawa at k = 0.1:** 128³ gives 1.0263 ± 0.0014 and 256³ gives 1.0200 ± 0.0005, a 0.6 % shift (about 4 SE). The
  256³ value is closer to linear theory (1.0166). I did not separate a resolution effect from the realisation change;
  three seeds in a 256 Mpc/h box are few at k = 0.1. Reported as is.
- **Memory:** the c256_linfr_s2 and s3 runs reported lower peak RSS (1.85 and 1.71 GB, against 2.11 for every other
  256³ PM run). macOS was swapping (5.5 GB of 6 GB swap in use at 04:12) because of other jobs, so the RSS figure there
  is unreliable. Their wall times were also 13-20 % longer.

## D. Fig 2 and Fig 4

### Fig 2 (`fig2_loop.py`): w0 = −0.85, wa = −0.6

**(a) H(z) / H_ΛCDM(z):** `Cosmology.E`, same h, ω_b and ω_c.
- Maximum 1.0158 at z ≈ 0.25.
- Crosses 1 near z ≈ 0.8.
- Minimum 0.9906 at z ≈ 1.75.
- 0.9933 at z = 3.

**(b) f σ8(z):** `cs.growth`, with the same primordial amplitude.
- σ8 for w0wa is 0.81565: the ΛCDM σ8 × D_w0wa(0)/D_ΛCDM(0), with D normalised at z = 50.
- At z = 0: 0.4275 for ΛCDM and 0.4294 for w0wa.
- At z = 0.4: 0.4762 and 0.4739.
- At z = 2: 0.3243 and 0.3297.
- The panel overlays the Gold-2017 compilation (18 points) shipped with the package
  (`likelihoods.fsigma8.gold2017`, Nesseris, Pantazis & Perivolaropoulos 2017, as cited in the package). It is shown,
  not fitted.

**(c) P_w0wa / P_ΛCDM at z = 0:** PM-200, 256³, box 512 Mpc/h, seeds 1-3, with the same seed in both models. 8
threads, 316-319 s per run, peak RSS 2.11 GB. Ratios (mean ± SE, n = 3):

| k [h/Mpc] | P ratio |
|---|---|
| 0.05 | 1.01125 ± 0.00009 |
| 0.1 | 1.01122 ± 0.00018 |
| 0.3 | 1.01395 ± 0.00014 |
| 1.0 | 1.01746 ± 0.00030 |

- On large scales the ratio sits at the linear (σ8 ratio)² = 1.0115 within 0.03 %.
- It rises to a nonlinear peak of about 1.018 near k ≈ 0.8.

**(d) Posterior (w0, wa)** from `fit("cpl", ["bao", "sn"])` (DESI DR2 BAO and Pantheon+):
- Chain: 32 walkers × 6000 steps, burn-in 1000, so 160 000 samples.
- Convergence: τ_max = 88.5 (h), and (N − burn)/τ_max = 56.5 (above 50).
- Monte Carlo SE: 0.0013 on w0 and 0.0077 on wa.
- Result: w0 = −0.878 ± 0.061 and wa = −0.34 ± 0.36 (posterior mean ± sd).
- Contours show 68 % and 95 %.
- The panel (a)-(c) model, (−0.85, −0.6), sits inside the 68 % region. ΛCDM (−1, 0) sits outside the 68 % region but
  inside the 95 % region, near its edge (Δχ² = −5.10 at best fit; see F).

### Fig 4 (`fig4_symmetron.py`): symmetron on the simulated density

**Setup:**
- PM-200, 256³, box 256 Mpc/h, seed 1, then `cs.Symmetron`: L_C = 2 Mpc/h, smoothing R_s = 2 Mpc/h, z* = −0.3, run to
  z = −0.2 (a = 1.2501).
- 8 threads. 657.6 s for the whole run (gravity plus field). Peak RSS 2.68 GB.
- One run, so no SE.

**`measure()` at z = −0.2:**
- broken fraction 0.591;
- 78 domains, 35 after condensing;
- 53 840 wall links (53 284 condensed);
- wall area per volume 0.00318;
- ⟨|χ|⟩ = 0.366;
- 31 void pieces, and the largest piece holds 99.95 % of the broken region.

**Visual check:** the walls sit inside the broken (low-density) region between ± domains, and χ ≈ 0 on the filaments
and nodes of the density slice. The figure was viewed.

## G. Fig 6 and the timing table

**Setup:**
- `fig6_timing.py`, runs `stages/G2.txt`, 02:59-03:20.
- Machine: MacBook Pro Mac16,7, Apple M4 Pro, 14 cores (10 P + 4 E), 48 GB RAM (`sysctl`: 51 539 607 552 bytes),
  macOS (Darwin 25.6.0).
- Threads: 8 (`threads=8`, which sets COSMOLOGY_SIMS_THREADS), run at nice 15.
- One process per run. GR, box 256 Mpc/h, seed 1, z = 0. 3 repeats of the same run.
- Wall time is the `run_to` call. Memory is the process's peak RSS (`getrusage`).

**Not met: "nothing else running".** Eli's other jobs (bet-models, the `a128_chain_fills` shards running until 07:40)
were on the machine the whole night. Load average at the start of each run was 8-9 for G, and 14-20 during the
f(R) / nDGP runs. My figure scripts for Fig 2 and Fig 4 (one thread, about 20 s) also overlapped G's first 64³ runs.
**These timings are from a shared machine and are upper bounds on a quiet one.** The repeat-to-repeat SE is small
(≤ 1.3 % for GR) because the load was steady, not because the machine was idle.

**f(R) and nDGP at 128³:** these are item C's three runs (seeds 1-3, 8 threads, BUDGET.md revision at 01:01), not
3 repeats of one seed. Their SE includes seed-to-seed solver cost.

**Results** (mean ± SE, n = 3; `fig6_timing.csv`):

| config | n | wall [s] | peak RSS [GB] | memory_estimate [GB] | RSS / estimate |
|---|---|---|---|---|---|
| PM-200 | 64 | 4.7 ± 0.2 | 0.064 ± 0.001 | 0.171 | 0.37 |
| PM-200 | 128 | 39.0 ± 0.4 | 0.291 ± 0.000 | 0.322 | 0.90 |
| PM-200 | 256 | 327.7 ± 2.5 | 2.111 ± 0.000 | 1.526 | 1.38 |
| COLA-20 | 64 | 0.6 ± 0.0 | 0.080 ± 0.001 | 0.171 | 0.47 |
| COLA-20 | 128 | 4.6 ± 0.0 | 0.416 ± 0.000 | 0.322 | 1.29 |
| COLA-20 | 256 | 38.9 ± 0.4 | 3.118 ± 0.000 | 1.526 | 2.04 |
| screened f(R) F5, PM-200 | 128 | 326.6 ± 15.2 | 0.414 ± 0.011 | 0.322 | 1.29 |
| nDGP r_c H0 = 1, PM-200 | 128 | 1033.8 ± 88.1 | 0.493 ± 0.000 | 0.322 | 1.53 |

**Scaling:**
- Wall time scales by 8.3× (64 → 128) and 8.4× (128 → 256) for PM-200, close to n³ (8×).
- COLA-20 is 8.4× faster than PM-200 at every n (10× fewer steps, each step dearer).
- At 128³, screened f(R) costs 8.4× PM-200 GR and nDGP costs 26.5×.

**Memory vs `cs.memory_estimate("gravity", n)`** (0.15 GB + 82 n³ bytes, labelled "Linux; macOS may show up to
1.45×"):
- PM-200 RSS sits below the estimate at 64³ and 128³ (the 0.15 GB constant dominates). It is 1.38× at 256³, inside
  the stated macOS allowance.
- COLA-20 (2.04× at 256³) and nDGP (1.53×) exceed that allowance. The estimate has no COLA, f(R) or nDGP kind (see
  "unexpected" below), so a user sizing a COLA run from it would under-provision by about 2× at 256³ on macOS.

**512³:**
- **PM-200 at 512³ was cut** (BUDGET.md: about 80 min a run, × 3).
- **COLA-20 at 512³ ran** (04:11-04:32): wall 412.0 ± 31.7 s and peak RSS 23.29 ± 1.44 GB (n = 3).
  - Per repeat: 474 / 392 / 370 s and 20.41 / 24.72 / 24.73 GB.
  - That is 2.09× `memory_estimate` (11.16 GB), the same ratio as COLA at 256³.
  - Wall time scales by 10.6× from 256³ (n³ would be 8×).
  - The macOS swap in use grew from 5.5 GB to 9.5 GB of 10 GB during this stage, with the other jobs at about 3 GB.
    Repeat 1 is the slow, low-RSS one, consistent with being paged. **The 512³ point is therefore memory-bound on this
    shared 48 GB machine and is the least reliable number in the table.**

---

## Things in the package that behaved unexpectedly

- **`Cosmology.linear_pk(k, z)` uses ΛCDM growth for every model.** `Cosmology.growth(a)` is documented as flat ΛCDM
  growth with Ω_m, and `linear_pk(k, z)` uses it whatever the model. For a w0wa or user-E(a) cosmology,
  `PowerSpectrum.linear()` at z ≠ 0 therefore carries ΛCDM growth, while the simulation and `cs.growth` use the model's
  own ODE. All of tonight's comparisons are at z = 0, where it makes no difference. Worth a docs line or a fix
  (not changed tonight).
- **`fit`'s ω_b box prior calibrates BAO-only H0** (see F).
- **`cs.memory_estimate` has only "gravity" and "symmetron".** COLA (two extra displacement fields), f(R) and nDGP
  (field meshes) have no estimate of their own (see G).
  - Measured on macOS against the "gravity" estimate: COLA-20 is 2.04× at 256³ and 2.09× at 512³. nDGP is 1.53× at
    128³.
  - These exceed the "macOS may show up to 1.45×" note that the estimate prints.
- **The Yukawa form is a long-range enhancement** (G_eff → G(1 + β) beyond 1/μ, Newtonian inside). It is documented in
  `crates/gravity/src/mg.rs`, but "range 20 Mpc/h" in a request reads naturally as the opposite (see C).
