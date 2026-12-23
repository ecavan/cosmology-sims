# r512_pod4 predictions: L_C 1, R_s 1, box 128, 512^3 (written before any run, 2026-12-11)

Setting: L_C 1, R_s 1 Mpc/h, box 128 Mpc/h, n = np = 512 (cell 0.25 Mpc/h, half the 256^3 cell), lseed 1, 2, 3; flags of
`scripts/pm_recipe256b.sh` otherwise (`scripts/pm_recipe512.sh`). Scoring rule unchanged (SUMMARY_256.md): per z, means
over landscapes, PASS purity >= 0.90 and share >= 2x baseline; FAIL purity < 0.75 or share < 1.5x baseline; PARTIAL otherwise.

256^3 mean purity for this setting (SUMMARY_256.md, r256/score.md: PASS at z = -0.1, PARTIAL at z = -0.2): **0.9042** (z = -0.1), **0.8961** (z = -0.2).

- **Control expectation:** 512^3 mean purity >= 0.90 at each z. Below 0.85 at either z means the 512^3 pipeline itself is suspect, and the pods 1-3 results are then not read for the grid-artefact question.
- Note, written before any run: the 256^3 control was 0.9042 (z = -0.1) and 0.8961 (z = -0.2), i.e. just below 0.90 at z = -0.2, so a 512^3 value near 0.90 at z = -0.2 is not by itself a failure of the control; the 0.85 line is the alarm.

Which reading held is decided from the mean over the landscapes that finish (n reported); fewer than 3 landscapes is
reported as such, with no verdict by the fixed rule.
