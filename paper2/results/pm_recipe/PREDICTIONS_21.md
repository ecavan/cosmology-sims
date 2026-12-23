<!-- Redacted copy: machine names, IP addresses and home paths replaced (14 lines). sha256 of the original: 4042eacadebd926a43b5fcb8a299252fabd09f412273032b652e19598acc3270 -->
# Pre-registered rules for follow-up 21 (2026-12-18/19): fifth-force gate 2a redo and science; A on fresh seeds; AsGRD in our regime

Written and pushed before any run of this follow-up. Eli's task text (2026-12-18 afternoon) is the source; where it is
ambiguous the stricter reading is applied and recorded here. No rule below is changed after data is seen. The pod 1
worker may add a dated addendum with setup details (seed, output list, estimator code) **before** its runs; an
addendum may only fix details left open here, never loosen a mark.

- **Pods:** five, up from about 15:28 UTC on 2026-12-18 and stopping about 03:27 UTC.
- **Hard limits:** nothing new starts after 02:00 UTC; everything is pushed by 02:45 UTC.
- **Numbers:** mean ± SE (sd/√n) or a 95 % interval, always with n. Nulls are stated plainly; no questions are asked
  overnight.
- **Code:** cosmology-sims 2.1.4 (~/runs_p2/venv-kz) with the legacy ICs. symm = ~/runs_p2/cr7/symm_dump; for pod 1, the branch build
  of fu20-rungB-fifth-force, which stays unmerged.
- **Outputs:** small files in r256v (pod 2 (a)) and r256w (pod 1 and pod 2 (b)); summaries SUMMARY_256v.md and
  SUMMARY_256w.md, pushed in stages; a final report.

---

## Pod 1. Fifth force (branch fu20-rungB-fifth-force)

### New gate 2a (must pass before any science run)

**Setup.**
- The G5 setup of PREDICTIONS_20's addendum (b63e207): n 128, box 512, L_C 8, z_star 1, beta 1, against beta 0 with
  the same phases. Everything as G5 except the seed.
- The seed is **new**: not used in FU20's G5 or its diagnostics. It is named in the addendum before the run.

**Prediction.**
- Linear growth D(k, a) from the growth equation with G_eff/G = 1 + 2 beta² X(a) k² / (k² + a² m²(a)) (DLMW12 eqs.
  39-40). X(a) and m²(a) are built from the run's own **measured** field.
- "Measured mean chi(a)" is ambiguous: G_eff needs (phi/phi_0)², which is not (mean chi)². Stricter reading: the gate
  is computed twice, and must pass with both:
  - X1(a) = (mean |chi|)² over the box, as FU20's post-hoc geff_pred_measured_chi.py;
  - X2(a) = mean(chi²) over the box.
- X(a) is taken at the run's saved epochs (at least 12 between a* and the end, fixed in the addendum) and
  interpolated linearly in a between them. m²(a) is the broken-phase mass of DLMW12 eq. (10) with the run's
  background density, as in FU20's prediction.

**Measured.** P_beta/P_0, mode-weighted over the k bins with k <= 0.1 h/Mpc, at the last output (as FU20 gate 2a).

**Pass mark.** |measured/predicted - 1| < 0.02, for **both** X1 and X2.

**The dropped phi-dot p term** (DLMW12 eq. 57 has -(phi phi-dot / M²) p; the branch omits it).
- Reported at every saved epoch: the box-rms of that term, divided by
  - the box-rms of the kept fifth-force term, and
  - the box-rms of the Hubble drag term.
- It is estimated from the run's chi(a) and particle momenta, with phi-dot from finite differences of the saved
  fields. Both the maximum over epochs and the value at the last output are reported.
- No reading. If it exceeds 5 % of the kept fifth-force term at any epoch, that is stated next to the gate result as a
  limitation.

**Stop rule.** If gate 2a has not passed by 23:00 UTC, no science run starts. The code stays on its branch, and the
failure is reported plainly.

### Science (only if gate 2a passes)

**Runs.**
- Settings C and P2a, seeds 4-10 (n = 7 each), at beta = 1, each paired with an existing beta = 0 run of the same
  landscape.
- "Existing" means a committed or on-Lustre run with identical inputs: glin, --outs, --pmsteps, --smooth, cap, deconv,
  amp, dump settings. --outs must be identical, because the output list changes the trajectory (FU20 item 3).
- The pairs are named in the addendum before any beta = 1 run: the existing run with the finest saved-epoch grid
  available for that setting and seed.
