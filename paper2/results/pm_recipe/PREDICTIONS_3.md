# Pre-registered expectations for follow-up 3 (instructor 2026-12-11)

Written, committed and pushed **before any run** of this follow-up: no symm output, flood or score of settings A and B
exists when this file is committed.

**Question:** which reading of the earlier results is right?
- **"R_s >= L_C":** the recipe needs the smoothing scale to be at least the Compton wavelength.
- **"R_s needs >= 2 cells":** the recipe needs the smoothing scale to span at least two grid cells.

The two settings are designed to separate these readings. Both have R_s = 2 cells (cell = box / 256), but they differ
in R_s / L_C.

**Runs:**
- `scripts/pm_recipe256c.sh`: a copy of `scripts/pm_recipe256b.sh` with only the settings and the output directories
  changed (same flags).
- 256^3, lseed 1-3.
- symm on 8 threads, floods one at a time with 5 workers (<= 10 cores).

| setting | L_C | R_s | box | R_s in cells | R_s / L_C |
|---|---|---|---|---|---|
| A | 2 | 2 | 256 | 2 | 1 |
| B | 2 | 1 | 128 | 2 | 0.5 |

**Measure:**
- purity is the mean over lseed 1-3, at z = -0.1 (the epoch of PREDICTIONS_2's rule), as printed by
  `python/walls/recipe_score.py`.
- z = -0.2 is reported too. If it gives a different reading from z = -0.1, that is stated; the decision is made at
  z = -0.1.

**Rule (fixed by the instructor before the runs):**
- **"R_s >= L_C" reading supported:** A purity >= 0.90 **and** B purity < 0.80.
- **"R_s needs >= 2 cells" reading supported:** A purity >= 0.85 **and** B purity >= 0.85.
- **Anything else:** neither reading is supported.

The two readings cannot both be met (B < 0.80 and B >= 0.85 exclude each other).

The verdict rule of SUMMARY_256.md (PASS / PARTIAL / FAIL from purity and share / baseline) is unchanged. It is also
reported for A and B, but the readings are decided on purity alone, as above.
