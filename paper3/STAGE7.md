# Paper 3, Stage 7: round 6 (2026-12-19/20), scored against PREDICTIONS.md "Round 6" and its addendum

Final, 2026-12-20 ~10:50 UTC. Earlier rounds (STAGE2-6) are not changed. Pods node18, node30, node31, node33, node34; no
fixed end (Eli, ~21:25 UTC); if the pods die mid-item, the item is "not done: pods ended". Registration 34e72e3
(21:24 UTC) and addendum 531e35b (21:26 UTC), both before any run they cover.

## Readings (PREDICTIONS.md "Round 6" and addendum; registered before every run they cover)

| item | reading / rule | value | n | verdict |
|---|---|---|---|---|
| 0 | rewritten removal test: passes on the right kernel, fails on a wrong one | right kernel 4/4 pass; wrong kernel mode/mean 0.055 > 0.02 (FAIL); round-3 test passed on the wrong kernel | - | **PASS** (test now discriminates) |
| 0b | B1p branch: 6 Rust tests + gate G1-G3 on the pod, then merge | 6/6; G1 bitwise, G2 2.05e-8, G3 <= 0.14 % | - | **PASS, merged (1fd3c94)** |
| 1 | B1 \|R/R_ref - 1\| + 2 SE <= 1 % (128^3/128 vs 256^3/256) | -0.05 ± 0.41 % (0.86 %) | 192 | **128 box usable** |
| 2 | B1 \|c\| + 2 SE <= 1 % (0.5 vs 1 Mpc/h, paired) | c = -0.05 ± 0.46 % (0.97 %) | 192 | **mesh-converged at 1 %** |
| 2 | B2 same | c = +0.57 ± 0.62 % (1.81 %) | 192 | **not converged** (correction +0.57 ± 0.62 %) |
| 2 | B1p same | c = -0.08 ± 0.46 % (0.99 %) | 192 | **mesh-converged at 1 %** |
| B1p | g at 0.5 Mpc/h: "numerical" if \|g\| + 2 SE <= 1 % | g = +0.252 ± 0.001 % (1 Mpc/h +0.274 %, 2 Mpc/h +2.137 %) | 400 | **numerical** |
| 3 | B1 \|c3\| + 2 SE <= 1 % (512^3/256 vs 512^3/512 Mpc/h) | c3 = -0.92 ± 0.43 % (1.78 %) | 18 vs 16 | **not converged** (correction -0.92 ± 0.43 %) |
| 2 vs 3 | disagreement > 2 SE? | c2(B1) - c3 = +0.87 ± 0.63 % | - | consistent within 2 SE (no combined verdict) |

**Cuts:** none. Item 2 and item 3 finished with their full seed lists after the 02:17 pod deaths (deviations 7-8).

## Item 1: is a 128 Mpc/h box usable? (128^3 / 128 Mpc/h, spacing 1; done 21:44 UTC)

576 runs (B1, B2, A x seeds 201-296 x 2 phases), all rc 0 (pool logs: 113 + 118 + 117 + 116 + 112). Walls ~50-110 s,
peak 1.3 GB. round6_score_item1.py; out/round6/item1.txt.

| variant | R = P/P_A, 0.5 < k <= 1, z = 0 (n 192) | against R_ref = 1.0401 ± 0.0020 (256^3/256 Mpc/h, n 96) | reading |
|---|---|---|---|
| B1 | **1.0396 ± 0.0037** | R/R_ref - 1 = -0.05 ± 0.41 %; \|.\| + 2 SE = 0.86 % <= 1.0 % | **"128 box usable"** |
| B2 | 1.1268 ± 0.0050 | (no reference, no mark) | - |

B1p (added by the addendum, after item 0b; 192 runs, rc 0): B1p/A = 1.0424 ± 0.0037 (n 192), no mark.

So item 2 runs (launched 21:46 UTC on node30, node31, node33 and node34; node18 joins after item 0b).

## Item 0: the round-3 removal test rewritten (done 21:45 UTC on node31; logs out/round6/item0/)

- The rewritten `removal_uniform_per_volume_clustered` (baeaec8) computes the removed mass per cell from the
  unnormalised deposit and checks the total removed (5 % of the mass).
