<!-- Redacted copy: machine names, IP addresses and home paths replaced (7 lines). sha256 of the original: 29da0a037111ffc4f78c112aaf827243c628984edfc59a493b9535bd636e7ebc -->
# Pre-registered rules for follow-up 10 (instructor 2026-12-13): score the uncondensed settings where they condense

Committed and pushed **before any run or scoring**. Nothing in this file has been computed from a follow-up 10 run.

Settings, seeds and flags are follow-up 9's (PREDICTIONS_9.md): 256^3, n = np = 256, seeds lseed 4-10, --density pm
--deconv 2 --cap 30, the setting's own L_C, R_s, box and z_star, a_init = min(0.4 a_star, 0.3), dumps every 4 PM steps
from a_init. Mean ± SE (sample sd / sqrt(n)) with n everywhere.

| id | L_C | R_s | box | z_star | follow-up 9 z_match | pod |
|---|---|---|---|---|---|---|
| P2b | 2 | 1 | 256 | -0.3 | -0.029 | 1 (pod05) |
| P1a | 1 | 1 | 128 | +0.5 | 0.85 | 2 (pod29) |
| P1b | 1 | 1 | 128 | +1.5 | 1.834 | 3 (pod13) |
| P3b | 2 | 2 | 256 | +1.5 | 1.699 | 3 (pod13) |
| P3a | 2 | 2 | 256 | +0.5 | 0.718 | 4 (pod17, the finished timing pod) |

## Runs

- **Continuing pass 1.** symm has no restart, so "continue to later epochs" is one new symm run per landscape from
  a_init to a_end = 1.5 a_star, with the same flags and pmsteps = round(211 ln(a_end / 0.02) / ln 62.5) (the
  follow-up 9 step rule): z_end 0 (P1a, P3a; 200 steps), 0.667 (P1b, P3b; 174), -0.533 (P2b; 239).
- **Saved epochs.** Fields (--save) at a = k * 0.02 a_star for every k with k * 0.02 a_star above the follow-up 9
  a_match, up to and including 1.5 a_star; z rounded to 3 decimals. Density dumps as in follow-up 9.
- **Condensed fraction** of a landscape at an epoch = the fraction of all sites in the condensed region cm of
  flood_symm.measured() (deep pieces eps < -0.1 with sum chi^2 > 0.25 sum(-eps)). This is cond_frac in part E, where
  control, A and P2a give about 0.39.

## Choosing the scored epoch (per setting)

- The scored epoch is the **first saved epoch whose seed-mean condensed fraction is within 0.03 of 0.39**.
- If the seed-mean never reaches 0.36 by 1.5 a_star, the setting is reported as **"does not condense"**, with its
  maximum seed-mean condensed fraction and the epoch where it occurs. That is a result, not a failure.
- If the seed-mean first reaches 0.36 at an epoch where it is already above 0.42, so that no saved epoch is inside the
  window, the setting is reported as **"overshoot"**. It is flooded and scored at that epoch for reference only, and
  counts as not evaluable.

## Scoring at the chosen epoch

- flood_symm mode A at that epoch, using the new run's fields and density dumps; then chance_baseline.py with 200
  periodic shifts (each component at least 8 L_C).
- Flood workers: 12 per landscape (6 on pod 3, which runs two settings). This changes parallelism only.
- **Validity, as follow-up 7:** a landscape counts if meas_pieces_cond >= 1, meas_domains >= 1, and its skill is
  finite. A setting scored on fewer than 3 valid landscapes is "not evaluable".
- **Per landscape at the scored epoch:** broken fraction (eps < 0), condensed fraction, density rms (smoothed density
  contrast, linear in a between dumps, as domains_n90.py), the minimum of eps, and the volume share with eps < -0.3.
  Also skill, purity, chance purity, validity, and the largest measured and predicted domain shares. Measured domain
  counts are not shown (follow-up 9, F).
- The condensed-fraction scan table (seed mean ± SE at every saved epoch) is reported for every setting.

## References (fixed by the instructor; pooled n = 14)

- **C** = 0.535 ± 0.057; **A** = 0.382 ± 0.047. **P2a** = 0.691 ± 0.051 (reported, not deciding).
- "within 2 SE of Y": |m - Y| < 2 sqrt(SE^2 + SE_Y^2). "at least 2 SE below Y": Y - m >= 2 sqrt(SE^2 + SE_Y^2).

## Readings (fixed now)

- **Ratio at fixed range 2 (P2b against A).**
  - "ratio matters" if P2b is at least 2 SE below A, or P2b does not condense;
  - "no ratio effect" if P2b is within 2 SE of A;
  - otherwise "neither" (reported as such);
  - "not evaluable" if P2b is scored on fewer than 3 valid landscapes, overshoots, or is not finished.
- **Contrast at fixed range 1 (P1a, P1b against C).**
  - "contrast lowers skill" if both are at least 2 SE below C;
  - "no contrast effect" if both are within 2 SE of C;
  - "mixed" otherwise.
- **Contrast at fixed range 2 (P3a, P3b against A).** The same rule against A.
- In the two contrast readings, a setting that is not evaluable (fewer than 3 valid landscapes, overshoot, not
  finished) **or does not condense** makes that reading "not evaluable"; the instructor's rule defines "does not
  condense" as an outcome only for P2b. The setting's own result is reported either way.

## Time and order

- Every setting's chain (symm, scan, flood, chance) starts before 10:30 UTC; nothing new starts after 10:30.
- All five settings start at once on four pods. The order P2b, P1a, P1b, P3a, P3b decides what is dropped if anything
  has to be: P3b shares pod 3 and is dropped first.
- Any flood still running at **12:05 UTC** is stopped; its setting is reported "not finished" (not evaluable).
  Results are copied off by 12:15 UTC; the hard stop is 12:37 UTC.

## Storage

The home directory (~) is a Lustre file system mounted from <ip>, not pod storage. It
survives the pods: ~/runs_p2/pm256d (created 2026-12-12 13:37 UTC by the previous pods) is still there on today's pods. So
fields and density grids stay on it. All CSVs are copied into the repo and off the pods regardless.

## New code (analysis only)

- python/walls/cond_scan.py: condensed fraction, broken fraction, rms, eps minimum and eps < -0.3 share per landscape
  and saved epoch; applies the epoch rule above.
- scripts/pm_recipe256j_pod.sh: the driver. Flood and chance run through pm_recipe256i.sh score mode and
  chance_baseline.py; FLOOD_WORKERS sets the flood workers (default 5, as before).
- symm and flood_symm.py are unchanged since d3bced8.

SUMMARY_256j.md: the scan tables, the chosen epochs or "does not condense", the per-landscape table, means ± SE and n,
and the three readings with every comparison.
