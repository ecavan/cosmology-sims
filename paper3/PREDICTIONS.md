# Paper 3 predictions, registered before any production run

Status: **FROZEN 2026-12-15**, before any production run (section 8; ruling 6 in STAGE1.md). The frozen text is
this file as of the commit whose message starts "paper3: freeze PREDICTIONS.md". Nothing above the "Changes after
the freeze" section at the end may be edited; anything added later goes in that section, dated and with its reason.
Every reading that fails will be reported. Numbers come from `paper3/linear.py`, Stage 0 (`out/stage0_table.csv`)
and Stage 1 (`out/stage1_*.json`) unless marked as a halo-model guess.

Readings covered: A, B1, B2, uniform-G C (this paper's own running-G model, `C_own` in the Stage 0 table) and C_BC
(Bibiano & Croton's delta G/G with their f(a) rebuilt here; constant nu only, see P6).

Production setup assumed (PROPOSAL.md section 5):
- 256^3 particles, 512 Mpc/h box, 200 steps from z = 49, paired and fixed.
- Twins with the same early matter density and the same phases.
- Couplings: the flipped P1 fit, and nu = ±0.02, ±0.05 with z_on = 3; B for nu > 0 only; uniform-G C on all of
  them. C_BC only in the Bibiano & Croton H1 head-to-head (P6).
- B runs use split = 4 (STAGE1.md, ruling 4). C and C_BC runs set the initial velocities with `ic_f` (S7).

## P1. Linear scales

For each variant and z in {2, 1, 0.5, 0}, P_model/P_twin over k <= 0.05 h/Mpc equals the ODE's [D_model/D_twin]^2
(fixed primordial amplitude, the run's own start) within 1 %. Expected values come from `linear.solve`.

Caveat from S2: with split = 4, B on onset-like histories carries a stated systematic of about -0.3 % in P at
z = 0 (B1 -0.32 %, B2 -0.13 % at split = 16; STAGE1.md). It is inside this mark and is reported with the B numbers.

For orientation, uniform-G C's [D_C/D_twin]^2 from Stage 0 (growing mode at a = 1e-3; the check itself uses
`linear.solve` from the run's own start):

| Case | z = 2 | z = 1 | z = 0.5 | z = 0 |
|---|---|---|---|---|
| flipped P1 | 1.011 | 1.014 | 1.002 | 0.987 |
| nu = +0.05 | 0.968 | 0.941 | 0.924 | 0.910 |
| nu = +0.02 | 0.986 | 0.974 | 0.967 | 0.961 |
| nu = -0.02 | 1.016 | 1.030 | 1.038 | 1.045 |
| nu = -0.05 | 1.044 | 1.083 | 1.107 | 1.127 |

S7b found C within 0.01 % of linear theory at k <= 0.03 once `ic_f` is used, so for uniform-G C this prediction
is expected to hold well inside 1 %.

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
- For A, uniform-G C and C_BC the difference is 0 within 2 % of psi.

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

| Case | A | B1 | B2 | uniform-G C |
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

## P6. Reading C, both versions (ruling 6)

Uniform-G C is this paper's own model, not a published one. C_BC is Bibiano & Croton's running-G model with their
delta G/G (Eq. 33), with their unpublished f(a) table rebuilt from their Eqs. 23-25 and 33. C_BC is defined only
for constant nu from early times (`linear.bc_delta_g` refuses a background with a switch), so it is not run on the
onset or flipped couplings; extending it would need a ruling and a derivation that the repo does not have.

Head-to-head, Bibiano & Croton H1: nu = -0.004, their cosmology, S5b's setup (256^3, 1024 Mpc/h, z = 49, 200
steps, normalised at z ~ 1000 with the same LCDM phases), `ic_f` on. P_model / P_LCDM at z = 0, mode-weighted:

| Variant | linear | Stage 1 sim, k <= 0.03 | Stage 1 sim, k <= 0.2 | Bibiano & Croton |
|---|---|---|---|---|
| uniform-G C | 1.067 | 1.066 | 1.069 | 1.142 (Table 2 sigma8 ratio squared; "13 %" in the text) |
| C_BC | 1.181 | 1.179 | 1.187 | 1.142 |

Predictions:
- Over k <= 0.03, each variant within 0.5 % of its linear value (S2's mark; Stage 1 was within 0.2 %).
- Over k <= 0.2, uniform-G C in [1.06, 1.08] and C_BC in [1.17, 1.20]. These ranges bracket the linear and Stage 1
  values above; they are not derived from a non-linear model.
- **Against Bibiano & Croton:** C_BC above their 1.142 by 3 to 5 % in P, and uniform-G C below it by 6 to 8 %. This
  is a recorded, unresolved comparison, not a pass mark. Its source is already in linear theory (rebuilt f(a), or
  their normalisation or background), not in the N-body code. The paper states that their table is not published.
- Haloes: both variants have more haloes than LCDM at high mass, C_BC more than uniform-G C (their linear amplitude
  is higher). No halo-model numbers were computed for H1 in Stage 0, so no size is predicted here.

Uniform-G C on the production couplings: P1 (table above), P3 (difference 0) and P4 (the uniform-G C column).

## Changes after the freeze

### 2026-12-15 (Eli's rulings on the production-round report; recorded after the production round was scored)

Nothing above this section is changed. The original scores stay in STAGE2.md, and the re-scored numbers are added in a
separate dated section there.

**(a) P4: the halo mass is the weighted (physical) mass.**
- A FoF group's mass = (sum of its members' weights / total weight) x Omega_m(today of the run) rho_crit V.
- The linking length is 0.2 x the mean interparticle spacing of the initial n^3 lattice.
- The 100-particle floor is counted in particles (members), not in weight.
- Reason: the frozen text did not fix a mass convention. STAGE2.md scored two conventions ('phys' and 'count') and
  counted a pass only if both passed. Eli rules that 'phys' (weighted, physical) is the one meant. For reading B, a
  count-based mass would count the lighter created particles as whole ones.

**(b) P3 stays FAIL as frozen.**
- The frozen statistic (f_theta_pi - f_delta within 2 % of |psi| of its target, for every reading) is not changed and
  its FAIL stands.
- Added, labelled post-freeze and with no pass mark: D(k) = [f_theta_pi - f_delta]_B - [f_theta_pi - f_delta]_A, paired
  per realisation (same phases, same coupling, fixed amplitude), compared with psi.
- Reason: STAGE2.md found a residual of about 0.0015-0.002 in every reading, A and C included, consistent with the
  f_delta finite-difference floor. The difference against A removes that common floor.
- Computed by paper3/post_freeze_p3.py; reported in STAGE2.md's re-scored section.


## Round 2 (2026-12-18)

Registered 2026-12-18 ~04:00 UTC, before any round-2 run (Eli's overnight task: steps 1, 2, 3a-c). Nothing above
is changed; round 1's results and verdicts stay as they are in STAGE2.md. Round-2 results go to new directories
(paper3/out/round2_*) and to STAGE3.md; round 1 is never overwritten. Every number: mean ± SE (sd/√n) and n.
Pods node14 and node22; no job starts after 14:00 UTC; everything pushed by 15:00 UTC. Code: paper3-stage0 at the
commit that adds this section (core unchanged since round 1's fixes f4d9cdd/acdfcf6; `Pm::remove` NOT fixed).
Where Eli's wording is ambiguous the stricter reading is applied; each such choice is marked **(J)**.

### Step 1: is P2 (B1 above A at 0.5 < k <= 1 h/Mpc) physical or injection noise?

- **Production's injection split was 4** (STAGE2 "B1 and B2 (split = 4)"; production.SPLIT default 4).
- Runs (production settings: 256^3, 512 Mpc/h, 200 steps from z = 49, fixed amplitude, paired phases, nu = +0.05
  onset at z_on = 3, s8 normalisation; seeds 1-4 x phases +/-, n = 8 realisations): B1 at split 4, 16, 64; A;
  LCDM twin; null = the twin with the nu = +0.05 creation schedule injected as massless (weight-0) particles,
  split 4. Script: paper3/split_conv.py (extended from seed 1 to seeds 1-4; reading as fixed there on 2026-12-17).
- Statistic: R_s = mode-weighted P_B1(split s)/P_A over 0.5 < k <= 1 h/Mpc at z = 0, per realisation (B1 and A of
  the same seed and phase). Change d = R_64/R_16 - 1, paired per realisation, mean ± SE over n = 8.
- **"converged"** (Eli): B1/A changes by less than 0.3 % between split 16 and 64. **(J)** applied as
  |mean d| + 2 SE < 0.003 (the whole 2-SE interval of the change inside ±0.3 %); the literal |mean d| < 0.003 is
  reported beside it.
- **S\***: the smallest split s in {4, 16} such that every step from s upward passes the same rule (4->16 and
  16->64 for s = 4; 16->64 for s = 16). "Production's split already converged" means S* = 4. If 16->64 fails,
  no tested split is converged: S* is "not established" (>= 64).
- **Null, "noise"** (Eli): the null shows excess power above 0.3 % in that band, i.e. mean over n = 8 of
  (P_null/P_twin, mode-weighted, 0.5 < k <= 1, z = 0) - 1 > +0.003. **Expected in advance: exactly 1, bitwise
  equal to the twin.** Weight-0 particles do not deposit and do not source gravity (S3b), so by construction this
  null cannot see the shot noise of *massive* injected particles; the split sequence is the real test of that.
  A null departing from 1 at all would point to a code problem, not to noise.
- Reported without a mark: R at each split (does B1 > A survive at S*?).

### Step 2 (depends on step 1)

- If S* = 4: rerun only the cases whose RSD number was invalidated: B1 s8 on flipped, nu+0.02, nu+0.05, seeds 1-4
  x 2 phases (24 jobs; A's stored RSD stands, its weights are all 1), with positions, momenta and weights saved at
  z = 0.5 (outside git) and the weight-aware cs.rsd_multipoles (f4d9cdd). Score the frozen RSD mark (nu = +0.05:
  (P2/P0)_B1/(P2/P0)_A - 1 in [+4 %, +6 %] over k <= 0.1 at z = 0.5) against round 1's A.
- If S* = 16: rerun every B1 and B2 production case (3 couplings x fa/s8 x 8 realisations = 96 jobs) at split 16,
  same saving, and rescore P1-P4 for B under the frozen marks (P4 with ruling (a)'s mass), using round 1's A and
  twins. Both rounds are labelled; round 1 stays.
- If S* is not established: rerun at split 64 in the order B1 s8, B1 fa, B2 s8, B2 fa and, within each, nu+0.05,
  flipped, nu+0.02, whole settings only, as far as the 14:00 UTC last start allows (from step 1's measured
  split-64 wall); every setting not run is listed as cut.

### Step 3a: resolution

nu = +0.05 onset (fa), A, B1, B2 and twin at 512^3 in the same 512 Mpc/h box, seeds 1-2 x 2 phases (n = 4). Report
P_variant/P_twin (mode-weighted, k <= 0.05 and 0.5 < k <= 1, z = 0, 0.5, 1, 2) at 512^3 against the same seeds'
256^3 round-1 value (and, for B, the step-2 value at S* if it exists), paired per realisation. No pass mark (Eli
gave none). B uses split S*. **(J)** If a B job at 512^3 and S* does not fit the pod memory (estimate
1.15 x (46 + 0.26 x (S*/4) x 8 x 15.5) GB), that variant is cut at 512^3; the split is not lowered to make it fit.

### Step 3b: the 1.2 % flipped-B deficit

- Run: flipped B1, fa, on a 2x finer mesh, seeds 1-2 x 2 phases (n = 4), with the flipped twin at the same
  resolution. **(J)** The force mesh is tied to the particle grid (nm = np, hard-wired in the Python binding; pm.rs
  warns against nm = 2 np), and no physics code is changed tonight, so the 2x finer mesh is realised as 512^3
  particles on a 512^3 mesh in the same box. Split 4, as in the round-1 run whose deficit is being explained (only
  the mesh changes).
- Deficit: P_B1/P_twin over k <= 0.05 at z = 0 divided by the ODE's [D_B1/D_twin]^2, minus 1 (the P1 statistic),
  mean ± SE over n = 4; also at z = 1.
- **Prediction (the diagnostic's, formula fixed now):** deficit(nm) = -0.078 x (1 - R(nm)), where 0.078 is the ODE's
  rise of P/P_twin across the removal window (1.0085 -> 1.0872, STAGE2 section 3) and R(nm) = S/nm^3 is
  paper3/diag_remove_kernel.py (p3diag.py on the pods) on round 1's B1_flipped_fa_s1p z = 0 snapshot at nm = 512.
  For nm = 256 this formula gives -0.078 x (1 - 0.8227) = -1.38 % (measured -1.2 %). R(512) is computed after this
  section is pushed and appended below, dated, before any 3b run.
- **"explained"** (Eli): the deficit at 512 lies within 2 SE of the prediction for that mesh. **(J)** Also required:
  the change from 256 to 512 has the sign the diagnostic predicts. (Eli's wording says "shrinks"; the diagnostic
  predicts R falls on a finer mesh, i.e. the deficit grows. Recorded as a question.)

### Step 3c (if time remains)

Flipped coupling, seeds 5-8 x 2 phases, all variants (twin, A, C fa; B1, B2 fa and s8 at S*; A s8), as round 1.
Reported beside seeds 1-4, never pooled into round 1's verdicts; no new mark.

### Sizing and cuts

From the Stage 2 benchmark (8 threads: A/twin 336-359 s, 5.8 GB; B1 split 4 756-1199 s, 9.8 GB; about 0.26 GB and
34 s per million created particles; nu+0.05 creates 15.5 M at split 4). Priority: step 1 > step 2 > 3a > 3b > 3c.
Whole settings are cut, never seeds; every cut is listed in STAGE3.md.

#### Step 3b prediction value (appended 2026-12-18 03:55 UTC, before any 3b run)

p3diag.py on round 1's B1_flipped_fa_s1p z = 0 snapshot (log $P3_WORK/r2/logs/diag512.log): R(256) = 0.8227 (as in
STAGE2), R(512) = 0.5107. **Predicted deficit at the 2x finer mesh: -0.078 x (1 - 0.5107) = -3.82 %** (z = 0,
k <= 0.05; the same formula gives -1.38 % at 256). The diagnostic therefore predicts the deficit **grows** on the finer
mesh. Caveat, stated before the run: this proxy deposits a 256^3 run's particles on a 512^3 mesh (21.9 % of them
then sit where rho_i < 0.1), so it likely overstates the non-uniformity of a run that has 512^3 particles. The
registered formula and value stand as written; the measured deficit is reported against them either way.

## Round 3 (2026-12-18, evening queue)

Registered 2026-12-18 ~15:50 UTC, before any round-3 run. Nothing above is changed. Pods node25, node08, node11; no
job starts after 02:00 UTC; everything pushed by 02:45 UTC. Results go to new directories (out/round3_*) and to
STAGE4.md; rounds 1 and 2 are not overwritten. Every number: mean ± SE (sd/√n) and n. Memory budgets: 1.3 x the
peaks measured in STAGE3 (256^3: A/twin 5.8 GB, B 9.8 GB; 512^3: A/twin 45.4 GB, B 77.6 GB). Stricter readings
where Eli's wording is ambiguous are marked **(J)**.

### (a) Pm::remove made uniform per volume; round-3 rerun of flipped B

- **Change (Rust, pm.rs `remove`):** each mesh cell c loses exactly r = dW / nm^3 of the weight that TSC attributes to
  it. Particle i loses the fraction r x sum_c W_c(x_i) / rho_c (the interpolated *inverse* density, instead of the
  inverse of the interpolated density). Summed over particles this removes exactly r per non-empty cell, so the share
  of a step removed uniformly is R = N_nonempty / nm^3 (round 1: R = 0.69-0.82 at production amplitude). Cap at the
  particle's weight as before; the shortfall of capped particles and of empty cells is taken in proportion to weight
  and both are counted in `misplaced` (so P5's counter now also includes empty cells).
- **Unit test (written before the change is used):** a clustered 16^3-mesh box (half uniform, half in three Gaussian
  clumps; density fundamental mode 0.44 of the mean; no empty cell), 5 % removal: misplaced = 0, total weight on goal
  to 1e-9, and the removed mass field's fundamental Fourier mode below 0.02 of its mean (the old scheme gives 0.085,
  a numpy prototype of the new one 0.005). The two existing removal tests must still pass.
- **No change elsewhere (checked before any science run):** with the fixed build, A_flipped_fa_s1p (no exchange),
  B1_nu+0.05_fa_s1p (creation only) and twin_flipped_fa_s1p must reproduce round 1's result.npz P(k) bitwise. If any
  differs, (a) stops and the cause is reported.
- **Gate (Eli: "an S2-type run at production amplitude matches the ODE to 0.3 %"):** flipped B1 and B2, fa, seed 1,
  both phases, production settings (256^3, 512 Mpc/h, sigma8 = 0.811, split 4). Statistic: P1's (P/P_twin over
  k <= 0.05, paired, divided by the ODE's [D/D_twin]^2, minus 1). **(J)** "fixed" only if |mean dev| < 0.003 at every
  z in {2, 1, 0.5, 0} for both B1 and B2 (n 2 each). If the gate fails: no rerun, report.
- **Round 3 (if the gate passes):** flipped B1 and B2, fa and s8, seeds 1-8 x 2 phases (64 jobs; the gate's 4 jobs
  are part of it), split 4. Twins and A reused from round 1 (seeds 1-4) and round 2 3c (seeds 5-8), justified by
  the bitwise check. Rescore P1 for B under the frozen 1 % mark (and report against the 0.3 % gate); report P2, P4
  and P5 (with the new counter) beside rounds 1/2 without new marks.

### (b) B1 and A at 512^3, nu = +0.05 onset, s8

B1_nu+0.05_s8 and A_nu+0.05_s8, seeds 1-2 x 2 phases, 512^3 in the 512 Mpc/h box, split 4. Report R = P_B1/P_A
(mode-weighted, 0.5 < k <= 1 h/Mpc, z = 0) mean ± SE (n 4) against 1.028 (256^3, n 8, STAGE3 step 1), and paired
against the same 4 realisations at 256^3. No mark (Eli gave none).

### (c) Growth-history test

- **Design:** an LCDM run (the onset twin's background, Omega_m and expansion; no exchange, matter conserved) whose
  linear growth D(a) is made equal to B1's (nu = +0.05 onset, s8) by a time-dependent, scale-independent growth
  source: G_eff/G = g(a) = [D'' + (2 + dlnE/dlna) D'] / (1.5 Omega_m,twin(a) D), with D = B1's linear D(a) from
  linear.solve(B1) (' = d/dln a), applied through the package's scale-independent modified-gravity callable (reading
  C's mechanism). Initial amplitude: B1 s8's initial delta (same phases), initial growth rate B1's f_delta(a_init).
  Then its linear power equals B1's at every a, so its sigma8 today equals B1 s8's (= the twin's). Velocities are
  LCDM's (theta = -f_delta delta), not B1's (theta = -(f_delta + psi) delta): only the growth history is matched.
  Script paper3/round3_hist.py; no package code is changed.
- **Validity checks, fixed now:** linear.solve on the constructed background reproduces B1's D(a) to 1e-4 (before
  running); in the runs, P_hist/P_B1 (B1 s8 round 1, same realisation) over k <= 0.05 within 0.5 % at z = 2, 1, 0.5,
  0 (n 8). If either fails the test is reported invalid.
- **Runs:** seeds 1-4 x 2 phases, 256^3, production settings.
- **Reading:** per realisation, E_B1 = P_B1/P_A - 1 and E_H = P_hist/P_A - 1 (0.5 < k <= 1, z = 0, round 1's B1 s8
  and A s8); ratio q = E_H / E_B1. **"History explains it"** if q reproduces 70 % or more of the excess. **(J)** applied
  as mean(q) - 2 SE >= 0.70 (n 8); the literal mean(q) >= 0.70 is reported beside it. Otherwise "history does not
  explain it" (and if mean(q) + 2 SE < 0.70, "history explains less than 70 %").

### (d) Linear RSD quadrupole prediction (no runs; post hoc)

Labelled post hoc: written after the +2.62 % measurement. Kaiser: P2/P0 = (4f/3 + 4f^2/7) / (1 + 2f/3 + f^2/5) with
f = f_theta (velocity growth rate; for B, f_theta = f_delta + psi), for B1 and A at z = 0.5 from linear.solve, and from
the measured f_theta_pi of the runs; ratio minus 1 compared with +2.62 ± 0.12 %. The measured sigma8(z) is reported
with it; in linear Kaiser theory the amplitude cancels from P2/P0, so it enters only through any non-linear
correction considered, which will be stated as such.

#### (c) clarification (appended 2026-12-18 15:40 UTC, before any (c) run)

B1's linear dD/dln a jumps at onset (z = 3): theta is continuous but D' = -theta - psi D. A growth source can give that
only as an impulse, so the history-matched run scales its momenta by f_after/f_before = 0.8433 at a = 0.25, and g(a) is
built from one-sided derivatives on each side (g = 0.913 just before onset, 0.773 just after, 0.729 today; 1.000 at
a_init). linear.solve with this g and the impulse reproduces B1's D(a) to 1.5e-5 (the registered check, < 1e-4).

### Round 3 extras (appended 2026-12-18 15:46 UTC, before any (a), (b) or (c) result was seen)

Labelled "extra" wherever reported. They run only after the main items (each waits until the main item it follows
has started, then uses the memory the main items free), are never pooled into the main readings without saying so,
and each has its reading here. Sized from STAGE3's measured costs (512^3 B1 ~2.2 h and 78 GB, A 0.75 h and 45 GB;
512^3 flipped B1 ~1.7 h and 75 GB; 256^3 jobs 6-20 min). Whole items are cut if time runs out, never seeds; 512^3 B1
starts no later than 00:15 UTC and 512^3 flipped B1 no later than 00:45 UTC so results are pushed by 02:45.

- **X1: (b) with seeds 3-4** (B1 and A, nu = +0.05 onset, s8, 512^3, both phases; 8 jobs; after (b)'s last job).
  Reported as (b) with n 8 (seeds 1-4) beside the main n 4. Reading as (b): R = P_B1/P_A (0.5 < k <= 1, z = 0)
  against 1.028, no mark.
- **X2: (c) with seeds 5-8** (hist runs, both phases; plus A and B1 nu = +0.05 s8 at 256^3 for seeds 5-8, which no
  earlier round ran; 24 jobs; after (c)'s last job). Reported as (c) at n 16 beside the main n 8, with the same
  validity checks and the same reading (J: mean(q) - 2 SE >= 0.70).
- **X3: nothing.** (a)'s round-3 rerun already covers flipped seeds 1-8.
- **X4: 512^3 flipped B1 (fa, split 4) with the fixed removal**, seeds 1-2 x 2 phases (4 jobs; runs only if (a)'s gate
  passes; after X1). Twins: round 2's 512^3 flipped twins (no exchange, unchanged by the fix). Statistic: the P1
  deficit (P/P_twin over k <= 0.05 / ODE - 1), mean ± SE (n 4). Reading (Eli): "deficit within 2 SE of zero at
  512^3"; **(J)** at every z in {2, 1, 0.5, 0}, not only z = 0; the z = 0 value is reported beside it. Compared with
  round 2's -2.05 % (old removal) at the same realisations.

### Round 3 extras (2) (appended 2026-12-18 17:25 UTC; no data exist yet for any of them, and no (c) result has been looked at)

Labelled "extra", run after everything above (they wait for the previous items' last jobs to start), never pooled
into a main reading without saying so. Last start 02:00 UTC; 512^3 B starts no later than 00:30 UTC. Whole items are
cut if time runs out, never seeds. Priority: X5, X6, X8, X7.

- **X5: (c) at 512^3.** The history-matched LCDM run (round3_hist.py, P3_N=512), seeds 1-2 x 2 phases (4 jobs),
  against (b)'s 512^3 B1 s8 and A s8 of the same realisations. Same statistic, validity checks (linear D to 1e-4;
  P_hist/P_B1 over k <= 0.05 within 0.5 % at z = 2, 1, 0.5, 0) and reading as (c): q = E_H/E_B1 at 0.5 < k <= 1,
  z = 0; "history explains it" iff (J) mean(q) - 2 SE >= 0.70 (n 4); paired difference q_512 - q_256 reported.
- **X6: X4 with seeds 3-4** (512^3 flipped B1 fa, fixed removal, both phases; plus the 512^3 flipped twins for seeds
  3-4, which no round has; 8 jobs). Reported as X4 at n 8 beside n 4; same reading (deficit within 2 SE of zero at
  every z).
- **X8: growth-history test for B2** (nu = +0.05 onset, s8): as (c) but with B2's linear D(a) (B2: theta continuous,
  D' = -theta - psi D as for B1; same impulse treatment, its own jump), seeds 1-4 x 2 phases (8 jobs, 256^3), against
  round 1's B2 s8 and A s8. Same validity checks and reading (q = E_H/E_B2, J: mean(q) - 2 SE >= 0.70, n 8).
- **X7: round-3 flipped B1 and B2 (fa and s8) at seeds 9-12**, both phases, fixed removal, with the twin, A fa and A
  s8 for those seeds (56 jobs, 256^3). P1 for B rescored under the frozen 1 % mark and reported against the 0.3 %
  gate; P2 (B1/A, B2/A) reported. Beside seeds 1-8, never pooled into the round-3 reading.

#### (c) amplitude bug and corrected rerun (appended 2026-12-18 18:22 UTC, after the first (c), X2 and X8 runs failed the registered validity check)

The first history-matched runs (c, X2, X8) fail the registered validity check: P_hist/P_B over k <= 0.05 is 4.2 %
low at z = 2 (-3.1 % at z = 0), against the 0.5 % mark. Cause, found before any rerun: round3_hist.py started the runs
at B's initial delta x ic_growth(tw)/ic_growth(bg) = 0.978 (2.2 % low in delta), because the core's own initial
displacement already contains ic_growth(bg). Those runs are reported as INVALID, with their numbers. Corrected (extra =
B's s8 extra_scale, the design as registered), the runs are repeated as **(c)-v2, X2-v2 and X8-v2** (job names
histv2_*, histB2v2_*; same seeds, statistic, validity checks and reading). X5 (512^3) had not started and runs with the
corrected code. No reading or mark is changed.

### Round 3 extras (3) (appended 2026-12-18 21:06 UTC; no data exist for any of them)

Labelled "extra", queued after everything above, never pooled into a main reading without saying so. 512^3 B starts
no later than 00:15 UTC, 512^3 A no later than 01:15, 256^3 jobs no later than 01:50. Whole items cut, never seeds.

- **X9: (b) at 512^3 with seeds 5-6** (B1 and A, nu = +0.05 onset, s8, both phases; 8 jobs). Reported as (b) at n 8
  (seeds 1-2 + 5-6; seeds 3-4 are X1) and n 12 with X1, beside the main n 4; paired against 256^3 (X2's seeds 5-6
  runs). Reading as (b): R (0.5 < k <= 1, z = 0) against 1.028, and the paired 512/256 change; no mark.
- **Not registered, with reasons:** B2/A at 512^3 seeds 1-2 needs four ~1.5 h starts that do not fit beside X6 and X9
  before the limits (only three would start), so it is cut whole; a 256^3 run on a 2x finer PM mesh is not possible
  without a code change (the Python binding fixes the mesh to the particle grid, nm = np).
- **X11: round-3 fixed-removal flipped runs at seeds 13-24** (256^3; B1 and B2 fa and s8, twin, A fa, A s8; both
  phases; 168 jobs). As X7: P1 for B against the frozen 1 % mark and the 0.3 % gate, P2 reported; beside seeds 1-12,
  never pooled into the round-3 reading.

### Round 3 extras (4) (appended 2026-12-18 23:50 UTC; no data exist for any of them)

Labelled "extra", 256^3 only (512^3 B can no longer start and finish by the limits: X9 holds every 512^3 lane until
~01:50), production settings, split 4, both phases; last start 01:50 UTC. Never pooled into a main reading without
saying so. Priority X13, X14, X15; whole items cut, never seeds.

- **X13: B1 and A, nu = +0.05 onset, s8, seeds 9-24** (64 jobs; round-2 build, no removal involved). Readings reported,
  no new mark: (i) the 256^3 reference R = P_B1/P_A (0.5 < k <= 1, z = 0) at n 48 (seeds 1-24: round 1, X2, X13);
  (ii) the frozen P3 RSD statistic ((P2/P0)_B1/(P2/P0)_A - 1, k <= 0.1, z = 0.5, weighted) at n 48 (seeds 1-4 from
  step 2, 5-8 from X2, 9-24 from X13) against the frozen +4 to +6 % mark, beside step 2's n 8 FAIL.
- **X14: B2, nu = +0.05 onset, s8, seeds 5-24** (40 jobs). P2's B2 rows (B2/A and "B2 below B1") at n 48 with X13's A
  and B1, beside round 1's n 8.
- **X15: round-3 fixed-removal flipped runs at seeds 25-40** (as X11; 112 jobs). P1 for B against 1 % and 0.3 %, P2
  reported; beside seeds 1-24.

## Round 4 (2026-12-19, pods node05, node12, node24 from 02:48 UTC)

Registered 2026-12-19 02:52 UTC, before any round-4 run. Nothing above is changed. Last new start 13:18 UTC
(10.5 h), everything pushed by 14:18 UTC (11.5 h). Results in out/round4_* and STAGE5.md. Mean ± SE (sd/√n) and n
on every number. Stricter readings where the wording is ambiguous are marked **(J)**. No extras beyond items 1-3.

### Sizing (from STAGE3/STAGE4 measured walls and peaks; budgets 1.3 x peak, <= 80 threads per pod)

| job | wall (measured, under load) | peak | budget | jobs | lane-hours |
|---|---|---|---|---|---|
| 256^3 B fa (item 1) | 950-1200 s | 9.8 GB | 12.7 GB | 32 | ~10 |
| 256^3 twin (item 1) | 315-360 s | 5.8 GB | 7.5 GB | 16 | ~1.5 |
| 512^3 B1 s8 (item 2) | 7680-8790 s | 77.6 GB | 101 GB | 8 | ~20 |
| 512^3 B2 s8 (item 2) | 5320-5450 s | 77.6 GB | 101 GB | 8 | ~12 |
| 512^3 A s8 (item 2) | 2550-2625 s | 45.4 GB | 59 GB | 8 | ~6 |
| 256^3 hist, B1 s8, A s8, twin (item 3) | 340-1200 s | 5.8-9.8 GB | 7.5-12.7 GB | 64 | ~11 |

One 512^3 B fits per pod at a time (2 x 101 GB > 163 GB). Item 2's 16 B runs need ~32 single-lane hours; the three
pods give ~25 before the last start once item 1 has used pod 1 for ~2 h. **Item 2's B2 is therefore cut whole now**
(the task's own rule: "if the budget is short, cut B2 whole and keep B1 and A"). The 256 Mpc/h box may be slower than
the 512 one (more halos); if B1 still cannot start all 8 before ~11:30 UTC (2.6 h wall before the 14:18 push), the
reverse-priority rule applies (item 3 before item 2's B1 would be cut; item 1 is first).

### Item 1: amplitude scaling of B's large-scale offset

- Runs: B1, B2 and the onset twin, nu = +0.05 onset, fixed amplitude (fa), 256^3, production settings, seeds 1-4 x 2
  phases, at 0.5x and 1.5x the fa amplitude (sigma8 of the shared base cosmology 0.4055 and 1.2165 instead of 0.811,
  twins and models alike; production.py's new P3_AMP, default 1, tested). 1x: round 1's fa runs (onset B has no
  removal, so the fix does not change them; checked bitwise on B1 s1p at P3_AMP = 1).
- Statistic: dev = (P/P_twin over k <= 0.05 at z = 0, mode-weighted, paired) / ODE [D/D_twin]^2 - 1 (P1's), mean ± SE
  (n 8) for B1 and B2 at each amplitude.
- Reading per variant, on r = dev(1.5x)/dev(0.5x) with its SE by the delta method: "second order" if r is in [6, 12],
  "amplitude-independent" if in [0.7, 1.4], otherwise "unclear". **(J)** a reading needs r's whole 2-SE interval inside
  the range; if the interval crosses a range edge, "unclear".
- s8 runs on the same curve: the s8 runs start at extra_scale x the fa amplitude (B1 1.194, B2 1.231). Their dev
  (round 1 s8 runs, seeds 1-4, P/P_twin at k <= 0.05, z = 0, against the s8 ODE expectation) is compared with the fa
  curve interpolated at that amplitude (power law through the two bracketing amplitudes, 1x and 1.5x). "Fits" if the
  difference is within 2 SE (SEs in quadrature); otherwise "does not fit".

### Item 2: box study (512^3 particles in a 256 Mpc/h box, nu = +0.05 onset, s8)

- B1 and A, seeds 1-4 x 2 phases (n 8; B2 cut, above). production.py's new P3_BOX (default 512, tested).
- Statistic: R = B1/A, mode-weighted over 0.5 < k <= 1 h/Mpc at z = 0, beside the existing 256^3 (n 48) and 512^3
  (n 12) values in the 512 Mpc/h box.
- Reading: "converged" if the change from 512^3/512 box to 512^3/256 box, R_256box/R_512box - 1, with its 2 SE, lies
  within ±0.5 %. Different boxes have different modes, so the two are not paired: SE = quadrature sum. **(J)** the
  512-box value is the same seeds' (1-4, n 8); the n 12 value is reported beside it. Otherwise "not converged".
- A runs may start on pods 2 and 3 beside B1 (placement recorded as a deviation from "A on pod 1").

### Item 3: growth history, re-registered (only after item 1 is scored)

- **(J)** Not run if item 1 reads "amplitude-independent" for B1 or for B2 (reason reported).
- Runs: the history-matched LCDM run (round3_hist.py as corrected, B1's linear D(a), impulse at onset), B1 s8, A s8 and
  the onset twin, seeds 25-32 x 2 phases (n 16), 256^3.
- Validity (new): P_hist/P_twin over k <= 0.05 divided by the linear expectation [(D_B1(z)/D_B1(0)) / (D_twin(z)/
  D_twin(0))]^2 (B1's linear ODE at s8), minus 1, within 0.5 % at every z in {2, 1, 0.5, 0} (mean over n 16).
- Statistic: q = E_H/E_B1, E = P/P_A - 1 over 0.5 < k <= 1 at z = 0, per realisation.
- Prediction: "history does not explain it" if mean(q) + 2 SE < 0.5; otherwise the prediction fails. Invalid if the
  validity check fails.

## Round 5 (2026-12-19, pods node18, node30, node31, node33 from 14:15 UTC)

Registered 2026-12-19 14:18 UTC, before any round-5 run. Nothing above is changed. Last new start 00:45 UTC,
everything pushed by 01:45 UTC (the usual limits, stricter reading). Results in out/round5_* and STAGE6.md. Mean ± SE
(sd/√n) and n on every number. No extras. Cut order if short: item 4, then 3, then 2; never item 1; never seeds.
Stricter readings where the wording is ambiguous are marked **(J)**. Checked before registering: round 3's 512^3
b_512 A and B1 s8 outputs for seeds 1-4 (both phases) exist on the shared home; the s8 256^3 B1 (X2) and B2 (X14)
outputs for seeds 5-8 exist.

### Sizing (measured in STAGE3-5; budgets 1.3 x peak; <= 80 threads per pod)

| item | jobs | wall each (measured) | peak | budget | lane-hours | placement |
|---|---|---|---|---|---|---|
| 1: 512^3 B2 s8, seeds 1-4 | 8 | 5320-5450 s (B2 fa) | 77.6 GB | 101 GB | ~12 | pods 1-2, one B lane each: 4 + 4 in sequence, ~6 h |
| 2: 256^3 B1, B2 fa at 1x and 1.5x, seeds 5-8 | 32 | 950-1200 s | 9.8 GB | 12.7 GB | ~10 | pod 3 first |
| 3: 256^3 in 256 Mpc/h, B1 and A s8, seeds 101-148 | 192 | B1 ~1000 s, A ~340 s | 9.8 / 5.8 GB | 12.7 / 7.5 GB | ~37 | pod 3 after item 2; small lanes elsewhere |
| 4: 512^3 B1 and A s8, seeds 7-8 | 4 + 4 | B1 7680-8884 s, A 2550-2863 s | 77.6 / 45.4 GB | 101 / 59 GB | ~10 + 3 | pod 4 (B1 in sequence, ~9.6 h; last start ~21:30) |

Disk: ~10 MB per result directory, z = 0 snapshots only for seed 1 phase + (~2 GB per 512^3 variant): well inside 635 GB;
pools stop starting jobs below 150 GB free. **Everything fits: no cut.** Items 2 and 3's 256^3 jobs may also use the
memory left on pods 1, 2 and 4 beside their single 512^3 B lane, through a cap that keeps 101 GB free for that lane's
next B start (non-B jobs <= 62 GB per pod); no other 512^3 B ever runs on pods 1-2 (recorded as a deviation).

### Item 1: B2/A at 512^3 (512 Mpc/h, nu = +0.05 onset, s8, seeds 1-4 x 2 phases, n 8)

- R = P_B2/P_A, mode-weighted over 0.5 < k <= 1 h/Mpc at z = 0; A = round 3's b_512 runs (same seeds and phases).
- d = R(B2/A) - R(B1/A, 512^3, same realisations: round 3 b_512), paired per realisation, mean ± SE (n 8).
- **"ordering holds"** if mean(d) > 2 SE; otherwise "ordering does not hold at 2 SE". (This is the measured 256^3
  ordering, B2 above B1; the frozen P2 expected B2 below B1, and that FAIL stands.)
- Reported, no mark: R(B2/A, 512^3)/R(B2/A, 256^3) - 1 paired over the same realisations (256^3: round 1).

### Item 2: is the s8 large-scale offset the model's own second-order term? (256^3, seeds 5-8 x 2 phases, n 8)

- Runs: B1 and B2, nu = +0.05 onset, fa at 1x and 1.5x (P3_AMP = 1, 1.5); s8 from X2 (B1) and X14 (B2), seeds 5-8.
- Per realisation, over k <= 0.05 at z = 0 (mode-weighted mean of the per-bin ratio): m = [P(1.5x)/(2.25 P(1x)) - 1]
  / 1.25; predicted P_s8/P_fa(1x) = A^2 (1 + m A^2)/(1 + m), A = production.setup's extra_scale at full precision
  (B1 1.1941921865764258, B2 1.2587...); measured = P_s8/P_fa(1x) over the same band; x = measured/predicted - 1.
- **"second order in the model's amplitude"** if |mean(x)| + 2 SE <= 0.3 % (n 8), per variant; otherwise "not explained".
- Reported, no mark: the s8 offset per k bin, P_s8/(A^2 P_fa(1x)) - 1, for every bin up to k = 0.1.

### Item 3: box at fixed mesh spacing (256^3 in a 256 Mpc/h box, s8, B1 and A, seeds 101-148 x 2 phases, n 96)

- R = P_B1/P_A over 0.5 < k <= 1 at z = 0, paired per realisation, mean ± SE (n 96).
- **"box-converged at 1 %"** if |R/R_ref - 1| + 2 SE <= 1.0 %, R_ref = 512^3 in the 512 Mpc/h box, seeds 1-6
  (n 12, 1.0400 ± 0.0023), SEs in quadrature; otherwise "not converged at 1 %". Round 4's "not converged" at 0.5 %
  stands and is not rescored.

### Item 4: precision only (512^3, 512 Mpc/h, s8, B1 and A, seeds 7-8 x 2 phases)

Pooled B1/A over 0.5 < k <= 1 at z = 0 for seeds 1-8 (n 16) beside the n 12 value. No reading.

### Round 5 extension (precision only, no reading) (appended 2026-12-19 20:54 UTC; no extension data exist)

Eli, 20:05 UTC: "Keep running stuff until the pods die or I tell you to stop." Only adds seeds to measurements
registered tonight, same settings and phases; no new reading, no rule change; reported separately from the registered
readings, which stay as registered. A run starts only if its estimated end is <= 01:30 UTC (512^3 B2 1.76 h: last start
23:40; 256^3 B1 ~0.3 h: last start 01:10); anything unfinished at 01:30 is reported as not done. One 512^3 B per pod.

- **E1 (first): item 1's B2/A at 512^3, 512 Mpc/h, nu = +0.05 onset, s8, seeds 5-8 x 2 phases** (8 B2 runs; A and B1
  for these realisations exist: round 3's X9 for seeds 5-6, item 4 for seeds 7-8). Reported: B2/A and d = B2/A - B1/A
  pooled over seeds 1-8 (n up to 16) beside item 1's registered n 8, no reading.
- **E2 (small lanes): item 3's 256^3 / 256 Mpc/h B1/A at further seeds 149-248 x 2 phases**, in seed order. Reported:
  pooled R over every complete seed (both phases, B1 and A) beside item 3's n 96, no reading; seeds not complete by
  01:30 are listed as not done.

#### Extension stopped (appended 2026-12-19 21:22 UTC)

Stopped at 21:21 UTC by Eli's decision, to free the pods for Round 6: every extension pool controller and job (E1, E2)
was stopped by PID; nothing else was touched. Finished runs stay on disk (E1: none; E2: B1 seeds 149-156, A seeds
149-161, both phases, in $P3_WORK/r5/out/ext_box); unfinished runs are "not done"; nothing from the extension is scored.

## Round 6 (2026-12-19, pods node18, node30, node31, node33, node34)

Registered 2026-12-19 21:24 UTC, before any round-6 run. Nothing above is changed.

Eli's text, verbatim:
"""
PAPER 3, ROUND 6 (4 pods). Register in PREDICTIONS.md "Round 6", pushed before any run. No extras.
Question: is B/A over 0.5 < k <= 1 at z = 0 converged in mesh spacing at 512^3/512 (spacing 1 Mpc/h)?
All runs nu = +0.05 onset, s8, paired phases. Cut order if short: item 3, then item 2. Never seeds.

Item 1 (gate, cheap): is a 128 Mpc/h box usable? 128^3 in a 128 box (spacing 1), B1, B2 and A,
seeds 201-296 x 2 phases (n 192). R = B1/A and B2/A.
Reading for B1: "128 box usable" if |R/R_ref - 1| + 2 SE <= 1.0 %, R_ref = 256^3/256 box (1.0401, n 96),
SEs in quadrature. B2 is reported with no mark (no 256-box reference exists). Item 2 runs only if usable.

Item 2: spacing 0.5 in the small box. 256^3 in a 128 box, B1, B2 and A, seeds 201-400 x 2 phases (n 400).
Statistic per variant: c = R(spacing 0.5, this item) / R(spacing 1, item 1, same seeds 201-296 where
both exist, paired; otherwise unpaired with SEs in quadrature) - 1.
Reading per variant: "mesh-converged at 1 %" if |c| + 2 SE <= 1.0 %; otherwise "not converged",
and report c as the measured correction.

Item 3: spacing 0.5 in the 256 box, independent of item 1. 512^3 in a 256 box, B1 and A, seeds 5-9 x 2 phases
(10 new, pooled with round 4's seeds 1-4, n 18). One 512^3 B per pod at a time.
Statistic: R / R(512^3/512, n 16) - 1, SEs in quadrature. Same reading and mark as item 2, reported
beside it. If items 2 and 3 disagree by more than 2 SE, say so; no combined verdict.

End with STAGE7.md: readings table, deviations, cuts.
"""

Eli's instruction at ~21:25 UTC, before any round-6 run, replacing the earlier 01:30 limit and up-front cuts: "Use all
5 pods for however long as they can stay up." So: five pods (node34 added; paper 2's extension there was stopped by the
coordinator, none of its processes were running at 21:24), no fixed end, nothing cut up front. **Rule:** if the pods
die mid-item, the unfinished item is recorded as cut ("not done: pods ended"), never partly scored and never with fewer
seeds; cut order item 3, then item 2. Results are pushed as each item is scored, STAGE7.md at least hourly from 01:00.

### Interpretation (stricter reading where ambiguous, marked (J))

- R = P_B/P_A, mode-weighted over 0.5 < k <= 1 h/Mpc at z = 0, paired per realisation (same seed and phase).
- Item 1: R_ref = round 5 item 3, 1.0401 ± 0.0020 (n 96; the stopped extension's seeds are not used). (J) The SE term is
  the quadrature sum of item 1's SE of R/R_ref and R_ref's own SE. B2: reported, no mark.
- Item 2 runs only if item 1 reads "128 box usable" for B1. (J) c is computed paired over the realisations that exist in
  both items (seeds 201-296 x 2 phases, n 192) and that paired c is the reading; the unpaired c (all n 400 against item
  1's n 192, SEs in quadrature) is reported beside it. Per variant (B1, B2): "mesh-converged at 1 %" iff |c| + 2 SE <=
  1.0 %; otherwise "not converged", with c reported as the measured correction.
- Item 3: round 4's 512^3 / 256 Mpc/h B1 and A for seeds 1-4 (both phases) exist on the shared home (checked: 16 result
  files); 10 new B1 and 10 new A (seeds 5-9) give n 18. Reference: 512^3/512 Mpc/h, seeds 1-8 (n 16: rounds 3 and 5),
  1.0411 ± 0.0019. c3 = R/R_ref - 1, SEs in quadrature; same reading. If |c2(B1) - c3| > 2 x the quadrature SE, it is
  stated; no combined verdict.

### Estimates (measured walls and peaks; budgets 1.3 x peak; <= 80 threads per pod; one 512^3 B per pod)

| item | jobs | wall each | peak | lane-hours | estimate |
|---|---|---|---|---|---|
| 1: 128^3 / 128 Mpc/h | 576 | B 110 s, A 52 s (timing run, 4 threads) | 1.3 GB | ~14.5 | 5 pods x 20 lanes: ~21:30 to ~21:50 |
| 2: 256^3 / 128 Mpc/h | 1200 | B ~1214 s, A ~362 s (256^3/256 box) | 9.8 / 5.8 GB | ~310 | 5 pods x 10 lanes: ~22:00 to ~04:15 |
| 3: 512^3 / 256 Mpc/h | 10 + 10 | B1 8100-8900 s, A ~2770 s | 77.6 / 45.4 GB | ~32 | after item 2 (5 pods, one B each): ~04:15 to ~09:15 |

(J) Order: item 2 has priority over item 3 (item 3 is cut first). A 512^3 B (101 GB) would take the memory of eight
item-2 lanes, so item 3 starts only once item 2's last job has started; if item 1 reads "not usable", item 2 is not run
and item 3 starts at once.

### Round 6 addendum (Eli; registered 2026-12-19 21:26 UTC, before any run it covers)

Eli's text, verbatim:
"""
ADDENDUM TO ROUND 6. Register in PREDICTIONS.md "Round 6" before any run.

Item 0 (first): the Rust test removal_uniform_per_volume_clustered cannot fail (deposit() divides by the mean
weight). Rewrite it on the unnormalised deposit, and show it FAILS on a deliberately wrong kernel before
restoring the right one. Then rerun the round-3 removal checks that relied on it and report.

Item 0b: merge paper3-b1prime into paper3-stage0 after its 6 Rust tests and gate pass on the pod.

Add variant B1p to items 1 and 2 (same seeds, s8), and run B1p at 256^3 in the 512 box, s8,
seeds 1-4 x 2 phases (n 8).
Statistic: g = P_B1p / P_B1 - 1 over 0.5 < k <= 1 at z = 0, paired, at mesh spacing 2, 1 and 0.5 Mpc/h.
Reading at spacing 0.5: "numerical" if |g| + 2 SE <= 1.0 %; "persists" if g - 2 SE >= 1.5 %;
otherwise "unclear". Report g at all three spacings and B1p/A beside B1/A. No reading from the trend.
"""

State when registered: item 1's B1, B2 and A at 128^3 (576 jobs) have been running on all five pods since 21:26 UTC;
they do not depend on the removal test and are not stopped (deviation). No other round-6 job has started.

**Item 0.** (i) Rewrite `removal_uniform_per_volume_clustered` (crates/gravity/tests/weights_exchange.rs) so the removed
mass field is computed from the *unnormalised* TSC deposit (deposit() x the mean weight at the time it is called), with
the marks of round 3 unchanged (misplaced 0; total weight on goal; removed field's fundamental mode < 2 % of its mean).
(ii) In a scratch clone on a pod (never on the branch, never used for production), replace the round-3 kernel by the
round-1/2 kernel (fraction r / rho_i): the rewritten test must FAIL there; the old test is also run on that wrong kernel
to show whether it could fail. Logs go to paper3/out/round6/. (iii) The correct kernel with the rewritten test must
PASS. If it fails on the correct kernel: recorded as a FAIL, item 0b is not merged and no B1p runs. (iv) "The round-3
removal checks that relied on it" (J): the round-3 (a) unit-test reading (STAGE4: "4/4 pass" for weights_exchange.rs)
is re-reported with the rewritten test, marks unchanged; the round-3 gate and rerun are production runs scored from
P(k) and did not rely on the test, so they are not rerun. Rust builds run only on a pod whose job threads leave room
under 80 (after item 1 ends).
**Item 0b.** On a pod: the six Rust tests of paper3-b1prime (U1, U2 and the four existing exchange tests, with item
0's rewritten test in place of the round-3 one) and its registered gate G1-G3 (PREDICTIONS_B1PRIME.md: G1 64^3 null
bitwise, G2 mass schedule 1e-6, G3 B1p fa seed 1 both phases within 0.3 % of the ODE at every z), rerun on the pod
build. Only if all pass: `git merge --no-ff origin/paper3-b1prime` into paper3-stage0 (no force-push; main, tags and
v2.2-dev untouched). Any fail: no merge, no B1p runs, recorded as a FAIL.
**B1p runs (only after 0b merges).** B1p (s8) is added to item 1 (128^3/128, seeds 201-296 x 2) and item 2
(256^3/128, seeds 201-400 x 2, with item 2's condition), and run at 256^3/512 Mpc/h, seeds 1-4 x 2 (n 8). B1 at
256^3/512 for seeds 1-4 exists (round 1's B1 s8; its P(k) is bitwise the step-2 rerun's), so no extra B1 runs.
g = P_B1p/P_B1 - 1 over 0.5 < k <= 1 at z = 0, paired per realisation, at spacing 2 (256^3/512), 1 (128^3/128) and
0.5 (256^3/128). Reading at spacing 0.5 only: "numerical" if |g| + 2 SE <= 1.0 %; "persists" if g - 2 SE >= 1.5 %;
otherwise "unclear". (J) If item 2 is not run, the reading is "not done". g at all three spacings and B1p/A beside B1/A
are reported; no reading from the trend.
**Time and cuts.** No fixed end. Items 0 and 0b are never cut. If the pods die: item 3, then item 2 (B1p inside an item
goes with it); an unfinished item is recorded as cut ("not done: pods ended"), never partly scored.

## Round 7 (2026-12-20, pods node27, node29, node37 from ~16:42 UTC)

Registered 2026-12-20 16:44 UTC, before any round-7 run. Nothing above is changed. Pods node13 and node23 are paper 2's
and are not used. 12 h mark ~04:42 UTC Dec 21; last new start 03:12 UTC (10.5 h), everything pushed by 04:12 UTC
(11.5 h). Results to $P3_WORK/r7/out (small files to git), STAGE8.md. Stricter readings where ambiguous are marked (J).

Eli's text, verbatim:
"""
PAPER 3, ROUND 7 (cosmology-sims, paper3-stage0; PREDICTIONS.md "Round 7")
Question: does the small-scale effect scale with the coupling, and flip sign with it?
All runs 256^3 in a 256 Mpc/h box, onset, s8, readings A, B1, B2, seeds 101-148 x 2 phases (n 96).
Reference: nu = +0.05, same box and seeds (round 5 item 3 for B1 and A; run B2 if missing).
E(nu) = R - 1, R = B/A over 0.5 < k <= 1 at z = 0, for B1 and for B2.
Item 1: nu = +0.02. Reading per variant: "linear in nu" if the 2-SE interval of E(0.02)/E(0.05) lies inside [0.25, 0.55]; otherwise "not linear", with the ratio.
Item 2: nu = -0.05. Gate first: P1 (k <= 0.05 against the linear ODE within 0.3 %) for A, B1, B2 on seed 101. Reading per variant: "sign flips" if E(-0.05) < 0 by at least 2 SE. Report E(-0.05)/E(+0.05), no mark.
Item 3: nu = +0.01, same reading as item 1 against [0.1, 0.3].
Also report, no mark: the large-scale offset from the ODE at each nu.
Cut order: item 3, then item 2. End with STAGE8.md.
"""
General rules: register each before any of its runs; no extras; nothing deleted; cuts are whole items, never seeds.

### Settings and references

- "onset, s8" = round 5's settings exactly: production.py setup for job `<X>_nu<+-v>_s8_s<seed><p|m>` (onset at z_on = 3,
  sigma8 = 0.811 base, s8 normalisation by production.s8_scale, split 4, 200 steps from z = 49), P3_N = 256,
  P3_BOX = 256, round-4 build ($VENV_p3r3, package 3a56623, paper3 code 950543b in $P3_WORK/r4/cs: the code round 5
  item 3 used; removal is round 3's fixed kernel, which nu < 0 needs).
- Reference nu = +0.05: round 5 item 3's B1_nu+0.05_s8 and A_nu+0.05_s8, seeds 101-148 x 2 phases (192 result files in
  $P3_WORK/r5/out/item3, checked). **B2 at +0.05 does not exist there: it is run** (96 jobs).
- Large-scale offset (no mark): (J) needs the LCDM twin in the same box and seeds; twin_onset_fa (shared by every onset
  coupling) at 256^3/256 Mpc/h, seeds 101-148 x 2, is run (96 jobs). Offset = [P/P_twin over k <= 0.05 at z = 0] /
  [extra_scale^2 x ODE (D/D_twin)^2] - 1, per realisation, mean ± SE, for A, B1, B2 at each nu.

### Statistics

- E_i(nu) = R_i - 1 per realisation i (R mode-weighted over 0.5 < k <= 1 h/Mpc at z = 0, B and A of the same
  realisation). E(nu) = mean ± SE (n 96).
- **Ratio and its SE (fixed now):** rho = mean_i E_i(nu) / mean_i E_i(0.05), the two means over the same 96
  realisations (paired); SE by the delta method with the paired covariance:
  var(rho) = rho^2 [var(m_nu)/m_nu^2 + var(m_05)/m_05^2 - 2 cov(m_nu, m_05)/(m_nu m_05)], with var(m) = s^2/n and
  cov(m_nu, m_05) = cov_i(E_i(nu), E_i(0.05))/n. 2-SE interval = rho ± 2 SE.
- Item 1 (nu = +0.02), per variant B1, B2: "linear in nu" iff [rho - 2 SE, rho + 2 SE] lies inside [0.25, 0.55];
  otherwise "not linear", with rho ± SE.
- Item 3 (nu = +0.01): the same against [0.1, 0.3].
- Item 2 (nu = -0.05), per variant: "sign flips" iff E(-0.05) + 2 SE < 0. rho(-0.05) reported, no mark.
- **Item 2 gate (before its production):** (J) "P1" is the frozen P1 statistic, which is defined at fixed primordial
  amplitude: A_nu-0.05_fa, B1_nu-0.05_fa, B2_nu-0.05_fa and twin_onset_fa, seed 101 both phases, 256^3/256 Mpc/h;
  dev(z) = [P/P_twin over k <= 0.05, paired] / ODE [D/D_twin]^2 - 1 (score_production.py's ODE). (J) Pass only if the
  mean over the two phases is within 0.3 % at every z in {2, 1, 0.5, 0}, for each of A, B1 and B2. If any fails, item 2
  stops and is reported as a gate FAIL; the other items continue.

### Estimates (measured walls at 256^3: 256 Mpc/h box at 4 threads, round 6; budgets 1.3 x peak; 80 threads per pod)

| block | jobs | wall each | budget | lane-hours |
|---|---|---|---|---|
| reference B2 +0.05 | 96 | ~1265 s | 12.7 GB | ~34 |
| twins | 96 | ~525 s | 7.5 GB | ~14 |
| item 1 (+0.02): A, B1, B2 | 288 | 525 / <=1616 / <=1265 s | 7.5 / 12.7 / 12.7 GB | ~91 (less: fewer created particles) |
| item 2 gate (-0.05 fa): A, B1, B2 | 6 | <= 1616 s | 12.7 GB | ~2 |
| item 2 (-0.05): A, B1, B2 | 288 | ~as item 1 | as item 1 | ~91 |
| item 3 (+0.01): A, B1, B2 | 288 | <= item 1 | as item 1 | ~91 (less) |
| total | 1062 | | | ~320 |

At 4 threads, memory (not threads) limits the lanes: ~12-16 per pod, ~40 on three pods, so ~8 h: 16:50 to ~01:00 UTC,
inside the 03:12 last start. **No cut is forced.** Order: reference B2 and twins, item 2 gate, item 1, item 2 (after
its gate passes), item 3. If time runs short, the cut order applies to whole items (item 3, then item 2), decided
before an item's first run starts. Disk: ~170 kB per result directory (~0.2 GB in all); no snapshots (seeds >= 101);
the pools keep starting only while >= 20 GB is free on the shared home (paper 2 needs ~50 GB of the ~164 GB free).

## Round 8 (2026-12-21, pods node10 and node19 from ~15:28 UTC)

Registered 2026-12-21 15:31 UTC, before any round-8 run. Nothing above is changed. node35 is paper 2's and is not used.
Pods end ~03:28 UTC Dec 22: last new start 01:58 UTC (10.5 h), everything pushed by 02:58 UTC (11.5 h). Results to
$P3_WORK/r8/out (small files to git), STAGE9.md. Stricter readings where ambiguous are marked (J).

Question (Eli): is the response linear on the negative side, and how curved is it on the positive side?
Setup: every run 256^3 in a 256 Mpc/h box, onset, s8 (round 5/7 settings, round-4 build $VENV_p3r3, $P3_WORK/r4/cs),
seeds 101-148 x 2 phases (n 96). E = R - 1 with R from `band` in score_production.py: sum_k N_k (P_B/P_A)_k /
sum_k N_k over bin centres 0.5 < k <= 1 h/Mpc at z = 0, B and A of the same seed, phase and nu (STAGE8's estimator).

### Item 1: nu = -0.02 and -0.01, readings A and B

- At nu < 0 the onset model only removes matter, so B1 = B2 (round 7: bitwise). B1 is run for all seeds; (J) B2 is
  run on seed 101 both phases at each nu (s8) and must be bitwise equal to B1 there (P(k) at every saved z). If not
  bitwise, item 1 reports B1 only, flags the mismatch, and B2 for all seeds is not run (no extra).
- Gate first (as round 7's, (J) the frozen P1 at fixed amplitude): A and B1 fa at nu = -0.02 and -0.01, seed 101 both
  phases; twins = round 7's twin_onset_fa_s101p/m (same box, seeds and code; the twin does not depend on nu). Pass iff
  |mean of the two phases of dev| < 0.3 % at every z in {2, 1, 0.5, 0} for each run type at each nu. If either nu
  fails, item 1's production is not run (gate FAIL reported).
- Reading: rho(nu) = mean E(nu)/mean E(-0.05) over the same 96 realisations, SE by round 7's paired delta method
  (covariance included); E(-0.05) = round 7 item 2's B1 (-5.799 ± 0.148 %). "linear in nu (negative side)" iff
  rho(-0.02) ± 2 SE lies inside [0.25, 0.55] AND rho(-0.01) ± 2 SE inside [0.1, 0.3]; otherwise "not linear", with both.

### Item 2: nu = +0.035, readings A, B1, B2 (no reading)

- Report E(+0.035) for B1 and B2 (mean ± SE, n 96).
- Fit per variant: E(nu) = a nu + b nu^2 (no intercept) through the four positive points nu = +0.01, +0.02, +0.035,
  +0.05 (round 7 items 3 and 1, this item, and round 5 item 3 / round 7's reference B2), by ordinary least squares on the
  four mean E values. **SEs (fixed now):** the realisations are shared across nu, so a and b's SEs come from a paired
  bootstrap over the 96 realisations: each resample draws 96 realisations with replacement and takes each drawn
  realisation's E at all four nu together, then refits; 2000 resamples, numpy default_rng(20261221); SE = sd of the
  resampled a and b. Reported with a, b, their SEs and their correlation. No mark.

### Sizing (round 7 measured walls at 4 threads; budgets 1.3 x peak; <= 80 threads per pod; 2 pods)

| block | runs | wall each | peak -> budget | lane-hours |
|---|---|---|---|---|
| item 1 gate (A, B1 fa at -0.02, -0.01, s101 p/m) | 8 | ~470 / ~730 s | 5.9 -> 7.6 GB | ~1.4 |
| item 1 bitwise B2 check (s8, s101 p/m at each nu) | 4 | ~730 s | 7.6 GB | ~0.8 |
| item 1 production (A, B1 at -0.02, -0.01) | 384 | ~470 / ~730 s | 5.8-5.9 -> 7.6 GB | ~64 |
| item 2 (A, B1, B2 at +0.035) | 288 | ~470 / <=1300 / <=1050 s | 5.8 / 9.8 / 9.8 -> 7.6 / 12.7 / 12.7 GB | ~75 |
| total | 684 | | | ~141 |

About 30 lanes on two pods (memory-limited at 4 threads): ~4.7 h, i.e. ~15:45 to ~20:30 UTC, well inside the 01:58 last
start. No cut is forced; the cut order (item 2, then item 1) applies to whole items if needed. Disk: ~0.19 MB per run,
~0.13 GB in all, no snapshots and no scratch (results and logs only; nothing to remove). Pools stop starting jobs if the
shared home falls below 20 GB free. Free at registration: 185 GB.

## Round 9 (2026-12-22, pods node02 and node15 from ~02:53 UTC)

Registered 2026-12-22 02:57 UTC, before any round-9 run (the nu = +-0.07 draft, approved by Eli with the change below;
this is the next free round name). Nothing above is changed. Pods end ~14:53 UTC: nothing starts that cannot finish
by 14:33 UTC. The other three new pods are paper 2's. Results to $P3_WORK/r9b/out (small files to git), STAGE11.md.
Stricter readings where ambiguous are marked (J).

### Item A: nu = +0.07 and nu = -0.07 (round 8 configuration)

- Runs: 256^3 in a 256 Mpc/h box, onset, s8, round-4 build ($VENV_p3r3 = 3a56623; $P3_WORK/r4/cs), seeds 101-148 x 2
  phases (n 96). nu = +0.07: A, B1, B2. nu = -0.07: A and B1; B1 = B2 at nu < 0, checked bitwise on seed 101 both
  phases at s8 (as round 8).
- Gate (as rounds 7-8, the frozen P1 at fixed amplitude): seed 101 both phases, twins = round 7's twin_onset_fa_s101p/m;
  (J) every production variant is gated: A, B1, B2 at +0.07; A, B1 at -0.07. Pass iff |mean dev| < 0.3 % at every z in
  {2, 1, 0.5, 0}. A gate fail stops that nu's production (reported).
- E = R - 1 with `band` (sum_k N_k (P_B/P_A)_k / sum_k N_k over bin centres 0.5 < k <= 1 at z = 0), B and A of the
  same seed, phase and nu. rho+ = E(+0.07)/E(+0.05) (E(+0.05): round 5 item 3's B1 and A, round 7's reference B2);
  rho- = E(-0.07)/E(-0.05) (E(-0.05): round 7 item 2). Same 96 realisations; paired delta-method SE with the
  covariance (round 7); **95 % interval = rho ± 1.96 SE.**
- **Reading (Eli):** "one curve, b < 0" HOLDS iff the 95 % interval of rho+ (B1) lies entirely below 1.4 AND the 95 %
  interval of rho- (B1 = B2) lies entirely above 1.4; otherwise it does not hold. Reported separately per side:
  "concave (positive side)" iff rho+'s interval < 1.4; "steeper than linear (negative side)" iff rho-'s interval > 1.4.
  (J) The reading uses B1 (the variant with both sides); B2 at +0.07 is run and reported (E, rho+) with no mark.
- Also reported, no mark: E(+-0.07), and round 8's fit E = a nu + b nu^2 refitted with +0.07 added (B1, B2; paired
  bootstrap as round 8).

### Item B (only if it fits after A): 512^3 in the 256 Mpc/h box, nu = +0.05, s8, A and B1, fresh seeds

- Seeds 10-11 x 2 phases (n 4 new; seeds 1-9 were used in rounds 4 and 6). (J) Seed count chosen to fit (sizing below).
- R = band(P_B1/P_A) at z = 0. **"spacing-converged in the 256 box"** holds iff the 95 % interval of
  R(h = 0.5)/R(h = 1) - 1 lies within ±1 %, with R(h = 0.5) from the new seeds only (n 4) and R(h = 1) = 512^3 in the
  512 Mpc/h box, seeds 1-8 (n 16, 1.0411 ± 0.0019); unpaired, SEs in quadrature, 95 % = 1.96 SE. The pooled value with
  round 4/6's seeds 1-9 (n 22) is reported separately, no mark.

### Sizing (measured walls at 4 threads unless noted; budgets 1.3 x peak; <= 80 threads per pod; 2 pods)

| block | runs | wall each | budget | lane-hours |
|---|---|---|---|---|
| A gate (fa, s101 p/m): +0.07 A, B1, B2; -0.07 A, B1 | 10 | 470-1500 s | 7.6-14.3 GB | ~3 |
| A bitwise B1 = B2 at -0.07 (s8, s101 p/m) | 4 | ~750 s | 7.6 GB | ~1 |
| A production +0.07: A, B1, B2 | 288 | ~470 / ~1500 / ~1400 s | 7.6 / 14.3 / 14.3 GB | ~90 |
| A production -0.07: A, B1 | 192 | ~470 / ~750 s | 7.6 / 7.6 GB | ~33 |
| B: 512^3/256 B1 (16 threads, one per pod at a time) | 4 | ~8900 s | 101 GB | 2 waves x 2.5 h |
| B: 512^3/256 A (16 threads) | 4 | ~2770 s | 59 GB | beside B1 |

A: ~127 lane-hours on ~28 memory-limited lanes, ~4.5 h (~03:05 to ~07:40). B: starts after A's last job has started:
two waves of one B1 per pod (A beside), ~07:40 to ~12:40, inside 14:33; a third wave would end after it, hence n 4.
Disk: A ~0.1 GB, B ~0.01 GB (no snapshots: seeds are not 1); no scratch (existing $P3_WORK/r4/cs clone, no bundle, no
clone), so nothing exceeds 1 GB and nothing is removed. Pools stop starting jobs if the shared home falls below 20 GB.
Free at registration: 97 GB.

#### Round 9 item B: correction (dated note, 2026-12-22 03:01 UTC, before any item-B run; the text above is unchanged)

- The registered item B compares h = 0.5 (512^3 in the 256 Mpc/h box) with h = 1 **in the 512 Mpc/h box** (1.0411 ±
  0.0019, n 16). That mixes box size and spacing. **Item B as corrected compares spacings in the same 256 Mpc/h box:**
  R(h = 0.5) = 512^3 in 256 Mpc/h and R(h = 1) = 256^3 in 256 Mpc/h, on the same fresh seeds, paired per realisation.
- **Seeds:** the registered seeds 10-11 are NOT fresh: they were used in round 2 (X7, flipped coupling, 256^3/512 Mpc/h)
  and round 3 extras (X13 and X14: B1, A and B2 at nu = +0.05, s8, 256^3/512 Mpc/h). Seeds 41-100 appear in no earlier
  output (searched $P3_WORK and git). **Corrected seeds: 41-42 x 2 phases (n 4).**
- **Runs (corrected):** B1 and A at nu = +0.05 onset, s8, seeds 41-42 x 2 phases, both at 512^3/256 Mpc/h (16 threads,
  one B1 per pod at a time, ~8900 s; A ~2770 s) and at 256^3/256 Mpc/h (4 threads, ~1214 / ~470 s). 16 runs.
- **Statistic and reading (corrected):** c_i = R_i(h = 0.5)/R_i(h = 1) - 1 per realisation (R by `band`, z = 0),
  mean ± SE (n 4); "spacing-converged in the 256 box" iff the 95 % interval mean ± 1.96 SE lies within ±1 %.
  Reported beside it, no mark: the pooled h = 0.5 value with seeds 1-9 (n 22) and, unpaired, the existing same-box
  h = 1 value (256^3/256 Mpc/h, seeds 101-148, 1.0401 ± 0.0020, n 96).
- Sizing unchanged in shape: after item A (~07:40 UTC), two waves of one 512^3 B1 per pod (A and the 256^3 runs beside
  them), ending ~12:40, inside 14:33. Disk ~0.03 GB, no scratch. If not settled before item A ends, item B is not
  started and is reported as not started.

## Round 10 (2026-12-22, pod node32 from ~15:13 UTC)

Registered 2026-12-22 15:17 UTC, before any round-10 run. Nothing above is changed. Eli's instruction supersedes "stop
at Round 9" for this item only. node06 is paper 2's. Pod ends ~03:13 UTC Dec 23: nothing starts that cannot finish by
02:53 UTC. Results to $P3_WORK/r10/out (small files to git), STAGE12.md. Stricter readings marked (J). Nothing is deleted.

### Growth-history test at the production configuration

- Configuration: 256^3 particles in a 256 Mpc/h box, nu = +0.05 onset, s8, round 7's build and settings ($VENV_p3r3 =
  3a56623; $P3_WORK/r4/cs: production.py sha256 bd02e926..., round3_hist.py sha256 3fdd200b..., both equal to git).
- New runs: the history-matched LCDM runs of round 3 (c) / round 4 item 3 (round3_hist.py, corrected amplitude): one
  with B1's linear D(a) (job histv2_<seed>) and one with B2's (job histB2v2_<seed>), seeds 101-148 x 2 phases (n 96 each;
  192 runs). Paired with the existing round 7 outputs, not rerun: A and B1 = round 5 item 3's A_ and B1_nu+0.05_s8
  (round 7's +0.05 reference), B2 = round 7's reference B2_nu+0.05_s8; twins = round 7's twin_onset_fa (for the validity
  check).
- **Gate (first):** rerun round 7's B2_nu+0.05_s8_s101p (4 threads, as committed) and require every saved P(k) array
  bitwise equal to the committed $P3_WORK/r7/out/ref one. If not equal, no history run starts (reported as a gate FAIL).
- **q, quoted from round 4 item 3:** "Statistic: q = E_H/E_B1, E = P/P_A - 1 over 0.5 < k <= 1 at z = 0, per
  realisation." Here E uses `band` (sum_k N_k (P/P_A)_k / sum_k N_k over bin centres 0.5 < k <= 1), the convention
  round 4 used; and for B2, q = E_H(B2's history)/E_B2.
- **Validity (round 4 item 3's, per variant):** P_hist/P_twin over k <= 0.05 divided by
  [(D_B(z)/D_B(0)) / (D_twin(z)/D_twin(0))]^2 (that variant's linear ODE at s8), minus 1, within 0.5 % at every z in
  {2, 1, 0.5, 0} (mean over n 96). (J) If it fails for a variant, that variant's reading is INVALID (q reported post hoc).
- **Reading (same rule as round 4 item 3), for B1 and B2 separately:** "history does not explain it" iff
  mean(q) + 2 SE < 0.5 (n 96); otherwise the prediction fails.
- No mark: q in the band at z = 2, 1, 0.5; and q(k) per k bin, (P_H/P_A - 1)_k/(P_B/P_A - 1)_k per realisation, mean ±
  SE, for every bin up to k = 1 at z = 0 and z = 2.

### Sizing (round 7 measured walls at 4 threads in this box; budgets 1.3 x peak; <= 80 threads)

| block | runs | wall each | budget | lane-hours |
|---|---|---|---|---|
| gate (B2 s101p rerun) | 1 | ~1205 s | 12.7 GB | 0.3 |
| history runs (B1's and B2's D(a)) | 192 | ~500 s (as round 7's twins, 495-511 s; history runs in the 512 box took 410-450 s at 8 threads) | 7.5 GB | ~27 |

20 lanes of 4 threads on the pod: ~1.4 h after the gate (~15:45 to ~17:15 UTC). **All 96 realisations fit; no seed is
cut.** Disk ~0.03 GB (P(k) only; no snapshots, no scratch). Free at registration: 390 GB.
