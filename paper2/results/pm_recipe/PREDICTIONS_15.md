<!-- Redacted copy: machine names, IP addresses and home paths replaced (1 lines). sha256 of the original: 00681884fb51fe032bf5bc3b046e85935a32715faa30261e5aa16b69e5ced187 -->
# Pre-registered rules for follow-up 15 (work-queue item 2, 2026-12-15): what sets the intercept c?

Committed and pushed **before any run** of this item, and before follow-up 14's G_1 values exist. Every number is
reported as a mean ± SE or a median with quartiles, with n. Nulls are reported plainly. Where a rule is ambiguous, the
stricter reading is applied and recorded.

## Hypothesis

c = 0.5 ln(M) + const, where M is the number of cells in the first condensed piece, because the seed is white noise
per cell.

## Test A (no new field physics; inputs regenerated)

**Landscapes:** those in follow-up 14's pooled fit, with c_l from that fit, as reported in SUMMARY_256n. That is,
P1a, P3a, P1b, and P3b if it entered.

**M:**
- Per run (landscape and amplitude), M = the cell count of the largest connected piece (periodic, 6-neighbour) of the
  condensed set cm (flood_symm.measured) at that run's a_1.
- If more than one piece is condensed at a_1, the largest is taken and the count is reported. This is the stricter
  reading of "the first condensed piece".
- M_l = the median of the three amplitudes' M.

**Fields needed:**
- The follow-up 14 fine runs (P1a, P3a; P3b amp 1e-8) have eps and chi at a_1.
- The follow-up 13 eps fields for P1b (all amps) and P3b (amp 1e-2, 1e-4) were deleted in the 2026-12-14 cleanup.
  These runs are regenerated with their exact follow-up 13 flags and pmsteps (E2 schedule), saving fields only at
  their a_1 and the run's last epoch.
- The regenerated chi at a_1 must equal the surviving follow-up 13 chi file byte for byte. The count of matches is
  reported. A run that fails is excluded from M and counted.

**Fit:**
- c_l = b × 0.5 ln(M_l) + const, ordinary least squares across landscapes.
- 95% percentile interval of b from 2000 bootstrap resamples of landscapes (numpy default_rng(15)).

**Verdict:**

| verdict | condition |
|---|---|
| "supported" | the interval contains 1 and excludes 0 |
| "not supported" | otherwise |

Fewer than 6 landscapes also gives "not supported", and this is stated.

## Test B (P1b at 128^3)

**Runs:**
- P1b at n = 128 (--n 128 --np 128): same box (128 Mpc/h), L_C 1, R_s 1, z_star 1.5, cap 30, deconv 2.
- Seeds 4-10, amp 1e-2, 1e-4 and 1e-8.
- The E2 output schedule (fields every 0.01 a_star for a in [0.68, 1.05] a_star, pmsteps 155), with density dumps.

**What changes with n (recorded, not judged):**
1. make_density.py draws its white noise in real space on n^3 cells, so seed l at n = 128 is a different realisation
   of the same spectrum. The landscapes are therefore **not** the 256^3 ones. The comparison is unpaired: the
   difference of mean c over the 7 landscapes at each n.
2. dx = 1 Mpc/h = L_C, so the eigen-operator uses dx^2 a^2 mu^2 = a^2 / 2, not a^2 / 8.
3. The analysis code assumes N = 256. It is generalised to take n, with a test that the n = 256 results are unchanged
   (the linstab selftest at both n and one follow-up 13 G_1 reproduced).
4. a_c at 128^3 comes from the follow-up 11 onset procedure (run11.onset) on the 128^3 density, with the follow-up 11
   rules.

Items 1 and 2 are consequences of n alone, so the test runs. Items 3 and 4 are analysis code, not run parameters.

**Measured at 128^3:**
- a_1, G_1 and statuses, as in follow-up 13.
- c_l from a fit with s fixed at follow-up 14's pooled s: c_l = mean over amps of (G_1 - s ln(1/amp)), over landscapes
  with all three amps included.

**Shift:** Δc = mean c(256^3, P1b) - mean c(128^3, P1b), with SE = sqrt(SE_256^2 + SE_128^2).
- The 256^3 values are the follow-up 13 P1b G_1, refitted the same way with the same s.
- The prediction is Δc = 0.5 ln 8 = 1.04.

**Verdict:**

| verdict | condition |
|---|---|
| "supported" | \|Δc - 1.04\| < 2 SE and \|Δc\| > 2 SE |
| "not supported" | otherwise |

**Stop rule:** the test is stopped and the reason recorded if:
- the 128^3 run needs any other flag change; or
- symm refuses n = 128 (the CFL limit dt < dx / sqrt 3 holds, since dt = 0.4 dx).

## Cuts, if time or disk runs short

1. Test B;
2. the P3b part of Test A.

Seeds are never cut.

## Outputs

- r256o: small files. Fields and dumps in ~/runs_p2/pm256o.
- SUMMARY_256o.md is pushed in stages: Test A, then Test B.
