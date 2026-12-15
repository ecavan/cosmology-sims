# Paper 3, Stage 1: code and the five tests before production

Branch `paper3-stage0` (Stage 1 continues on it). Section 8: stop and report after these tests, before production.

## Code

- Reading A: the package as is (`Cosmology(E=, matter=)`: equal-mass particles, Poisson source x m(a)).
- Reading B: `crates/gravity/src/pm.rs` `Exchange`.
  - Per-particle weights; with none set, the 2.1.4 code path is unchanged.
  - Creation: after each step, ceil(dW) particles of weight dW / ceil(dW) are placed at R3 low-discrepancy points.
    They take the local mass-weighted momentum (B1) or zero momentum (B2).
  - Removal (second version, after S2 failed with the first): each particle loses the fraction r / rho_s(x_i),
    with rho_s the TSC-smoothed weight density at the particle, capped at 1. The shortfall is taken from all
    particles in proportion to their weight and reported as misplaced mass. Removed matter keeps its velocity
    (ruling 1). The first version took the same mass from every NGP cell; it followed particle discreteness
    (see S2 below).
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

## Results (2026-12-14)

Raw outputs: `paper3/out/stage1_*.json` and `.log`. "dev" is sim / ODE - 1. Every S2/S6 number is a single
realisation (seed 0, 128^3, 1000 Mpc/h); the ratio to the twin with the same phases cancels most cosmic variance,
so no SE is quoted for them. Halo counts carry Poisson SEs.

Summary: S1, S3, S5a, S6 pass. S2 passes for 7 of 8 cases; onset B1 fails. S4 (ii) and S5b fail.

| Test | Result | Mark | Verdict |
|---|---|---|---|
| S1a | positions identical (max dx = 0) | bitwise | PASS |
| S1b | positions identical; g - 1 = 0 | bitwise | PASS (second run; see below) |
| S1c B1, B2 | P(k) identical, positions identical | < 1e-6 | PASS |
| S3b | first N0 positions and weighted P(k) identical; 60614 particles injected; intended weight 322737.121 = expected | bitwise | PASS |
| S5a | max rel. diff g 6.4e-15, E 1.2e-14 | < 1e-6 | PASS |
| S3a onset B1 | max \|rel. dev\| 6.8e-11; 484783 injected; misplaced 0 (no removal) | < 1e-6 | PASS |
| S3a flipped B1 | max \|rel. dev\| 8.0e-11; 444529 injected; misplaced 0 | < 1e-6 | PASS |
| S6 LCDM twin | f_theta dev +0.14 % (z = 0.5), +0.11 % (z = 0) | 1 % | PASS |
| S6 B1 onset | f_theta dev -0.27 % (z = 0.5), -0.82 % (z = 0) | 1 % | PASS |

S2 (P ratio to the twin over k <= 0.03 h/Mpc vs [D/D_twin]^2; dev at z = 1 / 0.5 / 0):

| Case | dev z = 1 | z = 0.5 | z = 0 | Verdict |
|---|---|---|---|---|
| onset A | +0.004 % | +0.004 % | +0.002 % | PASS |
| onset B1 | -0.11 % | -0.35 % | **-0.76 %** | **FAIL** |
| onset B2 | +0.03 % | -0.14 % | -0.44 % | PASS |
| onset C | +0.004 % | +0.005 % | +0.006 % | PASS |
| flipped A | +0.005 % | +0.006 % | +0.007 % | PASS |
| flipped B1 | +0.11 % | -0.12 % | -0.25 % | PASS (second run) |
| flipped B2 | +0.17 % | +0.09 % | +0.09 % | PASS (second run) |
| flipped C | -0.001 % | +0.000 % | +0.001 % | PASS |

S4: (i) P_IDE/P_LCDM = 2.53, 2.11, 2.10, 1.93 in the four bins at k <= 0.1 h/Mpc: PASS. (ii) N_IDE = 2698 vs
ST 2737; N_LCDM = 3885 vs ST 3672; ratio of ratios 0.93 +- 0.02 (Poisson): **FAIL** (mark [0.45, 0.80]).
Particle-mass change m_c(early)/m_c(0) = 1.370, as theirs.

