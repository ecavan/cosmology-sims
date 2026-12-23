<!-- Redacted copy: machine names, IP addresses and home paths replaced (3 lines). sha256 of the original: b46fdd752497a4ae1c0bb4b2e8fa5214808fa82df85bc8a0d2d0dca7a9e1f1ae -->
# Paper two, follow-up 21: report for Saturday (pods 15:28 UTC 2026-12-18 to 03:27 UTC 2026-12-19)

Rules: PREDICTIONS_21.md (e800181), the pod 1 worker's addenda (f3f6c84, ada85b2; X6: 080e1b7, 9cbebde) and the pod 2 worker's addendum 3
(3a5829f, extra X5), all pushed before their runs.
Summaries: SUMMARY_256w.md (pod 1, and pod 2 item (b)); SUMMARY_256v.md (pod 2 item (a)).

## Readings

| item | reading | rule | number | n | verdict |
|---|---|---|---|---|---|
| Pod 1 gate 2a (new seed 2, G5) | P_beta/P_0 over k <= 0.1 against the linear prediction built from the run's measured field | \|measured/predicted - 1\| < 0.02 with both X1 = (mean \|chi\|)² and X2 = mean(chi²) | measured 1.0698; X1 1.0842 (ratio 0.9867), X2 1.0882 (0.9831) | 1 pair, 2552 modes | **PASS** (narrow for X2: 1.69 %) |
| Pod 1, dropped phi-dot p term | rms(dropped)/rms(kept fifth force), rms(dropped)/rms(Hubble drag) | no reading; flagged if > 5 % | <= 1.7e-3 and <= 8.7e-4 (finite-difference chi-dot); <= 3.9e-3 and <= 1.7e-3 (checkpoint chi') | 5 checkpoints | below the flag |
| Pod 1 science, C | Δa_1 (epochs) and Δskill, beta 1 - beta 0, paired | robust: \|mean Δskill\| < 2 SE and \|Δa_1\| <= 1 epoch in every landscape | Δa_1 = 0 in 7/7; Δskill +8.2e-7 ± 1.6e-6 | 7 | **robust** |
| Pod 1 science, P2a | as C | as C | Δa_1 = 0 in 7/7; Δskill +1.3e-6 ± 7.0e-7 (\|mean\|/SE 1.82) | 7 | **robust** |
| Pod 1 extra X6 (080e1b7): P3a, beta 1 vs 0 | as C, at a* < 1 (E2 grid, scored z 0.6304) | as C | Δa_1 = 0 in 7/7; Δskill -4.8e-8 ± 1.9e-7 (\|mean\|/SE 0.25) | 7 | **robust** |
| Pod 1 extra X6: P1b | as C (scored z 1.6042) | as C; Δskill over finite pairs (>= 3) | Δa_1 = 0 in 7/7; Δskill +2.2e-7 ± 4.0e-7 (\|mean\|/SE 0.55) | 7 (a_1), 3 (skill) | **robust** |
| Pod 2 (b), AsGRD in our regime | at least 2 domains of each sign, each >= 5 % of the condensed volume, at >= 4 epochs | rule as stated | 0/18 (ICamp 1e-6) and 0/24 (ICamp 1e-3) holding epochs; one positive domain after condensation | 3 tuning runs | **degenerate**, stopped |
| Pod 2 (a): setting A, seeds 31-50 | mode vs flood, per comparison (X3 rule) | "replicates" if full coverage: mean > 0 and >= 2 SE, paired | full +0.192 ± 0.041 (4.7 SE); same-site +0.190 ± 0.090 (2.1 SE), no reading | 20 | **replicates** |
| Pod 2 extra X5 (addendum 3, 3a5829f): P2a, seeds 31-50 | mode vs flood, per comparison | counts at mean > 0, >= 2 SE, >= 3 pairs; no overall verdict | same-site +0.099 ± 0.035 (2.8 SE, counts); full -0.053 ± 0.048 (no) | 20 | mode beats flood **same-site only** |

## Deviations

1. **Pod 1 beta = 0 partners were rerun, not existing runs.**
   - With a_1 = the first saved epoch with a condensed site (cond_frac > 0, run13), the finest existing grid (E1,
     FU13) has a_1 at its first epoch in C 4/7 and P2a 5/7.
   - The registered rule then calls for reruns at beta = 0 with the branch binary, on a grid that resolves a_1. That
     grid is 83 epochs every 0.002 a*, a = 0.714-0.949, plus the scored epoch. FU20 gate 1 showed beta = 0 bitwise.
   - The rerun beta = 0 skills agree with FU17's setting means: C 0.601 ± 0.077, P2a 0.691 ± 0.051.
2. **Pod 1 gate 2a: checkpoints every 10 PM steps** in both runs. They only write files and were needed for the
   phi-dot p estimate.
3. **(b): the first tuning launch (15:32) was refused by the FU20 driver's old no-start window (14:00-16:00).** The
   fixed driver (run_asgrd8.sh) relaunched at 15:43. The clock was kept from 15:31.
4. **(b): two tuning runs were stopped by the worker** once one-signed: ICamp 5e-22 at a ≈ 0.50 and ICamp 1e-6 at
   a = 0.66. This freed cores. Both are listed.

5. **(a) and X5 ran with the X3 driver** (pm_recipe256v_x3.sh): pm_recipe256s_x3.sh with only the last-start time
   changed to 02:00 UTC, also for chance and part B. It used the pods' code copy, as all of X3, and 8 lanes (at most 40
   threads) each: (a) on pod16 (15:31-17:29 UTC), X5 on pod02 (17:25-19:03 UTC). The landscapes for seeds 31-50 were
   reused from X3 (make_density.py is deterministic). Both finished all 20 seeds.
