# Paper 3, Stage 7: round 6 (2026-12-19/20), scored against PREDICTIONS.md "Round 6" and its addendum

In progress; filled in stages. Earlier rounds (STAGE2-6) are not changed. Pods d96sf, qz8rm, qzgzf, rvllw, t2zzg; no
fixed end (Eli, ~21:25 UTC); if the pods die mid-item, the item is "not done: pods ended". Registration 34e72e3
(21:24 UTC) and addendum 531e35b (21:26 UTC), both before any run they cover.

## Item 1: is a 128 Mpc/h box usable? (128^3 / 128 Mpc/h, spacing 1; done 21:44 UTC)

576 runs (B1, B2, A x seeds 201-296 x 2 phases), all rc 0 (pool logs: 113 + 118 + 117 + 116 + 112). Walls ~50-110 s,
peak 1.3 GB. round6_score_item1.py; out/round6/item1.txt.

| variant | R = P/P_A, 0.5 < k <= 1, z = 0 (n 192) | against R_ref = 1.0401 ± 0.0020 (256^3/256 Mpc/h, n 96) | reading |
|---|---|---|---|
| B1 | **1.0396 ± 0.0037** | R/R_ref - 1 = -0.05 ± 0.41 %; \|.\| + 2 SE = 0.86 % <= 1.0 % | **"128 box usable"** |
| B2 | 1.1268 ± 0.0050 | (no reference, no mark) | - |

So item 2 runs (launched 21:46 UTC on qz8rm, qzgzf, rvllw and t2zzg; d96sf joins after item 0b).

## Item 0: the round-3 removal test rewritten (done 21:45 UTC on qzgzf; logs out/round6/item0/)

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

## Deviations

1. Item 1 started (21:26 UTC) before item 0: its B1, B2 and A runs do not depend on the removal test, so they were not
   stopped.
2. Item 1's runs used 4 threads per job (20 lanes per pod, 80 threads); 128^3 jobs are short and mostly serial.