- **Correct kernel (paper3-stage0 baeaec8): PASS**, with the other three exchange tests (4/4; good_all.log).
- **Deliberately wrong kernel** (rounds 1-2's r / rho_i, patched into a scratch clone only, never committed or used for
  production; wrong_kernel.diff): the rewritten test **FAILS** ("removed field's fundamental mode / mean =
  0.05495", mark < 0.02; wrong_rewritten.log), while the round-3 version of the test **passes** on the same wrong
  kernel (wrong_round3test.log). So the round-3 test could not tell the kernels apart, as Eli said; the rewritten one can.
- Round-3 removal check that relied on it, re-reported with its marks unchanged: STAGE4 (a)'s unit test ("4/4 pass")
  now **passes with the rewritten test (4/4)**: misplaced 0, total weight on goal, removed field's fundamental mode
  < 2 % of its mean. The round-3 gate and rerun were scored from P(k), not from this test, and stand.

## Item 0b: merge of paper3-b1prime (done 21:53 UTC on node18; logs out/round6/item0b/)

The merged tree (local no-ff merge 9c21bd7; pushed as 1fd3c94 on the then-current tip, code identical) was built on the
pod (venv $VENV_p3b1p) and tested there:
- **Rust exchange tests 6/6 pass** (U1 growth_uniform_per_volume_clustered, U2 growth_empty_cells_counted, and the four
  existing tests with item 0's rewritten removal test); paper3 Python tests 7/7.
- **Gate (PREDICTIONS_B1PRIME.md, marks unchanged), rerun on the pod build: PASS.** G1 nu = 0 null bitwise; G2 mass
  schedule max |M/M_target - 1| = 2.05e-8 over all six B1p runs (mark 1e-6); G3 B1p fa seed 1 within the ODE at every z
  (mean dev -0.05/-0.09/-0.11/-0.14 % at z = 2/1/0.5/0, mark 0.3 %, n 2).
- The pod rerun reproduces the branch's Mac numbers: 1c P_B1p/P_B1 = 1.03096 ± 0.00028 over 0.5 < k <= 1 (n 4,
  "discretisation-dependent"), 1.00035 on k <= 0.05; 1d s8 offset -1.04 % at z = 0 (B1 -1.08 %, n 2).
- **Merged** into paper3-stage0 with --no-ff (no force-push; main, tags, v2.2-dev untouched). B1p walls on the pod
  556-559 s at 8 threads, peak 5.82 GB.

## Item 2: spacing 0.5 Mpc/h in the small box (256^3 / 128 Mpc/h, seeds 201-400 x 2 phases; done 09:49 UTC)

1600 runs (B1, B2, B1p, A), all rc 0 (1222 before the 02:17 crash, 378 on the new pods). round6_score_23.py;
out/round6/item2_3.txt. c = R(item 2)/R(item 1) - 1, R = P/P_A over 0.5 < k <= 1 at z = 0; (J) the reading is the
paired c over the realisations in both items (seeds 201-296, n 192); the unpaired c (n 400 vs 192) is beside it.

| variant | R item 2 (n 400) | R item 1 (n 192) | c paired (n 192) | \|c\| + 2 SE | reading | c unpaired |
|---|---|---|---|---|---|---|
| B1 | 1.0339 ± 0.0025 | 1.0396 ± 0.0037 | -0.054 ± 0.459 % | 0.97 % | **mesh-converged at 1 %** | -0.546 ± 0.431 % |
| B2 | 1.1247 ± 0.0034 | 1.1268 ± 0.0050 | +0.569 ± 0.619 % | 1.81 % | **not converged** | -0.191 ± 0.532 % |
| B1p | 1.0365 ± 0.0025 | 1.0424 ± 0.0037 | -0.077 ± 0.458 % | 0.99 % | **mesh-converged at 1 %** | -0.567 ± 0.430 % |


- **B1: "mesh-converged at 1 %"** (c = -0.05 ± 0.46 %, |c| + 2 SE = 0.97 %, just inside the mark).
- **B2: "not converged"** (c = +0.57 ± 0.62 %, |c| + 2 SE = 1.81 %); the measured correction is +0.57 ± 0.62 %
  (unpaired: -0.19 ± 0.53 %), i.e. consistent with zero but not shown to be within 1 %.
- **B1p: "mesh-converged at 1 %"** (c = -0.08 ± 0.46 %, 0.99 %).
- Pairing across spacings barely reduces the SE (the 128 Mpc/h box's realisations scatter widely), so the 1 % marks
  are met only narrowly or not at n 192.

## B1p: g = P_B1p/P_B1 - 1 at three mesh spacings (out/round6/g.txt)

| spacing (Mpc/h) | g = P_B1p/P_B1 - 1 | B1p/A | B1/A | n |
|---|---|---|---|---|
| 2 (256^3/512 Mpc/h) | +2.137 ± 0.012 % | 1.0500 ± 0.0020 | 1.0280 ± 0.0020 | 8 |
| 1 (128^3/128 Mpc/h) | +0.274 ± 0.003 % | 1.0424 ± 0.0037 | 1.0396 ± 0.0037 | 192 |
| 0.5 (256^3/128 Mpc/h) | +0.252 ± 0.001 % | 1.0365 ± 0.0025 | 1.0339 ± 0.0025 | 400 |

reading at spacing 0.5: |g| + 2 SE = 0.25 %, g - 2 SE = 0.25 % -> numerical

- **Reading at spacing 0.5: "numerical"** (g = +0.252 ± 0.001 %, |g| + 2 SE = 0.25 % <= 1.0 %). B1p and B1 agree to
  0.25 % at 0.5 and 1 Mpc/h, against +2.14 % at 2 Mpc/h: the B1/B1p difference seen at production resolution (and in
  PREDICTIONS_B1PRIME 1c) is a coarse-mesh effect. No reading from the trend, as registered.

## Item 3: spacing 0.5 in the 256 Mpc/h box (512^3 / 256 Mpc/h, B1 and A; done 10:27 UTC)

10 new B1 (walls 8894-9010 s) and 10 new A, all rc 0, pooled with round 4's seeds 1-4 (n 18); reference 512^3/512
Mpc/h seeds 1-8 (n 16). round6_score_23.py; out/round6/item2_3.txt.

R (512^3/256 Mpc/h, n 18) = 1.0315 ± 0.0041; R_ref (512^3/512, n 16) = 1.0411 ± 0.0019; c3 = -0.922 ± 0.430 %; |c3| + 2 SE = 1.78 % -> **not converged**
item 2 (B1) vs item 3: c2 - c3 = +0.869 ± 0.629 % -> consistent within 2 SE (no combined verdict)

- **"not converged"** as registered: c3 = -0.92 ± 0.43 %, |c3| + 2 SE = 1.78 % > 1.0 %. At 0.5 Mpc/h in the 256 box
  B1/A is ~0.9 % lower than at 1 Mpc/h in the 512 box; item 2 (128 box) measures -0.05 ± 0.46 %. The two differ by
  +0.87 ± 0.63 %, i.e. within 2 SE, so they are not in disagreement; no combined verdict, as registered.

## Correction

- Commit 3fb99f1's message says "427 directories missing" from 3bf7866's item-2 copy. That is wrong: 3fb99f1 changed 28
  files, i.e. about 14 result directories were missing or truncated (including B1p s322p's result.npz). The scores
  (computed on the pod from the full set) are unaffected; the git copy is now complete (1600 directories, all load).

## Progress

- 23:30 UTC: item 2 419 of 1600 runs done (B1p 168 of 400), 0 runs with rc != 0 in any round-6 pool log; rate ~5.2
  runs/min since the 4-thread switch, so item 2 is projected to end ~03:20 UTC; item 3 (queued) then ~03:20 to ~08:20.

- 00:28 UTC: item 2 774 of 1600 done (B1p 360 of 400), 0 runs with rc != 0, all five pods running; rate ~6.1 runs/min,
  projected end ~02:45 UTC; item 3 (queued) then ~02:45 to ~07:45.

- 01:01 UTC: item 2 944 of 1600 done (B1p 400 of 400 done; B1, B2, A 544 of 1200), 0 runs with rc != 0, five pods
  running; rate ~5.2 runs/min, projected end ~03:10 UTC; item 3 (queued) then ~03:10 to ~08:10.

- 01:31 UTC: item 2 1078 of 1600 done, 0 failures; node34 released (deviation 6). Projected on four pods: item 2
  ~03:35 UTC; item 3 (10 B1 at ~2.4 h in three waves on four pods, A beside) ~03:35 to ~10:50.

- 02:35 UTC: no progress check possible: the cluster's AWS SSO credentials on the Mac have expired (kubectl cannot
  authenticate; a person must run granted sso login). The pools on the four pods run on their own and write to the
  shared home, so work continues; nothing is lost while the check is blind. Last verified state: 01:31 UTC (above).

- 05:04 UTC (new pods): item 2 1271 of 1600 (B1 233, B2 238 of 400), item 3 wave 1 B1 running 1 h 02 m on all five
  pods (RSS 14 GB, rising to ~78 GB at the end) with 4 item-2 lanes beside each; 0 runs with rc != 0. The pods use less
  than budgeted because budgets are 1.3 x end-of-run peaks. ETAs unchanged: wave 1 ~06:25, item 2 ~09:50, item 3 ~10:40.

- 08:00 UTC: item 2 1448 of 1600 (B1 323, B2 325 of 400; A and B1p complete), ~30 B runs/h, ETA ~10:35; item 3 wave 1
  done (5 B1, walls 8894-9010 s, ended 06:29-06:31), wave 2 (s7m, s8p, s8m, s9p, s9m) running 1 h 28-30 m on all five
  pods, ETA ~09:00; item 3's 10 A runs start when item 2's list is exhausted, ETA ~11:25. 0 runs with rc != 0; 448 GB free.

## Deviations

1. Item 1 started (21:26 UTC) before item 0: its B1, B2 and A runs do not depend on the removal test, so they were not
   stopped.
2. Item 1's runs used 4 threads per job (20 lanes per pod, 80 threads); 128^3 jobs are short and mostly serial.
3. B1p's 128^3 and 256^3 runs use the merged build ($VENV_p3b1p, merge tree 9c21bd7 = 1fd3c94's code); item 2's B1, B2
   and A and item 3's B1 and A use the round-4 build ($VENV_p3r3, 3a56623 + paper3 950543b), as items 1 and round 4 did;
   the merge adds mode 3 only and its existing exchange tests pass.
4. Item 3 is queued on all five pods (22:15 UTC) and starts only after the last job of each item-2 list (B1, B2, A,
   B1p at seeds 400m) has started (pool "after" with several claims; round2_pool.py change), so item 2 keeps priority.
5. From 22:18 UTC item 2's and B1p's remaining jobs run at 4 threads instead of 8 (their pool controllers were stopped
   and restarted on 4-thread copies of the same job lists and claims; running jobs were not touched). Jobs are mostly
   serial (load ~2.7 per 8-thread job) and memory, not threads, then limits the lanes (~14-16 per pod instead of 10).
   Thread count changes floating-point summation order, not the physics; done jobs are not rerun.
6. node34 released to paper 2 FU24 at 01:31 UTC by Eli. Its two pool controllers (item 2, item 3) were stopped so it
   claims nothing new; its 14 running item-2 jobs were left to finish (last ~01:57 UTC). Item 2's remainder and item 3
   run on node18, node30, node31 and node33 (shared claims).
7. **The five round-6 pods died at about 02:17 UTC.** Item 2 then had 1222 of 1600 runs done, 0 failures (A 400/400,
   B1p 400/400, B1 207/400, B2 215/400; 378 left); item 3 had not started (0 results).
8. **Eli started new pods at about 03:57 UTC** (node03, node09, node17, node21, node26; node36 is paper 2's).
   Round 6 items 2 and 3 resume on them with no seed cut: item 2 is finished with its full registered seed list and
   scored only when complete (never partly). Finishing instead of recording it as cut is Eli's call ("If we have to
   spin up more pods, we will"). Claims from before the crash are not reused: the resumed pools use a new claims
   directory ($P3_WORK/r6/claims2), and every job without a result.json is rerun from scratch; partial outputs of jobs
   killed mid-run stay on disk unused.

## Note (2026-12-21): B1p at 2 Mpc/h, fixed amplitude vs fixed sigma8

Confirmed: REPORT_B1PRIME's 1c gives P_B1p/P_B1 - 1 = +3.096 ± 0.028 % over 0.5 < k <= 1 (fixed amplitude, seeds 1-2,
n 4); this round's g at spacing 2 is +2.137 ± 0.012 % (fixed sigma8, seeds 1-4, n 8). Fixed-amplitude B1p runs exist
only for seeds 1-2 (none for 3-4), so g at fa cannot be computed on seeds 1-4. On the same seeds 1-2, the s8 runs give
+2.125 ± 0.015 % (n 4), against +2.137 % for seeds 1-4: the seed sets agree, and the ~1 point gap is the normalisation
(fa vs s8) alone. Report only; nothing was run for this.
