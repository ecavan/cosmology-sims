<!-- Redacted copy: machine names, IP addresses and home paths replaced (6 lines). sha256 of the original: 7491a2bbcf5a05b418b5c484719960d0442e25319c80c4104d8633d65561a8fc -->
# Pre-registered rules for follow-up 20 (overnight 2026-12-18): back-reaction ladder and the REPORT_THU loose ends

Written and pushed before any run of this follow-up. Eli's task text is the source; where it is ambiguous the stricter
reading is applied and recorded here. No rule below is changed after any data is seen.

- **Pods:** four up from about 03:37 UTC on 2026-12-18. Paper 2 uses two:
  - pod 1 = pod21 (back-reaction ladder);
  - pod 2 = pod33 (loose ends).
- **Hard limits:** nothing new starts after 14:00 UTC; everything is pushed by 15:00 UTC. No questions can be asked
  overnight, so every open choice is written down as a question for REPORT_FRI.md.
- **Code:** cosmology-sims 2.1.4 in ~/runs_p2/venv-kz with the legacy ICs; symm = ~/runs_p2/cr7/symm_dump (built from p2-kibble-zurek
  at 223ffef, the current source of symm). No `rm` or `mv` in any script. Large outputs stay outside git.
- **Numbers:** every number with mean ± SE (SE = sd/√n) or median [Q1, Q3] or a 95 % interval, and n. Nulls are stated
  as nulls.
- **Cuts:** whole settings, never seeds. A setting left unfinished is not scored on a partial seed set.
- **Outputs:** small files in results/pm_recipe/r256t (and r256s/x3 for item 2, next to X3's S and C); summaries in
  SUMMARY_256t.md (pod 2) and SUMMARY_256u.md (pod 1), pushed in stages; the final report is REPORT_FRI.md.

---

## Pod 1. Does the flood recipe survive back-reaction? (a ladder: stop at the first rung that succeeds)

### Rung A (preferred): an independent code with back-reaction

**Run.**
- One asevolution symmetron run (or AsGRD, its maintained successor, if it builds), with back-reaction ON.
- Their physics is not changed. The only additions are output settings and an adapter that reads their files.
- Snapshots of density and scalar field are wanted at 4 or more epochs around symmetry breaking. A crash after the
  snapshots are written is acceptable.

**Scoring.**
- OUR flood recipe (python/flood/flood_symm.py, mode A) and OUR chance baseline (python/walls/chance_baseline.py, 200
  periodic shifts), unchanged.
- The flood recipe is applied to THEIR density. It is scored against THEIR field's domain map (the sign of their
  scalar field on condensed cells).
- Mapping their outputs onto our inputs (units, normalisation of the field to its vacuum value, the condensed-cell
  threshold, L_C and a_star from their parameters) is a units adapter only. Every such choice is written into
  SUMMARY_256u.md and pushed before the first score is computed. A choice that would need their physics changed ends
  rung A.

**Scored epochs.**
- Every written snapshot at which their field has both signs among condensed cells and a condensed fraction of at least
  0.01 (otherwise the skill is undefined).
- Rung A needs at least 4 scored epochs (or seeds, if more than one seed runs).

**What "skill exceeds chance by 2 SE" means here (stricter reading).**
- For one map at one epoch, the only SE is that of the chance distribution.
- An epoch counts if (purity - chance purity) >= 2 × sd of the 200 shifted purities, i.e. chance_baseline's
  z_score >= 2.

**Reading.**

| verdict | condition |
|---|---|
| "recipe transfers" | an epoch or seed counts on at least 3 of 4. With more than 4 scored epochs or seeds, the strict reading is at least 75 % of them and at least 3. |
| "does not transfer" | otherwise, with at least 4 scored epochs or seeds |
| rung A failed | fewer than 4 scored epochs or seeds |

- Each scored epoch is reported with: skill, z_score, purity, chance purity ± sd, condensed fraction, and number of
  domains.

**Back-reaction off (only if their code has a switch).**
- Repeat once with back-reaction off, same seed, same output epochs.
- Report the fraction of condensed cells (condensed in both runs) whose sign differs, and the fraction that are condensed
  in only one run, per epoch.
- The sign difference is given as it comes and after the global sign flip that minimises it (the model is Z2
  symmetric).
- No reading.

**Give-up rule.**
- Rung A is abandoned if there are no usable snapshots 4 hours after its first build step starts (pod 1's log has the
  time).
- The reason (build, crash before output, no field output, adapter impossible without changing physics) is written down
  exactly.

### Rung B (only if rung A fails): the symmetron fifth force in OUR particle kick

**Code.**
- An option in the PM particle kick (p2-kibble-zurek/rust/kz3d), coupling beta, default off.
- It lives on a new branch off pm-gravity and is not merged.
- The force law and its normalisation come from Davis, Li, Mota & Winther 2012 (arXiv:1108.3081). The equation used is
  quoted, with its number, in SUMMARY_256u.md.

**Gates.** Both marks are fixed here, and both must pass before any science run.

