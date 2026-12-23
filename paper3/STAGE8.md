# Paper 3, Stage 8: round 7 (2026-12-20/21), scored against PREDICTIONS.md "Round 7"

Final, 2026-12-20 ~22:20 UTC. Earlier rounds are not changed. Pods node27, node29, node37 from ~16:42 UTC
(node13 and node23 are paper 2's); last new start 03:12 UTC, pushed by 04:12. Registration bd11532 (16:44 UTC, timestamp
fix 5c30b51) before any round-7 run; pools launched 16:45 UTC (4-thread jobs, <= 80 threads per pod, shared claims;
the 96 twins in their own claim block and pool, so no item reading depends on them).

## Readings (PREDICTIONS.md "Round 7", registered 16:44 UTC before any run)

| item | rule | B1 | B2 | verdict |
|---|---|---|---|---|
| 1 (nu = +0.02) | rho = E(0.02)/E(0.05), 2-SE interval inside [0.25, 0.55] | 0.454 ± 0.016, [0.423, 0.486] | 0.406 ± 0.008, [0.389, 0.422] | **linear in nu** (both) |
| 2 gate | P1 at nu = -0.05 within 0.3 % at every z | max \|dev\| 0.22 % | (= B1) | **PASS** |
| 2 (nu = -0.05) | E + 2 SE < 0 | E = -5.80 ± 0.15 % | E = -5.80 ± 0.15 % (bitwise B1) | **sign flips** (both) |
| 2 (no mark) | rho = E(-0.05)/E(0.05) | -1.445 ± 0.083, [-1.611, -1.280] | -0.446 ± 0.015, [-0.477, -0.415] | - |
| 3 (nu = +0.01) | 2-SE interval inside [0.1, 0.3] | 0.233 ± 0.010, [0.214, 0.253] | 0.203 ± 0.005, [0.193, 0.212] | **linear in nu** (both) |

n 96 for every number (seeds 101-148 x 2 phases); rho's SE by the registered paired delta method. **Cuts:** none.

## Item 2 gate: P1 at nu = -0.05 (fa, seed 101, 256^3/256 Mpc/h; done 17:00 UTC)

round7_gate.py; out/round7/gate.txt.

| reading | z | ODE | dev s101p, s101m | mean | \|mean\| < 0.003 |
|---|---|---|---|---|---|
| A | 2.0 | 1.03389 | +0.00026, -0.00041 | -0.00008 | True |
| A | 1.0 | 1.05898 | +0.00042, -0.00107 | -0.00033 | True |
| A | 0.5 | 1.06318 | +0.00029, -0.00151 | -0.00061 | True |
| A | 0.0 | 1.04227 | -0.00038, -0.00136 | -0.00087 | True |
| B1 | 2.0 | 1.11608 | +0.00111, +0.00022 | +0.00066 | True |
| B1 | 1.0 | 1.25042 | +0.00294, -0.00021 | +0.00136 | True |
| B1 | 0.5 | 1.33329 | +0.00439, -0.00107 | +0.00166 | True |
| B1 | 0.0 | 1.42778 | +0.00226, -0.00660 | -0.00217 | True |
| B2 | 2.0 | 1.11608 | +0.00111, +0.00022 | +0.00066 | True |
| B2 | 1.0 | 1.25042 | +0.00294, -0.00021 | +0.00136 | True |
| B2 | 0.5 | 1.33329 | +0.00439, -0.00107 | +0.00166 | True |
| B2 | 0.0 | 1.42778 | +0.00226, -0.00660 | -0.00217 | True |
GATE PASS

- **Gate PASS** (every |mean dev| < 0.3 %; largest B1/B2 -0.22 % at z = 0, A -0.09 %). Item 2's production was released
  at 17:07 UTC (pool condition on a claim file written only on PASS).
- At nu < 0 the onset model only removes matter, and B1 and B2 differ only in how created matter moves, so B1 and B2
  are the same run: their P(k) are bitwise equal (checked on s101p). Item 2's B1 and B2 readings will coincide; both
  are run and reported as registered.

## Items 1-3 and the large-scale offsets (done 22:10 UTC; round7_score.py, out/round7/scores.txt)

All 1064 runs (gate 8, reference B2 96, twins 96, items 1-3 3 x 288) exited rc 0. References at +0.05: round 5 item
3's B1 and A, this round's B2.

### E(nu) = R - 1, R = B/A over 0.5 < k <= 1, z = 0 (n 96)

| nu | E(B1) | E(B2) |
|---|---|---|
| +0.05 | +4.012 ± 0.201 % | +13.011 ± 0.272 % |
| +0.02 | +1.823 ± 0.093 % | +5.279 ± 0.131 % |
| +0.01 | +0.936 ± 0.046 % | +2.635 ± 0.064 % |
| -0.05 | -5.799 ± 0.148 % | -5.799 ± 0.148 % |

### Readings

