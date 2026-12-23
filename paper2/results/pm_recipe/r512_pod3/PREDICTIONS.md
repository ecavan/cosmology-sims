# r512_pod3 predictions: L_C 1, R_s 0.5, box 128, 512^3 (written before any run, 2026-12-11)

Setting: L_C 1, R_s 0.5 Mpc/h, box 128 Mpc/h, n = np = 512 (cell 0.25 Mpc/h, half the 256^3 cell), lseed 1, 2, 3; flags of
`scripts/pm_recipe256b.sh` otherwise (`scripts/pm_recipe512.sh`). Scoring rule unchanged (SUMMARY_256.md): per z, means
over landscapes, PASS purity >= 0.90 and share >= 2x baseline; FAIL purity < 0.75 or share < 1.5x baseline; PARTIAL otherwise.

256^3 mean purity for this setting (SUMMARY_256b.md, r256b/score.md: PARTIAL at both z): **0.8555** (z = -0.1), **0.8550** (z = -0.2).

- **"Grid artefact" reading:** 512^3 mean purity >= 0.90 (at each z).
- **"Physics" reading:** 512^3 mean purity within 0.04 of the 256^3 value at each z (i.e. 0.8555 +- 0.04 at z = -0.1 and 0.8550 +- 0.04 at z = -0.2).
- **Neither:** anything else (e.g. purity rises but stays below 0.90, or falls by more than 0.04).

Which reading held is decided from the mean over the landscapes that finish (n reported); fewer than 3 landscapes is
reported as such, with no verdict by the fixed rule.
