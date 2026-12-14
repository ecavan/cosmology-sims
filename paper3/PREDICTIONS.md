# Paper 3 predictions, registered before any production run

Status: draft of 2026-12-14. It is committed now and frozen by a commit tagged in this file's history immediately
before the first production run. Every reading that fails will be reported. Numbers come from `paper3/linear.py` and
Stage 0 (`out/stage0_table.csv`) unless marked as a halo-model guess.

Production setup assumed (PROPOSAL.md section 5):
- 256^3 particles, 512 Mpc/h box, 200 steps from z = 49, paired and fixed.
- Twins with the same early matter density and the same phases.
- Couplings: the flipped P1 fit, and nu = ±0.02, ±0.05 with z_on = 3; B for nu > 0 only.

## P1. Linear scales

For each variant and z in {2, 1, 0.5, 0}, P_model/P_twin over k <= 0.05 h/Mpc equals the ODE's [D_model/D_twin]^2
(fixed primordial amplitude, the run's own start) within 1 %. Expected values come from `linear.solve`.

Caveat from S2: B on the onset model was 0.4 to 0.8 % low at z = 0 in the linear test (see STAGE1.md). If that is
not fixed, B is expected near the edge of this mark at z = 0.

## P2. Reading B against A at fixed sigma8 today

**Yes, B1 has less non-linear power than A at fixed sigma8 today.** At fixed sigma8 today, B1's late growth is
faster (f_theta 0.607 against 0.564 at z = 0 for nu = 0.05), so its structure formed later. That gives lower halo
concentrations and less one-halo power. In addition, the mass created since z_on is smooth when it appears: 19 %
of today's mass for nu = 0.05. Halo-model guess for P_B1/P_A at z = 0, k = 0.5 to 1 h/Mpc:
- nu = 0.05: 0.95 to 0.99;
- nu = 0.02: 0.98 to 1.00;
- flipped P1: 0.93 to 0.99.

B2 lies below B1, by about half again of the B1-A gap.

## P3. f_theta - f_delta

**Accepted by ruling 3 (2026-12-14).** **This prediction changes the proposal's framing.** For reading B the continuity equation with uniform creation is
exact at all scales: delta' = -theta_pi - psi delta, with theta_pi = div[(1 + delta) v]/(aH), the statistic of
`stats.py`. Therefore
f_theta_pi - f_delta = psi **identically** at every k, with f_theta_pi = -P_{delta theta_pi}/P_{delta delta} and
f_delta = <delta' delta>/<delta delta>.
- The proposal's "falls towards zero inside haloes" does not apply to this statistic.
- Prediction: within 2 % of psi for k <= k_Nyq/3 at all z, for B1 and B2. Any larger deviation is numerical: injection
  discreteness, or the removal cap in the flipped model.
- For A and C the difference is 0 within 2 % of psi.

f_delta will be measured from closely spaced outputs, (1/2) dlnP/dlna.

The non-trivial non-linear velocity question is therefore a different statistic:
- the volume-weighted velocity divergence, which needs a tessellation or an adaptive estimator and is not in the
  code;
- or the redshift-space multipoles (`cs.rsd_multipoles`, which use mass-weighted particle velocities).

Prediction for the RSD quadrupole-to-monopole ratio, P2/P0 at k <= 0.1 h/Mpc, z = 0.5, in B1 against A at fixed
sigma8 today: higher by about the Kaiser shift. For f_theta 0.809 against 0.762 (nu = 0.05, z = 0.5) that is
+4 to +6 %. It falls towards zero at k >~ 0.3 with Fingers of God.

## P4. Haloes

Fixed primordial amplitude, relative to the twin. These are Sheth-Tormen numbers at each reading's linear sigma8(0),
with Omega_m differences ignored: a rough halo-model guess. Values are n(M) ratios at M = 1e13 / 1e14 / 3e14
Msun/h, z = 0:

| Case | A | B1 | B2 | C_own |
|---|---|---|---|---|
| flipped P1 | 0.93 / 0.72 / 0.55 | 0.86 / 0.53 / 0.31 | 0.83 / 0.47 / 0.25 | 1.00 / 0.99 / 0.98 |
| nu = 0.05 | 0.99 / 0.96 / 0.93 | 0.93 / 0.70 / 0.51 | 0.89 / 0.61 / 0.39 | 0.99 / 0.92 / 0.86 |
| nu = 0.02 | 1.00 / 0.99 / 0.97 | 0.98 / 0.88 / 0.79 | 0.97 / 0.85 / 0.73 | 0.99 / 0.97 / 0.94 |
| nu = -0.05 | 1.00 / 1.03 / 1.06 | n/a | n/a | 1.01 / 1.09 / 1.18 |

- Sign: a deficit for every nu > 0 reading, with B deeper than A.
- Size: within a factor of 1.5 of the deficit (1 - ratio) above, for M >= 100 particles.
- At fixed sigma8 today, the readings' mass functions are predicted to agree within 10 %, with B slightly lower at
  3e14 because of its later formation.

## P5. Misplaced mass (flipped model, B)

Under 1 % of the removed mass in production at sigma8 = 0.811. This rests on the Stage 0 lognormal estimate of
0.05 % at 2 Mpc/h. To be measured.