| item | nu | variant | rho = E(nu)/E(0.05) | 2-SE interval | rule | reading |
|---|---|---|---|---|---|---|
| 1 | +0.02 | B1 | 0.454 ± 0.016 | [0.423, 0.486] | inside [0.25, 0.55] | **linear in nu** |
| 1 | +0.02 | B2 | 0.406 ± 0.008 | [0.389, 0.422] | inside [0.25, 0.55] | **linear in nu** |
| 3 | +0.01 | B1 | 0.233 ± 0.010 | [0.214, 0.253] | inside [0.1, 0.3] | **linear in nu** |
| 3 | +0.01 | B2 | 0.203 ± 0.005 | [0.193, 0.212] | inside [0.1, 0.3] | **linear in nu** |
| 2 | -0.05 | B1 | -1.445 ± 0.083 (no mark) | [-1.611, -1.280] | E + 2 SE < 0: E = -5.799 ± 0.148 % | **sign flips** |
| 2 | -0.05 | B2 | -0.446 ± 0.015 (no mark) | [-0.477, -0.415] | E + 2 SE < 0: E = -5.799 ± 0.148 % | **sign flips** |

### Large-scale offset from the ODE (no mark): [P/P_twin, k <= 0.05, z = 0] / (extra^2 ODE) - 1 (n 96)

| nu | A | B1 | B2 |
|---|---|---|---|
| +0.05 | +0.035 ± 0.003 % | -0.742 ± 0.035 % | -0.682 ± 0.058 % |
| +0.02 | +0.014 ± 0.001 % | -0.281 ± 0.014 % | -0.253 ± 0.022 % |
| +0.01 | +0.007 ± 0.001 % | -0.138 ± 0.007 % | -0.124 ± 0.011 % |
| -0.05 | -0.034 ± 0.003 % | +0.487 ± 0.032 % | +0.487 ± 0.032 % |

- The small-scale excess scales with the coupling and flips sign with it. For nu > 0 it is close to linear but a little
  below proportional at small nu for B2 (rho 0.406 and 0.203 against 0.4 and 0.2 for exact proportionality; B1 0.454
  and 0.233), and both are inside the registered linear windows.
- At nu = -0.05, B1 and B2 coincide (matter is only removed, so the creation velocity rule never acts). The negative
  excess is larger in size than B1's positive one (-5.8 % vs +4.0 %) and smaller than B2's (+13.0 %); E(nu) is not
  odd in nu. No mark, as registered.
- Large-scale offset (no mark): A within 0.04 % at every nu; B1 and B2 -0.7 % at +0.05, -0.28/-0.25 % at +0.02,
  -0.14/-0.12 % at +0.01, and +0.49 % at -0.05: roughly proportional to nu and of opposite sign, consistent with round
  5 item 2's second-order-in-amplitude reading.

## Progress

- 18:20 UTC: gate 8/8, reference B2 96/96, twins 96/96, item 1 78/288, item 2 0/288 (queued behind item 1), item 3
  0/288; 0 runs with rc != 0; job threads per pod 52-56 (memory-limited lanes, <= 80); ETA ~23:30 UTC for everything.
  Round 7 has written 47 MB to the shared home ($P3_WORK/r7: results, logs, claims; no snapshots, no new build or venv).
- 21:19 UTC: item 1 288/288, item 2 288/288, item 3 118/288; 0 runs with rc != 0; 148 MB in $P3_WORK/r7; ETA ~22:10 UTC.

## Deviations

1. The 96 twin runs (twin_onset_fa, 256^3/256 Mpc/h, seeds 101-148 x 2) were added at registration so that the
   large-scale offset from the ODE could be reported; they are in their own claim block and no item reading depends on
   them. Eli's ruling (relayed 2026-12-20): "no change; finish Round 7 as registered. The 96 twin runs are accepted as a
   recorded deviation."

## Pods

No Round 7 process left on node27, node29 or node37 (checked 22:11 UTC). Round 7 wrote 148 MB to the shared home
($P3_WORK/r7); the small result files (191 MB) are also in git under out/round7/.

## Clarification (2026-12-20 ~22:45 UTC)

E is computed with R = sum_k N_k (P_B/P_A)_k / sum_k N_k (N_k = mode count, row 2 of pk_0.0000; P row 1), over bins
whose centre (row 0) satisfies 0.5 < k <= 1 h/Mpc: the function `band` in score_production.py, the convention since
round 1. The coordinator reproduced every E value independently with it. The ratio-of-sums estimator
(sum N_k P_B / sum N_k P_A) gives E = +1.864 / +5.289 / -5.866 / +0.956 % (B1 +0.02, B2 +0.02, B1 -0.05, B1 +0.01)
with every reading unchanged (rho 0.451, 0.404, 0.232, 0.202 inside their windows; E(-0.05) + 2 SE < 0).

## Corrections (2026-12-21, dated notes; registered text and earlier sections unchanged)

a. The items 1-3 paragraph above says the excess is "a little below proportional at small nu for B2 (rho 0.406 and
   0.203 against 0.4 and 0.2 for exact proportionality; B1 0.454 and 0.233)". That is wrong in direction: all four
   ratios are ABOVE the proportional values 0.4 and 0.2 (B2 0.406 and 0.203; B1 0.454 and 0.233), so the excess is
   slightly MORE than proportional at small nu, more so for B1. The readings ("linear in nu") are unchanged.
b. The 22:45 UTC clarification's ratio-of-sums values, labelled (n 96 each): item 1 (+0.02) B1 +1.864 ± 0.090 %,
   item 1 (+0.02) B2 +5.289 ± 0.126 %, item 2 (-0.05) B1 (= B2) -5.866 ± 0.144 %, item 3 (+0.01) B1 +0.956 ± 0.044 %,
   and item 3 (+0.01) B2 +2.639 ± 0.062 %. With the registered `band` estimator item 3's B2 is +2.635 ± 0.064 %.
