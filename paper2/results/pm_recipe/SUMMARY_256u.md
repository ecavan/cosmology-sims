<!-- Redacted copy: machine names, IP addresses and home paths replaced (4 lines). sha256 of the original: 6ca25a895394cf8a1fe68b04c86ffa597424edaf560eb07824f138ac6b44ecb7 -->
# Follow-up 20, pod 1 (pod21): does the flood recipe survive back-reaction?

Rules: PREDICTIONS_20.md (pushed in 2e50e4a before any run). This file is pushed in stages. Scripts:
scripts/fu20_pod1/. Large outputs on the pods' Lustre home, ~/runs_p2/br20 (not in git).

## Rung A. Stage 1 (04:20 UTC): code, adapter and run setup, written before any score is computed

**Clock.** Rung A's first build step started at **2026-12-18 03:43:38 UTC** (pod 1 log ~/runs_p2/br20/build.log). Give-up time
under the 4-hour rule: 07:43:38 UTC.

**Code: AsGRD, the maintained successor of asevolution.** It builds.

| piece | version |
|---|---|
| AsGRD | github.com/oyvach/AsGRD 2d212df501d818ce467b7069b9f5617b7b6b3bdb (HEAD on 2026-12-18) |
| LATfield2 (modified) | github.com/oyvach/LATfield2 9fe90ced25216e07d0aca20cdcd3aead9b177388 |
| asevolution (not used) | github.com/oyvach/asevolution e25ecf42b01e0b8dda7deed299320b11fe101210 |
| deps (built from source, build.sh, build2.sh) | OpenMPI 4.1.6, FFTW 3.3.10 (double and float), GSL 2.7.1, HDF5 1.14.3 parallel |

- Built with AsGRD's own makefile and flags (-DSINGLE -DPHINONLINEAR -DEXACT_OUTPUT_REDSHIFTS -DGW
  -DCIC_PROJECT_TIJ); only the include and library paths were set. Build: about 7 min for the deps, 10 s for AsGRD.
- No source file of AsGRD or LATfield2 was changed.

**The run (run_asgrd.sh): the shipped settings/cosmology.ini, with only these changed.**

| setting | shipped | here | why |
|---|---|---|---|
| xistar | 3.33e-4 | 3.3356410e-4 | L_C = xistar × c/H0 = 1 Mpc/h (parser.hpp: mu = H0 / (√2 xistar); our mu² = 1/(2 L_C²)) |
| astar | 0.33 | 0.6666667 | z_star = 0.5, as our P1a/P3a |
| aMG (field switched on) | 0.28 (0.85 astar) | 0.5666667 | the shipped ratio aMG/astar = 0.85 |
| Ngrid, boxsize | 256, 512 | 256, 128 | dx = 0.5 Mpc/h = L_C/2, as all our runs; box and L_C as P1a |
| tiling factor | 64 | 64 (Ngrid/4) | sc1 crystal |
| seed | 42 | 4 | |
| As_Courant (field substep, numerical) | 0.2 | **0.05** | see below |
| outputs | Pk only | snapshots of T00 and achi at 51 epochs; Pk of delta, achi at z = 0.1 | see below |
| back-reaction | on | on (run br_on_s4); off (run br_off_s4) | As_5th_force, As_5th_force_Newton, As_source_gravity all 1, or all 0 |

All else as shipped: symmetron (betastar = betastar2 = 1), random field ICs of amplitude 5e-22, RK4 field solver with
relativistic equations (As_rel_eom 2), GR, z_in = 100, Courant factor 10, Planck transfer function.

**Deviation: the field substep.** With the shipped As_Courant = 0.2 at our dx = L_C/2, the field went NaN within one
cycle of being switched on, in every test (128³, box 64, seed 999, before any science run):
- smoke128 (no snapshots): the achi power spectrum at z = 0.1 is all NaN;
- smoke128b-e (with snapshots; also with T00 only, achi only, without -DEXACT_OUTPUT_REDSHIFTS, and with
  -DH5_HAVE_PARALLEL): NaN particle positions at the first snapshot after aMG, abort (rc 134).

The shipped example has dx = 2 L_C; at dx = L_C/2 the stiff term in the field equation needs a smaller substep.
As_Courant = 0.05 (4x the substeps) ran clean to the end (asc05: 51 snapshots, no NaN, rc 0, 7 min on 32 ranks).
As_Courant = 0.02 (asc02) was also run at 128³ as a step-size check. As_Courant is a time-step setting, not a
physics parameter. The 128³ seed-999 runs are not scored.

