# Paper 3, Stage 1: code and the five tests before production

Branch `paper3-stage0` (Stage 1 continues on it). Section 8: stop and report after these tests, before production.

## Code

- Reading A: the package as is (`Cosmology(E=, matter=)`: equal-mass particles, Poisson source x m(a)).
- Reading B: `crates/gravity/src/pm.rs` `Exchange`.
  - Per-particle weights; with none set, the 2.1.4 code path is unchanged.
  - Creation: after each step, ceil(dW) particles of weight dW / ceil(dW) are placed at R3 low-discrepancy points.
    They take the local mass-weighted momentum (B1) or zero momentum (B2).
  - Removal: the same mass is taken from every NGP cell, capped at the cell's mass. The shortfall is taken from
    all particles in proportion to their weight and reported as misplaced mass. Removed matter keeps its velocity
    (ruling 1).
  - The force is recomputed after each change. Python: `Pm.set_exchange(mode, target, massless)`, `Pm.weights()`,
    `Pm.exchange_stats()`.
- Reading C: `mg=` with a scale-independent g(a), on C's own background from `linear.running_g_own`.
- Initial conditions: one fixed-amplitude field for model and twin, rescaled so that delta(a_init) is identical in
  both (the same primordial amplitude). For C from early times (test 5), it is also rescaled by C's linear growth
  from a = 1e-3, i.e. normalised at z ~ 1000 as Bibiano & Croton did.

## Pass marks (fixed 2026-12-14, before any of these tests was run)

| Test | What | Pass mark |
|---|---|---|
| S1a | A, nu = 0: `Cosmology(E=E0, matter=1)` vs `Cosmology(E=E0)`, 64^3, 256 Mpc/h, 50 steps | positions bitwise at z = 0 |
| S1b | C, nu = 0: C's own background with nu = 0, `mg = g(a)` (identically 1) vs `mg=None` | positions bitwise at z = 0 |
| S1c | B1 and B2, nu = 0 (target m = 1) vs the same run without exchange | max rel. diff of P(k) < 1e-6 at z = 0 (proposal: "to round-off") |
| S2 | Large-scale growth vs this branch's ODEs (`paper3/linear.py`). 128^3, 1000 Mpc/h, 200 steps from z = 49, fixed amplitude, sigma8_twin = 0.0811 (linear). Cases: onset nu = 0.05, z_on = 3 (A, B1, B2, C_own) and the flipped P1 best fit (A, B1, B2 with capped removal, C_own). P_model/P_twin over k <= 0.03 h/Mpc (mode-weighted) vs [D_model/D_twin]^2 at fixed primordial amplitude | within 0.5 % at z = 1, 0.5 and 0, for every case |
| S3a | B mass bookkeeping: m_init sum(w) / N0 vs target(a), B1 runs of S2 (onset and flipped) | rel. diff < 1e-6 at z = 2, 1, 0.5, 0 |
| S3b | Injection without gravity: LCDM background, the nu = 0.05 (z_on = 3) creation schedule, massless injected particles, vs the plain LCDM run, 64^3, 256 Mpc/h, 100 steps | first N0 positions and the weighted P(k) bitwise at z = 0 |
| S4 | Zhai et al. 2026 (2606.11368), xi = -0.27, by mass scaling (reading A). 256^3, 256 Mpc/h, PM, z = 49, 200 steps, same phases as the LCDM run. Assumed (not stated in the paper): w = -1, coupling to CDM only, Omega_b h^2 = 0.0224, EH spectra normalised to their sigma8 (IDE 1.0674, LCDM 0.8120). The background reproduces their particle-mass change: m_c(z=inf)/m_c(0) = 1.37 against their "~37 %". FoF b = 0.2, haloes >= 100 particles | (i) P_IDE/P_LCDM > 1 at k <= 0.1 h/Mpc, z = 0 (their large-scale enhancement); (ii) halo deficit: [N_IDE / ST(IDE)] / [N_LCDM / ST(LCDM)] for 2e13 <= M <= 1e15 Msun/h, all haloes in that range counted together, in [0.45, 0.80] (theirs ~0.6 against Despali et al.; the ratio of ratios cancels our 256^3 resolution bias of B2.2) |
| S5a | Bibiano & Croton 2016 background, nu = -0.004: g(z) and E(z) from `linear.running_g_own` vs their implicit Eq. 29, 1/g - 1 + nu ln(1/g - nu) = nu ln(Om0 (1+z)^3 + OL0 - nu), with E^2 = g (Om + OL), OL = OL0 + nu (E^2 - 1) | max rel. diff < 1e-6 for z in [0, 49] |
| S5b | Bibiano & Croton H1 (nu = -0.004), C from early times on its own background, mg = g(a), with no delta G term. Their cosmology: Om 0.3175, Ob 0.049, h 0.6711, ns 0.9624, sigma8_LCDM 0.8344. 256^3, 1024 Mpc/h, z = 49, 200 steps; normalised at z ~ 1000 with the same LCDM phases | P_C/P_LCDM, mode-weighted over k <= 0.2 h/Mpc, z = 0, in [1.10, 1.16] (theirs: "13 %" higher at k <~ 0.2) |
| S6 | (added 2026-12-14, before running; not one of the proposal's five) Momentum-divergence estimator `paper3/stats.py`: theta_pi = div[(1 + delta) v] / (aH). Linear-amplitude runs as S2 (128^3, 1000 Mpc/h, sigma8 = 0.0811): f_theta^sim = -P_{delta theta}/P_{delta delta}, mode-weighted over k <= 0.03 h/Mpc, for the LCDM twin and B1 (onset nu = 0.05, z_on = 3) at z = 0.5 and 0, vs `linear.solve` f_theta (from the run's own start) | within 1 % for each |

Known before running:
- S5b leaves out Bibiano & Croton's delta G/G term (their Eq. 33, a tabulated f(a)), which the proposal's C does not
  have. A miss here may come from that.
- S4 rests on the assumptions listed.