| gate | test | mark |
|---|---|---|
| 1 | beta = 0 against the existing run of the same landscape (same binary inputs, same --outs, same --pmsteps) | bitwise equal: the symm CSV, every saved field and every density dump byte-identical |
| 2 | on linear scales, the growth enhancement P_beta/P_0 (same phases, paired) against the model's linear [D_beta/D_0]^2 from DLMW12's linear G_eff | \|measured / predicted - 1\| < 0.02 |

Details for gate 2:
- The ratio is mode-weighted over the k bins with k <= 0.1 h/Mpc at the last output.
- In settings C and P2a, a_star > 1, so the background is symmetric throughout and the linear G_eff is 1. A gate whose
  prediction is "no change" cannot fail on the force.
- Stricter reading: gate 2 is therefore also run on a configuration whose predicted linear enhancement at the last
  output is at least 5 %, and it must pass there too.

**Stop rule.** If either gate has not passed by 11:00 UTC, rung B stops. The code stays on its branch, unmerged.

**Science.** Run only if both gates pass.
- Settings C and P2a, seeds 4-10 (n = 7 each), at beta = 1, against beta = 0 runs of the same landscapes (the same
  recipe, glin and --outs).
- Per setting, paired over landscapes, mean ± SE (sd of the 7 paired differences / √7), n:
  - Δa_1 = a_1(beta = 1) - a_1(beta = 0), with a_1 the first condensed epoch on the saved-epoch grid (run11.onset's
    definition);
  - Δ(flood skill) at the setting's scored z (C: -0.013, P2a: -0.112), each with its own 200-shift chance baseline.
- No pass mark was given, so there is no reading. A difference of 2 SE or more is labelled "changes"; otherwise "no
  detectable change".

### Rung C (if rungs A and B both fail)

The limitation paragraph for the paper: what was tried, and exactly why it failed. No reading.

---

## Pod 2. Loose ends from REPORT_THU.md

### Item 1. Setting C chance skills differ by up to 0.016 after regeneration, although purities match

**Candidate causes, and the test for each:**

| | cause | test | if it is the cause |
|---|---|---|---|
| (a) | **shift seeds.** chance_baseline draws its 200 shifts from crc32 of "setting,lseed,z". The committed file (r256g/chance_control.csv, follow-up 7) labels the setting "control", the regeneration (r256q/chance_C.csv) "C". | rerun chance_baseline on the regenerated C runs with the label "control" | equal to the committed purity_chance, sd_chance and skill for 7/7 landscapes at printed precision |
| (b) | **flood_symm version** | purities (and purity_flood_csv) are already equal in 7/7, so (b) can only matter through the predicted map; it is tested only if (a) fails | — |
| (c) | **eps fields** (regenerated after the 2026-12-14 deletion) | if (a) reproduces the committed numbers exactly from the regenerated fields, (c) is excluded for this quantity | — |

**Reading.**
- "explained by (a)" if the relabelled run gives 7/7 exact matches. Otherwise the result is reported as it comes and
  (b), then (c), are tested.
- Expected before running: (a).

**Which numbers are right.**
- If (a) explains it, both files are valid 200-shift estimates with different random shifts.
- The difference is then reported against the Monte Carlo SE of the chance purity (sd_chance/√200), per landscape.
- The numbers the paper should use are the ones whose label convention matches the rest of the table. That choice
  is a question for Eli.

### Item 2. X3 for L and P2b (seeds 31-50), under the PREDICTIONS_19 rule

The rule from PREDICTIONS_19, unchanged:

> For each borderline setting:
> - seeds 31-50 (n = 20), same recipe as item 3 (pm_recipe256p_v2.sh);
> - reported separately and never pooled with seeds 4-10 or 11-30;
> - item 3's per-setting rule is applied to the new set alone and reported as "mode beats flood" or not, per
>   comparison.
>
> No overall verdict is formed from X3.

Item 3's per-setting rule (PREDICTIONS_16, the PREDICTIONS_12 part B rule):
- "mode beats flood" if the mean paired difference (mode - flood) is > 0 and >= 2 SE of the differences;
- the mean is over landscapes where both skills are finite, with at least 3 pairs.

L and P2b met the borderline rule after item 3 finished (REPORT_THU).

**Running it.**
- The recipe is pm_recipe256s_x3.sh, copied as pm_recipe256t_x3.sh with only the last-start time changed (14:00 UTC
  2026-12-18).
- P2b uses follow-up 10's full output list (run folder P2b_full), as items 3 and X3.
- Runs go in ~/runs_p2/pm256s/x3/{L,P2b_full}, small files in r256s/x3, next to X3's S and C.
- The code is the pods' copy used for item 3 and X3 (identical to pm-gravity except run11.py's LOBPCG cap of 512, which
  item 3 and X3 S/C also ran with).

### Item 3. REPORT_THU deviation 2: the output list changes the field trajectory

**Design** (scripts/outlist_diag.sh and python/walls/outlist_diag.py, committed in 4fc7905, run on pod 2 with the pod
paths):
- One landscape: setting C, seed 11, as pm_recipe256p_v2.sh.
- Two output lists:
  - L1: every 0.005 a_star from 0.56 to 0.70 a_star, plus the scored and last epoch;
  - L2: L1 plus the midpoints.