**Epochs.** Snapshots at a = 0.30, 0.35, 0.40, 0.45 and every 0.01 from 0.50 to 0.92, plus z = 0.4, 0.3, 0.2, 0.1
(z written to 4 decimals because the settings parser keeps 512 characters per value). The run ends at its last
output, a = 0.92, so the end-of-run crashes seen in follow-up 18 are not reached. achi is written only from aMG on
(a >= 0.57): 38 field epochs.

**Adapter (convert.py): units only.**
- 1 + delta = T00 / mean(T00) on the snapshot grid. T00 is the projected particle energy density, the field's source.
- eps = clip((a*/a)³ (1 + delta) - 1, -1, 30) in f32, as symm's eps_into (cap 30, as all our runs). AsGRD's
  symmetron uses the same definition of symmetry breaking (rho_ssb = mean matter density at astar; parser.hpp sets M
  from astar).
- The field: AsGRD's achi is phi / (mu/√lambda), the vacuum value, so its local minimum is at achi² = -eps, as our
  chi. It is written as round(100 achi), clamped to [-127, 127], int8, as symm.rs line 224.
- Density dumps (dumps.txt) are the 51 T00 snapshots, with a = 1/(1 + z) from the output list.
- The condensed-cell rule and everything after it are flood_symm.measured() and compare(), unchanged (deep = 0.1; a
  deep piece is condensed if sum chi² > 0.25 sum(-eps)).

**Scoring (score.py and flood_symm.py, unchanged).**
- flood_symm.py --density-dumps (their density) --n 256 --box 128 --lc 1 --zstar 0.5 --om 0.313466 (their Omega_m)
  --cap 30 --mode A --da 0.005, with outputs at every field epoch.
- chance_baseline.parts / purity / offsets / chance / stats, imported unchanged: 200 periodic shifts of at least
  8 L_C, seeded from crc32("AsGRD_on,4,z") (and "AsGRD_off,4,z").
- Scored epochs (PREDICTIONS_20): condensed fraction >= 0.01 and both signs among condensed cells (at least one cell
  of each: the literal reading). An epoch counts if z_score >= 2.

**First look at the field (format check on asc05; no scoring).** achi is finite at every epoch. It starts at about
1e-21, grows to order one by a = 0.60, and then its box mean stays at +0.41 to +0.56 (rms 0.21-0.24). So one sign
dominates in that run. If that also holds in br_on_s4, few epochs may have both signs, and rung A could fail on the
epoch count.

## Rung A. Stage 2 (06:50 UTC): runs done; the flood is too slow; diagnosis and two variants, written before any score

**Runs.** Both 256³ runs finished cleanly, with all 51 snapshots, no NaN and rc 0:

| run | start (UTC) | end (UTC) | wall | ranks |
|---|---|---|---|---|
| br_on_s4 (back-reaction on) | 04:14 | 05:24 | 70 min | 32 |
| br_off_s4 (back-reaction off) | 04:22 | 05:31 | 70 min | 32 |

So rung A has usable snapshots well inside the 4-hour limit (07:43:38 UTC). They are finite, both runs completed, and
the field is written at 38 epochs.

**The pre-registered flood is too slow to finish before 14:00.**
- flood_symm on the full dump list starts at the first dump, a = 0.30. It warns that sites are already broken there.
- Progress: 10 steps from a = 0.405 to 0.455 took 2272 s (br_on) and 2210 s (br_off), with 2176 eigen tests.
- It has 161 steps to a = 0.92, and the broken region keeps growing, so it cannot finish in time.

