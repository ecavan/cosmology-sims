<!-- Redacted copy: machine names, IP addresses and home paths replaced (2 lines). sha256 of the original: 9bc7e819c704877304a9427fa433739567ee4a49a98d3236765ce201dad39cbc -->
# Pre-registered expectations for follow-up 7 (instructor 2026-12-12): the scale scan at matched breaking

Written, committed and pushed **before any field run or scoring** at the matched epochs. When this file is committed,
only step 1 (landscape-only, from existing density grids) has run.

Scales, all 256^3, z_star = -0.3, dx = L_C / 2, seeds lseed 4-10:

| scale | L_C = R_s | box (Mpc/h) |
|---|---|---|
| S | 0.5 | 64 |
| control | 1 | 128 |
| A | 2 | 256 |
| L | 4 | 512 |

Every number is mean ± SE (sample sd / sqrt(n)) with n. A difference of two scales has SE_D = sqrt(SE_1^2 + SE_2^2);
the scales use different boxes, so they are independent.

## Step 1 result (landscape only): the target and the four a_match values

**Script and inputs:** `python/walls/match_breaking.py`, outputs in `r256g/m_*.csv`.
- Broken fraction = fraction of sites with eps < 0, using `flood_symm.DensityDumps.eps` on the existing --dumpdens
  grids (r256f for S and L, r256d for control and A; all 211-step runs).
- **Check:** at the last grid, a = 1.25 (z = -0.2), the seed-mean grid values equal the symm-reported broken fractions:
  S 0.7722, control 0.6974, A 0.5905, L 0.4467.

**The target is not 0.57.**
- The existing L grids end at z = -0.2, because the r256f L runs stopped there. There, L's seed-mean broken fraction
  is 0.4467 ± 0.0008 (n = 7), below 0.57.
- Whether L would reach 0.57 by z = -0.4 cannot be known without a new field run, and step 1 allows none.
- So, by the fallback in the instructions, the target is **the highest broken fraction all four scales reach on
  existing grids: 0.4467** (L at its last grid).
- At this target, control is no longer at z = -0.1 (its broken fraction there is 0.5693), so **control needs a new run
  and is not reused.**

| scale | a_match (solved) | z_match (solved) | **z scored** | pmsteps | how |
|---|---|---|---|---|---|
| S | 0.90948 | +0.0995 | **0.1** | (existing run) | flood only, on the existing r256f S fields and grids at z = 0.1 (a saved output of the same 211-step runs; grid broken fraction there about 0.445) |
| control | 1.01356 | -0.0134 | **-0.013** | 200 | new symm + flood, ~/runs_p2/pm256g |
| A | 1.13221 | -0.1168 | **-0.117** | 206 | new symm + flood, ~/runs_p2/pm256g |
| L | 1.25 | -0.2 | **-0.2** | (existing) | existing r256f flood and chance scores at z = -0.2 reused, no run |

- **pmsteps** keeps the 211-to-z=-0.2 step size (log-spaced from a = 0.02 to the last output): 211 ln(a/0.02) / ln(62.5),
  rounded.
- **Tolerance:** at the scored epoch, the seed-mean broken fraction reported by the flood CSV must lie within 0.03 of
  0.4467. A scale outside it is still reported, but flagged and kept out of the reading.

**Per landscape at a_match** (r256g/m_landscape.csv, means here, n = 7 each). These quantities come from the density
grid that the field sees (smoothed at R_s), as 1 + delta.

| scale | broken fraction | delta rms | delta skewness | broken at the first grid (a = 0.63) |
|---|---|---|---|---|
| S | 0.4467 ± 0.0041 | 5.29 ± 0.23 | 43.9 ± 4.5 | 0.0225 ± 0.0006 |
| control | 0.4467 ± 0.0026 | 2.99 ± 0.07 | 23.4 ± 1.7 | 0.0020 ± 0.0001 |
| A | 0.4467 ± 0.0016 | 1.658 ± 0.014 | 10.36 ± 0.37 | 0.0000 ± 0.0000 |
| L | 0.4467 ± 0.0008 | 0.925 ± 0.002 | 4.50 ± 0.07 | 0.0000 ± 0.0000 |

## Validity (fixed now)

**Valid landscape:** a landscape counts at its scored epoch only if its field has condensed, defined from the flood CSV
columns the pipeline already writes:
- **meas_pieces_cond >= 1:** at least one deep piece (eps < -0.1, >= 8 sites) passes symm's condensation test,
  sum chi^2 > 0.25 sum(-eps);
- **meas_domains >= 1:** at least one sign domain of >= 8 sites in the condensed region.

For L at z = -0.1 in follow-up 6, both were 0 in all 7 landscapes.

**Undefined skill:** skill is undefined when purity_chance = 1 (one sign covers the condensed region; S lseed 7 in
follow-up 6). Such a landscape stays in raw purity and is left out of the skill means. The n of each mean is stated.

## Readings (fixed now), on skill of valid landscapes; raw purity reported alongside

Skill is computed as in follow-up 6 (`chance_baseline.py`, 200 shifts, each component >= 8 L_C).
- **"scale effect survives matching"** if mean skill falls at each step, S > control > A > L, and
  skill(S) - skill(L) >= 2 SE_D.
- **"breaking state explains it"** if every pairwise difference of mean skill (6 pairs) is < 2 SE_D in absolute
  value.
- **"mixed"** otherwise, with the table of all pairwise differences.
- A scale outside the tolerance, or with fewer than 3 valid landscapes, makes the reading "not scored", and the reason
  is given.

## If time runs short (hard stop 01:00 UTC on pods 1 and 2)

- Nothing new starts after 00:15 UTC. Anything still running at 00:50 UTC is stopped by the session.
- Priority: S (flood only), then control, then A.
- **If A does not finish,** its existing r256d z = -0.1 scores are used: seed-mean broken fraction 0.4175, which is
  0.029 from the target and so inside the tolerance by 0.001. That is flagged.
- **If control does not finish,** its existing r256d fields at z = 0 are flooded instead: grid broken fraction about
  0.43, inside the tolerance. That is flagged.

## Step 4

SUMMARY_256g.md:
- per-landscape table, means ± SE;
- the reading;
- skill against delta rms as a table, without interpretation.

Small files are committed and pushed.
