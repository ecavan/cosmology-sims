<!-- Redacted copy: machine names, IP addresses and home paths replaced (2 lines). sha256 of the original: ed4c554bd452d48cacb4b9681c747c526a4dc0ecac3ebbd6246b48fab7a65469 -->
# Follow-up 21: pod 1 (fifth force, pod02) and pod 2 item (b) (AsGRD in our regime, pod16)

Rules: PREDICTIONS_21.md (e800181) and the pod 1 worker's addendum (f3f6c84), both pushed before any run. Pushed in
stages. Small files in r256w; scripts in scripts/fu21_pod1/.

## Pod 1. New gate 2a: **PASS** (15:40 UTC)

Branch fu20-rungB-fifth-force 8247524 (unmerged). G5 setup, new seed lseed 2. Runs b0 and b1, 51 outputs, both rc 0,
about 2 min each on 8 threads. Files: r256w/gate2a/.

| quantity | value |
|---|---|
| measured P_beta/P_0, k <= 0.1 (2552 modes) | **1.0698** |
| predicted with X1 = (mean \|chi\|)² | 1.0842: measured/predicted = **0.9867** (\|1 - r\| = 1.33 %) |
| predicted with X2 = mean(chi²) | 1.0882: measured/predicted = **0.9831** (1.69 %) |
| mark | < 2 % with both: **PASS** (narrowly; 1.7 % for X2) |

Per bin (k_f = 0.0123 h/Mpc):

| k | 0.016 | 0.027 | 0.039 | 0.050 | 0.063 | 0.075 | 0.087 | 0.099 |
|---|---|---|---|---|---|---|---|---|
| measured | 1.0180 | 1.0349 | 1.0399 | 1.0425 | 1.0584 | 1.0732 | 1.0739 | 1.0851 |
| predicted, X2 | 1.0078 | 1.0217 | 1.0377 | 1.0546 | 1.0722 | 1.0875 | 1.0996 | 1.1099 |

- The measured field is 0 until a = 0.58, 0.03 at a = 0.60, and then oscillates while domains form: X2 = 0.71, 0.20,
  0.25, 0.66, 0.33 at a = 0.61-0.65. It settles to 0.65-0.84 from a = 0.70 on. The background minimum is 0.64 at a =
  0.70 and 0.875 at a = 1.
- The b1 run ends with 7 domains, broken fraction 0.99, mean |chi| 0.91.
- The measured enhancement is below the prediction at the high-k bins (by about 2.3 % at k = 0.099). The mark is on
  the mode-weighted mean, and it passes.

