# r512_pod2: recipe test at 512^3, L_C 1.5, R_s 1, box 256 (2026-12-11)

Landscapes finished: 3 of 3 (lseed 1, 2, 3). Flags: `scripts/pm_recipe512.sh` (those of `pm_recipe256b.sh` at n = np = 512). Rule fixed in advance and unchanged: PASS purity >= 0.90 and share >= 2x baseline; FAIL purity < 0.75 or share < 1.5x baseline; PARTIAL otherwise. Predictions: `PREDICTIONS.md` (committed before any run). Per-landscape table and scoring: `score.md`; diagnostics: `diag_*.txt`.

## Per landscape

| lseed | z | predicted domains | measured domains | purity | share r<=3 / baseline | deep region percolates at z | condensation onset z |
|---|---|---|---|---|---|---|---|
| 1 | -0.1 | 30 | 405 | 0.7804 | 6.65 | 0.116 | 0.0 |
| 2 | -0.1 | 40 | 389 | 0.8773 | 5.05 | 0.116 | 0.0 |
| 3 | -0.1 | 40 | 347 | 0.8391 | 5.45 | 0.116 | 0.1 |
| 1 | -0.2 | 30 | 131 | 0.7753 | 5.47 | 0.116 | 0.0 |
| 2 | -0.2 | 40 | 118 | 0.8656 | 5.16 | 0.116 | 0.0 |
| 3 | -0.2 | 40 | 161 | 0.8286 | 4.85 | 0.116 | 0.1 |

## Means over landscapes (± SE), against 256^3

| z | n | predicted domains | measured domains | 512^3 purity | 256^3 purity | share / baseline | verdict 512^3 | verdict 256^3 |
|---|---|---|---|---|---|---|---|---|
| -0.1 | 3 | 36.7 ± 3.3 | 380.3 ± 17.3 | 0.8323 ± 0.0282 (n = 3) | 0.8014 | 5.7 ± 0.5 | PARTIAL | PARTIAL |
| -0.2 | 3 | 36.7 ± 3.3 | 136.7 ± 12.7 | 0.8232 ± 0.0262 (n = 3) | 0.7912 | 5.2 ± 0.2 | PARTIAL | PARTIAL |

## Which prediction held

- z = -0.1: mean 0.8323 vs 256^3 0.8014 (change +0.0309): physics (within 0.04)
- z = -0.2: mean 0.8232 vs 256^3 0.7912 (change +0.0320): physics (within 0.04)

## Cost

- 15:53:44 end symm lc1.5_rs1_box256_l2 rc=0 wall 4822 s; peak RSS 13.7 GB; hour 1.60
- 15:53:44 end symm lc1.5_rs1_box256_l1 rc=0 wall 4824 s; peak RSS 13.7 GB; hour 1.60
- 15:53:44 end symm lc1.5_rs1_box256_l3 rc=0 wall 4820 s; peak RSS 13.6 GB; hour 1.60
- 17:58:44 end flood lc1.5_rs1_box256_l1 rc=0 wall 7500 s; peak RSS (summed, upper bound) 113.0 GB; hour 3.68
- 18:01:18 BUDGET: lseed 2 then lseed 3, one at a time (24 workers)
- 19:47:49 end flood lc1.5_rs1_box256_l2 rc=0 wall 6391 s; peak RSS (summed, upper bound) 103.5 GB; hour 5.50
- 22:18:26 end flood lc1.5_rs1_box256_l3 rc=0 wall 8863 s; peak RSS (summed, upper bound) 111.8 GB; hour 8.01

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
