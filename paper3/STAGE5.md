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
"unclear", so **item 3 runs** (launched ~04:20 UTC).