**The dropped phi-dot p term** (dropterm.py, the b1 run's 5 checkpoints at a >= a*; coef = phi_0²/M² = 1.08e-4):

| a | rms(dropped)/rms(kept), finite difference | /rms(drag), finite difference | /rms(kept), checkpoint chi' | /rms(drag), checkpoint chi' |
|---|---|---|---|---|
| 0.545 | 0 (fields 0 at both outputs) | 0 | 3.9e-3 | 1e-10 |
| 0.663 | 1.4e-3 | 7.5e-4 | 2.4e-3 | 1.2e-3 |
| 0.807 | 1.6e-3 | 8.7e-4 | 3.1e-3 | 1.7e-3 |
| 0.981 (last) | 1.7e-3 | 7.8e-4 | 3.0e-3 | 1.4e-3 |

- At most 0.17 % of the kept fifth-force term with the registered estimator (0.39 % with the checkpoint's chi').
- At most 0.17 % of the Hubble drag.
- Well under the 5 % limitation line.

**Science launched** at 15:40 UTC (gate passed before the 23:00 stop rule): sci21.sh, C and P2a, seeds 4-10, beta 0 and
1, 14 lanes.

## Pod 2 (b), AsGRD. Stage 1 (16:05 UTC): tuning in progress

Clock started 15:31 UTC; it ends 21:31 UTC.
- The first launch of the tuning runs (15:32) was refused by the FU20 driver's old 14:00-16:00 no-start window.
  run_asgrd8.sh has the new window (nothing new 02:00-15:00 UTC); the tuning runs were relaunched at 15:43.
- Tuning runs: 128³, box 64, seed 999, 16 ranks each, aMG 0.45 (regime number 0.386 at a = 0.45 in tune_amg45_ic6,
  inside [0.35, 0.45]). Never scored. Gate quantities so far:

| run | ICamp | what the field does | status |
|---|---|---|---|
| tune_amg45 | 5e-22 (shipped) | grows as a single sign: at a = 0.47-0.50 the whole box is positive (min > 0) | stopped at about 15:55 UTC (one-signed by construction; cores reused) |
| tune_amg45_ic6 | 1e-6 | mostly positive by a = 0.50 (mean 0.008, min -8e-7, max 0.35). Condensed fraction 0 to a = 0.54 (field below the 0.25 sum(-eps) rule). Broken fraction 0.53 at a = 0.50, 0.64 at a = 0.54 | running |
| tune_amg45_ic3 | 1e-3 | launched about 15:56 UTC | running |

**Why one sign (reading of the code, no data beyond the above).**
- AsGRD's field equation is odd in the field (kappa_as = 0, every term linear in achi or aq), so the bias is not in
  the equation.
- The field grows from tiny seeds along the lowest eigenmode of -lap + a² mu² eps over the broken region. That mode
  has no nodes, so one connected broken region grows one sign.
- At a broken fraction of 0.39 and rising, the broken region is already connected across the box, as FU20 found.
- A larger ICamp shortens the growth, so the field condenses earlier, while pieces are smaller. Hence the ICamp scan.

## Pod 1. Science: C and P2a at beta = 1. Final (17:30 UTC)

**Runs.** sci21.sh, 15:40-17:08 UTC. 28 symm runs, all rc 0, 1503-1659 s each on 3 threads. Then cond_scan at all 84
outputs, flood mode A at the scored z, and chance_baseline with 200 shifts (labels "C" and "P2a", the same for both
betas). Files: r256w/sci/{C,P2a}_b{0,1}/ (symm, cond, flood and chance CSVs, logs).
- Grid: 83 epochs every 0.002 a*, a = 0.714-0.949, plus the scored epoch.
- One saved epoch is Δa = 0.00286.
- No landscape is censored: a_1 lies at grid index 18-39 in every run.

| setting | Δa_1, epochs (beta 1 - beta 0), per landscape | Δa_1, mean ± SE (n 7) | Δskill, mean ± SE (n 7) | \|mean\|/SE | max \|Δskill\| | verdict |
|---|---|---|---|---|---|---|
| C (z = -0.013) | 0, 0, 0, 0, 0, 0, 0 | 0 ± 0 epochs (0 ± 0 in a) | +8.2e-7 ± 1.6e-6 | 0.52 | 6.0e-6 | **robust** |
| P2a (z = -0.112) | 0, 0, 0, 0, 0, 0, 0 | 0 ± 0 epochs | +1.3e-6 ± 7.0e-7 | 1.82 | 4.6e-6 | **robust** |

Reading (PREDICTIONS_21): "robust" needs |mean Δskill| < 2 SE AND |Δa_1| <= 1 epoch in every landscape. Both hold in
both settings.

**What this means: the force is almost absent in these settings.**
- beta = 1 moves a_1 by zero epochs everywhere and the skill by at most 6e-6. P2a's |mean|/SE = 1.82 is close to the
  2 SE edge, but on differences of order 1e-6.
- In C and P2a, a* = 1.43 > 1. coef = phi_0²/M² = 6 beta² Om (H0 L_C)²/a*³ = 7.2e-8, against 1.1e-4 in G5, and the
  field is only locally broken.
- In C seed 4 at the last epoch, the CSV differs only in wall links: 24907 against 24909.
- So this says the recipe is robust to a beta = 1 symmetron force at L_C = 1 Mpc/h and z_SSB = -0.3, where that
  force's measured effect on the density is tiny: rms difference 5e-6 against an rms delta of 2.8 (C seed 4, FU20
  gate 2b). It does not test a regime where back-reaction is strong.
- beta = 0 skills, as a check on the reruns: C 0.601 ± 0.077, P2a 0.691 ± 0.051 (n 7). FU17 on its 4-output grid gave
  C 0.601 ± 0.079 and P2a 0.691 ± 0.051 (DRAFT_RESULTS §4). The per-landscape values differ slightly, because the
  output list changes the trajectory.

## Pod 2 (b), AsGRD in our regime. Final: **"degenerate"** (16:13 UTC)

Three tuning runs (128³, box 64, seed 999, 16 ranks, aMG 0.45, As_Courant 0.05, back-reaction on). The regime number
is 0.386 at a = 0.45, inside [0.35, 0.45]:

