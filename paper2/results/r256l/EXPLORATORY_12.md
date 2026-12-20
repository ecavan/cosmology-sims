# Follow-up 12: exploratory additions (labelled; no readings)

Written 2026-12-13 ~20:40 UTC, before these runs. The user asked that idle pods be used for exploration. Nothing here
changes or adds a pre-registered reading of PREDICTIONS_12.md.

## E1. Fine-grid amplitude scan (pods 1 and 2)

**Motivation.**
- Part D's saved epochs are 0.02 a_star apart.
- At that spacing the amp 1e-8 and amp 1e-2 runs condense at the same epoch in 13 of 14 landscapes.
- So the shift with amplitude is below the grid, and D's Delta G criterion cannot see it.

**Runs.**
- C (pod 1) and P2a (pod 2), seeds 4-10, z_star -0.3, amp 1e-8, 1e-4 and 1e-2.
- Otherwise the part D flags, with fields every 0.002 a_star for a in [0.83, 0.95].
- Each run ends at the last of those epochs, with pmsteps by the step rule.
- No floods.

**Reported.**
- Per landscape, a_m(amp) = the first saved epoch with condensed fraction > 0.01. Also the first epoch with any
  condensed piece, and the condensed fraction against a.
- The shifts a_m(1e-8) - a_m(1e-4) and a_m(1e-4) - a_m(1e-2), and the growth
  Delta G = ∫ sqrt(-lambda_0) d eta across each shift.
  - lambda_0 is computed as in part A, on these runs' density grids.
  - Delta G is compared with ln(1e4) = 9.21.

## E2. Growth to the first condensed piece (pod 3, after part A)

**Motivation.** Part A's G, from a_c to a_m (condensed fraction > 0.01), is far above 9.2. Perhaps the first unstable
well condenses at G ~ 9 while most of the volume condenses later.

**Measured.**
- For the fine-grid settings P1a, P1b, P3a, P3b, take a_1 = the first follow-up 10 saved epoch with condensed
  fraction > 0 (any condensed piece; r256j c_scan.csv).
- G_1 = ∫ from a_c to a_1, computed as in part A.
- Reported per landscape and per setting, with the epoch spacing.

## E3, if a pod is still idle: Hubble friction in G

G_H = ∫ (sqrt(H_c^2 - lambda_0) - H_c) d eta, H_c = a'/a (conformal), for the part A landscapes. This shows how much
friction changes G. The expectation is very little, since sqrt(-lambda_0) >> H_c here.

## E2 revised (20:56 UTC, before the new runs)

The first attempt was censored for all 28 landscapes:
- follow-up 10's scans start just after follow-up 9's a_match;
- every landscape already has a few condensed sites there (condensed fraction 1e-7 to 1e-6).

**Runs.**
- P1a, P1b, P3a and P3b, seeds 4-10, amp 1e-4, with the follow-up 9/10 flags.
- Fields every 0.01 a_star for a in [0.68, 1.05] a_star, which starts before every follow-up 11 a_c.
- pmsteps by the step rule to the last epoch.

**Measured.**
- a_1 = the first of these epochs with condensed fraction > 0.
- G_1 = ∫ from a_c to a_1, with a_c and lambda_0 from follow-up 11's runs, as part A.

These are separate PM runs from follow-up 10's (different pmsteps), so their density differs slightly. a_1 is also
reported with the follow-up 10 a_m for comparison.
