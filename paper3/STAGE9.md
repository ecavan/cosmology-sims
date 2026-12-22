# Paper 3, Stage 9: round 8 (2026-12-21/22), scored against PREDICTIONS.md "Round 8"

Final, 2026-12-22 ~00:50 UTC. Earlier rounds are not changed. Pods node10 and node19 from ~15:28 UTC
(node35 is paper 2's); last new start 01:58 UTC, pushed by 02:58. Registration 42404c20 (15:31 UTC; timestamp fix
caecd810) before any round-8 run; drivers 49ac0f2c (sha256: round8_specs.py a5c638be..., round8_gate.py 59b0fe39...,
round8_pool.sh 19f2caaf..., job list r8_main.jsonl 083e95a0..., round2_pool.py ff06af17...). Pools launched detached
(setsid nohup) at 15:34 UTC: node10 pool PID 112, node19 pool PID 53. Shared home free at start: 185 GB.

## Readings (PREDICTIONS.md "Round 8", registered 15:31 UTC before any run)

| item | rule | value (n 96) | verdict |
|---|---|---|---|
| 1 gate | P1 at -0.02, -0.01 within 0.3 % at every z | max \|dev\| 0.081 % | **PASS** |
| 1 | B1 = B2 on seed 101 | bitwise 4/4 | **equal** |
| 1 | rho(-0.02) +- 2 SE in [0.25, 0.55] and rho(-0.01) +- 2 SE in [0.1, 0.3] | 0.366 ± 0.010 [0.345, 0.386]; 0.180 ± 0.006 [0.168, 0.191] | **linear in nu (negative side)** |
| 2 (no mark) | E(+0.035) | B1 +3.009 ± 0.154 %; B2 +9.162 ± 0.206 % | - |
| 2 (no mark) | E = a nu + b nu^2, paired bootstrap SEs | B1 a 0.984 ± 0.060, b -3.6 ± 1.0; B2 a 2.656 ± 0.088, b -1.1 ± 1.7 | - |

**Cuts:** none.

## Item 1 gate and B1 = B2 check (seed 101, 256^3/256 Mpc/h; done 15:48 UTC; round8_gate.py, out/round8/gate.txt)

BITWISE B1 == B2, nu -0.02, s101p: True
BITWISE B1 == B2, nu -0.02, s101m: True
BITWISE B1 == B2, nu -0.01, s101p: True
BITWISE B1 == B2, nu -0.01, s101m: True
| nu | reading | z | ODE | dev s101p, s101m | mean | \|mean\| < 0.003 |
|---|---|---|---|---|---|---|
| -0.02 | A | 2.0 | 1.01353 | +0.00010, -0.00017 | -0.00003 | True |
| -0.02 | A | 1.0 | 1.02338 | +0.00017, -0.00043 | -0.00013 | True |
| -0.02 | A | 0.5 | 1.02518 | +0.00012, -0.00061 | -0.00024 | True |
| -0.02 | A | 0.0 | 1.01704 | -0.00014, -0.00055 | -0.00035 | True |
| -0.02 | B1 | 2.0 | 1.04506 | +0.00044, +0.00009 | +0.00026 | True |
| -0.02 | B1 | 1.0 | 1.09379 | +0.00116, -0.00008 | +0.00054 | True |
| -0.02 | B1 | 0.5 | 1.12229 | +0.00176, -0.00037 | +0.00070 | True |
| -0.02 | B1 | 0.0 | 1.15292 | +0.00244, -0.00081 | +0.00081 | True |
| -0.01 | A | 2.0 | 1.00676 | +0.00005, -0.00008 | -0.00002 | True |
| -0.01 | A | 1.0 | 1.01166 | +0.00009, -0.00021 | -0.00006 | True |
| -0.01 | A | 0.5 | 1.01257 | +0.00006, -0.00030 | -0.00012 | True |
| -0.01 | A | 0.0 | 1.00854 | -0.00007, -0.00028 | -0.00017 | True |
| -0.01 | B1 | 2.0 | 1.02231 | +0.00022, +0.00004 | +0.00013 | True |
| -0.01 | B1 | 1.0 | 1.04589 | +0.00058, -0.00004 | +0.00027 | True |
| -0.01 | B1 | 0.5 | 1.05944 | +0.00088, -0.00018 | +0.00035 | True |
| -0.01 | B1 | 0.0 | 1.07371 | +0.00122, -0.00040 | +0.00041 | True |
GATE PASS

