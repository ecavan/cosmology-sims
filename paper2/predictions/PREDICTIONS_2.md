# Pre-registered expectations for the follow-up recipe runs (instructor 2026-12-10)

Written after the floods finished and **before** `recipe_score.py` was run on them: only the flood's predicted domain
count was read (`python/walls/recipe_predict.py`, which reads nothing but the `pred_domains` column of the z = -0.1
rows; no purity, share or baseline was read or printed).

**Hypothesis (instructor, exploratory so far):** the recipe works when domains are seeded before the deep region
percolates.

**Rule (fixed by the instructor before the runs):** per setting, the mean over landscapes of N_pred at z = -0.1:
- N_pred >= 20 -> expect PASS or PARTIAL;
- N_pred < 10 -> expect FAIL;
- otherwise no prediction.

The existing data (SUMMARY_256.md) gave 1 and 6 -> FAIL, and 30-36 -> PASS / PARTIAL.

**Runs:**
- 256^3, lseed 1-3, the same flags as `scripts/pm_recipe256.sh` (`scripts/pm_recipe256b.sh`; symm on 8 threads).
- Settings: (L_C 1, R_s 0.5, box 128), (L_C 1.5, R_s 1, box 256), (L_C 1, R_s 2, box 128).
- Floods: mode A, z = -0.1, -0.2.

| L_C | R_s | box | N_pred (lseed 1, 2, 3) at z = -0.1 | mean | expected verdict |
|---|---|---|---|---|---|
| 1 | 0.5 | 128 | 8, 10, 11 | 9.7 | FAIL |
| 1.5 | 1 | 256 | 42, 53, 39 | 44.7 | PASS or PARTIAL |
| 1 | 2 | 128 | 38, 40, 46 | 41.3 | PASS or PARTIAL |

Setting 1 (mean 9.7) falls in the FAIL band only just: 9.7 < 10. Its landscapes are 8, 10 and 11.

The scoring rule is unchanged (results/pm_recipe/SUMMARY_256.md); it is applied at z = -0.1 and -0.2, but these
expectations are stated for each setting as a whole.
