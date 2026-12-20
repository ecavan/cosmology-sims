> Redacted copy: pod names replaced by "pod 1" ... "pod 5"; nothing else changed. Unredacted file: cosmology-research (private), branch pm-gravity, p2-kibble-zurek/results/pm_recipe/PREDICTIONS_19.md, sha256 2240990530d66d2f88cd538f09c78046c27abd6054ec3d710ea9b28e4f479f79.

# Pre-registered rules for follow-up 19: extras approved by Eli on 2026-12-15 ~17:50 UTC

These are labelled extras, run on the paper 2 pods (pod 1, pod 2, pod 3) after or alongside queue items 3 and 4.
- **Hard stop:** 02:45 UTC on 2026-12-16; nothing new starts after 02:15.
- **Priority** (and order of cuts from the end): X1, X2, X3, X4.
- **Committed and pushed before any run of these extras.** Item 3 has no results yet; X3 depends on them only through
  the selection rule fixed here.
- Mean ± SE or median [Q1, Q3], with n. Nulls are reported plainly.
- The queue items' own readings are never changed by these extras.

## X1. Item 2 test B at 192^3 (instead of 128^3, which symm refused)

**Runs:**
- P1b at --n 192 --np 192, box 128 Mpc/h (dx = 0.667 Mpc/h = 0.667 L_C, inside symm's dx <= 0.75 L_C guard).
- L_C 1, R_s 1, z_star 1.5, cap 30, deconv 2.
- Seeds 4-10 (make_density.py --n 192: a different realisation of the same spectrum, so the comparison is unpaired).
- amp 1e-2, 1e-4 and 1e-8.
- The E2 schedule (fields every 0.01 a_star for a in [0.68, 1.05] a_star, pmsteps 155); density dumps from the
  amp 1e-4 run.

**Analysis:**
- run15.part_b128 generalised to n (dx = box / n; operator dx^2 a^2 mu^2 = (2/3)^2 a^2 / 2); the existing _check
  covers the generalisation.
- a_c by run11.onset; G_1 by run12.growth.
- c_l = mean over amps of (G_1 - 0.947 ln(1/amp)), over landscapes with all three amps included.

**Shift:**
- Δc = mean c(256^3 P1b, follow-up 14's c_l) - mean c(192^3), with SE = sqrt(SE_256^2 + SE_192^2).
- The hypothesis predicts 0.5 ln((256/192)^3) = 0.432.

**Reading (same form as PREDICTIONS_15):**

| verdict | condition |
|---|---|
| "supported" | \|Δc - 0.432\| < 2 SE and \|Δc\| > 2 SE |
| "not supported" | otherwise |

If symm needs any other change at n = 192, X1 stops and the reason is recorded.

## X2. Item 4: the other judgement calls (labelled extras; item 4's reading stays the literal one)

On item 4's regenerated landscapes (seeds 4-10, six settings), scored exactly like item 4 (run17). Each variant
changes one call from the literal reading:

| variant | change |
|---|---|
| X2a (J2) | ball of **diameter** L_C: radius 1 cell (7 cells) |
| X2b (J3) | the **ball mean** of eps < 0 over the radius-L_C ball (33 cells), not every cell |
| X2c (J1/J2) | eps **Gaussian-smoothed** with sigma = L_C (periodic FFT), then smoothed eps < 0 pointwise |

**Per variant and setting:** flood minus variant, paired, mean ± SE (n), and the classes as item 4 ("flood better" /
"variant better" / "no difference" at 2 SE).

## X3. Item 3: more seeds, for borderline settings

**Selection (fixed now, before item 3's results):** a setting is borderline if, on either comparison (same-site or
full-coverage), its paired mean difference (mode - flood) at n = 20 is > 0 and between 1 SE (inclusive) and 2 SE
(exclusive).

**For each borderline setting:**
- seeds 31-50 (n = 20), same recipe as item 3 (pm_recipe256p_v2.sh);
- reported separately and never pooled with seeds 4-10 or 11-30;
- item 3's per-setting rule is applied to the new set alone and reported as "mode beats flood" or not, per
  comparison.

No overall verdict is formed from X3. If no setting is borderline, X3 is not run.

## X4. Item 1: P1b and P3b on the fine grid (all four settings on the same grid)

**Restore:** P1b's follow-up 10 density (the 7 runs; pm_restore256n.sh P1b), with the same byte-for-byte CSV test as R2.

**Fine runs** (pm_recipe256n.sh, as P1a/P3a):
- P1b amp 1e-2, 1e-4 and 1e-8, and P3b amp 1e-2 and 1e-4;
- fields every 0.002 a_star within ±0.03 a_star of each run's follow-up 13 (or E2) a_1, plus E2's last epoch.

**P3b amp 1e-8:** fields every 0.002 a_star within ±0.03 a_star of its follow-up 14 a_1, on follow-up 14's P3b
schedule (end 1.30 a_star, pmsteps 166).

**G_1:** as follow-up 14 (restored follow-up 10 density).

**Fit:** the follow-up 14 pooled fit, rerun on the all-fine data (28 landscapes if none is censored).
- Reported: s with its 95% interval, and the verdict under PREDICTIONS_14's rule, labelled "all-fine-grid extra".
- Follow-up 14's reading ("slope one", s = 0.947 [0.783, 1.094]) stands as pre-registered either way. If the extra
  disagrees, that is reported as a disagreement.

## Outputs

- r256s: small files. Fields and dumps in ~/pm256s.
- SUMMARY_256s.md is pushed in stages (X1, X2, X3, X4).