- If no existing beta = 0 run resolves a_1 (a_1 at the first saved epoch, or never condensed, in any landscape), the
  beta = 0 partners are rerun with the branch binary at beta = 0 on a grid that does. FU20 gate 1 showed beta = 0
  bitwise. This is recorded as a deviation; it is not a choice made after seeing beta = 1 data.

**Readings, per setting** (paired over landscapes; n = 7):
- Δa_1 in saved epochs: a_1 is the first saved epoch with a condensed site, as run11.onset. Δ = index(beta = 1) -
  index(beta = 0).
- Δskill: flood skill at the setting's scored z (C: -0.013, P2a: -0.112). Each run is scored against its own field,
  with chance_baseline's 200 shifts from the same label for both members of a pair (FU20 item 1: the label sets the
  shifts).

| verdict | condition |
|---|---|
| "robust" | \|mean Δskill\| < 2 SE (SE = sd of the 7 paired differences / √7) AND \|Δa_1\| <= 1 saved epoch in **every** landscape (stricter reading of "a_1 moves by at most one saved epoch") |
| "not robust" | otherwise |

- A landscape whose a_1 is censored in either member counts as failing the a_1 condition.
- Reported also: mean Δa_1 ± SE in epochs and in a, and the saved-epoch spacing, so the one-epoch tolerance can be
  judged.
- No combined verdict over the two settings beyond listing both.

---

## Pod 2

### (a) Setting A, seeds 31-50: mode against flood

**Recipe.** pm_recipe256s_x3.sh with A's own line (lc 2, rs 2, box 256, outs 0.25,0.1,0,-0.1,-0.117, pmsteps 206,
dumpfrom 0.6, scored z -0.117), as FU16 ran seeds 11-30. Copied as pm_recipe256v_x3.sh with only the last-start time
changed (02:00 UTC 2026-12-19). Runs in ~/runs_p2/pm256s/x3/A; small files in r256s/x3, next to X3's S, C, L and P2b. Never
pooled with seeds 4-10 or 11-30.

**Per-setting rule** (PREDICTIONS_16, the PREDICTIONS_12 part B rule, as used by X3): a comparison counts if the mean
paired difference (mode - flood) is > 0 and >= 2 SE of the differences, over landscapes where both skills are finite,
with at least 3 pairs.

