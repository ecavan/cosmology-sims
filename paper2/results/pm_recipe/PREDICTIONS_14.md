<!-- Redacted copy: machine names, IP addresses and home paths replaced (5 lines). sha256 of the original: bdeadebe260fec3a56b318cfc08b5156fc7eb8808290e419f97c9fd9f2264c5e -->
# Pre-registered rules for follow-up 14 (work-queue item 1, 2026-12-15): is the slope of G_1 against ln(1/amp) equal to one?

Committed and pushed **before any run** (the restore runs included). Every number is reported as a mean ± SE or a median
with quartiles, with n. Nulls are reported plainly. If a rule turns out ambiguous, the stricter reading is applied and
recorded.

## Budget

- Queue budget: pods pod09, pod22 and pod35 (pods pod04 and pod08 run paper 3).
- Hard stop 02:45 UTC on 2026-12-16 for tonight. Items left over resume when new pods are started.
- Item 1 share: about 3 h of the three pods.
- Free disk at the start: 1.6 TB.

## Restore step (the inputs were deleted)

A cleanup at 2026-12-14 04:36 UTC (~/runs_p2/cosmo_delete_*.txt) deleted:
- every glin landscape;
- most density dumps, including the follow-up 10 dumps that run11.setup uses for lambda_0;
- most eps fields.

**Restore:**
- **R1. Landscapes:** python/walls/make_density.py --n 256 --box B --seed l --smooth 0, for box 128 and box 256,
  seeds 4-10, into ~/runs_p2/pm256n/glin. This is the command the earlier drivers used, with a fixed seed.
- **R2. Densities:** the follow-up 10 symm runs of P1a, P3a and P3b are rerun with their exact flags, z list and
  pmsteps (r256j run logs), writing density dumps only (no fields), into ~/runs_p2/pm256n/fu10/<setting>.
  - **Test:** each rerun's per-epoch CSV must match the committed r256j/<setting>/symm_*.csv in every column, to the
    printed precision.
  - The maximum difference is reported.
  - If a landscape fails the test, it is excluded from G_1 and counted, and the item continues.
- run11.setup is pointed at the restored dumps. a_c stays follow-up 11's value (r256k/k_*.csv).

## Runs

**P1a and P3a, amp 1e-8, 1e-4 and 1e-2, seeds 4-10:**
- Fields every 0.002 a_star from a_1 - 0.03 a_star to a_1 + 0.03 a_star (31 epochs).
- a_1 is that run's follow-up 13 first-condensed epoch (r256m g3 for 1e-8/1e-2, r256l g2 for 1e-4).
- E2's last epoch (1.05 a_star) is added as the final output, so the PM schedule (pmsteps 181) is E2's.
- No density dumps; cond_scan links E2's dumps.
- Otherwise the E2 / follow-up 13 flags, with the restored glin.

**P3b, amp 1e-8, seeds 4-10:**
- Fields every 0.01 a_star for a in [0.68, 1.30] a_star.
- pmsteps by the step rule to 1.30 a_star. This schedule differs from E2's, so the density differs slightly from the
  P3b amp 1e-2 / 1e-4 runs. Recorded as a deviation.
- Density dumps every 4 PM steps from 0.16 (cond_scan's delta_rms needs them).

## Measured per run

- **a_1** = the first saved epoch with condensed fraction > 0 (flood_symm.measured, via cond_scan).
- **G_1** = ∫ from a_c to a_1 of sqrt(-lambda_0) d eta: the follow-up 13 code (run13.part_g1 → run12.growth), on the
  restored follow-up 10 density.
- **Statuses** (as follow-up 13):
  - before onset: G_1 = 0, included;
  - left-censored: a_1 = first saved epoch; excluded and counted;
  - right-censored: none by the last epoch; excluded and counted;
  - no onset: excluded and counted.
- **P1b** (all three amps) and **P3b at amp 1e-2 / 1e-4** keep their follow-up 13 G_1 values (0.01 a_star grid).

## Reading

**Fit:** one pooled slope over all landscapes that have an included G_1 at all three amplitudes.
- Settings P1a, P3a, P1b, and P3b if its 1e-8 runs condense.
- G_1(l, amp) = s ln(1/amp) + c_l: a shared s with one intercept per landscape, by least squares (the within-landscape
  estimator).
- ln(1/amp) = 4.605, 9.210 and 18.421.

**Interval:** 95% percentile interval of s from 2000 bootstrap resamples of the landscapes, with replacement, pooled
across settings (numpy default_rng(14)).

**Verdict:**

| verdict | condition |
|---|---|
| "slope one" | the interval contains 1 and excludes both 0.5 and 2 |
| "not slope one" | the interval excludes 1 |
| "unclear" | otherwise |

Fewer than 6 landscapes in the fit makes it "unclear" (stated).

**Also reported (no reading):**
- s per setting, by the same fit;
- per landscape: c_l, its setting, and G_1 at each amplitude;
- censored and other counts per setting and amplitude;
- the fine-grid a_1 against the follow-up 13 coarse a_1.

## Per-site clock (exploratory, labelled; no reading)

- Settings: P1a and P3a fine runs and the P3b amp 1e-8 runs.
- p = the share of all sites with eps < -0.1 and |chi| > 0.5 sqrt(-eps).
- Reported per setting and amplitude, as medians and quartiles (n):
  - a_1^p = the first saved epoch with p > 0;
  - a_0.01^p = the first epoch with p > 0.01.
- No S/P2a agreement test: the S and P2a eps fields were deleted in the cleanup.

## Cuts, if time or disk runs short

1. the per-site clock;
2. P3b amp 1e-8;
3. P3a.

Seeds are never cut. A run does not start with < 50 GB free.

## Outputs

- results/pm_recipe/r256n: small CSVs and logs.
- Fields and dumps in ~/runs_p2/pm256n, outside git.
- SUMMARY_256n.md is pushed in stages:
  1. restore test;
  2. runs and censoring;
  3. G_1 and the reading;
  4. clock.
