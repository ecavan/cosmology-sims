# Paper 3, Stage 3: round 2 (2026-12-18 overnight), scored against PREDICTIONS.md "Round 2"

In progress; filled in stages as results land. Round 1 (STAGE2.md, out/production/) is not changed.

- Pods 964f8 (A) and kgb9p (B); last new start 14:00 UTC, everything pushed by 15:00 UTC.
- Code: paper3-stage0 from 02c8caa on (clone ~/p3/r2/cosmology-sims, venv ~/venv-p3r2, package 2.1.4, 6 tests pass).
- Predictions: 645c903 (Round 2 readings), 457dd80 (3b predicted value), both pushed before any round-2 run.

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