| run | ICamp | gate: epochs holding / field epochs | what the field does |
|---|---|---|---|
| tune_amg45 | 5e-22 | not evaluated (stopped at a ≈ 0.50) | one sign over the whole box by a = 0.47 (min > 0) |
| tune_amg45_ic6 | 1e-6 | 0 / 18 (to a = 0.66; r256w/gate_tune_ic6.txt) | condenses at a = 0.58, 100 % positive |
| tune_amg45_ic3 | 1e-3 | **0 / 24** (to a = 0.714; r256w/b21_chain.log) | some negative values before condensing (snapshot min -0.075, mean +0.03 at a ≈ 0.50), then condenses at a = 0.58 into one positive domain (pos_share 1.000; condensed fraction 0.69-0.85) |

- By the addendum 2 rule (fewer than 4 holding epochs on ic3), the verdict is **"degenerate"**. (b) stops. No final
  run, no flood, no skill.
- The ic3 run went on to its end (rc 0) after the decision. It is not used.
- Clock used: 15:31-16:13 UTC, about 0.7 of the 6 hours.

**Why** (a reading of the code and these runs, no reading of a rule):
- AsGRD's field equation is odd in the field.
- But the field grows from small seeds along the lowest, nodeless eigenmode of the broken region. That region is
  connected across the box from switch-on (0.39 broken at a = 0.45, 0.53 by a = 0.50).
- So one sign wins everywhere for every seed amplitude tried (5e-22 to 1e-3). Our own symm runs get two signs because
  their broken region is still in separate pieces when the field condenses.
- Getting both signs in AsGRD would need either condensation before the broken region connects (a broken fraction well
  below the registered 0.35-0.45 at switch-on), or a different initial field. Both are setup decisions for Eli.

## Pod 1 extra X6: the fifth force at a* < 1 (P3a, P1b). Final (00:30 UTC 2026-12-19)

Registered in PREDICTIONS_21 addendum 3 (080e1b7, wording 9cbebde) before any X6 run. Ran on pod16 from 17:30 UTC
(after the setting-A item ended) to 00:06 UTC, 8 lanes. All 28 symm runs, 28 floods and 4 chance runs rc 0. Files:
r256w/x6/{P3a,P1b}_b{0,1}/.
- Grid: E2's 38 epochs, every 0.01 a*, a = 0.68-1.05 a*.
- Skill scored at z = 0.6304 (P3a) and z = 1.6042 (P1b).

**Check on the reruns.** The beta = 0 a_1 indices reproduce E2's committed ones in every landscape:
- P3a: 21, 19, 19, 19, 18, 19, 20;
- P1b: 25, 25, 25, 24, 21, 24, 24.

| setting | Δa_1, epochs, per landscape | Δa_1, mean ± SE (n 7) | Δskill, mean ± SE | n (finite pairs) | \|mean\|/SE | max \|Δskill\| | verdict |
|---|---|---|---|---|---|---|---|
| P3a (z* 0.5, L_C 2) | 0, 0, 0, 0, 0, 0, 0 | 0 ± 0 epochs (one epoch = 0.0067 in a) | -4.8e-8 ± 1.9e-7 | 7 | 0.25 | 7.3e-7 | **robust** |
| P1b (z* 1.5, L_C 1) | 0, 0, 0, 0, 0, 0, 0 | 0 ± 0 epochs (one epoch = 0.0040 in a) | +2.2e-7 ± 4.0e-7 | 3 | 0.55 | 9.4e-7 | **robust** |

- Both conditions hold in both settings: |mean Δskill| < 2 SE, and |Δa_1| <= 1 epoch in all 7 landscapes, none
  censored. For P1b, Δskill is over its 3 landscapes with a finite skill. Seeds 6-9 have purity = chance purity = 1
  in both members, as in FU10, and the registered minimum is 3 pairs.

**How to read it.**
- beta = 1 does change these runs: 8-14 of the 38 CSV rows differ (wall-link counts) in the seeds checked (4 and 7 of
  each setting). But it moves a_1 by zero epochs everywhere, and the skill by at most 9e-7.
- The scored skill itself is about 0 at these epochs: beta = 0 P3a 0.003 ± 0.004 (n 7), P1b 0.008 ± 0.006 (n 3). As
  FU10 found, the flood predicts only a few basins right after condensation, so purity ≈ chance purity. A Δskill on a
  near-zero skill is a weak test.
- As registered beforehand, the force has had little time to act by 0.92-0.96 a*. The predicted linear P_beta/P_0 at
  the last output is 1.0002-1.0003.
- So X6 says a beta = 1 symmetron force does not move the onset of condensation, by even one saved epoch, in two a* < 1
  settings. It cannot say much about the domain skill, because the skill at those epochs is near zero anyway.
