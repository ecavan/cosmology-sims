# Pre-registered rules for follow-up 8 (instructor 2026-12-12): analysis only, from existing outputs

Committed and pushed **before any new number is computed**. That covers the density rms at the r256e epochs, both
slopes, every domain-size statistic and the N90 values. Part A uses only skill values that are already in the chance
CSVs committed with follow-ups 6 and 7. No simulation is run.

Every number is mean ± SE (sample sd / sqrt(n)) with n. Validity is as in PREDICTIONS_7:
- a landscape counts at an epoch if meas_pieces_cond >= 1, meas_domains >= 1, and its skill is finite.

## A. Is skill set when a region breaks, or does it follow the current contrast?

**Data:** control (L_C = R_s = 1, box 128) and A (L_C = R_s = 2, box 256), lseed 4-10.
- **Epochs used for the slope:**
  - r256e at z = -0.1, -0.2, -0.3, -0.4 (one run per landscape, 226 steps);
  - r256g at the matched epoch: control z = -0.013 (200 steps), A z = -0.117 (206 steps).
- **Epochs tabulated only:** r256d z = -0.1, -0.2. These are earlier runs of the same landscapes at different step
  positions. They are left out of the slope, so no epoch is counted twice.
- **Skill, purity and chance purity:** taken unchanged from
  - r256f/chance_{control,A}_r256e.csv and chance_{control,A}_r256d.csv;
  - r256g/chance_{control,A}.csv.
- **Broken fraction:** from the flood CSVs.
- **Density rms at an epoch:** rms of delta = grid - 1 of the smoothed density grid (--dumpdens), linear in a between
  grids, as `match_breaking.stats_at`. Each run uses its own grids at its own output a.

**Within-scale slope**, from paired differences inside each landscape:
- For each landscape, b_i is the least-squares slope of skill on ln(rms) over its valid epochs. It needs at least 3 of
  the 5. b_i depends only on differences between epochs of that landscape.
- The within-scale slope W is the mean of b_i over landscapes; SE_W = sd(b_i) / sqrt(n).
- Reported alongside, but not deciding: the mean slope from consecutive epoch pairs,
  (skill_j+1 - skill_j) / (ln rms_j+1 - ln rms_j).

**Between-scale slope B:**
- Least-squares slope of skill on ln(delta rms) over every valid landscape at matched breaking:
  - S z = 0.1, control z = -0.013, A z = -0.117, L z = -0.2;
  - skill from SUMMARY_256g, delta rms from r256g/m_landscape.csv;
  - 27 points: S n = 6, the others n = 7.
- SE_B is the ordinary least-squares standard error.
- The slope through the 4 scale means is reported but does not decide.

**Readings (fixed now),** decided separately for control and for A, with D = W - B and SE_D = sqrt(SE_W^2 + SE_B^2):
- **"follows current contrast":** W >= 2 SE_W, i.e. skill rises with rms, **and** |D| < 2 SE_D.
- **"set at breaking":** |W| < 2 SE_W **and** D <= -2 SE_D.
- **"unresolved":** any other outcome.
- **Overall:** if the two scales give the same reading, that is the overall reading. Otherwise it is "differs by
  scale", and both are stated.
- Fewer than 3 landscapes with a slope at a scale makes that scale "not scored".

## B. Domain counts that mean something

**Data:** every landscape with saved fields and a cached prediction:
- r256d (control, A; z = -0.1, -0.2);
- r256e (control, A; z = -0.1 ... -0.4);
- r256f (S, L; z = -0.1, -0.2; S also z = 0.1);
- r256g (control z = -0.013, A z = -0.117).

**Definitions:**
- **Measured domains:** same-sign components of the condensed region with at least 8 sites (flood_symm.measured,
  i.e. symm's domains_condensed).
- **Predicted domains:** flood labels (the cached dom_*.npy) restricted to the same condensed region, at least 8 sites,
  as in domvol.py. This differs from pred_domains in the flood CSV, which counts labels over the deep region; that
  column is tabulated too.
- **N90 of a kind:** the smallest number of that kind's largest domains whose volume is at least 90% of the total volume
  of that kind's domains. Each kind's coverage of the condensed volume is reported.
- **Small-domain share:** the share of measured domains (by count) with volume < (2 L_C)^3. dx = L_C / 2 at every
  scale, so that is < 64 sites. The share of measured-domain volume they hold is reported too, and the same quantities
  for predicted domains.
- **Size distribution:** counts and volume share in factor-2 volume bins from 8 sites, per landscape, epoch and kind
  (CSV).
- **Ratio:** r = N90_measured / N90_predicted per landscape, averaged over valid landscapes. The mean ± SE of each N90
  is also given.

**Reading per scale (fixed now):**
- "counts agree" if |mean r - 1| < 2 SE(r); "disagree" otherwise.
- It is decided at matched breaking: S z = 0.1, control -0.013, A -0.117, L -0.2.
- Every other epoch is reported with the same rule and decides nothing.
- Fewer than 3 valid landscapes makes it "not scored".

## C. Paper table and the list of readings

**Per scale at matched breaking:**
- n;
- skill, purity, chance purity (SUMMARY_256g);
- wall share over baseline: mean wall_near_r3 / mean base_r3 from the flood CSVs, the ratio of means as in earlier
  summaries;
- N90 measured and predicted (part B);
- delta rms and skewness (m_landscape.csv).

**Readings list:** every pre-registered reading from follow-ups 3 to 8, each with its outcome, including the ones
against the hypothesis.

## D. Pod-1 REPORT_TIMING.md

State where a copy of cosmology-sims paper/REPORT_TIMING.md from the pod-1 timing run exists (pod NFS, local copy, or
paste), or that it is lost.

## Time

The pods shut down at about 01:32 UTC. Parts A (rms) and B need the pod disk.
- Anything not finished by 01:20 UTC is reported as not computed. No number is estimated in its place.
- Outputs are copied back after each part.
