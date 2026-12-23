# r512_pod4: recipe test at 512^3, L_C 1, R_s 1, box 128 (2026-12-11)

Landscapes finished: 3 of 3 (lseed 1, 2, 3). Flags: `scripts/pm_recipe512.sh` (those of `pm_recipe256b.sh` at n = np = 512). Rule fixed in advance and unchanged: PASS purity >= 0.90 and share >= 2x baseline; FAIL purity < 0.75 or share < 1.5x baseline; PARTIAL otherwise. Predictions: `PREDICTIONS.md` (committed before any run). Per-landscape table and scoring: `score.md`; diagnostics: `diag_*.txt`.

## Per landscape

| lseed | z | predicted domains | measured domains | purity | share r<=3 / baseline | deep region percolates at z | condensation onset z |
|---|---|---|---|---|---|---|---|
| 1 | -0.1 | 29 | 67 | 0.8837 | 4.35 | 0.116 | 0.25 |
| 2 | -0.1 | 33 | 82 | 0.9114 | 5.40 | 0.116 | 0.25 |
| 3 | -0.1 | 31 | 85 | 0.9087 | 5.73 | 0.116 | 0.1 |
| 1 | -0.2 | 29 | 29 | 0.8820 | 4.38 | 0.116 | 0.25 |
| 2 | -0.2 | 33 | 25 | 0.9016 | 4.91 | 0.116 | 0.25 |
| 3 | -0.2 | 31 | 33 | 0.8979 | 5.42 | 0.116 | 0.1 |

## Means over landscapes (± SE), against 256^3

| z | n | predicted domains | measured domains | 512^3 purity | 256^3 purity | share / baseline | verdict 512^3 | verdict 256^3 |
|---|---|---|---|---|---|---|---|---|
| -0.1 | 3 | 31.0 ± 1.2 | 78.0 ± 5.6 | 0.9013 ± 0.0088 (n = 3) | 0.9042 | 5.2 ± 0.4 | PASS | PASS |
| -0.2 | 3 | 31.0 ± 1.2 | 29.0 ± 2.3 | 0.8938 ± 0.0060 (n = 3) | 0.8961 | 4.9 ± 0.3 | PARTIAL | PARTIAL |

## Which prediction held

- z = -0.1: mean 0.9013: control met (>= 0.90)
- z = -0.2: mean 0.8938: below 0.90 but above the 0.85 alarm (pipeline not suspect)

## Cost

- 16:30:49 end symm lc1_rs1_box128_l2 rc=0 wall 7044 s; peak RSS 13.6 GB; hour 2.22
- 16:30:50 end symm lc1_rs1_box128_l1 rc=0 wall 7047 s; peak RSS 13.6 GB; hour 2.22
- 16:30:50 end symm lc1_rs1_box128_l3 rc=0 wall 7043 s; peak RSS 13.6 GB; hour 2.22
- 17:21:18 end flood lc1_rs1_box128_l1 rc=0 wall 3028 s; peak RSS (summed, upper bound) 94.6 GB; hour 3.06
- 17:22:40 BUDGET: lseed 2 then lseed 3, one at a time (24 workers)
- 18:08:05 end flood lc1_rs1_box128_l2 rc=0 wall 2725 s; peak RSS (summed, upper bound) 95.9 GB; hour 3.84
- 19:31:30 end flood lc1_rs1_box128_l3 rc=0 wall 4903 s; peak RSS (summed, upper bound) 95.9 GB; hour 5.23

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