S5b: P_C/P_LCDM over k <= 0.2 h/Mpc at z = 0 = 1.043: **FAIL** (mark [1.10, 1.16]). Our linear C without
delta G predicts 1.067 for the same normalisation.

### Failures and what was done (none of the marks was changed)

1. S1b, first run: NaN positions. C's background was built only for 9e-4 < a <= 1, but the core's growth table
   spans 1e-4 to 4. Fixed by extending the background to 5e-5 < a < 4.5 (the forward part uses nu(1)). Rerun:
   bitwise. A range bug in my code, not in the physics.
2. S2 flipped B1 and B2, first run: +60 to +80 % off. Removal took the same mass from each NGP cell; at
   sigma8 = 0.08 and 7.8 Mpc/h cells, the cells' particle counts are mostly shot noise, so the cap bit in 26 % of
   the removed mass and removal imprinted the particle grid's discreteness. That is not the uniform removal the
   reading means. Rewrote removal on the TSC-smoothed density (see Code). Rerun: both pass, misplaced mass 0.
   First-run outputs kept as `stage1_s2_run1_ngp_removal.*`.
3. S2 onset B1: -0.76 % at z = 0, not fixed. Diagnostic (`d_steps`, 400 steps instead of 200): B1 -0.76 % ->
   -0.64 %, B2 -0.44 % -> -0.37 %. The error is not mainly time-step splitting. It grows with the injected mass
   (B1 onset injects more than flipped by z = 0) and is larger for B1, whose new particles copy the TSC-smoothed
   local momentum. Suspects: the smoothing of injected velocities (which lowers the new particles' velocity
   divergence at the scales near the cell size, and through mode coupling a little at k <= 0.03), and injection
   once per step after the kick. Not yet tested. S6 shows the same deficit in f_theta (-0.82 %, inside its 1 %
   mark).
4. S4 (ii): the halo deficit of Zhai et al. is not reproduced. Our IDE run has 0.93 +- 0.02 of the ST-expected
   halo-count ratio; theirs ~0.6. Candidate reasons, none tested: their delta Q (perturbed coupling) is not stated
   and we have none; their ICs and normalisation; Despali vs Sheth-Tormen; HOP vs FoF; RAMSES vs PM at 256^3.
   Mass scaling (reading A) on our side reproduces their background and large-scale enhancement but not their
   halo deficit.
5. S5b: ratio 1.043 vs theirs ~1.13. Two parts:
   - The proposal's reading C has no delta G/G term. Bibiano & Croton's simulations include one (their Eq. 33).
     Without it our linear prediction is already only 1.067; their sigma8 ratio squared,
     (0.8916 / 0.8344)^2 = 1.14, needs roughly double our linear effect. So reading C, as the proposal defines
     it, is not the model Bibiano & Croton simulated, and S5b cannot pass by construction.
   - Our own simulation is 2.4 % below our own linear prediction at k <= 0.2 h/Mpc. S2 shows the C code matches
     linear theory to 1e-5 at k <= 0.03, so this is most likely the k range (mildly non-linear at z = 0 up to
     k = 0.2) rather than a code fault. Not checked separately.

### What changes the plan

