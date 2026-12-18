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
