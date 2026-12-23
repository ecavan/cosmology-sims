# r512_pod3: recipe test at 512^3, L_C 1, R_s 0.5, box 128 (2026-12-11)

Landscapes finished: 3 of 3 (lseed 1, 2, 3). Flags: `scripts/pm_recipe512.sh` (those of `pm_recipe256b.sh` at n = np = 512). Rule fixed in advance and unchanged: PASS purity >= 0.90 and share >= 2x baseline; FAIL purity < 0.75 or share < 1.5x baseline; PARTIAL otherwise. Predictions: `PREDICTIONS.md` (committed before any run). Per-landscape table and scoring: `score.md`; diagnostics: `diag_*.txt`.

**Pod 3: neither prediction held.** Purity fell by ~0.06 at the finer grid (0.8555 -> 0.7993 at z = -0.1), outside both
the grid-artefact (>= 0.90) and physics (+-0.04) readings; the verdict stays PARTIAL.

## Per landscape

| lseed | z | predicted domains | measured domains | purity | share r<=3 / baseline | deep region percolates at z | condensation onset z |
|---|---|---|---|---|---|---|---|
| 1 | -0.1 | 9 | 168 | 0.7584 | 3.52 | 0.256 | 0.1 |
| 2 | -0.1 | 11 | 149 | 0.8762 | 4.97 | 0.231 | 0.1 |
| 3 | -0.1 | 14 | 239 | 0.7632 | 5.78 | 0.231 | 0.25 |
| 1 | -0.2 | 9 | 67 | 0.7547 | 3.94 | 0.256 | 0.1 |
| 2 | -0.2 | 11 | 56 | 0.8716 | 4.65 | 0.231 | 0.1 |
| 3 | -0.2 | 14 | 100 | 0.7537 | 6.25 | 0.231 | 0.25 |

## Means over landscapes (± SE), against 256^3

| z | n | predicted domains | measured domains | 512^3 purity | 256^3 purity | share / baseline | verdict 512^3 | verdict 256^3 |
|---|---|---|---|---|---|---|---|---|
| -0.1 | 3 | 11.3 ± 1.5 | 185.3 ± 27.4 | 0.7993 ± 0.0385 (n = 3) | 0.8555 | 4.8 ± 0.7 | PARTIAL | PARTIAL |
| -0.2 | 3 | 11.3 ± 1.5 | 74.3 ± 13.2 | 0.7933 ± 0.0391 (n = 3) | 0.8550 | 4.9 ± 0.7 | PARTIAL | PARTIAL |

## Which prediction held

- z = -0.1: mean 0.7993 vs 256^3 0.8555 (change -0.0562): neither
- z = -0.2: mean 0.7933 vs 256^3 0.8550 (change -0.0617): neither

## Cost

- 16:30:40 end symm lc1_rs0.5_box128_l3 rc=0 wall 7034 s; peak RSS 13.7 GB; hour 2.21
- 16:30:41 end symm lc1_rs0.5_box128_l2 rc=0 wall 7037 s; peak RSS 13.7 GB; hour 2.21
- 16:30:41 end symm lc1_rs0.5_box128_l1 rc=0 wall 7039 s; peak RSS 14.2 GB; hour 2.21
- 18:19:02 end flood lc1_rs0.5_box128_l1 rc=0 wall 6501 s; peak RSS (summed, upper bound) 131.4 GB; hour 4.02
- 18:20:34 BUDGET: lseed 2 then lseed 3, one at a time (24 workers)
- 19:59:14 end flood lc1_rs0.5_box128_l2 rc=0 wall 5920 s; peak RSS (summed, upper bound) 111.7 GB; hour 5.69
- 22:32:11 end flood lc1_rs0.5_box128_l3 rc=0 wall 9066 s; peak RSS (summed, upper bound) 123.2 GB; hour 8.24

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
