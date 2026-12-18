# Paper 3, Stage 3: round 2 (2026-12-18 overnight), scored against PREDICTIONS.md "Round 2"

In progress; filled in stages as results land. Round 1 (STAGE2.md, out/production/) is not changed.

- Pods 964f8 (A) and kgb9p (B); last new start 14:00 UTC, everything pushed by 15:00 UTC.
- Code: paper3-stage0 from 02c8caa on (clone ~/p3/r2/cosmology-sims, venv ~/venv-p3r2, package 2.1.4, 6 tests pass).
- Predictions: 645c903 (Round 2 readings), 457dd80 (3b predicted value), both pushed before any round-2 run.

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
(~/p3/r2/snapshots_step2_split4, not in git). Results: out/round2_step2/ (script round2_score_step2.py). Statistic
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

## Deviations (so far)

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
5. **A third pod lent from paper 2 after its queue finished:** dprqw (paper 2's pod 1), from 07:39 UTC to the 14:00
   last start. Only ~/p3/r2 was used on it; no paper 2 file or process was touched.
6. Step 1 took 3 h 45 min (03:50-07:35), not the hour in the task: split 64 at 4 seeds x 2 phases is about 1.6-1.8 h
   per job, and deviation 1 cost about 2 h.
7. From 07:41 the pools share claim files on the Lustre home (~/p3/r2/claims; O_EXCL), so a job can start on only
   one pod; all pods take step 2, then 3c, in priority order. The 512^3 3b jobs and 512^3 twins stay with the
   05:44 pools on 964f8 and kgb9p (seeds 1 and 2), which keep their own 163 GB budget; the new pools beside them
   on those pods are capped at 40 GB and 48 threads, so the sum stays within 80 threads and, on measured peaks,
   within the node's memory.
8. Measured 512^3 peaks: A and twin 45.4 GB (n 3), exactly 8 x the 256^3 value; wall 2580-2615 s at 16 threads.
   512^3 B is budgeted at 1.3 x 8 x production's 9.8 GB = 102 GB, so one runs per pod at a time, about 2 h each;
   none starts after 12:30 UTC so that results can be pulled by 15:00.
9. **A fourth pod lent from paper 2:** qbrd2, from 08:29 UTC, after paper 2's X3 L finished (paper 2's P2b
   floods still running there). Pool capped at 120 GB and 56 threads, taking only the 3a 512^3 B jobs through the
   shared claims. No paper 2 file or process touched.
10. At ~09:45 UTC, with Eli's approval, the coordinator stopped the 05:44 pool controllers (964f8 PID 660015, kgb9p
    PID 645418). Their last jobs, B1_flipped_fa_s1m (PID 2588871, from 09:27) and B1_flipped_fa_s2m (PID 2552406,
    from 09:30), kept running; their pool logs have no "end" line, so rc and wall come from each result.json.
11. qbrd2 became wholly paper 3's at ~09:45 (paper 2 finished); its pool was restarted counting every job on the pod
    (163 GB budget). The running B1_nu+0.05_fa_s2m was not touched.
12. Measured 512^3 B1 flipped (split 4): wall 6214 and 6349 s, peak 74.7 GB (n 2), as estimated (1.3 x = 99 GB,
    one per pod). To fit four B2 starts, B2 at 512^3 may start up to 12:45 UTC (est. 1.8 h, done by ~14:35) instead
    of the 12:30 used for the other 512^3 jobs. Planned starts: dprqw B1 s1m ~09:55 and B1 s2p ~12:10; qbrd2 B2 s1p
    ~10:45 and B2 s2m ~12:35; 964f8 B2 s1m ~11:10; kgb9p B2 s2p ~11:15. If a slot slips past its latest start,
    that 512^3 variant is reported as cut whole (incomplete realisations are not used for a reading).
