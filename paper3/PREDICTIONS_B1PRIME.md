# Paper 3, B1' (B1p): a second discretisation of reading B1 (registered 2026-12-18, before any code change or run)

Branch paper3-b1prime, cut from paper3-stage0 at 950543b. Local Mac work: at most 7 of 14 cores, nice 15, no pods.
paper3/PREDICTIONS.md is not edited. Every number is reported as mean ± SE with n. A failed test is reported as a FAIL;
no mark below is changed after this file is pushed.

## Definition

- **B1 (production):** every step, the created mass (uniform per volume) is put on *new* particles at R3
  low-discrepancy points, split = 4 per unit weight, with the local mass-weighted momentum.
- **B1p (this file):** the particle number is conserved. Every step, the created mass is given to *existing* particles,
  uniformly per volume at the force-mesh resolution: the round-3 `Pm::remove` kernel with the sign reversed. Mesh cell
  c gains r = dW / nm^3 of the weight that TSC attributes to it, so particle i's weight is multiplied by
  1 + r sum_c W_c(x_i) / rho_c (rho_c is the TSC-deposited weight of cell c). Momenta (velocities) are not changed,
  so the Euler equation is unchanged. This is the scheme of Kaeonikhom (Portsmouth thesis 2023, ch. 4): particle mass
  grows at rate Q / rho_local.
- **Empty cells** (rho_c = 0) cannot receive their share r. That mass is given to all particles in proportion to
  their weight, so the total still follows the schedule, and it is summed in the `misplaced` counter (units rho_m0 V)
  with the per-step empty-cell count. It is reported for every run. If the target falls (not the case for nu > 0
  onset), B1p uses the round-3 removal unchanged.
- Implementation: `Exchange` mode 3 in crates/gravity/src/pm.rs. The Python reading is "B1p"; its linear theory is
  B1's ODE (linear.solve(bg, "B1")); the s8 normalisation uses B1's extra_scale computation.

## 1a. Unit tests (Rust, crates/gravity/tests/weights_exchange.rs; marks fixed here)

- U1 `growth_uniform_per_volume_clustered`: the round-3 clustered box (no empty cell), target +5 %. Pass if the
  particle count is unchanged, momenta are bitwise unchanged, |total weight - 1.05 N| < 1e-8 N, misplaced = 0, and the
  added mass field's fundamental Fourier mode is below 2 % of its mean.
- U2 `growth_empty_cells_counted`: the round-3 cap test's box (60 particles in one corner, 4 isolated; many empty
  cells), target +50 %. Pass if total weight is within 1e-6 of the goal, and misplaced equals
  (empty cells) x r x m_init / N0 to 1e-9 relative.
- U3: the four existing exchange tests still pass (B1, B2 and removal untouched).

## 1b. Gate (marks fixed here; 1c and 1d run only if all three pass)

- G1 (nu = 0 null): onset background with nu = 0, n = 64, box 256, 50 steps (stage1_tests S1 settings). B1p's
  positions and P(k) at z = 0 are **bitwise** equal to reading A's on the same background (S1a showed that run is
  bitwise the plain LCDM run through the user-E path).
- G2 (mass schedule): in every B1p run of this file, at every saved epoch,
  |m_init sum(w) / (N0 m(a)) - 1| <= 1e-6.
- G3 (linear limit): B1p, nu = +0.05 onset, fixed amplitude (fa), production settings (256^3, 512 Mpc/h, 200 steps,
  deconv 2), seed 1, both phases. dev(z) = [mode-weighted P_B1p/P_twin over 0 < k <= 0.05 h/Mpc] / ODE - 1, the ODE
  ratio computed as in round3_gate.py with B1's linear growth. Pass if |mean of the two phases' dev| < 0.003 at each
  of z = 2, 1, 0.5, 0. Twins: round 1's twin_onset_fa_s1p/s1m (out/production; pod build). B1's own dev from round 1
  is printed beside it, for reference only.

## 1c. Reading (only if 1b passes)

- Runs: B1p_nu+0.05_fa, seeds 1-2 x phases p, m (n 4). The seed-1 runs are G3's runs (same code and settings).
- Compared with round 1's B1_nu+0.05_fa for the same realisations (out/production). B1's creation-only runs are
  bitwise unchanged by the round-3 removal fix (STAGE4 (a)).
- Measured, per realisation then mean ± SE (n 4): R_lo = mode-weighted P_B1p/P_B1 over 0 < k <= 0.05, and
  R_hi = the same over 0.5 < k <= 1 h/Mpc, both at z = 0.
- Reading: **"same model"** if [mean - 2 SE, mean + 2 SE] lies inside [0.995, 1.005] for both R_lo and R_hi;
  otherwise **"discretisation-dependent"**, with the size and the sign of the departure for each band.

## 1d. Number only (only if 1b passes)

- Runs: B1p_nu+0.05_s8, seed 1, phases p, m (n 2).
- Reported: dev_s8(z) = [mode-weighted P_B1p/P_twin over k <= 0.05] / (extra_scale^2 x fa ODE ratio) - 1 at
  z = 2, 1, 0.5, 0, beside the same number for round 1's B1_nu+0.05_s8 (B1: about -1.2 % at z = 0, STAGE4 (c)-v2).
  No reading.

## Runs and outputs

- Six production jobs (`production.py job`, reading B1p): B1p_nu+0.05_fa_s1p, s1m, s2p, s2m, B1p_nu+0.05_s8_s1p,
  s1m; plus the 64^3 null pair for G1. At most 2 jobs at a time x 3 threads, nice 15.
- result.npz / result.json (about 200 kB each) go to paper3/out/b1prime/. Particle snapshots go to $P3_WORK/b1prime/,
  never to git.
- Scorer: paper3/b1prime_score.py, written before the runs finish and not changed after the first score is printed,
  except for bugs that are reported.
