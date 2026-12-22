# Paper 3, B1p: results (2026-12-19), scored against PREDICTIONS_B1PRIME.md

Mac, 7 of 14 cores, nice 15; code d56e1f2; scores out/b1prime/gate.txt and score_all.txt (b1prime_score.py).

| item | value | n | verdict |
|---|---|---|---|
| U1-U3 unit tests | 6/6 pass | - | PASS |
| G1 nu = 0 null | positions and P(k) bitwise reading A's (trivial: no growth step fires) | 1 | PASS |
| G2 mass schedule | max \|M/M_target - 1\| 9e-9 to 2.1e-8 (mark 1e-6) | 6 runs | PASS |
| G3 linear limit, k <= 0.05 | -0.05 / -0.09 / -0.11 / -0.14 % at z = 2 / 1 / 0.5 / 0 (mark 0.3 %) | 2 | PASS |
| 1c P_B1p/P_B1, k <= 0.05, z = 0 | 1.00035 ± 0.00000 | 4 | inside 0.5 % |
| 1c P_B1p/P_B1, 0.5 < k <= 1, z = 0 | **1.03096 ± 0.00028** | 4 | outside: **discretisation-dependent** |
| 1d s8 dev from ODE at z = 0, k <= 0.05 | B1p -1.04 % (s1p -1.16, s1m -0.92); B1 -1.08 % | 2 | number only |

- **1c reading: discretisation-dependent.** The two schemes agree on large scales (+0.035 %) and differ on small
  scales: B1p has 3.1 % more power than B1 at 0.5 < k <= 1 h/Mpc (per realisation +3.02 to +3.15 %), at fixed
  amplitude.
- 1d: B1p shows the same large-scale offset from the ODE at fixed sigma8 as B1 (-1.04 % against -1.08 % at z = 0);
  the offset is not specific to particle injection.
- Empty-cell (misplaced) mass at z = 0: 1.0-1.2e-5 of the created mass (fa), 8.6-8.8e-5 (s8).
- Deviations: (1) G2's first score used the 4-decimal z tag for m(a) and read FAIL at 1.55e-6 (gate_v1_scorer_bug.txt);
  the scorer was fixed to the exact z, mark unchanged. (2) peak_rss_gb in result.json is wrong on macOS (ru_maxrss is
  in bytes there). (3) Twins and B1 are round 1's pod runs; B1p ran on the Mac build.
- Found, not changed: the round-3 test removal_uniform_per_volume_clustered cannot fail (deposit() divides by the mean
  weight, so the removed field sums to -8.4e-14 and `worst` stays 0).
