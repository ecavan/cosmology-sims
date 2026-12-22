# Paper 3, Stage 6: round 5 (2026-12-19), scored against PREDICTIONS.md "Round 5"

Readings complete 21:00 UTC; the precision-only extension is added below as it finishes. Rounds 1-4 (STAGE2-5) are not changed. Pods node18 (1), node30 (2), node31 (3), node33
(4) from 14:15 UTC; last new start 00:45, everything pushed by 01:45. Predictions b3e7179 (14:18 UTC, timestamp fix
88ec6b8), before any round-5 run; no code change (round 4's 950543b). Launched 14:20 UTC.

## Readings (PREDICTIONS.md "Round 5", registered 14:18 UTC before any run)

| item | reading / rule | value | n | verdict |
|---|---|---|---|---|
| 1 | B2/A - B1/A > 2 SE (paired), 512^3/512 Mpc/h | d = +0.0917 ± 0.0009 (B2/A 1.1334 ± 0.0032, B1/A 1.0417 ± 0.0028) | 8 | **ordering holds** |
| 1 | B2/A 512^3 vs 256^3, paired (no mark) | +1.74 ± 0.43 % (256^3: 1.1141 ± 0.0027) | 8 | - |
| 2 | B1: \|measured/predicted - 1\| + 2 SE <= 0.3 % | -0.026 ± 0.004 % (0.034 %) | 8 | **second order in the model's amplitude** |
| 2 | B2: same | -0.022 ± 0.004 % (0.030 %) | 8 | **second order in the model's amplitude** |
| 3 | \|R/R_ref - 1\| + 2 SE <= 1 %, 256^3/256 Mpc/h vs 512^3/512 Mpc/h | +0.01 ± 0.30 % (0.60 %) | 96 vs 12 | **box-converged at 1 %** |
| 4 | pooled B1/A, 512^3/512 Mpc/h (no reading) | 1.0411 ± 0.0019 (seeds 1-6: 1.0400 ± 0.0023, n 12) | 16 | - |

**Cuts:** none.

## Item 2: is the s8 large-scale offset the model's own second-order term? (done ~15:00 UTC)

round5_score_m.py; out/round5/item2.txt. 256^3, nu = +0.05 onset, seeds 5-8 x 2 phases (n 8): B1 and B2 at fa 1x and
1.5x (32 new runs, all rc 0), s8 from X2 (B1) and X14 (B2). Over k <= 0.05 at z = 0.

| variant | A = extra_scale | m (n 8) | x = measured/predicted - 1 | \|x\| + 2 SE | reading |
|---|---|---|---|---|---|
| B1 | 1.1941921865764258 | -0.0163 ± 0.0011 | -0.026 ± 0.004 % | 0.034 % | **second order in the model's amplitude** |
| B2 | 1.258720114161278 | -0.0152 ± 0.0011 | -0.022 ± 0.004 % | 0.030 % | **second order in the model's amplitude** |

- With each model's own second-order coefficient m measured from its 1.5x/1x pair, the s8 runs' large-scale power is
  predicted to 0.03 %: the ~1 % s8 offset is the model's amplitude dependence (non-linear coupling reaching the
  k <= 0.05 band), not a normalisation error. This supersedes round 4's post hoc guess that extra_scale was at fault.
- s8 offset per k bin (no mark), from the scorer output:

```
## B1: A = extra_scale = 1.1941921865764258
  m = -0.01633 ± 0.00108 (n 8)
  x = measured/predicted - 1 = -0.026 ± 0.004 % (n 8); |x| + 2 SE = 0.034 % -> second order in the model amplitude
  s8 offset per k bin, P_s8/(A^2 P_fa(1x)) - 1 (k h/Mpc: mean ± SE %):
   0.0157: -0.19 ± 0.06; 0.0274: -0.43 ± 0.03; 0.0385: -0.68 ± 0.18; 0.0498: -0.89 ± 0.09; 0.0626: -0.99 ± 0.19; 0.0751: -1.01 ± 0.15; 0.0868: -1.04 ± 0.13; 0.0985: -0.51 ± 0.11
## B2: A = extra_scale = 1.258720114161278
  m = -0.01516 ± 0.00109 (n 8)
  x = measured/predicted - 1 = -0.022 ± 0.004 % (n 8); |x| + 2 SE = 0.030 % -> second order in the model amplitude
  s8 offset per k bin, P_s8/(A^2 P_fa(1x)) - 1 (k h/Mpc: mean ± SE %):
   0.0157: -0.24 ± 0.08; 0.0274: -0.55 ± 0.04; 0.0385: -0.86 ± 0.24; 0.0498: -1.12 ± 0.13; 0.0626: -1.21 ± 0.24; 0.0751: -1.21 ± 0.20; 0.0868: -1.22 ± 0.17; 0.0985: -0.47 ± 0.15
```
- The offset grows from ~-0.2 % at the fundamental to ~-1 % at k = 0.05-0.09, i.e. it is scale-dependent and largest
  in the upper part of the P1 band.

