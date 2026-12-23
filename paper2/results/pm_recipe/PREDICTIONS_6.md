# Pre-registered expectations for follow-up 6 (instructor 2026-12-12)

Written, committed and pushed **before any scoring**: when this file is committed, no chance baseline or skill has been
computed for any real landscape, the step-0 tests have not run, and no S or L landscape exists. The only computation
done so far is the synthetic self-test of the chance-baseline script (below).

Settings, all 256^3, z_star = -0.3, dx = L_C / 2, flags and pipeline of `scripts/pm_recipe256d.sh`:

| name | L_C | R_s | box (Mpc/h) | source |
|---|---|---|---|---|
| S | 0.5 | 0.5 | 64 | new, r256f |
| control | 1 | 1 | 128 | r256d (follow-up 4) |
| A | 2 | 2 | 256 | r256d (follow-up 4) |
| L | 4 | 4 | 512 | new, r256f |

Seeds lseed 4-10, n = 7 per setting. Every number is mean ± SE (SE = sample sd / sqrt(n)) with n. For a difference of
two settings, SE_D = sqrt(SE_1^2 + SE_2^2), as in PREDICTIONS_4.md (the settings use different boxes, so they are
treated as independent).

## Step 0: flood_symm.py a tolerance

`DensityDumps.eps` now accepts a requested a within a relative 1e-6 of the last dumped grid's a, and then uses the last
grid with weight 1 (no extrapolation). Both tests run the new code with fresh cache and checkpoint folders.

- **(a) a = 1.25 case:** r256d control lseed 9, z = -0.1 and -0.2, original dumps. **Pass** if every column of
  `r256d/flood_lc1_rs1_box128_l9.csv` except `flood_s` (wall time) is reproduced exactly.
- **(b) z = -0.4 case:** r256e control lseed 9, z = -0.1 ... -0.4, the original full-precision dumps that failed in
  follow-up 5. **Pass** if every numeric column of the symlink-rerun CSV `r256e/flood_lc1_rs1_box128_l9.csv`, except
  `flood_s`, is reproduced to 1e-6.
- If either fails, the S and L floods (which stop at a = 1.25, where the change does nothing) are still valid; the
  failure is reported plainly.

## Step 1: chance baseline (analysis only)

**Script:** `python/walls/chance_baseline.py`.
- For each landscape and epoch, purity is recomputed from the saved fields and the saved predicted basin map (flood
  cache), exactly as `flood_symm.compare()`. The recomputed value is checked against the flood CSV.
- **Shifts:** the predicted basin map is shifted by a random periodic offset, each of the three components at least
  8 L_C (16 cells for every setting) from zero, i.e. uniform in [16, 240] cells. Purity is recomputed against the
  unshifted measured field. 200 shifts, seeded from (setting, lseed, z).
- **Per landscape:**
  - purity_chance = mean of the 200 shifted purities;
  - sd = their standard deviation;
  - skill = (purity - purity_chance) / (1 - purity_chance);
  - z = (purity - purity_chance) / sd.
- **Also recorded per landscape:**
  - broken fraction (eps < 0);
  - dominant-sign share = max(f, 1 - f), where f is the fraction of the condensed region with chi >= 0.
- **Synthetic self-test (`--selftest`, run before this file was committed):** 64^3 smoothed random sign fields,
  eps = -1 everywhere.
  - A perfect prediction (the measured sign components themselves) must give skill 1 within 1e-12.
  - An independent random prediction (sign components of an independent field) must give skill 0 within 2 SE over
    20 realisations.
  - Result: perfect skill = 1.0 exactly (chance 0.5310 ± 0.0012 sd). Independent skill = +0.0022 ± 0.0025 (n = 20),
    0.88 SE. **Both pass.**

**Data:**
- r256d (z = -0.1, -0.2) and r256e (z = -0.1, -0.2, -0.3, -0.4), A and control, seeds 4-10.
- r256e repeats r256d to z = -0.4 with 226 instead of 211 PM steps.

**Reading, fixed now.** It is decided on **r256d at z = -0.1**, the data on which follow-up 4 measured the purity gap
(control - A = +0.0762 ± 0.0314, 2.42 SE). D_skill = mean skill(control) - mean skill(A), n = 7 each.
- **"gap is real"** if D_skill >= 2 SE_D.
- **"gap is baseline"** if D_skill < 2 SE_D.
- Every other epoch and the r256e set are reported with the same statistic but do not decide the reading.

**Old marks in skill units (post-hoc).**
- The purity marks are 0.90 (PASS needs purity >= 0.90) and 0.75 (FAIL if purity < 0.75). They are converted with
  mark_skill = (mark - pc) / (1 - pc), where pc is the measured mean purity_chance of that setting at that epoch
  (n = 7).
- These skill marks are **post-hoc**: pc is known only after the chance baseline is computed, so they are not a
  pre-registered test. They are reported next to the old verdicts and decide nothing.
- The share / baseline conditions of the marks are unchanged.

## Step 2: physical-scale scan

**New runs:** S and L, lseed 4-10, scored at z = -0.1 and -0.2 with the flood and the chance baseline of step 1.
Together with control and A (r256d, the same seeds and pipeline), they give four physical scales at identical lattice
resolution in L_C units.

**Stated up front:** S uses a 64 Mpc/h box, which lacks large-scale modes (no wavelength longer than
64 Mpc/h, so the density field misses the power and the coherent flows those modes carry). It is the least trustworthy point of the four. L (512 Mpc/h)
has the most large-scale power.

**Reading, fixed now,** at **z = -0.1** (z = -0.2 is reported with the same rule but does not decide):
- **"monotonic"** if both of these hold:
  - mean skill falls at each step, S > control > A > L, and skill(S) - skill(L) >= 2 SE_D;
  - mean raw purity falls at each step, S > control > A > L, and purity(S) - purity(L) >= 2 SE_D.
- **"not monotonic"** otherwise.
- The summary also states which of the two conditions holds on its own, so that a split between skill and purity is
  visible.

**Recorded for every landscape:** purity, purity_chance ± sd, skill, z, broken fraction, dominant-sign share, predicted
and measured domains, and the old PASS / PARTIAL / FAIL marks per setting (reported, not deciding).

## Step 3

SUMMARY_256f.md:
- per-landscape tables, means ± SE with n;
- both readings;
- raw purity next to skill everywhere.

Small files are committed and pushed. Budget: 6 h hard across pods 1 and 2; see `r256f/BUDGET.md`.