| verdict | condition |
|---|---|
| "replicates" | the **full-coverage** comparison counts (A's FU16 result, seeds 11-30: +0.129 ± 0.041, n 20) |
| "does not replicate" | otherwise |

The same-site comparison is reported with no reading (FU16: +0.186 ± 0.074 counted).

If A cannot finish all 20 seeds before the limits, it is not scored on a partial seed set; it is reported as
unfinished.

### (b) AsGRD with back-reaction on, in our regime

**Setup tuning comes first, on the gate quantities only.**
- AsGRD as in FU20 rung A: the same build, no change to its physics, As_Courant 0.05, back-reaction on.
- The run setup (astar, aMG, box and cells, seed) may be tuned to reach the regime below.
- Tuning decisions use only the broken fraction and the gate quantities. No flood or skill is computed on any run
  until the final configuration has passed the gate.
- Every tuning run is listed with its settings and gate numbers.

**Regime.**
- "Broken fraction near 0.4 at switch-on" is read as: the raw fraction of cells with eps < 0 at the last density dump
  at or before aMG lies in [0.35, 0.45], with eps as FU20's adapter.
- "Both signs present" is part of the gate below.

**Gate.**
- A domain is a connected component (periodic, face-connected) of condensed cells of one sign, with FU20's condensed
  rule and adapter.
- The gate is evaluated at every field epoch with condensed fraction >= 0.01. At such an epoch it holds if there are
  at least two domains of each sign, each holding >= 5 % of the condensed volume.
- **Passed** if it holds at >= 4 epochs, because FU20's rung A rule needs 4 scored epochs.
- Otherwise the verdict is **"degenerate"**: report it and stop.

**Scoring (only after the gate passes).** FU20 rung A unchanged (PREDICTIONS_20): flood mode A on their density,
chance_baseline with 200 shifts, scored against their field's domain map.
- Scored epochs are the gate-passing epochs.
- An epoch counts if z_score >= 2.

| verdict | condition |
|---|---|
| "recipe transfers" | at least 75 % of the scored epochs count, and at least 3 |
| "does not transfer" | otherwise |

**Time limit.** 6 hours from the first (b) run step, inclusive of tuning; the start time is logged. If the gate has
not passed by then, it is reported as "degenerate" (or "not reached", with the reason) and stops.

---

## Addendum, pod 1 worker (2026-12-18, about 15:45 UTC): setup details, written before any FU21 pod 1 or (b) run

Only details this file leaves open are fixed here; no mark is changed. Scripts: scripts/fu21_pod1/.

### Pod 1, new gate 2a (g2a21.sh on pod02)

**Code.** Branch fu20-rungB-fifth-force 8247524, binary ~/runs_p2/br20/rungB/symm_8247524 (the gate 1 binary).

**Seed.** **lseed 2**, glin from make_density.py --n 128 --box 512 --seed 2 --smooth 0. FU20 G5 and its diagnostics
used seed 1 only.

**Setup.** As G5 otherwise.
- Saved epochs: every 0.01 in a from 0.50 (= a*) to 1.00. That is 51 outputs, 50 of them after a*.
- --save fields at every output, dumps as G5.
- Checkpoints every 10 PM steps (--ckdir --ckevery 10), in both runs, for the phi-dot p estimate. Checkpoints only
  write files.

**X(a).** From the beta = 1 run's saved chi (int8/100), over all n³ cells: X1 = (mean |chi|)², X2 = mean(chi²).
- Linear in a between outputs. 0 for a < 0.50.
- m²(a) = (1 - (a*/a)³)/L_C², DLMW12 eq. (10), broken phase, at the background density.
- G_eff/G = 1 + 2 beta² X k²/(k² + a² m²).
- Growth from a = 0.02 (D = a), in bins of width k_f over k <= 0.1 (geff_pred_chi.py).

**Measured.** pk_ratio.py (FU20), from the a = 1 density grids of the two runs.

**Pass.** |measured/predicted - 1| < 0.02 with X1 **and** with X2.

**phi-dot p term (dropterm.py).** At every beta = 1 checkpoint with a >= a*, over all particles (nearest lattice
node), DLMW12 eq. (55) terms:
- kept = coef |chi grad chi|/a²;
- dropped = coef |chi chi-dot| |x'|;
- drag = 2H|x'|, with x' = p/a².

chi-dot is computed two ways:
- the PREDICTIONS_21 estimator: a finite difference of the saved fields bracketing the checkpoint;
- a cross-check: the checkpoint's own conformal chi'/a.

Reported: rms(dropped)/rms(kept) and rms(dropped)/rms(drag), as the maximum over checkpoints and at the last one.

### Pod 1, science (only if gate 2a passes; sci21.sh, sci21_lane.sh)

**Pairs.** No existing beta = 0 run resolves a_1. With a_1 = the first saved epoch with a condensed site
(cond_frac > 0, as run13.py):
- E1 (FU13, ~/runs_p2/pm256l/E1_{C,P2a}_a1e-4, the finest existing grid: every 0.002 a* for a in [0.83, 0.95]) has a_1 at the
  first saved epoch in **C 4/7** (seeds 4, 6, 9, 10) and **P2a 5/7** (4, 6, 7, 8, 10), from the committed
  r256l/E1_*_a1e-4/c_scan.csv;
- FU17's runs (~/runs_p2/pm256q) have 4-5 outputs from a = 0.8.

So, by the rule above, the beta = 0 partners are **rerun** with the branch binary at beta = 0 (FU20 gate 1:
bitwise). This is recorded as a deviation, decided before any beta = 1 science data exists.

**Recipe.** pm_recipe256q.sh's line for each setting:
- C: lc 1, rs 1, box 128, pmsteps 200, dumpfrom 0.6;
- P2a: lc 1, rs 2, box 128, pmsteps 206, dumpfrom 0.3;
- deconv 2, cap 30, amp 1e-4, noise 0, threads 3, glin ~/runs_p2/pm256q/glin/glin_n256_box128_s{4..10}.f32 (FU17's
  regeneration).

Outputs differ from that recipe:
- every 0.002 a* (E1's spacing; a* = 1/0.7) for k = 250..332, i.e. a = 0.714 to 0.949 (83 epochs);
- plus the scored epoch (C: z = -0.013, P2a: z = -0.112), which is also the last output, so the PM schedule ends where
  FU17's did.

beta = 0 and beta = 1 use identical commands except --beta 1.

**a_1.** cond_scan.job at every output. The index of the first output with cond_frac > 0. A landscape with a_1 at the
first output (a = 0.714), or never condensed by a = 0.949, is censored and fails the a_1 condition.

**Skill.** flood_symm mode A at the scored z, 5 workers, each run on its own dumps and field. Then chance_baseline
with 200 shifts and the label "C" or "P2a", the same for beta = 0 and 1, so both members of a pair get the same shifts.

**Lanes.** 14 at a time on pod02 (14 × 3 threads, plus flood workers). Nothing new after 02:00 UTC; at least 150 GB
free required.

### Pod 2 (b), AsGRD (on pod16, at most 40 ranks)

**Clock.** The 6-hour clock started at **15:31 UTC** (first (b) step, two tuning runs launched at 15:32), so it ends
21:31 UTC.

**Fixed for every (b) run.** FU20 rung A's AsGRD build and run_asgrd (now run_asgrd7.sh, the same driver with aMG and
ICamp as options):
- As_Courant 0.05, back-reaction on;
- astar 0.6667 (z* 0.5), xistar for L_C = 1 Mpc/h, dx = L_C/2;
- 51 dump epochs, as FU20.

**Tuning knob.** aMG, the field switch-on.
- From FU20's br_on_s4 dumps (seed 4, diag_dens.py), the raw broken fraction is 0.394 at a = 0.45 and 0.685 at
  a = 0.56. So **aMG = 0.45** puts the regime number in [0.35, 0.45].
- ICamp (shipped 5e-22) is the second knob, for "both signs".

**Tuning runs.** 128³, box 64, seed 999, 16 ranks each. They are never scored and are listed with their gate numbers:
- tune_amg45 (aMG 0.45, ICamp 5e-22);
- tune_amg45_ic6 (aMG 0.45, ICamp 1e-6).

**Gate measurement.** gate_b.py:
- the regime number is the raw broken fraction at the last dump at or before aMG;
- at each field epoch with condensed fraction >= 0.01, domains are periodic face-connected same-sign components of
  the condensed cells (flood_symm.measured, common.label_periodic);
- an epoch holds if each sign has >= 2 domains of >= 5 % of the condensed volume.

**Final run.** 256³, box 128, a new seed (**seed 5**), 4×8 = 32 ranks, with the tuned aMG/ICamp. It is named in a
further dated addendum before it starts. Flood and skill are computed only after it passes the gate.

## Addendum 2, pod 1 worker (2026-12-18, about 16:10 UTC): (b) final configuration rule, before the final run

Written before the (b) final run starts. It uses tuning gate quantities only, and no flood or skill has been computed.

**Tuning so far** (128³, seed 999, aMG 0.45, regime number 0.386):
- ICamp 5e-22: one sign over the whole box by a = 0.47 (min > 0). Stopped.
- ICamp 1e-6: condenses at a = 0.58, 100 % positive; 0 of 18 field epochs hold, to a = 0.66. Stopped.
- ICamp 1e-3 (tune_amg45_ic3): running.

**Rule, applied unattended by b_chain.sh:**
- When tune_amg45_ic3's field epochs reach a >= 0.70 (or it ends), the gate is evaluated on its epochs so far
  (gate_partial.py: the same quantities as gate_b.py, read directly from the HDF5 snapshots).
- If at least 4 epochs hold, the tuning run is stopped and the **final run** starts: 256³, box 128, **seed 5**,
  aMG 0.45, **ICamp 1e-3**, As_Courant 0.05, back-reaction on, 4×8 = 32 ranks (run_asgrd8.sh b21_s5).
- If fewer than 4 hold, the verdict is **"degenerate"** and (b) stops.
- After the final run: convert.py, then gate_b.py. Scoring runs only if gate_b passes (>= 4 holding epochs). The
  scoring is FU20 rung A's reading variant (amg: the flood from the last dump at or before aMG, here a = 0.45), then
  score.py with the label "AsGRD21". The scored epochs are the gate-passing epochs from gate_b21_s5.csv.
- Nothing starts after 21:31 UTC (the 6-hour clock) or after 02:00 UTC.

## Addendum 3, pod 2 worker (2026-12-18, about 17:30 UTC): extra X5, written before any P2a seed 31-50 run

**Extra X5: setting P2a, seeds 31-50, mode vs flood.** Labelled extra.
- X3 has now covered S, C, L, P2b and (FU21 (a)) A on seeds 31-50, but not P2a. X5 completes the set.
- **Rule:** the same per-setting rule as X3. Full coverage and same-site are each reported. A comparison counts at
  mean > 0, >= 2 SE of the paired differences, and >= 3 pairs (both skills finite). No overall verdict is formed.
- FU16's P2a on seeds 11-30, for reference: same-site -0.094 ± 0.161, full -0.080 ± 0.051 (n 20); neither counted.
- **Recipe:** pm_recipe256s_x3.sh with P2a's own line (lc 1, rs 2, box 128, outs 0.25,0.1,0,-0.1,-0.112, pmsteps 206,
  dumpfrom 0.3, scored z -0.112). Copied as pm_recipe256v_x3.sh (the FU21 (a) copy; last start 02:00 UTC, also for
  chance and part B).