**Diagnosis** (diag_dens.py on br_on_s4's dumps; no scoring). Their density is far more skewed at dx = 0.5 Mpc/h than
our landscapes. Most of the volume is below the mean, so most of the box is broken once a approaches a*:

| a | cells with 1 + delta < 0.01 | broken fraction (eps < 0), raw | broken, smoothed at R_s = 1 Mpc/h |
|---|---|---|---|
| 0.30 | 0.006 | 0.042 | 0.000 |
| 0.45 | 0.043 | 0.394 | 0.116 |
| 0.56 | 0.083 | 0.685 | 0.510 |
| 0.60 | 0.097 | 0.757 | 0.620 |
| 0.70 | 0.132 | 0.860 | 0.793 |
| 0.80 | 0.164 | 0.911 | 0.880 |
| 0.92 | 0.196 | 0.945 | 0.932 |

- The units are not at fault. eps follows symm's definition, and AsGRD's own symmetry-breaking density is the mean
  matter density at astar. Their field is zero until aMG = 0.5667 and condenses from a = 0.667 on (convert.py log:
  rms achi 0 at a <= 0.59, 0.15 at a = 0.60).
- By then 69-76 % of the box is broken. In our settings the broken fraction at the scored epochs was 0.38-0.44
  (DRAFT_RESULTS §4).
- The field takes one dominant sign. Its box mean is +0.02 at a = 0.60, +0.40 at a = 0.65 and +0.85 at a = 0.92 (rms
  0.41 falling to 0.14), in both runs.
- Back-reaction on and off agree closely in these field statistics: the box means agree to 0.002 at every epoch. The
  per-cell comparison is in compare_on_off.csv.

**Variant amg (an epoch choice, part of rung A).**
- The flood steps from the last dump before AsGRD switches its field on (a = 0.56; aMG = 0.5667), not from a = 0.30.
- Their field is not evolved before aMG, so no domain of theirs can form earlier.
- The recipe, the dumps from a = 0.56 on, the measured side, the shifts and the scored-epoch rule are all unchanged.
  Only the first flood step moves.
- The rung A reading is taken from this variant if it finishes. The all-dumps flood keeps running and is reported if
  it finishes too.

**Variant smooth (extra, labelled, no reading).**
- As amg, but each density dump is Gaussian-smoothed at R_s = 1 Mpc/h (sigma = 2 cells, periodic) before the flood.
  That is the smoothing our P1a landscapes carry.
- The measured side (their raw eps and field) is not touched.
- Reported as an extra only, because smoothing changes their density, not just its units.

## Rung A. Stage 3 (07:00 UTC): reading

**Correction to stage 2.** The field condenses between a = 0.60 and 0.61, not "from a = 0.667". At a = 0.60 only 94
cells are condensed, at a = 0.61 74 % of the box is. The rms of achi is 0 at a <= 0.59 and 0.15 at a = 0.60.

**Usable snapshots: yes,** inside the 4-hour limit. Both runs ended cleanly at 05:24 and 05:31 UTC; the limit was 07:43.

**The reading uses variant amg** (stage 2: the flood steps from a = 0.56). It finished in about 5 min. Files in
r256u: flood_ and chance_br_on_s4_amg.csv, score_br_on_s4_amg.log.

| quantity | value |
|---|---|
| field epochs | 40 |
| scored epochs (condensed fraction >= 0.01 and both signs among condensed cells) | 27 (a = 0.61 to 0.84) |
| epochs counting (z_score >= 2) | **0 of 27** |
| z_score on scored epochs where it is defined | -0.19 to +0.15 (14 epochs, a = 0.61 to 0.73) |
| scored epochs with purity = chance purity = 1, sd 0 (z undefined, does not count) | 13 (a = 0.74 to 0.84) |

**Reading (PREDICTIONS_20): "does not transfer"** (0 of 27 scored epochs, rule: at least 75 % and at least 3).

**Why: a degenerate test, not a fair one.** The verdict is a null as the rule defines it. But it says little about
whether the recipe works:
- Their broken region percolates. 69 % of the box is broken when the field switches on (a = 0.56), and 74-94 % is
  condensed afterwards. Our settings had 0.38-0.44 at the scored epochs.
- The flood therefore predicts **one domain** at every step: the whole broken region is one connected piece,
  unstable at its first test.
- A single predicted domain scores purity = the share of the majority sign. A periodic shift of a box-filling domain
  gives the same number, so skill is about 0 by construction.
- Their field takes one dominant sign: positive cells 70 % of condensed at a = 0.61, 99.9 % by a = 0.75, 100 % from
  a = 0.85 on. Domains (>= 8 cells, condensed) fall from 221 to 1-2.
- So this run cannot separate a working recipe from a failing one. Matching their regime to ours (broken fraction
  near 0.4 when domains form) would need a different astar/aMG choice, or coarser cells. That is a run-setup choice
  for Eli, not made overnight.

**Extra "smooth" (density smoothed at R_s = 1 Mpc/h before the flood; no reading).** It also predicts one domain at
every step. z_score is -1.47 to +0.33 over the 14 defined scored epochs; 0 of 27 at >= 2.

**The all-dumps flood** (from a = 0.30, as first launched) is still running on the pod and will not finish before
14:00. It is not used.

**Back-reaction on against off** (compare_on_off.csv; same seed, same epochs; no reading), over 36 epochs with
condensed fraction >= 0.01:
- condensed in both runs, sign differs: 0 to 0.26 % of cells (the same after the best global flip; no flip helps);
- condensed in only one run: 0.001 % to 0.25 % of the union.

So switching AsGRD's back-reaction off barely changes their domain map, at L_C = 1 Mpc/h, beta = 1, z_star = 0.5.

**Ladder.** Rung A reached a reading, so the ladder stops at rung A ("stop at the first rung that succeeds"). Rung B
science runs are not started. The rung B gate runs started as a hedge are reported below.

## Rung B gates (hedge, run on the branch; no science run, since rung A gave a reading). Stage 1 (07:05 UTC)

Code: branch fu20-rungB-fifth-force, 8247524 (unmerged). Gate details: the PREDICTIONS_20 addendum (b63e207).

**Gate 2a (G5: n 128, box 512, L_C 8, z_star 1, beta 1): FAIL.** Measured P_beta/P_0 = **1.0724** against the predicted
1.1433 (k <= 0.1 h/Mpc, 2552 modes): measured/predicted = 0.938.

| k (h/Mpc) | 0.016 | 0.027 | 0.039 | 0.050 | 0.063 | 0.075 | 0.087 | 0.099 |
|---|---|---|---|---|---|---|---|---|
| measured | 1.0137 | 1.0305 | 1.0407 | 1.0524 | 1.0598 | 1.0684 | 1.0796 | 1.0893 |
| predicted, beta = 1 | 1.0181 | 1.0445 | 1.0713 | 1.0971 | 1.1224 | 1.1434 | 1.1595 | 1.1730 |
| beta = 1/√2, no reading | 1.0090 | 1.0221 | 1.0352 | 1.0478 | 1.0599 | 1.0700 | 1.0776 | 1.0840 |

- The measured enhancement is close to the linear prediction for beta² = 1/2, within 0.5 % per bin. So the force acts
  about half as strongly as DLMW12's G_eff expects.
- The unit test of the force itself passes: a cosine field gives coef chi grad chi.
- So the factor of 2 lies either in the coefficient or in the field's linear response delta chi inside symm. It has
  not been found. The G5 runs end with a single domain (symm CSV: domains_condensed = 1, mean |chi| = 0.92), so walls
  are not the cause.
- Gate 1 and gate 2b (C seed 4) are still running. Their results come in the next stage.

## Parent-session judgement calls (about 07:00 UTC; flagged for Eli, not rulings)

1. Rung A's reading stands as reported: "does not transfer", degenerate. A degenerate test does not answer the
   question, so it does not count as the rung "succeeding". The ladder continues to rung B, and both are reported.
2. Gate 2a's factor (measured ≈ the beta² = 1/2 prediction) was to be checked as a possible convention bug in the new
   code. The gate marks do not move. "If either gate fails by 11:00 UTC, stop" is read as: both gates must pass on the
   final code by 11:00, and a failed first attempt and any fix are recorded plainly.
3. If both pass: run C and P2a, seeds 4-10, at beta = 1 against beta = 0.
4. Pod 1's two all-dumps floods (rung A, never going to finish, outputs unused) were stopped at about 07:00 UTC to
   free the pod. They were this session's own jobs.

## Rung B gates: final (07:10 UTC)

**DLMW12 equation numbers** (arXiv:1108.3081 v1 source, numbered environments counted):
- (8) rho_SSB = mu² M² = 3 H0² M_pl² Om (1 + z_SSB)³, with M_pl = 1/√(8πG);
- (10) m² = 2 mu² (1 - rho/rho_SSB) in the broken phase;
- (17) the fifth force, phi grad phi / M², with beta = phi_0 M_pl / M²;
- (39)-(40) G_eff/G = 1 + 2 beta² (phi/phi_0)² / (1 + a²/(lambda_phi² k²));
- (55) the particle equation, x'' + 2H x' = -(1/a³) grad Phi - (1/a²)(phi/M²) grad phi - (phi phi-dot / M²) x';
- (56)-(57) the same in p = a² x'. The branch implements (57) without its phi-dot p term.

| gate | test | result | verdict |
|---|---|---|---|
| 1 | C seed 11, no --beta and --beta 0, against ~/runs_p2/pm256p/C/runs and r256p/C/symm_lc1_rs1_box128_l11.csv | CSV, 8/8 fields, 12/12 dump files (11 grids + dumps.txt) **byte-identical**, both variants | **PASS** |
| 2a | G5, P_beta/P_0 over k <= 0.1 | 1.0724, predicted 1.1433 (ratio 0.938) | **FAIL** |
| 2b | C seed 4, P_beta/P_0 over k <= 0.1 (one bin, 18 modes) | 1.00000 | **PASS** |

- In 2b, beta = 1 does act, but weakly: the a = 1.013 density grids differ by at most 1.3e-4 (rms 5e-6, against an rms
  delta of 2.8). Wall links differ by 1-2.

**Why 2a fails: the field lags its background minimum. No code bug was found.**
- The parent's convention hypotheses were checked against the DLMW12 source:
  - the k²/(k² + a² m²) form equals eq. (40)'s 1/(1 + a²/(lambda² k²));
  - M_pl is the reduced Planck mass in eq. (8) and in beta's definition (17), and the code's coef = phi_0²/M² =
    6 beta² Om (H0 L_C)²/a*³ follows from (8) and (17);
  - the linear G_eff was re-derived from (55) and the quasi-static field equation, and gives 2 beta², as eq. (40).
- The diagnostic rerun (diag_chi.sh: G5, beta = 1, twelve outputs; r256u/rungB/gate2_diag_g5_b1_outs.csv) shows symm's
  field still near zero at a = 0.56 (mean |chi| 1e-4), 0.04 at a = 0.59 and 0.44 at a = 0.63. The background minimum
  is 0.52, 0.62 and 0.70 there (0.85 and 0.89 at a = 0.77 and 0.83, where the field has 0.82 and 0.86). The field grows from the seed amplitude 1e-4 and reaches the minimum only by a ≈ 0.8.
  The frozen prediction assumes the field sits at the minimum from a* = 0.5 on.
- **Post hoc, labelled, no reading** (geff_pred_measured_chi.py): the same DLMW12 equations with the measured field
  amplitude give **1.0786**. measured/that = 0.994, and per bin it is within 0.5-1.0 %.
  - So the force is implemented with DLMW12's normalisation, as far as this test can show.
  - The near-match with beta² = 1/2 is a coincidence of the lag.
- The code has no bug to fix, and the runs are deterministic, so rerunning gate 2a as frozen gives the same failure.
  Making it pass would need a different gate configuration (e.g. a larger seed amplitude). That would change a
  pre-registered gate after seeing it fail, which is not done.

**Rung B stops** (PREDICTIONS_20: a gate has not passed). The code stays on fu20-rungB-fifth-force (8247524), unmerged.
No science run was made.

**Extra (no reading): AsGRD back-reaction off, scored like amg** (flood_/chance_br_off_s4_amg.csv). The same
degenerate picture: one predicted domain at every step.

## Rung C: limitation paragraph for the paper (draft, no reading)

> The flood recipe was derived and tested with a prescribed density: the symmetron field responds to a particle-mesh
> matter distribution but does not act back on it. We tried two routes to a test with back-reaction. First, we ran the
> public relativistic N-body code AsGRD (the maintained successor of asevolution; Christiansen, Hassani & Mota) with
> its symmetron and fifth force switched on, at our resolution (dx = L_C/2, L_C = 1 Mpc/h, z_SSB = 0.5, 256³ in a
> 128 Mpc/h box), and applied the recipe unchanged to its density. The run completed, but in that configuration 69 %
> of the volume is already below the symmetry-breaking density when the field is switched on, and 74-94 % condenses
> afterwards. The broken region percolates, the recipe predicts a single box-filling domain, and the field settles
> into one sign. The resulting skill is zero by construction, so the test is uninformative rather than negative.
> Switching AsGRD's back-reaction off changed its domain map by at most 0.26 % of condensed cells in this run.
> Second, we added the symmetron fifth force (Davis et al. 2012, eqs. 17 and 57) to our particle-mesh code. With the
> coupling off it reproduces our runs bit for bit. With beta = 1 its linear growth falls 6 % below the homogeneous-
> background prediction (eq. 40), because our field starts from small seeds and reaches its minimum only well after
> symmetry breaking. With the measured field amplitude the prediction agrees to 0.6 %, but the pre-registered gate
> failed, and we made no science runs with it. A back-reaction test of the recipe therefore remains open. It needs
> either an AsGRD configuration whose broken fraction at domain formation matches ours (about 0.4), or a fifth-force
> validation with a field initialised at its minimum.

**Questions for Eli (REPORT_FRI):**
1. Rung A: rerun AsGRD in our regime (broken fraction near 0.4 when domains form: a later aMG relative to astar,
   coarser cells, or a smoothed source)? That is a setup choice.
2. Rung B: accept the post-hoc 0.994 as validation, or pre-register a new gate 2a with the field starting at its
   minimum (or a larger seed amplitude), then run the C/P2a science?
3. Rung A's "succeeded" reading: does a degenerate test end the ladder, or move it on (the parent session's call 1)?
