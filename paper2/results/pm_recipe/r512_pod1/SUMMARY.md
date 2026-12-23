<!-- Redacted copy: machine names, IP addresses and home paths replaced (1 lines). sha256 of the original: 57595903628e33f4384b062d07ddcb799a2b25cc3adf838243b4ffd18d007944 -->
# r512_pod1: recipe test at 512^3, L_C 2, R_s 1, box 256 (2026-12-11)

Landscapes finished: 3 of 3 (lseed 1, 2, 3). Flags: `scripts/pm_recipe512.sh` (those of `pm_recipe256b.sh` at n = np = 512). Rule fixed in advance and unchanged: PASS purity >= 0.90 and share >= 2x baseline; FAIL purity < 0.75 or share < 1.5x baseline; PARTIAL otherwise. Predictions: `PREDICTIONS.md` (committed before any run). Per-landscape table and scoring: `score.md`; diagnostics: `diag_*.txt`.

**Lseed 3 ran on pod 4.** BUDGET.md dropped lseed 3 on pod 1. Pod 4 was idle from hour 5.3, so lseed 3 ran there
from hour 6.08 (`scripts/pm_recipe512_flood.sh`, same flags). It took 11963 s and finished at hour 9.40, before hour 10.
Pod 4 cgroup peak over the whole day (its own run plus this flood): 80.4 GB. All 3 landscapes are scored.

## Per landscape

| lseed | z | predicted domains | measured domains | purity | share r<=3 / baseline | deep region percolates at z | condensation onset z |
|---|---|---|---|---|---|---|---|
| 1 | -0.1 | 3 | 521 | 0.6145 | 1.85 | 0.116 | 0.0 |
| 2 | -0.1 | 3 | 434 | 0.6713 | 3.82 | 0.116 | 0.0 |
| 3 | -0.1 | 2 | 395 | 0.5791 | 5.73 | 0.116 | -0.1 |
| 1 | -0.2 | 3 | 156 | 0.6258 | 2.10 | 0.116 | 0.0 |
| 2 | -0.2 | 3 | 124 | 0.6697 | 4.28 | 0.116 | 0.0 |
| 3 | -0.2 | 2 | 185 | 0.5747 | 4.39 | 0.116 | -0.1 |

## Means over landscapes (± SE), against 256^3

| z | n | predicted domains | measured domains | 512^3 purity | 256^3 purity | share / baseline | verdict 512^3 | verdict 256^3 |
|---|---|---|---|---|---|---|---|---|
| -0.1 | 3 | 2.7 ± 0.3 | 450.0 ± 37.2 | 0.6216 ± 0.0269 (n = 3) | 0.7075 | 3.8 ± 1.1 | FAIL | FAIL |
| -0.2 | 3 | 2.7 ± 0.3 | 155.0 ± 17.6 | 0.6234 ± 0.0275 (n = 3) | 0.7067 | 3.6 ± 0.7 | FAIL | FAIL |

## Which prediction held

- z = -0.1: mean 0.6216 vs 256^3 0.7075 (change -0.0859): neither
- z = -0.2: mean 0.6234 vs 256^3 0.7067 (change -0.0833): neither

## Cost

- 15:49:15 end symm lc2_rs1_box256_l3 rc=0 wall 4692 s; peak RSS 13.7 GB; hour 1.52
- 15:49:47 end symm lc2_rs1_box256_l1 rc=0 wall 4728 s; peak RSS 13.7 GB; hour 1.53
- 15:49:47 end symm lc2_rs1_box256_l2 rc=0 wall 4726 s; peak RSS 13.7 GB; hour 1.53
- 18:17:54 end flood lc2_rs1_box256_l1 rc=0 wall 8887 s; peak RSS (summed, upper bound) 137.1 GB; hour 4.00
- 18:19:44 BUDGET: lseed 2 only; lseed 3 dropped (would not finish by hour 10)
- 21:49:43 end flood lc2_rs1_box256_l2 rc=0 wall 12599 s; peak RSS (summed, upper bound) 131.6 GB; hour 7.53
- 23:41:55 end flood lc2_rs1_box256_l3 rc=0 wall 11963 s; peak RSS (summed, upper bound) 151.2 GB; hour 9.40 (on pod25)

Peak RSS for floods is summed over the worker processes (forked workers share pages, so it is an upper bound); the pod cgroup peak (true total) is in `BUDGET.md`.

## Across the four pods (null reported plainly)

- Grid-artefact reading (512^3 mean purity >= 0.90): **held in none of pods 1-3**, at either z.
- Physics reading (within 0.04 of 256^3): held for pod 2 (L_C 1.5, R_s 1; +0.03 at both z). Pod 3 (L_C 1, R_s 0.5)
  fell by about 0.06 at both z (neither). Pod 1 (L_C 2, R_s 1) fell by about 0.08-0.09 (neither; FAIL at both z, as at 256^3).
- Control (pod 4, L_C 1, R_s 1, box 128): 0.9013 and 0.8938, the same verdicts as 256^3 (PASS at z = -0.1, PARTIAL
  at z = -0.2) and well above the 0.85 alarm, so the 512^3 pipeline is not suspect.
- Every setting keeps its 256^3 verdict. Halving the cell does not raise purity towards 0.90 in the failing settings.
- Percolation z is read from the K = 4 dumps, so it is quantised to the dump grid (z = 0.116 is one grid point).
- Memory: pod cgroup peaks 51-61 GB (BUDGET.md), 80.4 GB on pod 4 once pod 1 lseed 3 ran there; the summed-RSS figures above overcount shared pages.