- **Where:** runs in ~/runs_p2/pm256s/x3/P2a; small files in r256s/x3. Never pooled with seeds 4-10 or 11-30.
- **Pod:** pod02, at most 40 threads (8 lanes × at most 5) and about 60 GB.
- An unfinished seed set is not scored.

## Addendum 3, pod 1 worker (2026-12-18, about 17:45 UTC): extra X6, the fifth-force science test at a* < 1

Registered before any X6 run (the parent session's request; REPORT_SAT question 1). It is an extra, with its own
reading below and no change to anything above.

**Test.** As pod 1's science: beta = 1 against beta = 0 reruns, with identical commands and outputs, branch 8247524.
- **"robust"** if |mean Δskill| < 2 SE (n 7 paired) AND |Δa_1| <= 1 saved epoch in every landscape; otherwise "not
  robust".
- A censored a_1 (at the first saved epoch, or never by the last) fails the a_1 condition.
- a_1 = the first saved epoch with cond_frac > 0 (run13).

**Settings: P3a and P1b, seeds 4-10.**
- Of the four a* < 1 settings, all have a fine existing grid that resolves a_1: E2 (FU12, every 0.01 a* for a in
  [0.68, 1.05] a*). From the committed r256l/E2_*_a1e-4/c_scan.csv, a_1 sits at index 9-11 (P1a), 18-21 (P3a),
  21-25 (P1b) and 34-35 (P3b) of 38, never at 0.
- The skill is the deciding point. At FU10's scored epochs (SUMMARY_256j), the flood skill is finite in **P3a 7/7,
  P1b 3/7, P3b 3/7, P1a 2/7**.
- P1a, the parent's suggestion, would leave 2 pairs, too few for a Δskill. P3b has the same 3/7 as P1b, and its FU10 flood for seed 10 did not finish in time (slow floods at box 256, L_C 2, z* 1.5).
- So: **P3a** (L_C 2, R_s 2, box 256, z* 0.5) and **P1b** (L_C 1, R_s 1, box 128, z* 1.5, the earliest breaking).

**Commands.** pm_recipe256l_E2.sh's: amp 1e-4, deconv 2, cap 30, threads 3, the E2 output list (38 epochs), pmsteps
by the 211 ln(a_end/0.02)/ln 62.5 rule, dumps from min(0.4 a*, 0.3) every 4. The glin is ~/runs_p2/pm256q/glin (make_density
is deterministic; E2's ~/runs_p2/pm256g copies were deleted on 12-14).

**Scored epoch for the skill.** The E2 epoch at FU10's scored a/a*:
- P3a: 0.92 a*, z = 0.6304 (FU10: 0.63);
- P1b: 0.96 a*, z = 1.6042 (FU10: 1.604).

flood_symm mode A, 4 workers; chance_baseline with 200 shifts and the setting's label for both betas.
- **Δskill is evaluated over landscapes with a finite skill in both members.** With fewer than 3 such pairs it is
  "not evaluable", and the setting is then "not robust" (stricter reading).

**How much the force can act here (computed before running).**
- coef = phi_0²/M² = 6 beta² Om (H0 L_C)²/a*³: P3a **2.8e-6**, P1b **3.3e-6**, against **7.2e-8** in C and P2a
  (a* = 1.43), so 40-46x larger. G5 was 1.1e-4.
- With a* < 1 the background field is broken from a* on, not only in voids.
- But the E2 grid ends at 1.05 a*, and the skill is scored at 0.92-0.96 a*, just after breaking starts. So the linear
  enhancement by the last output is small. Background-field prediction, mode-weighted over k <= 1 h/Mpc: P_beta/P_0 =
  **1.00019** (P3a) and **1.00028** (P1b), against 1.00000 for C.
- The test therefore has more teeth than C/P2a, but not many. This is a property of the recipe, scored near
  symmetry breaking, where a beta = 1 force has had little time to act. Stated now so the result is read that way.

**Where and when.** On pod16 (at most 40 threads, about 80 GB), 8 lanes (sci22.sh). It starts only once paper 2's
setting-A item has no processes left. Nothing starts after 02:00 UTC, chance included.