- Reading C: either add a delta G term (Bibiano & Croton's form, or a derivation of our own) or state that C is a
  homogeneous-G toy and not their model. Needs a ruling before production.
- Reading A vs Zhai et al.: no halo deficit appears from mass scaling alone. The proposal's use of their result as
  a check of reading A does not hold as written.
- For reading B, f_theta_pi - f_delta = psi is an identity (exact mass continuity), so the proposal's non-linear
  f_theta - f_delta question is empty for the momentum statistic. See PREDICTIONS.md P3.
- Reading B1 onset is 0.76 % off at z = 0 against a 0.5 % mark. Production B1 numbers at the sub-percent level
  would carry this as a known bias until it is found.

## Rulings after the checkpoint (2026-12-14, Eli, relayed from another session)

1. Reading C: add Bibiano & Croton's delta G/G (their Eq. 33) as a second variant, C_BC, with a test. Keep
   uniform-G C, labelled as this paper's own model, not theirs. Re-run S5b against C_BC, mark unchanged.
2. Zhai et al.: the halo-deficit check (S4 (ii)) is dropped as a pass mark. Its result stands as measured
   (0.93 +- 0.02 against [0.45, 0.80], FAIL) and is recorded as unexplained: their perturbed coupling delta Q is not
   stated. It does not block production.
3. Velocity question: P3 accepted. f_theta_pi - f_delta = psi is exact for reading B; the redshift-space quadrupole
   is the observable.
4. Reading B1 onset bias: chase it before production, starting with the smoothing of created velocities. Marks
   stay fixed; the result is recorded either way.
5. Push paper3-stage0 (done, only that branch).

## C_BC (ruling 1)

`linear.bc_delta_g(bg)`: on C's own background, solve Bibiano & Croton's Eq. 25 (third order) from the growing
mode at a = 6e-5; their Eq. 23 then gives delta G/G, and with the flat sum rule (Om~ + OL~ = 1) their Eq. 33 is
f = (delta G/G) / delta. G~ = G (1 + f) (Eq. 35) goes into the run as mg = g (1 + f), scale-independent. Their f(a)
is a table not given in the paper; this rebuilds it by their recipe. Their Eq. 24 (delta_m = -(delta G)'/G') is
integrated alongside as a check. Equations transcribed from the arXiv HTML of 1605.00714 (v1). For nu = -0.004:
f = 0.0132 at a = 1e-3, 0.0125 at 0.1, 0.0119 at 0.5, 0.0109 at 1.

Pass marks (fixed before running; I had printed f from both equations once, before writing L9's mark):

| Test | What | Mark |
|---|---|---|
| L8 | `solve(C, g = g_eff)` (its own frozen-coefficient start at a = 1e-3) vs Eq. 25, D(z)/D(a = 1e-3) at z = 100, 10, 1, 0 | max rel. diff < 1e-5 |
| L9 | f from Eq. 23 vs f from Eq. 24, a in [1e-3, 1] | max abs. diff < 1e-6 |
| S5b_bc | S5b with C_BC in place of C, same setup and normalisation | [1.10, 1.16], unchanged |

Results:
- L9: 2.7e-12. PASS.
- L8: 2.5e-5. **FAIL.** Diagnosis: `solve()` starts on a growing mode with frozen coefficients at a = 1e-3,
  f_delta = 1.013151, where Eq. 25 has 1.013214. That shifts all later D by a constant 2.5e-5. Started from Eq. 25's
  own f_delta (test L8b, added after the diagnosis, same mark): 3.7e-8, PASS. L8 stays in the suite as a strict
  xfail. The same frozen start sits under every C run's normalisation; 2.5e-5 is far below any simulation mark.
- Linear prediction for S5b_bc, written before its run: P_C_BC / P_LCDM = 1.181 (uniform-G C: 1.067). Their
  Table 2 sigma8 ratio squared is 1.142. So with their delta G our linear growth overshoots theirs by about 1.7 %
  in D, and the linear prediction already lies above the mark's upper edge. Possible reasons, not checked: their
  f(a) table (they say it reproduces Eq. 25 to "<1 %", ours does so exactly), their normalisation at z ~ 1100 vs our
  a = 1e-3, or a difference in the background.

## B1 onset bias (ruling 4)

Diagnostic `d_inject` (onset nu = 0.05, 200 steps, no mark; dev at z = 1 / 0.5 / 0, S2's numbers in brackets):

| Run | z = 1 | z = 0.5 | z = 0 |
|---|---|---|---|
| B1, flow velocity on a 256^3 mesh (2x finer) | -0.08 % | -0.32 % | -0.82 % [-0.76 %] |
| B1, 4x more created particles (split = 4) | -0.18 % | -0.26 % | -0.36 % [-0.76 %] |
| B2, split = 4 | -0.05 % | -0.09 % | -0.16 % [-0.44 %] |

- Smoothing of created velocities, the first suspect, is ruled out: a 2x finer flow mesh changes nothing
  (-0.82 % vs -0.76 %). B2, whose created particles carry no velocity, was also off, which pointed elsewhere.
- The deviation falls with the number of created particles. Taking off the part that falls with the step size
  (d_steps: about 0.12 % for B1 and 0.07 % for B2 at z = 0), the rest goes from 0.64 % to 0.24 % (B1) and from
  0.37 % to 0.09 % (B2) for 4x the particles: close to 1 / N_created. A discreteness effect of injection, sign
  negative; its mechanism is not identified.
- Action: S2 and S3a for B1, B2 (onset and flipped) rerun with split = 4, marks unchanged (`s2_split4`); and a
  convergence diagnostic with split = 16 (`d_split16`, onset only, no mark). Written before either was run.

## S5b_bc result, and a flaw in the C runs' initial conditions

S5b_bc: P_C_BC / P_LCDM = 1.152 over k <= 0.2 h/Mpc (1.145 over k <= 0.03), z = 0. Inside [1.10, 1.16]: **PASS
as run, but not to be trusted**, for this reason:
- The simulation was 3 % below its own linear prediction (1.181) even at k <= 0.03. Cause: the core sets the
  initial velocities from its growth table, which has g = 1. At a_init = 1/50 that gives f = 0.976, while C_BC's
  growing mode has f = 1.013 (uniform-G C: 1.005). The run therefore starts with a decaying-mode admixture that
  costs 2.9 % in P by z = 0 (C: 2.3 %).
- Linear prediction from the run's own start: C_BC 1.181 x 0.971 = 1.147 (sim 1.145 at k <= 0.03); C
  1.067 x 0.977 = 1.043 (sim 1.043 at k <= 0.2, the original S5b). Both simulations are right for the ICs they
  were given; the ICs were wrong for C. S2 did not catch it because S2 compares with the ODE from the run's own start.
- So S5b_bc's pass partly rests on the IC error. With C_BC's true growing mode the expected ratio is about
  1.18-1.19, above the mark.

Fix: `Pm.scale_momenta(s)` (binding, crates/py/src/lib.rs) and `sim.run(..., ic_f=f)`, which multiplies the
initial momenta by f / f_core before the first step. (With 2LPT this also scales the small second-order velocity
by the first-order ratio; at z = 49 that is negligible.) Production C runs use it.

Pass marks (fixed before running):

| Test | What | Mark |
|---|---|---|
| S7a | `scale_momenta(1.1)` multiplies every momentum by 1.1 exactly (float32); a run with `scale_momenta(1.0)` gives positions identical to one without, 64^3, 10 steps | exact / bitwise |
| S7b | S2's C cases (onset nu = 0.05, flipped P1) with ic_f = C's growing-mode f_delta at a_init, vs `linear.solve` from its own growing mode | 0.5 % at z = 1, 0.5, 0 (S2's mark) |
| S5b_v | S5b (uniform-G C) with ic_f | [1.10, 1.16], unchanged |
| S5b_bc_v | S5b_bc (C_BC) with ic_f | [1.10, 1.16], unchanged |

Expected before running: S5b_v about 1.07 (FAIL; uniform-G C cannot reach their 13 %), S5b_bc_v about 1.18-1.19
(FAIL, just above the mark). If so, C_BC with our rebuilt f(a) gives a larger effect than Bibiano & Croton report.

## B1 bias: results of the split4 rerun and the split16 check

dev at z = 1 / 0.5 / 0; marks unchanged (0.5 %, 1e-6):

| Case | split = 1 (S2) | split = 4 (`s2_split4`) | split = 16 (`d_split16`) |
|---|---|---|---|
| onset B1 | -0.11 / -0.35 / -0.76 % FAIL | -0.18 / -0.26 / -0.36 % **PASS** | -0.18 / -0.24 / -0.32 % |
| onset B2 | +0.03 / -0.14 / -0.44 % | -0.05 / -0.09 / -0.16 % PASS | -0.05 / -0.08 / -0.13 % |
| flipped B1 | +0.11 / -0.12 / -0.25 % | +0.02 / -0.12 / -0.27 % PASS | - |
| flipped B2 | +0.17 / +0.09 / +0.09 % | +0.09 / +0.09 / +0.06 % PASS | - |
| S3a onset / flipped | PASS | PASS (max 8.5e-11 / 7.2e-11; misplaced 0) | PASS |

- Converged in the number of created particles by split = 4: split = 16 moves onset B1 by 0.03 % at z = 0.
- What is left at z = 0 (B1 -0.32 %, B2 -0.13 %) is partly the time-step part (d_steps: about 0.12 % and 0.07 %
  at 200 steps); about 0.2 % in B1 is not explained. It is inside the mark.
- The original S2 onset B1 FAIL stands in the record. Production B runs use split = 4 and carry the remaining
  -0.3 % at z = 0 (onset-like histories) as a stated systematic.
- The mechanism of the 1 / N_created part is not identified: a fresh R3 point set each step, of a few thousand
  particles, is close to uniform but not exactly, and its sign is negative. Not pursued further.

### Results of S7 and S5b_v

- S7a: PASS (momenta x 1.1 exact; scale 1 bitwise).
- S7b onset C: dev +0.004 / +0.005 / +0.007 % (z = 1 / 0.5 / 0), PASS. f_true 1.0000 vs f_core 1.0849: for
  nu = +0.05 the core's IC velocities were 8.5 % too high.
- S7b flipped C: dev -0.000 / +0.001 / +0.002 %, PASS. f_true 1.0000 vs f_core 1.0217.
- S5b_v (uniform-G C): 1.069 over k <= 0.2 (1.066 over k <= 0.03; linear 1.067). **FAIL**, as expected.
- S5b_bc_v (C_BC): 1.187 over k <= 0.2 (1.179 over k <= 0.03; linear 1.181). **FAIL**, as expected, 2.7 % above
  the mark's upper edge.

Conclusion for ruling 1: with correct initial velocities the simulations follow linear theory at k <= 0.03 to
0.2 %, for both C and C_BC. Uniform-G C gives +7 %; C_BC, with f(a) rebuilt from Bibiano & Croton's Eqs. 23-25 and
33, gives +19 %, against their "13 %" (and their Table 2 sigma8 ratio squared, 1.142). The gap is in linear theory
already (1.181 vs 1.142), not in the N-body code. Their f(a) table is not published; candidate causes are listed
above (their table's accuracy, their normalisation at z ~ 1100, background details). The earlier S5b_bc PASS
(1.152) came from the IC error and is withdrawn.

## Ruling 6: both versions of reading C go to production (2026-12-14, late; Eli, relayed from another session)

Decision record. Context: after S7, C_BC with its f(a) rebuilt from Bibiano & Croton's Eqs. 23-25 and 33 gives
P_C_BC / P_LCDM = 1.187 (linear 1.181), above their 13 % (Table 2 sigma8 ratio squared 1.142); uniform-G C gives
1.069 (linear 1.067). Options put to him: run C_BC as rebuilt and report the gap; ask the authors for their table;
or run uniform-G C only.

Ruling:
1. Production runs **both** versions of C.
   - **C_BC**, as rebuilt here, for the head-to-head with Bibiano & Croton. The paper reports the gap and says
     plainly that their f(a) table is not published and was rebuilt from their Eqs. 23-25 and 33.
   - **Uniform-G C** (C_own, `running_g_own`), labelled as this paper's own model, not a published one, on every
     production coupling.
2. The authors are not contacted.
3. Predictions for A, B1, B2, uniform-G C and C_BC are frozen in PREDICTIONS.md before any production run
   (section 8), and work stops before production until Eli gives the go-ahead.

Consequences:
- **The C_BC gap is a recorded, unresolved comparison, not a pass mark.** S5b_bc_v stays a FAIL in the record
  (1.187 against [1.10, 1.16]). It is already in linear theory (1.181 against their 1.142), and the simulations
  follow our linear theory to 0.2 % at k <= 0.03, so it comes from the rebuilt f(a) or their setup, not the N-body
  code. Candidate causes, none tested: their table's accuracy ("<1 %" to Eq. 25), their normalisation at z ~ 1100
  against our a = 1e-3, details of the background.
- **C_BC is defined for constant nu from early times only** (`bc_delta_g` raises when the background has a
  switch; their Eq. 25 assumes constant nu). Production C_BC is therefore the H1 head-to-head (nu = -0.004, S5b's
  setup). Running it on the onset (z_on = 3) or flipped couplings would need a new derivation of delta G across a
  switch, which nothing in the repo provides. That needs a ruling of its own; it is not assumed here.
- Every production C and C_BC run uses `ic_f` (S7).
- No new code, test or pass mark comes with this ruling.