## Item 3: box at fixed mesh spacing (256^3 in a 256 Mpc/h box, s8, seeds 101-148 x 2 phases; done 16:54 UTC)

round5_score_box.py; out/round5/item3.txt. 192 runs, all rc 0. R = P_B1/P_A over 0.5 < k <= 1 at z = 0.

| configuration | mesh spacing | R = B1/A | n |
|---|---|---|---|
| 256^3 in 512 Mpc/h (STAGE4 X13) | 2 Mpc/h | 1.0312 ± 0.0011 | 48 |
| 512^3 in 256 Mpc/h (STAGE5 item 2) | 0.5 Mpc/h | 1.0375 ± 0.0071 | 8 |
| **256^3 in 256 Mpc/h (item 3)** | 1 Mpc/h | **1.0401 ± 0.0020** | 96 |
| 512^3 in 512 Mpc/h, seeds 1-6 (R_ref) | 1 Mpc/h | 1.0400 ± 0.0023 | 12 |

- R/R_ref - 1 = **+0.01 ± 0.30 %**; |.| + 2 SE = 0.60 % <= 1.0 %: **"box-converged at 1 %"**. At the same mesh spacing
  (1 Mpc/h) the 256 and 512 Mpc/h boxes give the same B1/A; what moved B1/A from 1.031 to 1.040 between 256^3 and
  512^3 in the 512 box is the mesh spacing, not the box. Round 4's "not converged" at 0.5 % stands, not rescored.


## Item 1: B2/A at 512^3 (512 Mpc/h, nu = +0.05 onset, s8, seeds 1-4 x 2 phases; done 20:55 UTC)

round5_score_14.py; out/round5/item1_4.txt. 8 B2 runs, rc 0, walls 5551-6351 s, peak 77.6 GB; A and B1 from round 3.

```
Item 1: B2/A = +1.1334 ± 0.0032 (n 8); B1/A (same realisations) = +1.0417 ± 0.0028 (n 8)
  d = B2/A - B1/A = +0.0917 ± 0.0009 (n 8); mean > 2 SE: True -> ordering holds
  B2/A at 256^3 (same realisations) = +1.1141 ± 0.0027 (n 8); 512^3/256^3 - 1 paired = +0.0174 ± 0.0043 (n 8)
Item 4: B1/A pooled seeds 1-8 = +1.0411 ± 0.0019 (n 16); seeds 1-6 = +1.0400 ± 0.0023 (n 12)
```
- **"ordering holds":** B2 is above B1 at 512^3 by +0.0917 ± 0.0009 (n 8), as at 256^3. The frozen P2 expectation
  (B2 below B1) fails at both resolutions.
- B2/A rises with resolution like B1/A: +1.74 ± 0.43 % from 256^3 to 512^3 (B1/A: +1.33 ± 0.37 %, STAGE4 X1).

## Item 4: B1/A precision (512^3, seeds 7-8; done 20:55 UTC)

4 B1 (walls 7873-8400 s) and 4 A runs, rc 0. Pooled B1/A seeds 1-8: **1.0411 ± 0.0019 (n 16)**, beside seeds 1-6:
1.0400 ± 0.0023 (n 12). No reading.

## Deviations

1. Items 2 and 3's 256^3 jobs also ran on pods 1, 2 and 4 in the memory beside their single 512^3 B lane, capped at
   62 GB of non-B jobs per pod so that the lane's next 512^3 start was never blocked; no 512^3 run other than item 1's
   B2 ran on pods 1-2.
2. Pod 3 (idle after items 2-3) took item 4's B1 s8p from 16:56 UTC (shared claims), bringing item 4 forward.
3. Item 1's B2 at s8 took 5551-6351 s, longer than the 5320-5450 s (B2 fa) it was sized from; it still fitted.
