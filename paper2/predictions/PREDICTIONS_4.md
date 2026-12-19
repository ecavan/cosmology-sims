# Pre-registered expectations for follow-up 4 (instructor 2026-12-12)

Written, committed and pushed **before any run** of this follow-up: no symm output, flood or score for lseed 4-10 of
either setting exists when this file is committed.

**Question:** at R_s = L_C, is purity the same for L_C = 1 and L_C = 2?

No new settings, only more realisations. Same pipeline, flags and marks as PREDICTIONS_3.md (256^3, z_star = -0.3,
`--density pm --deconv 2 --cap 30 --pmsteps 211`, dumps from a = 0.6 with K = 4, flood mode A), scored at z = -0.1
and z = -0.2.

| setting | L_C | R_s | box | seeds 1-3 so far (z = -0.1 / -0.2, mean ± SE, n = 3) |
|---|---|---|---|---|
| A | 2 | 2 | 256 | 0.8532 ± 0.0335 / 0.8359 ± 0.0375 (r256c) |
| control | 1 | 1 | 128 | 0.9042 ± 0.0166 / 0.8961 ± 0.0167 (r256) |

**New runs:** landscape seeds (lseed) 4 to 10 for each setting, 7 new per setting, so n = 10 pooled with lseed 1-3.
Script `scripts/pm_recipe256d.sh`; outputs in `results/pm_recipe/r256d/`.

**Marks (fixed now, as before), per setting and z, means over landscapes:**
- PASS: purity >= 0.90 and wall share >= 2x baseline.
- FAIL: purity < 0.75 or share < 1.5x baseline.
- PARTIAL: otherwise.

Each setting is scored twice: on the 7 new seeds alone, and on the pooled 10.

**Readings (fixed now), decided on the 7 new seeds alone at z = -0.1:**
- Let D = control - A (mean purity) and SE_D = sqrt(SE_control^2 + SE_A^2), each SE = sample std / sqrt(7).
- **"same"** if |D| < 2 SE_D. This supports: at R_s = L_C the recipe's purity does not depend on L_C (between 1 and
  2), so what matters is the ratio R_s / L_C.
- **"L_C matters"** otherwise. This supports: R_s = L_C is not enough by itself; the value of L_C (or the cell count
  it implies) changes purity. The sign of D is stated (D > 0: L_C = 2 is worse).
- z = -0.2 is reported too. If it gives a different reading from z = -0.1, that is stated; the decision is made at
  z = -0.1.
- The pooled-10 difference is reported but does not decide the reading (seeds 1-3 were seen before this file).
- The PASS / PARTIAL / FAIL verdicts are reported separately and do not decide the reading.
