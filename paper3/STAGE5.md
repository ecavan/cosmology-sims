# Paper 3, Stage 5: round 4 (2026-12-19), scored against PREDICTIONS.md "Round 4"

In progress; filled in stages. Rounds 1-3 (STAGE2-4) are not changed. Pods 4cs6v (pod 1), 7qm4q (pod 2), lb465
(pod 3) from 02:48 UTC; last new start 13:18, everything pushed by 14:18. Predictions 4ac1705 (02:52 UTC), code
950543b (P3_AMP, P3_BOX; tests 7/7 on the pod), before any round-4 run.

## Item 1: amplitude scaling of B's large-scale offset (done 04:10 UTC)

round4_score_amp.py; out/round4/item1.txt. nu = +0.05 onset, fa, 256^3, seeds 1-4 x 2 phases (n 8 each).
1x = round 1's runs (B1 s1p rerun at P3_AMP = 1: bitwise equal, so the fix and the new knob change nothing there).
dev = (P/P_twin over k <= 0.05 at z = 0) / ODE [D/D_twin]^2 - 1.

| variant | dev(0.5x) | dev(1x) | dev(1.5x) | r = dev(1.5x)/dev(0.5x) | 2-SE interval | reading |
|---|---|---|---|---|---|---|
| B1 | -0.257 ± 0.012 % | -0.201 ± 0.023 % | -0.131 ± 0.034 % | 0.51 ± 0.13 | [0.25, 0.78] | **unclear** |
| B2 | -0.080 ± 0.011 % | +0.087 ± 0.021 % | +0.308 ± 0.031 % | -3.87 ± 0.66 | [-5.18, -2.55] | **unclear** |

- Neither is "second order" ([6, 12]) nor "amplitude-independent" ([0.7, 1.4]). B1's offset *shrinks* with amplitude
  (it is largest at the lowest amplitude); B2's changes sign between 0.5x and 1x. The fa offsets are all small
  (<= 0.31 %).
- **s8 runs on the curve: does not fit, for both.** B1 s8 (amplitude 1.194 x fa): dev = -0.989 ± 0.043 % against the
  fa curve's -0.167 ± 0.022 % at that amplitude; B2 s8 (1.259 x fa): -0.913 ± 0.066 % against +0.178 ± 0.021 %.
  So the ~1 % offset of the s8 runs is not the fa offset at a higher amplitude: it comes from the s8 normalisation
  itself (the linear-theory extra_scale), not from B's non-linear evolution. (Post hoc interpretation; the reading is
  "does not fit".)
- Deviation: the registration quoted B2's extra_scale as 1.231; the scorer uses production.setup's value, 1.2587.

## Item 3 decision

Registered condition (J): item 3 is not run if item 1 reads "amplitude-independent" for B1 or for B2. Both read
"unclear", so **item 3 runs** (launched 04:17 UTC; done ~06:10).

## Item 3: growth history, re-registered (seeds 25-32 x 2 phases, n 16; round4_score_hist.py, out/round4/item3.txt)

| z | linear expectation | P_hist/P_twin / expectation - 1 | within 0.5 % |
|---|---|---|---|
| 2.0 | 1.27616 | -0.051 ± 0.022 % (n 16) | True |
| 1.0 | 1.13801 | -0.009 ± 0.017 % (n 16) | True |
| 0.5 | 1.06673 | +0.050 ± 0.012 % (n 16) | True |
| 0.0 | 1.00000 | +0.168 ± 0.004 % (n 16) | True |

E_B1 = +0.0288 ± 0.0021; E_H = +0.0072 ± 0.0002 (n 16)
q = 0.269 ± 0.017 (n 16); mean + 2 SE = 0.302
verdict: history does not explain it (q + 2 SE < 0.5): prediction holds

- **Valid**: the history-matched run follows B1's linear ODE to within 0.17 % at every z (mark 0.5 %).
- **q = 0.269 ± 0.017 (n 16); q + 2 SE = 0.302 < 0.5: "history does not explain it", the prediction holds.** The
  matched linear growth history reproduces about a quarter of B1's small-scale excess over A (E_H = +0.72 % against
  E_B1 = +2.88 %).

## Item 2 (partial, not a reading): B1/A at 512^3 in a 256 Mpc/h box

2 of 8 realisations done (s1p 1.0068, s1m 1.0528; out/round4/item2_partial.txt); walls 8346 and 8884 s, peak 77.6 GB,
as sized. The remaining six end by ~10:15 UTC.

## Deviations

1. Item 2's B2 cut whole before any run (budget: one 512^3 B per pod at a time; the task's own rule).
2. Item 2's A runs ran on pods 2 and 3 beside their B1 runs, not "on pod 1 after item 1".
3. Item 3 ran on all three pods (not only pod 1), in pools that cap the pod's non-B1 jobs at 62 GB so that a 512^3 B1
   can always start (round2_pool.py --small-cap); item 2's B1 kept priority.
4. The registration quoted B2's s8 extra_scale as 1.231; the scorer uses production.setup's value, 1.2587.

