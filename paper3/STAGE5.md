# Paper 3, Stage 5: round 4 (2026-12-19), scored against PREDICTIONS.md "Round 4"

Final, 2026-12-19 10:20 UTC. Rounds 1-3 (STAGE2-4) are not changed. Pods node05 (pod 1), node12 (pod 2), node24
(pod 3) from 02:48 UTC; last new start 13:18, everything pushed by 14:18. Predictions 4ac1705 (02:52 UTC), code
950543b (P3_AMP, P3_BOX; tests 7/7 on the pod), before any round-4 run.

## Readings (PREDICTIONS.md "Round 4", registered 02:52 UTC before any run)

| item | reading / rule | value | n | verdict |
|---|---|---|---|---|
| 1 | B1: r = dev(1.5x)/dev(0.5x); "second order" [6, 12], "amplitude-independent" [0.7, 1.4] (J: whole 2-SE interval) | r = 0.51 ± 0.13 (dev -0.257 / -0.201 / -0.131 %) | 8 per amplitude | **unclear** |
| 1 | B2: same | r = -3.87 ± 0.66 (dev -0.080 / +0.087 / +0.308 %) | 8 per amplitude | **unclear** |
| 1 | s8 runs on the fa curve (within 2 SE) | B1 -0.99 ± 0.04 % vs curve -0.17 ± 0.02 %; B2 -0.91 ± 0.07 % vs +0.18 ± 0.02 % | 8 | **does not fit** (both) |
| 2 | B1/A, 512^3 in 256 Mpc/h vs 512 Mpc/h box: "converged" iff \|change\| + 2 SE <= 0.5 % | 1.0375 ± 0.0071 vs 1.0417 ± 0.0028; change -0.40 ± 0.73 % | 8 vs 8 | **not converged** (change consistent with zero, but its 2-SE interval is +-1.5 %) |
| 2 | B2/A | - | - | **cut** (budget, before any run) |
| 3 | validity: P_hist vs B1's linear ODE within 0.5 % at every z | max offset +0.17 % (z = 0) | 16 | **valid** |
| 3 | prediction: q + 2 SE < 0.5 ("history does not explain it") | q = 0.269 ± 0.017; q + 2 SE = 0.302 | 16 | **prediction holds** |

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

## Item 2: box study (512^3 particles in a 256 Mpc/h box, nu = +0.05 onset, s8; B1 and A, n 8)

round4_score_box.py; out/round4/item2.txt. All 8 B1 (walls 8103-8884 s, peak 77.6 GB) and 8 A (2760-2863 s, 45.4 GB)
exited 0. R = P_B1/P_A over 0.5 < k <= 1 at z = 0; the boxes are not paired, so SEs are combined in quadrature.

R, 512^3 in 256 Mpc/h: 1.0375 ± 0.0071 (n 8); per realisation s1p 1.0068, s1m 1.0528, s2p 1.0555, s2m 1.0413, s3p 1.0383, s3m 1.0639, s4p 1.0221, s4m 1.0190
vs 512^3 in 512 Mpc/h, seeds 1-4 (registered comparison): R = 1.0417 ± 0.0028 (n 8); change = -0.40 ± 0.73 %; |change| + 2 SE = 1.86 % -> not converged
vs 512^3 in 512 Mpc/h, seeds 1-6 (beside it): R = 1.0400 ± 0.0023 (n 12); change = -0.25 ± 0.71 %; |change| + 2 SE = 1.68 % -> not converged

| configuration | R = B1/A | n |
|---|---|---|
| 256^3, 512 Mpc/h (STAGE4 X13) | 1.0312 ± 0.0011 | 48 |
| 512^3, 512 Mpc/h, seeds 1-4 (registered comparison) | 1.0417 ± 0.0028 | 8 |
| 512^3, 512 Mpc/h, seeds 1-6 | 1.0400 ± 0.0023 | 12 |
| **512^3, 256 Mpc/h** | **1.0375 ± 0.0071** | 8 |

- **Not converged, as registered:** the change from the 512 to the 256 Mpc/h box is -0.40 ± 0.73 % (n 8 vs 8), so
  |change| + 2 SE = 1.86 % > 0.5 %. The change is consistent with zero, but the 256 Mpc/h box has 8x fewer modes in
  the band and its realisations scatter widely (1.007-1.064), so n 8 cannot show convergence at 0.5 %.
- Post hoc: B1 > A holds in all 8 realisations of the smaller box (R - 1 = +3.8 ± 0.7 %).

## Deviations

1. Item 2's B2 cut whole before any run (budget: one 512^3 B per pod at a time; the task's own rule).
2. Item 2's A runs ran on pods 2 and 3 beside their B1 runs, not "on pod 1 after item 1".
3. Item 3 ran on all three pods (not only pod 1), in pools that cap the pod's non-B1 jobs at 62 GB so that a 512^3 B1
   can always start (round2_pool.py --small-cap); item 2's B1 kept priority.
4. The registration quoted B2's s8 extra_scale as 1.231; the scorer uses production.setup's value, 1.2587.

5. Item 2 was scored against seeds 1-4 of the 512 Mpc/h 512^3 runs (the registered comparison, n 8); the n 12 value
   is reported beside it and gives the same verdict.

## Cuts

- Item 2's B2/A (16 jobs at 512^3), cut whole before any run: one 512^3 B fits per pod at a time and B1 + B2 needed
  ~32 lane-hours against ~25 available (the task's rule: "cut B2 whole and keep B1 and A"). Nothing else was cut.

## Open questions for Eli

1. **The s8 offset (~-1 %) is not an amplitude effect** (item 1: it does not fit the fa curve, whose offsets are
   <= 0.3 % and not second order). The likely cause is the s8 normalisation (extra_scale from the linear ODE with the
   core's initial growth rate). Check s8_scale against a run-measured sigma8, before quoting any s8 large-scale number?
2. **Box convergence of B1/A is undecided at n 8** (+-1.5 % at 2 SE). Run more 256 Mpc/h seeds (each ~2.4 h at
   512^3), or a 256^3/256 Mpc/h set (cheap, same mesh spacing as 512^3/512) to separate box size from resolution?
3. **Growth history explains about a quarter of B1's excess** (q = 0.27 ± 0.02, n 16, valid). The rest comes from
   B1's velocity structure (created matter moving with the flow) or from the uniform-position creation itself. Is a
   velocity-matched variant worth registering?
4. B2/A at 512^3 (cut twice now for capacity) is still unmeasured.
