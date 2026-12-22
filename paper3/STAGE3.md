# Paper 3, Stage 3: round 2 (2026-12-18 overnight), scored against PREDICTIONS.md "Round 2"

Final, 2026-12-18 ~14:30 UTC. Round 1 (STAGE2.md, out/production/) is not changed.

- Pods node14 and node22 (Eli's two), plus node20 from 07:39 and node28 from 08:29, both lent by paper 2 (deviations 5, 9,
  11); last new start 14:00 UTC (512^3: 12:30 / 12:45), everything pushed by 15:00 UTC.
- Code: paper3-stage0 from 02c8caa on (clone $P3_WORK/r2/cosmology-sims, venv $VENV_p3r2, package 2.1.4, 6 tests pass).
- Predictions: 645c903 (Round 2 readings), 457dd80 (3b predicted value), both pushed before any round-2 run.

## Readings (all pre-registered in PREDICTIONS.md "Round 2")

| item | reading | rule | value | n | verdict |
|---|---|---|---|---|---|
| 1 | split convergence, 16 -> 64 | (J) \|mean\| + 2 SE of R_64/R_16 - 1 < 0.003 | +0.00003 ± 0.00001 | 8 | **converged** |
| 1 | split convergence, 4 -> 16 | same | +0.00002 ± 0.00002 | 8 | **converged**; **S\* = 4** (production's split) |
| 1 | null "noise" | mean P_null/P_twin - 1 > 0.003 (0.5 < k <= 1, z = 0) | 1.00000 ± 0.00000, bitwise 8/8 | 8 | **not noise** (as predicted) |
| 1 | (no mark) P2 B1/A at S* | | 1.0280 ± 0.0020 at splits 4, 16, 64 | 8 | B1 > A is not injection noise |
| 2 | P3 RSD, nu = +0.05 (frozen mark +4 % to +6 %) | weighted rsd_multipoles | +2.62 ± 0.12 % | 8 | **FAIL** (round 1's +22.8 % was the weight artefact) |
| 2 | RSD flipped, nu+0.02 (no mark) | | +1.15 ± 0.14 %, +1.10 ± 0.05 % | 8 each | - |
| 3a | resolution 512^3 vs 256^3, nu = +0.05 fa (no mark) | ratio to own twin, paired | k <= 0.05: all within 0.1 %; 0.5 < k <= 1: A -0.28 ± 0.05 %, B1 -0.01 ± 0.21 %, B2 -0.53 ± 0.23 % at z = 0 | 4 per variant | reported (section 3a) |
| 3b | flipped-B deficit "explained" | within 2 SE of -3.82 % and (J) grows from 256 | -2.052 ± 0.022 % (256: -1.254 ± 0.014 %) | 4 | **NOT explained** (grows, but to about half the predicted size) |
| 3c | flipped seeds 5-8 (no mark) | score_production.py unchanged | every flipped pass/fail as seeds 1-4; values within SEs | 8 | reproduces round 1 |

**Cuts:** none. Every pre-registered item ran with all its realisations (3a B2 needed the 12:45 latest start,
deviation 12).

## Step 1: is P2 physical or injection noise? (n = 8: seeds 1-4 x 2 phases; complete 07:35 UTC)

Production's split was 4. nu = +0.05 onset, s8 normalisation, production settings; split_conv.py, results in
out/split_conv/ (report: out/split_conv/report.md).

| split | R = P_B1/P_A, 0.5 < k <= 1 h/Mpc, z = 0 | created particles at z = 0 (s1p) | wall s, median | peak RSS GB |
|---|---|---|---|---|
| 4 | 1.02804 ± 0.00199 (n 8) | 15.5 M | 960 | 2.40 |
| 16 | 1.02806 ± 0.00199 (n 8) | 62.0 M | 2414 | 4.17 |
| 64 | 1.02809 ± 0.00198 (n 8) | 248.2 M | 6191 | 11.28 |

| reading | rule (PREDICTIONS Round 2) | value | verdict |
|---|---|---|---|
| converged 16 -> 64 | (J) \|mean d\| + 2 SE < 0.003 | d = R_64/R_16 - 1 = +0.00003 ± 0.00001 (n 8); \|mean\| + 2 SE = 0.00004 | **converged** (literal rule too) |
| converged 4 -> 16 | same | +0.00002 ± 0.00002 (n 8); 0.00007 | **converged** |
| **S\*** | smallest split from which every step passes | | **S\* = 4: production's split was already converged** |
| null "noise" | mean P_null/P_twin - 1 > +0.003 | 1.00000 ± 0.00000 (n 8); bitwise equal to the twin in 8/8 | **not noise** (as predicted: exactly 1) |

- **P2's excess is not injection noise.** B1/A = 1.028 ± 0.002 (n 8) at every split; quadrupling the created
  particles twice moves it by 3e-5. The frozen P2 FAIL (B1 above A, not below) stands as physics of reading B1
  as defined (uniform-position creation), not as a numerical artefact.
- The split-4 jobs reproduce round 1's production numbers exactly (max |R ratio - 1| = 0, n 8).
- Caveat stated in advance: the massless null cannot see shot noise of massive injected particles; the split
  sequence is the test of that, and it is flat.
- Consequence for step 2 (pre-registered): S* = 4, so only the cases whose RSD number was invalidated are rerun:
  B1 s8 on flipped, nu+0.02, nu+0.05, seeds 1-4 x 2 phases (24 jobs), with velocity snapshots and the weighted RSD.

## Step 2 (S* = 4): RSD rerun of the 24 B1 s8 jobs (done 08:30 UTC)

Production settings at split 4, weighted cs.rsd_multipoles (f4d9cdd), positions/momenta/weights saved at z = 0.5
($P3_WORK/r2/snapshots_step2_split4, not in git). Results: out/round2_step2/ (script round2_score_step2.py). Statistic
and mark as frozen: (P2/P0)_B1 / (P2/P0)_A - 1 at z = 0.5, mode-weighted over k <= 0.1, against round 1's A s8.

| coupling | round 2: k <= 0.1 | mark | verdict | round 2: k in (0.3, 0.5] (no mark) | round 1 (invalid), k <= 0.1 | P(k) rerun = round 1 |
|---|---|---|---|---|---|---|
| flipped | +0.0115 ± 0.0014 (n 8) | none | - | -1.2909 ± 0.0469 (n 8) | +0.2389 ± 0.0016 (n 8) | 8/8 |
| nu+0.02 | +0.0110 ± 0.0005 (n 8) | none | - | -0.4436 ± 0.0168 (n 8) | +0.1035 ± 0.0007 (n 8) | 8/8 |
| nu+0.05 | +0.0262 ± 0.0012 (n 8) | [0.04, 0.06] | FAIL | -1.1044 ± 0.0421 (n 8) | +0.2276 ± 0.0015 (n 8) | 8/8 |

- **P3 RSD (nu = +0.05, mark +4 % to +6 %): +2.62 ± 0.12 % (n 8): FAIL** (below the mark). The frozen P3 RSD
  reading fails, now on a valid measurement.
- Round 1's +22.8 % was the unweighted-deposit artefact: the same jobs give +2.6 % with weights.
- The rerun P(k) equals round 1's bitwise in 24/24, so only the RSD changed.
- k in (0.3, 0.5] (no mark): the ratio is below -1 because P2/P0 changes sign there; it is reported only for
  completeness and should not be read as a size.

## Step 3a: resolution (512^3 vs 256^3, nu = +0.05 onset, fa; seeds 1-2 x 2 phases)

A, B1, B2 (split 4 = S*) and the twin at 512^3 in the same 512 Mpc/h box; each variant's P/P_twin at its own
resolution, paired with round 1's 256^3 run of the same realisation. Script round2_score_3a.py; results
out/round2_n512/ (score_3a.md). No mark. Walls at 16 threads: A and twin 2535-2625 s (45.4 GB); B1 7679-8245 s; B2 5318-5454 s (77.6 GB peak, n 4 each).

| variant | band (h/Mpc) | z | P/P_twin at 256^3 | P/P_twin at 512^3 | 512/256 - 1, paired |
|---|---|---|---|---|---|
| A | 0.0-0.05 | 2.0 | 0.9665 ± 0.0001 (n 4) | 0.9664 ± 0.0001 (n 4) | -0.0001 ± 0.0000 (n 4) |
| A | 0.0-0.05 | 1.0 | 0.9434 ± 0.0001 (n 4) | 0.9432 ± 0.0002 (n 4) | -0.0002 ± 0.0001 (n 4) |
| A | 0.0-0.05 | 0.5 | 0.9387 ± 0.0001 (n 4) | 0.9384 ± 0.0002 (n 4) | -0.0003 ± 0.0001 (n 4) |
| A | 0.0-0.05 | 0.0 | 0.9581 ± 0.0001 (n 4) | 0.9578 ± 0.0002 (n 4) | -0.0003 ± 0.0001 (n 4) |
| A | 0.5-1.0 | 2.0 | 0.9546 ± 0.0000 (n 4) | 0.9552 ± 0.0000 (n 4) | 0.0007 ± 0.0000 (n 4) |
| A | 0.5-1.0 | 1.0 | 0.9288 ± 0.0003 (n 4) | 0.9259 ± 0.0003 (n 4) | -0.0031 ± 0.0005 (n 4) |
| A | 0.5-1.0 | 0.5 | 0.9317 ± 0.0003 (n 4) | 0.9277 ± 0.0002 (n 4) | -0.0043 ± 0.0001 (n 4) |
| A | 0.5-1.0 | 0.0 | 0.9749 ± 0.0003 (n 4) | 0.9722 ± 0.0003 (n 4) | -0.0028 ± 0.0005 (n 4) |
| B1 | 0.0-0.05 | 2.0 | 0.8943 ± 0.0001 (n 4) | 0.8943 ± 0.0001 (n 4) | -0.0000 ± 0.0000 (n 4) |
| B1 | 0.0-0.05 | 1.0 | 0.7970 ± 0.0002 (n 4) | 0.7968 ± 0.0002 (n 4) | -0.0002 ± 0.0001 (n 4) |
| B1 | 0.0-0.05 | 0.5 | 0.7469 ± 0.0002 (n 4) | 0.7465 ± 0.0004 (n 4) | -0.0005 ± 0.0002 (n 4) |
| B1 | 0.0-0.05 | 0.0 | 0.6998 ± 0.0003 (n 4) | 0.6993 ± 0.0005 (n 4) | -0.0008 ± 0.0003 (n 4) |
| B1 | 0.5-1.0 | 2.0 | 0.8775 ± 0.0000 (n 4) | 0.8799 ± 0.0000 (n 4) | 0.0027 ± 0.0000 (n 4) |
| B1 | 0.5-1.0 | 1.0 | 0.7568 ± 0.0002 (n 4) | 0.7596 ± 0.0003 (n 4) | 0.0037 ± 0.0005 (n 4) |
| B1 | 0.5-1.0 | 0.5 | 0.6956 ± 0.0003 (n 4) | 0.6966 ± 0.0002 (n 4) | 0.0015 ± 0.0004 (n 4) |
| B1 | 0.5-1.0 | 0.0 | 0.6394 ± 0.0005 (n 4) | 0.6393 ± 0.0010 (n 4) | -0.0001 ± 0.0021 (n 4) |
| B2 | 0.0-0.05 | 2.0 | 0.8865 ± 0.0001 (n 4) | 0.8864 ± 0.0001 (n 4) | -0.0001 ± 0.0000 (n 4) |
| B2 | 0.0-0.05 | 1.0 | 0.7659 ± 0.0001 (n 4) | 0.7657 ± 0.0002 (n 4) | -0.0002 ± 0.0001 (n 4) |
| B2 | 0.0-0.05 | 0.5 | 0.6989 ± 0.0002 (n 4) | 0.6986 ± 0.0003 (n 4) | -0.0005 ± 0.0002 (n 4) |
| B2 | 0.0-0.05 | 0.0 | 0.6318 ± 0.0002 (n 4) | 0.6311 ± 0.0004 (n 4) | -0.0010 ± 0.0003 (n 4) |
| B2 | 0.5-1.0 | 2.0 | 0.8747 ± 0.0001 (n 4) | 0.8748 ± 0.0000 (n 4) | 0.0001 ± 0.0000 (n 4) |
| B2 | 0.5-1.0 | 1.0 | 0.7420 ± 0.0002 (n 4) | 0.7387 ± 0.0003 (n 4) | -0.0044 ± 0.0006 (n 4) |
| B2 | 0.5-1.0 | 0.5 | 0.6682 ± 0.0004 (n 4) | 0.6640 ± 0.0002 (n 4) | -0.0063 ± 0.0004 (n 4) |
| B2 | 0.5-1.0 | 0.0 | 0.5963 ± 0.0006 (n 4) | 0.5932 ± 0.0010 (n 4) | -0.0053 ± 0.0023 (n 4) |

- Linear scales (k <= 0.05): every ratio moves by at most 0.1 % (B1 -0.08 %, B2 -0.10 %, A -0.03 % at z = 0),
  so the P1 numbers of round 1 are resolution-converged at this level.
- 0.5 < k <= 1: A and B2 fall by 0.3-0.6 % relative to their twins at z <= 1, B1 by 0.0 to +0.4 % depending on z.
  These shifts (<= 0.6 %) are small next to P2's 2.8 % B1-A difference, but P2 itself (s8 runs) was not repeated at
  512^3.

## Step 3b: the flipped-B deficit on a 2x finer mesh (512^3, split 4; done 11:06 UTC)

flipped B1 fa and the flipped twin at 512^3 (mesh 512^3, 1 Mpc/h), seeds 1-2 x 2 phases, against round 1's 256^3 runs of
the same realisations. Script round2_score_3b.py (ODE as score_production.py); results out/round2_n512/. Walls
5682-6349 s, peak 74.7 GB (n 4).

| z | ODE [D_B1/D_twin]^2 | deficit 256^3 (round 1, seeds 1-2) | deficit 512^3 | 512 - 256, paired |
|---|---|---|---|---|
| 2.0 | 1.0085 | -0.133 ± 0.003 % (n 4) | -0.275 ± 0.005 % (n 4) | -0.142 ± 0.002 % (n 4) |
| 1.0 | 1.0872 | -1.276 ± 0.002 % (n 4) | -2.228 ± 0.004 % (n 4) | -0.952 ± 0.004 % (n 4) |
| 0.5 | 0.9253 | -1.218 ± 0.004 % (n 4) | -2.066 ± 0.006 % (n 4) | -0.848 ± 0.004 % (n 4) |
| 0.0 | 0.7695 | -1.254 ± 0.014 % (n 4) | -2.052 ± 0.022 % (n 4) | -0.797 ± 0.009 % (n 4) |

z = 0: deficit 512 = -2.052 ± 0.022 % (n 4); prediction -3.82 %; |mean - pred| = 1.768 % vs 2 SE = 0.044 %: False; grows (512 - 256 < 0): True (-0.797 ± 0.009 % (n 4)); verdict: NOT explained
per realisation z = 0 (256, 512): s1p -1.218/-1.996, s1m -1.272/-2.095, s2p -1.280/-2.076, s2m -1.247/-2.040

| reading | rule | value | verdict |
|---|---|---|---|
| 3b "explained" | deficit at 512 within 2 SE of the registered -3.82 % **and** (J) it grows from 256 | -2.052 ± 0.022 % (n 4); 2.3 % from the prediction (> 2 SE = 0.04 %); grows by -0.797 ± 0.009 % | **NOT explained** |

- The direction is as the diagnostic predicted: on the finer mesh the deficit grows, from -1.25 % to -2.05 % at z = 0,
  and it again builds up only in the removal window (z = 2 -> 1) and stays flat after.
- The size is not: the registered proxy (a 256^3 run's particles on a 512^3 mesh, R = 0.51) predicted -3.82 %. The
  caveat registered with it (the proxy overstates the non-uniformity of a 512^3 run) is the likely reason, but that
  is an interpretation after the fact, not a test.
- So the mesh dependence supports "a property of the removal scheme, not physics", but the diagnostic's number does
  not predict the size at 512. Fixing `Pm::remove` (STAGE2 question) remains the real test.

## Step 3c: flipped coupling, seeds 5-8 (64 jobs, done 09:06 UTC)

All variants at split 4 (S*), round 1's settings. score_production.py unchanged on the new seeds
(round2_score_3c.py; full output out/round2_c3/score_seeds5-8.md). Beside round 1's seeds 1-4 (STAGE2), not pooled,
no new mark; each cell mean ± SE (n 8).

| statistic (flipped) | seeds 1-4 (round 1; RSD from step 2) | seeds 5-8 (round 2) |
|---|---|---|
| P1 A / ODE - 1, z = 0 | +0.0009 | +0.0009 |
| P1 B1 / ODE - 1, z = 1 / z = 0 | -0.0127 / -0.0125 | -0.0127 / -0.0126 |
| P1 B2 / ODE - 1, z = 1 / z = 0 | -0.0121 / -0.0086 | -0.0120 / -0.0086 |
| P1 C / ODE - 1, z = 0 | +0.0003 | +0.0002 |
| P2 B1/A (s8, 0.5 < k <= 1) | 1.0225 ± 0.0019 | 1.0234 ± 0.0026 |
| P2 B2/A | 1.0981 ± 0.0027 | 1.1005 ± 0.0035 |
| P3 RSD (P2/P0)_B1/(P2/P0)_A - 1, k <= 0.1 (weighted) | +0.0115 ± 0.0014 | +0.0129 ± 0.0022 |
| P3 f_theta_pi - f_delta (max dev., z = 0.5), B1 | 0.0022 | 0.0025 |
| P4 'phys' n/n_twin at 1e14, A / B1 / B2 / C | 1.210 / 0.996 / 0.952 / 1.038 | 1.205 / 0.995 / 0.958 / 1.039 |
| P4 'phys' at 3e14, A / B1 / B2 / C | 1.218 / 0.990 / 0.949 / 1.023 | 1.234 / 1.003 / 0.946 / 1.031 |
| P5 misplaced / removed, B1 and B2 | 0 | 0 (n 8) |

- The new seeds reproduce round 1's flipped results to within their SEs: every pass and fail of the flipped rows is
  the same (P1 B fails at z <= 1, P2 FAIL with B1 above A, P3 f_theta passes, P4 fails, P5 passes).

## Deviations

1. **First sizing was wrong by about 6x on memory.** The step-1 plan used production's B1 peak (9.8 GB at split 4)
   and 0.26 GB per million created particles, so a split-64 job was budgeted at 74 GB and only two ran per pod,
   with one small job beside them. Measured (split_conv.py jobs, which skip production's halo/RSD/theta_pi
   outputs): split 4 2.40 GB, split 64 11.28 GB peak RSS (n 4), i.e. about 0.04 GB per million created
   particles; wall 5784-5812 s for split 64 at 36 threads. Jobs use 1-4 cores each (mostly serial). Effect: the
   pods ran at load ~3 from 03:50 to 05:44 UTC and step 1 finishes about 2 h later than it could have. Fixed at
   05:44 UTC: pools restarted with budgets of 1.3 x the measured peaks (round2_specs.py, 532adfa/25f90ed); no
   running job was stopped.
2. For about 10 minutes after the 05:44 restart, each pod ran 88 threads (one null job of the earlier pool,
   8 threads, outside the new pool's count), above the 80-thread rule.
3. The split-64 jobs of seeds 1 and 3 ran at 36 threads; those of seeds 2 and 4 at 16. Thread count can change
   floating-point summation order, not the physics.
4. `Pm::remove` is not fixed (STAGE2 section 3), so every flipped-coupling B run of round 2 carries the round-1
   removal non-uniformity.
5. **A third pod lent from paper 2 after its queue finished:** node20 (paper 2's pod 1), from 07:39 UTC to the 14:00
   last start. Only $P3_WORK/r2 was used on it; no paper 2 file or process was touched.
6. Step 1 took 3 h 45 min (03:50-07:35), not the hour in the task: split 64 at 4 seeds x 2 phases is about 1.6-1.8 h
   per job, and deviation 1 cost about 2 h.
7. From 07:41 the pools share claim files on the Lustre home ($P3_WORK/r2/claims; O_EXCL), so a job can start on only
   one pod; all pods take step 2, then 3c, in priority order. The 512^3 3b jobs and 512^3 twins stay with the
   05:44 pools on node14 and node22 (seeds 1 and 2), which keep their own 163 GB budget; the new pools beside them
   on those pods are capped at 40 GB and 48 threads, so the sum stays within 80 threads and, on measured peaks,
   within the node's memory.
8. Measured 512^3 peaks: A and twin 45.4 GB (n 3), exactly 8 x the 256^3 value; wall 2580-2615 s at 16 threads.
   512^3 B is budgeted at 1.3 x 8 x production's 9.8 GB = 102 GB, so one runs per pod at a time, about 2 h each;
   none starts after 12:30 UTC so that results can be pulled by 15:00.
9. **A fourth pod lent from paper 2:** node28, from 08:29 UTC, after paper 2's X3 L finished (paper 2's P2b
   floods still running there). Pool capped at 120 GB and 56 threads, taking only the 3a 512^3 B jobs through the
   shared claims. No paper 2 file or process touched.
10. At ~09:45 UTC, with Eli's approval, the coordinator stopped the 05:44 pool controllers (node14 PID 660015, node22
    PID 645418). Their last jobs, B1_flipped_fa_s1m (PID 2588871, from 09:27) and B1_flipped_fa_s2m (PID 2552406,
    from 09:30), kept running; their pool logs have no "end" line, so rc and wall come from each result.json.
11. node28 became wholly paper 3's at ~09:45 (paper 2 finished); its pool was restarted counting every job on the pod
    (163 GB budget). The running B1_nu+0.05_fa_s2m was not touched.
12. Measured 512^3 B1 flipped (split 4): wall 6214 and 6349 s, peak 74.7 GB (n 2), as estimated (1.3 x = 99 GB,
    one per pod). To fit four B2 starts, B2 at 512^3 may start up to 12:45 UTC (est. 1.8 h, done by ~14:35) instead
    of the 12:30 used for the other 512^3 jobs. Planned starts: node20 B1 s1m ~09:55 and B1 s2p ~12:10; node28 B2 s1p
    ~10:45 and B2 s2m ~12:35; node14 B2 s1m ~11:10; node22 B2 s2p ~11:15. If a slot slips past its latest start,
    that 512^3 variant is reported as cut whole (incomplete realisations are not used for a reading).
13. The 3b and 3a scorers (round2_score_3a.py, round2_score_3b.py, round2_score_3c.py) were written after the
    readings were registered and before the 3a/3b data were complete; they implement the registered statistics
    and were not changed after seeing the results.

## Open questions for Eli

1. **`Pm::remove`:** 3b shows the flipped-B deficit grows on a finer mesh (-1.25 % -> -2.05 %), as the kernel
   diagnosis predicts in sign but not in size. Fix removal to be exactly uniform per volume (with an S2-type test at
   production amplitude) and rerun flipped B, or state the deficit as a known limitation?
2. **P2 is physics of the B1 definition:** B1 > A at fixed sigma8 survives splits 4-64 unchanged, a 2x finer mesh and
   4 new seeds. Keep uniform-position creation as B1, or define B1 differently before the paper?
3. **P3 RSD:** the valid number is +2.6 % (nu = +0.05) against the frozen +4 to +6 %. Is the frozen mark's
   reasoning (halo-model/linear) worth revisiting in the text, or stated as a fail?
4. **3b wording:** the task expected the deficit to shrink on a finer mesh; the diagnostic predicts growth and the
   data grow. Was a coarser removal mesh meant?
5. **Emulator round** (~3000 runs) still waits on your go-ahead; round 2 measured the costs: 256^3 A 315-360 s,
   B (split 4) ~900-1200 s, 512^3 A 2600 s and B 5700-8250 s, memory 45 / 75-78 GB at 512^3.

## Where things are

| what | where |
|---|---|
| readings | PREDICTIONS.md "Round 2" (645c903, 457dd80) |
| step 1 | out/split_conv/ (report.md), split_conv.py |
| step 2 | out/round2_step2/ (rsd_table.md), round2_score_step2.py; velocity snapshots on the pods' home (below) |
| 3a, 3b | out/round2_n512/ (score_3a.md, score_3b.md), round2_score_3a.py, round2_score_3b.py |
| 3c | out/round2_c3/ (score_seeds5-8.md), round2_score_3c.py |
| tooling | round2_pool.py, round2_specs.py, round2_launch*.sh; logs on the pods' home $P3_WORK/r2/logs |

Large outputs left on the shared Lustre home (not in git): $P3_WORK/r2/snapshots_step2_split4 (16 GB: positions,
momenta, weights at z = 0.5 for the 24 step-2 jobs), $P3_WORK/r2/snapshots_n512 (14 GB: z = 0 snapshots of the 512^3
seed-1 + runs), $P3_WORK/r2/cosmology-sims (0.4 GB clone), $VENV_p3r2 (0.3 GB), $P3_WORK/r2/*.bundle (9 git bundles,
~0.3 GB). Nothing was deleted.