- **B1 = B2 bitwise** at nu = -0.02 and -0.01 on s101p and s101m (P(k) at every saved z): 4/4.
- **Gate PASS:** every |mean dev| < 0.3 % (largest B1 +0.081 % at nu = -0.02, z = 0). Item 1's production released at
  15:51 UTC (claim file written only on PASS).

## Items 1 and 2 (production done 20:23 UTC; round8_score.py, out/round8/scores.txt)

688 runs (gate 8, B1 = B2 check 8, item 1 384, item 2 288), all rc 0 (pool logs: 335 on node10, 353 on node19); every
result file loads. E by the `band` estimator (STAGE8 clarification). References: E(-0.05) round 7 item 2;
E(+0.01), E(+0.02) round 7 items 3 and 1; E(+0.05) round 5 item 3 (B1, A) and round 7's reference B2.

### Item 1

E(-0.05) (round 7 item 2, B1 = B2) = -5.799 ± 0.148 % (n 96)

| nu | E(B1 = B2) | rho = E(nu)/E(-0.05) | 2-SE interval | window | inside |
|---|---|---|---|---|---|
| -0.02 | -2.122 ± 0.090 % | 0.366 ± 0.010 | [0.345, 0.386] | [0.25, 0.55] | True |
| -0.01 | -1.043 ± 0.046 % | 0.180 ± 0.006 | [0.168, 0.191] | [0.1, 0.3] | True |

reading: **linear in nu (negative side)**

### Item 2

| variant | E(+0.01) | E(+0.02) | E(+0.035) | E(+0.05) | a | b | corr(a, b) |
|---|---|---|---|---|---|---|---|
| B1 | +0.936 ± 0.046 % | +1.823 ± 0.093 % | +3.009 ± 0.154 % | +4.012 ± 0.201 % | 0.9838 ± 0.0597 | -3.612 ± 0.988 | -0.74 |
| B2 | +2.635 ± 0.064 % | +5.279 ± 0.131 % | +9.162 ± 0.206 % | +13.011 ± 0.272 % | 2.6564 ± 0.0879 | -1.085 ± 1.668 | -0.79 |

(E in %, n 96 each; a and b fit E as a fraction: E = a nu + b nu^2; no mark.)

- **Negative side, as registered: "linear in nu"** (both ratios inside their windows). Both sit below the exactly
  proportional values 0.4 and 0.2 (0.366 and 0.180): |E| grows slightly faster than |nu| towards -0.05.
- **Positive side (no mark):** B1 is concave, b = -3.6 ± 1.0 (3.7 SE from zero), so E/nu falls from 0.94 at +0.01 to
  0.80 at +0.05; B2's curvature, b = -1.1 ± 1.7, is not resolved. a and b are anticorrelated (-0.74, -0.79).
- One curve with b < 0 describes both sides for B1: it makes E more than proportional on the negative side and less
  than proportional on the positive side, as measured. This is a post hoc reading; the negative points were not used
  in the fit.

## Disk and pods

- Shared home free: 185 GB at the start (15:34 UTC), 98 GB at the end (00:45 UTC Dec 22). The drop is other users of
  the shared Lustre: round 8 itself wrote 112 MB ($P3_WORK/r8: results and logs; no snapshots, no scratch).
- No round-8 process left on node10 or node19 (both pools logged "ALL DONE" at 20:21 and 20:23 UTC; checked 00:45).
- Small result files (126 MB) and the two pool logs are in git under out/round8/.

## Deviations

1. The B1 = B2 check ran B1 and B2 at s8 on seed 101 in their own directory (8 runs, not the 4 B2-only runs of the
   sizing), so the B1 s101 runs exist twice (bitwise check and item 1); 688 runs in all instead of 684.
