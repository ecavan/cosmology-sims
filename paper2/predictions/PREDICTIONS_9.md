# Pre-registered rules for follow-up 9 (instructor 2026-12-13): contrast, range or ratio?

Committed and pushed **before any field run or scoring**. Nothing in this file has been computed from a follow-up 9
run.

All runs are 256^3, n = np = 256, seeds lseed 4-10, --density pm --deconv 2 --cap 30, symm 8 threads, flood mode A with
5 workers. These are the r256d/f/g flags, except z_star, the output epochs and the dump start given below.

Every number is mean ± SE (sample sd / sqrt(n)) with n.

## Settings

dx = box / 256 = L_C / 2 in every setting, so the lattice resolution in L_C units is the same everywhere.

| id | pod | L_C | R_s | box | z_star | R_s / L_C | driver it tests |
|---|---|---|---|---|---|---|---|
| P1a | 1 | 1 | 1 | 128 | +0.5 | 1 | contrast (control's range and ratio, breaking earlier) |
| P1b | 1 | 1 | 1 | 128 | +1.5 | 1 | contrast |
| P2a | 2 | 1 | 2 | 128 | -0.3 | 2 | ratio (control's range) |
| P2b | 2 | 2 | 1 | 256 | -0.3 | 0.5 | ratio (A's range) |
| P3a | 3 | 2 | 2 | 256 | +0.5 | 1 | contrast at A's range |
| P3b | 3 | 2 | 2 | 256 | +1.5 | 1 | contrast at A's range |
| C+ | 3, if time | 1 | 1 | 128 | -0.3 | 1 | control, seeds 11-17 (reference, not deciding) |
| A+ | 3, if time | 2 | 2 | 256 | -0.3 | 1 | A, seeds 11-17 (reference, not deciding) |

## Matching the breaking state

The target is a seed-mean broken fraction of **0.4467**, with a tolerance of 0.03.

**Pass 1 (density grids only).**
- symm runs to a_end = 1.15 a_star, with z_end rounded to 3 decimals:
  - z_star +0.5: output z = 0.304;
  - z_star +1.5: output z = 1.174;
  - z_star -0.3: output z = -0.391.
- PM steps keep the step size of the 211-step runs: pmsteps = round(211 ln(a_end / 0.02) / ln 62.5).
- --dumpdens with --dumpfrom = a_init = min(0.4 a_star, 0.3), the field's start, and --dumpevery 4. No fields are saved.

**First-grid check.**
- Report the broken fraction (eps < 0) at each landscape's first grid.
- **A setting whose seed-mean broken fraction at the first grid exceeds 1% is stopped** and reported as stopped.

**a_match.**
- Bisection on the seed-mean grid broken fraction, as in match_breaking.py, with the setting's own a_star.
- z_match = 1/a_match - 1, rounded to 3 decimals.
- If the seed-mean at a_end is below 0.4467, pass 1 is repeated once to 1.5 a_star (z = 0, 0.667 and -0.533 for z_star +0.5, +1.5 and -0.3). If it is still below, the setting is
  reported as not matched.

**Pass 2 (scored run).**
- symm runs to z_match, with --save fields and the same dumps.
- Outputs: the standard z = 0.25, 0.1, 0, -0.1 that lie before z_match, then z_match.
- pmsteps follows the same rule as pass 1.
- flood_symm at z_match only.
- chance_baseline.py: 200 periodic shifts, each component at least 8 L_C, as in follow-up 6.

**C+ and A+.**
- One pass straight to follow-up 7's epochs: control z = -0.013 (200 steps), A z = -0.117 (206 steps), dumps from a = 0.3.
- Their broken fraction is reported against the tolerance.

**Tolerance and validity.**
- **Tolerance:** the seed-mean flood-CSV broken fraction at z_match must lie within 0.03 of 0.4467. A setting outside it
  is reported, flagged, and does not count.
- **Validity, as follow-up 7:** a landscape counts if meas_pieces_cond >= 1, meas_domains >= 1, and its skill is finite.
  A setting with fewer than 3 valid landscapes is "not scored".

**Density rms of a setting.** The rms of the smoothed density contrast (grid - 1) at z_match, from the pass-2 run's own
grids, linear in a, as domains_n90.py. x = mean over valid landscapes of ln(rms).

## Reference values (fixed by the instructor; follow-up 7, n = 7 each)

- **control C** = 0.602 ± 0.080; **A** = 0.286 ± 0.070.
- **B-line:** skill = 0.1873 + 0.3419 x, where x = ln(rms).
  - This is the follow-up 8 fit over 27 landscapes: x̄ = 0.7590, Sxx = 10.8899, residual s = 0.19598.
  - Its standard error at x is SE_line(x) = 0.19598 sqrt(1/27 + (x - 0.7590)^2 / 10.8899).
- C+ and A+ (pooled n = 14) are reported next to C and A, but **the readings use the fixed values above**.

**Comparisons.** m is a setting's mean skill of valid landscapes, with SE.
- "within 2 SE of Y": |m - Y| < 2 sqrt(SE^2 + SE_Y^2).
- "at least 2 SE below Y": Y - m >= 2 sqrt(SE^2 + SE_Y^2).
- "at least 2 SE above": the same, with the sign reversed.
- "below control": m < 0.602 (point estimate, as worded).

## Readings (fixed now) and the settings that decide each

- **"contrast drives"** needs all three:
  - P1a is within 2 SE of the B-line at its x AND at least 2 SE below C;
  - P1b, the same;
  - P2a is below control.
- **"range drives"** needs:
  - P1a, P1b and P2a each within 2 SE of C;
  - P2b, P3a and P3b each within 2 SE of A.
- **"ratio drives"** needs:
  - P2a at least 2 SE above P2b;
  - P1a and P1b each within 2 SE of C;
  - P3a and P3b each within 2 SE of A.

**Combining.**
- Exactly one reading met → that reading.
- "range" and "ratio" can both be met (P2a ≈ C and P2b ≈ A with C - A about 2.8 SE_D). Two met → **"not separated"**,
  naming both.
- None met → **"mixed"**, with the full table of every comparison.
- A deciding setting that is stopped, unmatched, outside tolerance or not scored makes every reading that needs it
  "not evaluable". If no reading is met and one is not evaluable, the outcome is "mixed (incomplete)", with the reason.
- P3a and P3b do not enter "contrast drives". They are reported against the B-line and A in the same way.

## E. Basin-sign walls (every landscape-epoch with a saved field and flood cache: r256d/e/f/g and the new runs)

**Signs and the predicted wall set.**
- Each predicted basin (flood label) gets the majority measured sign of its settled condensed sites in the deep region,
  as in the purity of flood_symm.compare(). A basin with no such site has no sign.
- **Predicted wall set P:** sites of the deep region that have a face neighbour (periodic) in a different basin, where
  both basins have signs and the signs are opposite.
- **Measured walls:** condensed sign-change links, as in compare() (wall_near). A link sits at its lower site.

**Shares.**
- **share_m:** fraction of measured wall links within 3 sites of P (P dilated by 3, periodic).
- **share_p:** fraction of P ∩ condensed region with a measured-wall site (either end of a link) within 3 sites.

**Baseline.**
- The same two shares with the basin map rolled by 50 periodic offsets (each component at least 8 L_C, as
  chance_baseline). Majority signs are recomputed after each shift.
- Reported: baseline mean and sd, share / baseline, and z = (share - baseline) / sd. Per landscape, and per setting and
  epoch as mean ± SE.
- 50 shifts (not 200) keeps E inside the budget. This is descriptive; no reading.

## F

Measured domain counts are dropped from every table. The largest measured and largest predicted domain shares are kept
(as domains_n90.py).

## Analysis code changes (no physics code)

chance_baseline.py, match_breaking.py and domains_n90.py hard-code z_star = -0.3 in file tags. They get an optional
z_star argument or environment variable, defaulting to -0.3, so old outputs reproduce. New basin_walls.py for E.
symm and flood_symm.py are unchanged.

## Summary

SUMMARY_256i.md contains:
- the per-landscape table;
- means ± SE and n per setting;
- the reading with every comparison;
- skill against rms, against L_C and against R_s / L_C, as tables;
- E per setting.
