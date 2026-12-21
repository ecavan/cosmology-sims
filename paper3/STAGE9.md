# Paper 3, Stage 9: round 8 (2026-12-21/22), scored against PREDICTIONS.md "Round 8"

In progress; filled in stages. Earlier rounds are not changed. Pods 699f4bcdc4-7nn79 and -ddmtq from ~15:28 UTC
(wt26t is paper 2's); last new start 01:58 UTC, pushed by 02:58. Registration 42404c20 (15:31 UTC; timestamp fix
caecd810) before any round-8 run; drivers 49ac0f2c (sha256: round8_specs.py a5c638be..., round8_gate.py 59b0fe39...,
round8_pool.sh 19f2caaf..., job list r8_main.jsonl 083e95a0..., round2_pool.py ff06af17...). Pools launched detached
(setsid nohup) at 15:34 UTC: 7nn79 pool PID 112, ddmtq pool PID 53. Shared home free at start: 185 GB.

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

## Deviations

1. The B1 = B2 check ran B1 and B2 at s8 on seed 101 in their own directory (8 runs, not the 4 B2-only runs of the
   sizing), so the B1 s101 runs exist twice (bitwise check and item 1); 688 runs in all instead of 684.
