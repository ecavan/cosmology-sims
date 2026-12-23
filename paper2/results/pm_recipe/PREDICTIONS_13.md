<!-- Redacted copy: machine names, IP addresses and home paths replaced (4 lines). sha256 of the original: 35bcc6a121c2a2c36908ad0081871d326a4d704c42b85a1497f5148f31309fd5 -->
# Pre-registered rules for follow-up 13 (instructor 2026-12-14): does the seed amplitude set the time of first condensation?

Committed and pushed **before any run**. Every number is reported as a mean ± SE (sample sd / sqrt(n)) or a median with
quartiles, with n. Nulls are reported plainly.

## Pods, time and size

| pod | runs |
|---|---|
| 1, pod12 | P1b |
| 2, ...-pod10 | P3b |
| 3, ...-pod28 | P3a, then P1a |

**Hard limit:** all pod work finished and pushed by 04:15 UTC. Nothing new starts after 03:45 UTC (scripts check).

**Timing, from the follow-up 12 E2 logs (run_log_E2_*.txt):**
- 28 concurrent symm runs at 3 threads each, on one 96-core pod, took 1430-2110 s wall (24-35 min).
- G_1 solves (run12 A1) took up to 2320 s per landscape at 14 parallel jobs.

**Plan:**

| step | per pod | estimate | due by |
|---|---|---|---|
| symm | 14 runs (pods 1, 2) or 28 runs (pod 3), 3 threads each | about 35 min | |
| G_1 | 14-28 landscapes | about 40 min | |
| all work | | | about 02:30 UTC |

Margin to 04:15 is about 1.7 h. No scope is cut.

**Disk:** the shared home has 255 GB free; an E2 run set was 36 GB (fields 21 GB, density dumps 16 GB).
- The density does not depend on amp (the field does not act on the PM particles), and the new runs use E2's exact
  flags and pmsteps.
- So the new runs write no density dumps. cond_scan reads E2's dumps through a symlink (only for its delta_rms column).
- New fields: 8 sets × about 21 GB = about 168 GB.
- A symm run does not start if less than 30 GB is free.

**If time runs short, cuts in this order:**
1. the exploratory second clock;
2. P1a;
3. P3a.

Settings are dropped from the end, never seeds.

## Runs

- **Settings:** P1b, P3b, P3a, P1a (follow-up 10 settings), seeds 4-10.
- **Amplitudes:** amp 1e-8 and amp 1e-2.
- **Same setup as E2 (scripts/pm_recipe256l_E2.sh):**
  - --density pm --deconv 2 --cap 30 --noise 0, the same glin landscapes, --threads 3;
  - fields every 0.01 a_star for a in [0.68, 1.05] a_star;
  - pmsteps by the step rule to the last epoch (P1a/P3a 181, P1b/P3b 155).
- **Amp 1e-4:** the existing E2 runs and r256l/g2_*.csv, not rerun.
- --noise 0 gives the same initial random pattern at every amplitude, only scaled. So the three amplitudes are paired by
  seed.
- **Scan:** python/walls/cond_scan.py on each run set, giving the condensed fraction (flood_symm.measured) per saved epoch.

## Measured per run

- **a_1** = the first saved epoch with condensed fraction > 0 (any condensed site).
- **G_1** = ∫ from eta(a_c) to eta(a_1) of sqrt(-lambda_0) d eta, computed exactly as run12 part A1 (the g2 values):
  - same solver (linstab.lowest), operator, density (run11.setup, the follow-up 10/11 runs);
  - a_c from r256k/k_*.csv;
  - midpoint refinement and the (2/3) first interval as PREDICTIONS_12 A.
- **Before onset:** if a_1 <= a_c then G_1 = 0 (as g2), the run is included, and the number of such runs is reported.
- **Left-censored:** a_1 is the first saved epoch (0.68 a_star), so the first condensed site came before the first saved
  field. Excluded and counted.
  - Since 0.68 a_star < a_c in every landscape (follow-up 12), such a run would have G_1 = 0. A secondary median with
    them set to 0 is reported with no reading.
- **Right-censored:** no condensed site by 1.05 a_star. Excluded and counted.
- **No onset:** follow-up 11 gave no a_c. Excluded and counted. For P1a seed 7 (the follow-up 11 censored landscape),
  g2 has an a_c, so it is used as in g2.

## Reading

**Slope, per setting:**
- At each amplitude, the median G_1 over the included runs. ln(1/amp) = 4.605 (1e-2), 9.210 (1e-4), 18.421 (1e-8).
- s = the ordinary least-squares slope of the median G_1 against ln(1/amp).
- An amplitude with fewer than 3 included runs is left out. With fewer than 2 amplitudes left, the setting is
  "not evaluable" and counts for no category.

**Bootstrap SE:**
- 2000 resamples of the 7 seeds with replacement (numpy default_rng(13)).
- The same seeds are drawn at every amplitude, keeping the pairing.
- Medians over the included runs in the resample, then the slope over the amplitudes used for the point estimate.
- A resample is skipped if one of those amplitudes has no included run.
- SE = sd of the slopes. The SE is reported; the reading uses the point estimate s.

**Categories, over the settings run:**

| category | condition |
|---|---|
| "linear growth as computed" | s in [0.8, 1.2] in at least 3 settings |
| "rate is half" | s in [1.6, 2.4] in at least 3 |
| "not seed-limited" | \|s\| < 0.3 in at least 3 |
| "unclear" | otherwise, including fewer than 3 settings run or evaluable |

Also reported per setting: the median and quartiles of G_1 at each amplitude, the median a_1 / a_star, and the counts of
censored, before-onset and no-onset runs.

## Second clock (exploratory, labelled; no reading)

**Per-site condensed fraction p_f** = the share of all sites with eps < 0 and |chi| > f sqrt(-eps), for f = 0.25, 0.5
and 0.75. chi is read from the saved int8 fields (resolution 0.01).

**Test first, on S and P2a at a_m:**
- Fields and a_m from follow-up 11 (run11.setup, r256k/k_*.csv), seeds with an a_m.
- Per landscape, d = p_f - (the flood_symm.measured condensed fraction).
- f passes if |mean d| < 2 SE(d) on both S and P2a.

**Then, for each f that passes,** on all runs of this follow-up and the E2 amp 1e-4 runs:
- a_1^f = the first saved epoch with p_f > 0;
- a_0.01^f = the first with p_f > 0.01.

These are reported as medians and quartiles per setting and amplitude. An f that fails is reported with its test numbers
only.

## Also reported, no reading

The field equation the PM code integrates (kz3d/src/cosmo.rs, as used by symm_dump), written out, and whether it has a
friction term that G leaves out.

## Outputs

- results/pm_recipe/r256m: small CSVs and logs.
- Fields in ~/runs_p2/pm256m (outside git).
- SUMMARY_256m.md is pushed in stages:
  1. runs and censoring;
  2. G_1 and the reading;
  3. second clock;
  4. field equation.
- Then stop.
