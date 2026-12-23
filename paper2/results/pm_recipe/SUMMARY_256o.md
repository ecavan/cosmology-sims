<!-- Redacted copy: machine names, IP addresses and home paths replaced (1 lines). sha256 of the original: c6deb4147cf2b8b23ef0d2a60a5719cec5fab157d7b8f77211a80b331340b7aa -->
# Follow-up 15 (queue item 2): what sets the intercept c?

Pre-registered rules: PREDICTIONS_15.md (e4e4bb4), pushed before any of this item's runs and before follow-up 14's
G_1 existed. c_l comes from follow-up 14's pooled fit (s = 0.947; r256n/fu14_fit.json).

## Test A: c against 0.5 ln M

**Regeneration check (deviation):**
- The follow-up 13 eps fields for P1b (all amps) and P3b (amp 1e-2, 1e-4) were deleted.
- P1b was regenerated (21 runs: exact flags and E2 schedule, fields saved only at a_1 and the last epoch).
- **0 of 21 regenerated chi files are byte-identical to the surviving follow-up 13 chi.**
  - About 0.03% of cells at a_1 differ by one int8 step (0.01), and up to 5% at the end epoch (max |Δ| 4 steps).
  - So the set of output epochs perturbs the trajectory slightly (r256o/run_log_regen.txt).
- **P1b is excluded by the pre-registered rule.**
- **P3b is excluded too:** it would need the same regeneration for amp 1e-2 and 1e-4, which would fail the same check.
  Its amp 1e-8 M alone cannot give the three-amplitude median.
- This finding also changed item 3: P2b was relaunched with follow-up 10's full output list (PREDICTIONS_16 had
  assumed outputs do not change the dynamics).

**Inputs:** M from the follow-up 14 fine runs (P1a, P3a; 42 runs) at each run's fine a_1. M = the largest condensed
piece (periodic, 6-neighbour) of flood_symm.measured's cm.

Landscapes with M at all three amplitudes: 14 (P1a 7, P3a 7, P1b 0, P3b 0); excluded 14 (P1b, P3b: no regenerated fields passed the byte check).

**b = 0.158; 95% interval [-9.807, 15.295]** (2000 resamples, default_rng(15); bootstrap SE 6.284).

**Reading (test A): "not supported".**

| setting | n | M_l median [Q1, Q3] | 0.5 ln M_l median [Q1, Q3] | c_l median [Q1, Q3] | landscapes with > 1 condensed piece at a_1 (any amp) |
|---|---|---|---|---|---|
| P1a | 7 | 3.00 [1.50, 3.50] | 0.55 [0.17, 0.62] | 15.42 [13.50, 24.58] | 5 |
| P3a | 7 | 2.00 [1.00, 5.00] | 0.35 [0.00, 0.76] | 11.93 [9.44, 14.20] | 4 |

Per landscape: M at amp 1e-2 / 1e-4 / 1e-8 (pieces), c_l.

| setting | seed | M (pieces) | c_l |
|---|---|---|---|
| P1a | 10 | 4 (2) / 4 (1) / 11 (1) | 37.98 |
| P1a | 4 | 3 (2) / 3 (1) / 1 (1) | 15.42 |
| P1a | 5 | 5 (1) / 20 (1) / 1 (1) | 14.88 |
| P1a | 6 | 6 (1) / 2 (1) / 2 (1) | 18.69 |
| P1a | 7 | 1 (1) / 1 (1) / 2 (2) | 30.48 |
| P1a | 8 | 30 (2) / 3 (1) / 1 (1) | 12.12 |
| P1a | 9 | 2 (2) / 1 (1) / 1 (1) | 8.48 |
| P3a | 10 | 2 (1) / 2 (1) / 1 (1) | 16.87 |
| P3a | 4 | 1 (1) / 11 (2) / 21 (2) | 10.14 |
| P3a | 5 | 1 (1) / 23 (1) / 1 (1) | 8.54 |
| P3a | 6 | 1 (1) / 6 (1) / 3 (1) | 8.74 |
| P3a | 7 | 1 (1) / 1 (1) / 28 (2) | 14.81 |
| P3a | 8 | 3 (1) / 7 (1) / 25 (3) | 13.59 |
| P3a | 9 | 1 (3) / 1 (2) / 1 (1) | 11.93 |

Notes:
- **The first condensed piece is tiny:** M is 1-30 cells (median 2-3), and at a_1 there are often 2-3 pieces.
  - So 0.5 ln M_l spans only 0-1.7, while c_l spans 8.5-38.
  - The regression has almost no lever arm, so the interval is huge. The null is a statement about this design, not
    evidence against the hypothesis.
- **M at a_1 is set by the 0.002 a_star epoch spacing as much as by the landscape:** a piece that grows between two
  saved epochs is first seen larger.

## Test B: P1b at 128^3: stopped

- symm refuses the run: `lattice too coarse: need dx <= 0.75 L_C to resolve a wall (dx = 1, L_C = 1)`
  (kz3d/src/bin/symm.rs:53).
- At 128^3 in the same 128 Mpc/h box, dx = 1 Mpc/h = L_C.
- Running it would need a code change (lifting the wall-resolution guard) or another parameter change (a smaller box
  or a larger L_C).
- Both go beyond n, so by PREDICTIONS_15 the test is stopped. No 128^3 result exists. The glin files at n = 128 were
  generated (~/runs_p2/pm256o/glin128) and are unused.
- **Question for you:** test B could be rerun at 192^3 (dx = 0.667 L_C, inside the guard). The predicted shift would
  then be 0.5 ln((256/192)^3) = 0.43, not 1.04. Should it be?