6. **X6 used FU17's regenerated glin** (~/runs_p2/pm256q/glin) with E2's command, because E2's ~/runs_p2/pm256g copies were deleted on
   12-14. The beta = 0 a_1 indices reproduce E2's committed ones in 14/14 landscapes. X6 ran on pod16 from 17:30 UTC,
   once the setting-A item had no processes left, to 00:06 UTC.

## What the numbers mean

- **Fifth force.**
  - The implementation now passes the linear test against DLMW12 with the measured field (FU20's fail was the field
    lagging its minimum, not the code).
  - In C and P2a the force has almost no effect (coef 7e-8, a* = 1.43 > 1; density changes rms 5e-6). So "robust"
    there is not a test of strong back-reaction.
  - X6 moved the test to a* < 1 (P3a, P1b; coef 40-46x larger). beta = 1 changes the runs (8-14 of 38 CSV rows differ)
    but moves a_1 by zero epochs in 14/14 landscapes. The scored skill is about 0 there (P3a 0.003 ± 0.004, n 7), so
    the Δskill half of "robust" is a weak test. The force has had little time to act by 0.92-0.96 a*: the predicted
    linear effect is 2-3e-4, stated in advance.
- **Mode vs flood on seeds 31-50** (X3, (a), X5; each setting on its own, no overall verdict):

  | setting | same-site | full coverage |
  |---|---|---|
  | S | no | no |
  | C | **yes** | no |
  | A | **yes** | **yes** |
  | L | no | **yes** |
  | P2a | **yes** | no |
  | P2b | **yes** | no |

  Full coverage counts only in the large-L_C settings A and L, as on seeds 11-30. That is now replicated for A, on 20
  fresh seeds. Same-site counts in 4/6 on these seeds, against 1/6 on seeds 11-30, so the same-site comparison is not
  stable across seed sets.
- **AsGRD.**
  - In the registered regime (broken fraction 0.35-0.45 at switch-on), the broken region is already connected across
    the box, and the field grows one sign everywhere for every seed amplitude tried (5e-22 to 1e-3).
  - The test is degenerate, as FU20's was. It gives no evidence for or against the recipe.

## Open questions for Eli

1. Fifth force with teeth: X6 (a* < 1) shows the onset unmoved, but the skill is ~0 at the scored epochs. A real test
   needs a setting whose skill is non-zero long after a* (or a larger beta). Which, if any, should be pre-registered?
2. AsGRD both-sign regime: allow a broken fraction well below 0.35 at switch-on (condensation before the broken region
   connects), or seed AsGRD's field from our symm field / a structured initial field? Each is a setup choice outside
   the registered regime.
3. Gate 2a passed at 1.69 % against a 2 % mark with X2, and the high-k bins fall up to 2.3 % below the prediction. Is
   a second seed wanted before the force is used for science?
4. The rung B branch (fu20-rungB-fifth-force, 8247524) stays unmerged. Merge it into pm-gravity, or keep it on the
   branch?
5. Mode vs flood: full coverage now replicates in A on fresh seeds, and L repeats too. Pre-register the
   scale-dependent rule (mode for large L_C, flood otherwise) as a hypothesis for a new seed set, e.g. seeds 51-70?
6. Same-site mode vs flood flips between seed sets (1/6 counting on seeds 11-30, 4/6 on 31-50). Should the paper report
   same-site only pooled over seed sets, or drop it as unstable?