- Both end at the same epoch, so the PM schedule is identical.
- Checkpoints just before (PM step J_before) and just after (J_after) L2's first extra output, and the same pair with
  --refresh 1 as a control.

**What "the first step where they differ" means.**
- The smallest PM step j at which the checkpointed state differs bitwise between the two runs. The state is chi, pi,
  particle positions and momenta, and the density bracket d0/d1.
- Checkpoints exist only at PM steps, so the first difference is located to a PM-step interval. Within that interval,
  the field step is named from the code.

**Hypothesis, written before running.**
- run_with_pm_hook (rust/kz3d/src/pm.rs) refreshes the frozen eps interpolation point a_ref when `stale || k % refresh
  == 0`.
- symm.rs restarts k at 0 for every output (k0 = 0 after the first), so each extra output re-phases the eps refresh.
- Predicted:
  - checkpoints bitwise equal at J_before;
  - different in chi and pi (not in particles or density, which do not depend on the field) at J_after with refresh 4;
  - bitwise equal at J_after with --refresh 1.

**Reading.**
- "cause named" if all three predictions hold.
- Otherwise the hypothesis is rejected, and the observed pattern is reported.

**Effect reported** (L1 vs L2):
- cells differing at each L1 epoch (number and max |Δ| in int8 steps);
- a_1;
- condensed fraction at the scored epoch;
- flood skill at the scored epoch, with the same predicted map and the same 200 shifts for both runs.
- n = 1 landscape, so these are differences, not means.

**Fix.**
- Proposed, not applied: carry k across outputs, so the refresh phase does not depend on the output list.
- Proposed test: a small PM run with two output lists, L1 and L2 = L1 plus midpoints, must give byte-identical fields
  at every common epoch.

---

## Addendum (2026-12-18, about 07:00 UTC, pod 1): rung B gate details, fixed before any gate run

Written before any rung B gate run. Nothing above is changed. Rung B *science* runs still start only if rung A fails
under its own rule. The gates are code tests and run now as a hedge (the gate deadline is 11:00 UTC).

**Code.** Branch fu20-rungB-fifth-force, commit 8247524 (unmerged).
- kz3d::pm::Fifth adds g5 = -a grad(coef chi² / 2) to the PM force, with coef = phi_0²/M² = 6 beta² Om (H0 L_C)² / a*³.
- This is DLMW12's particle equation (label eom_nbody_particles): dp/dt = -(1/a) grad Phi - (phi/M²)(grad phi + phi-dot
  p), with beta = phi_0 M_pl / M² (label fifth force). The phi-dot p term is dropped (quasi-static).
- chi is copied from the field before every PM step. symm takes --beta B (default 0 = off).
- Unit tests (tests/fifth.rs) pass on pod 1: chi = 0 gives bitwise the gravity-only force, a cosine field gives the
  analytic force, and the coefficient checks out.

**Gate 1, as frozen.** The branch's symm with no --beta, and with --beta 0, rerun on setting C seed 11 (follow-up 16's
command in pm_recipe256p_v2.sh). Compared with ~/runs_p2/pm256p/C/runs and the committed r256p/C/symm_lc1_rs1_box128_l11.csv:
every byte equal.

**Gate 2a: the configuration with a predicted enhancement of at least 5 % ("G5").**
- n = np = 128, box 512 Mpc/h, L_C = 8 Mpc/h (dx = L_C/2), z_star = 1 (a* = 0.5), --smooth 0, --deconv 2, --cap 30,
  --pmsteps 200, --outs 0, lseed 1, noise 0.
- glin from make_density.py --n 128 --box 512 --seed 1 --smooth 0.
- beta = 1 against no --beta, same binary.
- Measured: P_beta/P_0 from the density grids at a = 1 (the last dump), per k_f-wide bin, mode-weighted over bins
  with mean k <= 0.1 h/Mpc.
- Predicted: DLMW12 eq. (label quasistatic_approx), G_eff/G = 1 + 2 beta² chi² / (1 + a² m²/k²), with the
  background chi² = 1 - (a*/a)³ and m² = chi²/L_C². Integrated from a = 0.02 (gate2/geff_pred.py), with the same
  bins and weights: **1.1433** (bins 1-8, 2552 modes).
- Pass: |measured/predicted - 1| < 0.02.
- Known limitation, stated before running: symm's field forms domains, and its walls (width ~ L_C) are not in the
  homogeneous-background prediction. A fail can come from that and not from the force.

**Gate 2b: setting C (predicted 1.0000 to 4 decimals).**
- C seed 4 (glin ~/runs_p2/pm256q/glin/glin_n256_box128_s4.f32, follow-up 17's regeneration), with C's command (--outs
  0.25,0.1,0,-0.013, --pmsteps 200, --smooth 1).
- beta = 1 against no --beta. The same ratio over k <= 0.1 at the last output (the grid at a = 1/(1 - 0.013)).
- Pass: |measured - 1| < 0.02.
- If both gates pass and rung A has failed, these two C seed 4 runs are reused as the seed-4 pair of the science run.
