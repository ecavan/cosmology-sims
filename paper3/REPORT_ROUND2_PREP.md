# Paper 3: round-2 preparation (2026-12-18)

**Overtaken by events.** While this ran on the Mac, a pod session ran the same work at n = 8 and also ran round 2
step 2 (STAGE3.md, from 645c903 on). This file therefore records only:
- the Mac run (seed 1, n = 2), as an independent cross-platform check of STAGE3 step 1;
- what changed in run_round2.sh;
- where the pod numbers are.

STAGE3.md is the result of record.

## 1. Is P2 physical or injection noise?

**Production used split = 4** (production.SPLIT; STAGE2 "B1 and B2 (split = 4)").

Mac run setup:
- 14 cores, 7 threads, nice 15; build 2.1.4 at git db7b88faa9a7.
- split_conv.py at 7b422ff; the reading was fixed in its docstring before any run.
- Results are in out/split_conv_mac/.
- Settings: production (256^3, 512 Mpc/h, nu = +0.05 onset, s8 normalisation), seed 1, both phases.

R is the mode-weighted P_B1/P_A over 0.5 < k <= 1 h/Mpc at z = 0.

| split | R, Mac (seed 1) | phase + | phase - | R, pods (STAGE3) | created particles z = 0 (+) | Mac wall s (+, -) | Mac peak RSS GB |
|---|---|---|---|---|---|---|---|
| 4 | 1.02671 ± 0.00597 (n 2) | 1.0207451 | 1.0326824 | 1.02804 ± 0.00199 (n 8) | 15 511 876 | 984, 900 | 3.59 |
| 16 | 1.02671 ± 0.00599 (n 2) | 1.0207202 | 1.0326929 | 1.02806 ± 0.00199 (n 8) | 62 047 393 | 1757, 1730 | 6.36 |
| 64 | 1.02673 ± 0.00601 (n 2) | 1.0207247 | 1.0327424 | 1.02809 ± 0.00198 (n 8) | 248 189 458 | 5189, 5291 | 12.61 |

Change in R between splits (Mac, paired per phase, n 2):
- R_16/R_4 − 1 = −0.00001 ± 0.00002;
- R_64/R_16 − 1 = +0.00003 ± 0.00002.

On the pods (n 8) these are +0.00002 ± 0.00002 and +0.00003 ± 0.00001. The fixed reading (|change 16 → 64| < 0.003) is
**converged** on both machines. 4 → 16 passes too, so S* = 4: production's split was already converged.

Mac against pods, per job (seed 1, both phases, all three splits): the band ratios agree to ≤ 4e-15. The P(k) arrays
agree to round-off (A: max relative difference 7e-16), not bitwise. Split 4 on both machines equals round-1 production.

Null (massless injected particles on the nu = +0.05 schedule, split 4, against the twin): band ratio 1.000000 and
bitwise equal to the twin in both phases (Mac n 2; pods 8/8). This was expected. Weight-0 particles neither source
gravity nor deposit, so this null cannot see shot noise from massive injected particles. The split sequence is the
test of that.

**Reading: P2 is not injection noise.** Discreteness moves R by ≲ 5e-5. The excess is R − 1 = 0.028 ± 0.002 (n 8,
pods).

## 2. Round 2

run_round2.sh (8debdce) now defaults to SPLIT = 4. It was 16, a placeholder until item 1 was known. Its 64^3 smoke test
ran on the Mac (out/round2_smoke/).

The RSD rerun itself was not done with run_round2.sh. It was done on the pods with round2_pool.py: STAGE3 step 2,
24 B1 s8 jobs at split 4, with velocity snapshots. Result: P3 RSD for nu = +0.05 is +2.62 ± 0.12 % (n 8) against the
+4 % to +6 % mark, so **FAIL**. Round 1's +22.8 % was the weighting artefact.

## 3. Wall time on one 80-core pod

Measured, not estimated: STAGE3 step 2 finished at 08:30 UTC. See STAGE3.md for pods and walls.

run_round2.sh's sizing (round2_sizing.py: 0.26 GB per million created particles, from production's peak RSS) is the
memory over-estimate that STAGE3 deviation 1 describes, about 6×. split_conv-style jobs peak at 2.4 GB (split 4) on
the pods. That is conservative, but it under-uses a pod. round2_pool.py is the tool to use.

Notes:
- A_s1p's Mac wall (816 s) includes about 2 min when it was paused to run the smoke test. Results are unaffected.
- An earlier version of run_round2.sh's in-repo check left an empty, untracked directory paper3/out/x in the Mac
  worktree. I can't delete it (no rm).
- The Mac worktree has an unpushed local commit with the same files under out/split_conv/, which collides with the
  pods' paths. This commit puts them under out/split_conv_mac/ instead.
