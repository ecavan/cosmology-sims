<!-- Redacted copy: machine names, IP addresses and home paths replaced (3 lines). sha256 of the original: 745a3ac1a232e9348fb00174e8b7cd365b390d8dd05f355315f53c9c1bfbfc99 -->
# Follow-up 14 (queue item 1): is the slope of G_1 against ln(1/amp) equal to one?

Pre-registered rules: PREDICTIONS_14.md (7729e9c, pushed before any run).
- Queue pods pod09, pod22 and pod35; tonight's hard stop is 02:45 UTC on 2026-12-16.
- Inputs deleted by the 2026-12-14 04:36 UTC cleanup (~/runs_p2/cosmo_delete_*.txt) were regenerated as below.
- Small files are in r256n/; fields and dumps are in ~/runs_p2/pm256n (outside git).

## 1. Restore test (R1, R2)

Every follow-up 10 rerun (regenerated glin, exact flags; density dumps only) compared with the committed r256j per-epoch CSV, every column at printed precision:

| setting | runs | MATCH | epochs per run | max abs difference | wall s, median |
|---|---|---|---|---|---|
| P1a | 7 | 7 | 35 | 0.0 | 1679.0 |
| P3a | 7 | 7 | 32 | 0.0 | 1370.0 |
| P3b | 7 | 7 | 29 | 0.0 | 1266.0 |

The regenerated landscapes are therefore the deleted ones, and G_1 uses the same density as follow-ups 11-13.

## 2. Runs and censoring

Status counts per setting and amplitude (n 7 each). Columns: G_1 source, included (ok + before onset), before onset, left-censored, right-censored, no onset, missing; median [Q1, Q3] of a_1 / a_star; and for the fine runs, the median shift of a_1 from the follow-up 13 coarse a_1 (in a_star).

| setting | amp | source | incl. | before | left | right | no onset | missing | a_1 / a_star | fine - coarse a_1 |
|---|---|---|---|---|---|---|---|---|---|---|
| P1a | 1e-2 | fu14 | 7 | 0 | 0 | 0 | 0 | 0 | 0.77 [0.76, 0.77] (n 7) | 0.0000 [-0.0060, 0.0000] (n 7) |
| P1a | 1e-4 | fu14 | 7 | 0 | 0 | 0 | 0 | 0 | 0.77 [0.76, 0.77] (n 7) | -0.0020 [-0.0140, -0.0010] (n 7) |
| P1a | 1e-8 | fu14 | 7 | 0 | 0 | 0 | 0 | 0 | 0.77 [0.77, 0.78] (n 7) | -0.0080 [-0.0180, -0.0040] (n 7) |
| P3a | 1e-2 | fu14 | 7 | 0 | 0 | 0 | 0 | 0 | 0.86 [0.85, 0.86] (n 7) | -0.0140 [-0.0170, -0.0030] (n 7) |
| P3a | 1e-4 | fu14 | 7 | 0 | 0 | 0 | 0 | 0 | 0.86 [0.86, 0.87] (n 7) | -0.0080 [-0.0150, 0.0000] (n 7) |
| P3a | 1e-8 | fu14 | 7 | 0 | 0 | 0 | 0 | 0 | 0.88 [0.88, 0.89] (n 7) | -0.0020 [-0.0060, 0.0000] (n 7) |
| P1b | 1e-2 | fu13 | 7 | 0 | 0 | 0 | 0 | 0 | 0.91 [0.89, 0.91] (n 7) |  |
| P1b | 1e-4 | fu12 E2 | 7 | 0 | 0 | 0 | 0 | 0 | 0.92 [0.92, 0.93] (n 7) |  |
| P1b | 1e-8 | fu13 | 7 | 0 | 0 | 0 | 0 | 0 | 0.94 [0.93, 0.95] (n 7) |  |
| P3b | 1e-2 | fu13 | 7 | 0 | 0 | 0 | 0 | 0 | 1.00 [1.00, 1.01] (n 7) |  |
| P3b | 1e-4 | fu12 E2 | 7 | 0 | 0 | 0 | 0 | 0 | 1.03 [1.02, 1.03] (n 7) |  |
| P3b | 1e-8 | fu14 | 7 | 0 | 0 | 0 | 0 | 0 | 1.07 [1.06, 1.07] (n 7) |  |

Notes:
- **No run was censored**, so every included run is ok or before onset.
- **The fine a_1 lies 0-0.014 a_star before the follow-up 13 coarse a_1**, as expected on a 5× finer grid.
- **The fine runs' outputs differ from E2/follow-up 13's, so their fields differ slightly too.** Changing the output
  list changes the trajectory at the level of 1 int8 step in about 0.03% of cells: follow-up 15's regeneration check.
  The schedule (pmsteps, a_end) is E2's.
- **P3b amp 1e-8 uses its own schedule** (pmsteps 166, to 1.30 a_star) and condenses at a_1 about 1.07 a_star. This
  is past follow-up 13's last epoch, which is why follow-up 13 right-censored all 7.
- **G_1 for every setting uses the restored follow-up 10 density**, identical to the original (stage 1).

## 3. Pooled slope and the reading

Fit G_1 = s ln(1/amp) + c_l over the 28 landscapes with an included G_1 at all three amplitudes (P1a 7, P3a 7, P1b 7, P3b 7).

**s = 0.947; 95% interval [0.783, 1.094]** (2000 landscape resamples, default_rng(14); bootstrap SE 0.080).

**Reading: "slope one".**

Per setting (same estimator, no reading): s, and the intercept c_l = mean over amps of (G_1 - s_pooled ln(1/amp)).

| setting | n landscapes | s (own fit) | c_l mean ± SE | c_l median [Q1, Q3] |
|---|---|---|---|---|
| P1a | 7 | 0.647 | 19.72 ± 4.01 | 15.42 [13.50, 24.58] (n 7) |
| P3a | 7 | 0.903 | 12.09 ± 1.20 | 11.93 [9.44, 14.20] (n 7) |
| P1b | 7 | 1.111 | 10.43 ± 0.85 | 9.74 [9.30, 10.46] (n 7) |
| P3b | 7 | 1.125 | 9.78 ± 0.62 | 9.40 [8.49, 10.86] (n 7) |

Per landscape: G_1 at amp 1e-2 / 1e-4 / 1e-8 and c_l.

| setting | seed | G_1 1e-2 | G_1 1e-4 | G_1 1e-8 | c_l |
|---|---|---|---|---|---|
| P1a | 4 | 27.01 | 25.58 | 24.20 | 15.42 |
| P1a | 5 | 17.10 | 22.42 | 35.65 | 14.88 |
| P1a | 6 | 28.32 | 25.45 | 32.80 | 18.69 |
| P1a | 7 | 41.18 | 42.89 | 37.88 | 30.48 |
| P1a | 8 | 12.91 | 16.67 | 37.28 | 12.12 |
| P1a | 9 | 11.83 | 17.90 | 26.23 | 8.48 |
| P1a | 10 | 46.42 | 46.42 | 51.61 | 37.98 |
| P3a | 4 | 13.58 | 21.99 | 25.35 | 10.14 |
| P3a | 5 | 11.58 | 16.61 | 27.95 | 8.54 |
| P3a | 6 | 12.48 | 17.63 | 26.64 | 8.74 |
| P3a | 7 | 18.79 | 25.38 | 30.78 | 14.81 |
| P3a | 8 | 20.28 | 19.47 | 31.52 | 13.59 |
| P3a | 9 | 18.20 | 19.00 | 29.10 | 11.93 |
| P3a | 10 | 22.66 | 25.18 | 33.29 | 16.87 |
| P1b | 4 | 14.14 | 18.01 | 26.56 | 9.40 |
| P1b | 5 | 13.25 | 17.06 | 30.08 | 9.96 |
| P1b | 6 | 12.93 | 20.79 | 29.69 | 10.96 |
| P1b | 7 | 15.33 | 28.12 | 32.87 | 15.27 |
| P1b | 8 | 12.51 | 16.28 | 29.30 | 9.19 |
| P1b | 9 | 11.86 | 19.55 | 28.31 | 9.74 |
| P1b | 10 | 13.35 | 17.15 | 25.56 | 8.51 |
| P3b | 4 | 12.30 | 16.87 | 27.19 | 8.62 |
| P3b | 5 | 12.02 | 16.56 | 26.85 | 8.31 |
| P3b | 6 | 13.24 | 17.91 | 28.38 | 9.67 |
| P3b | 7 | 15.36 | 20.24 | 31.08 | 12.05 |
| P3b | 8 | 15.37 | 20.26 | 31.11 | 12.08 |
| P3b | 9 | 12.25 | 19.28 | 27.17 | 9.40 |
| P3b | 10 | 11.27 | 15.73 | 28.61 | 8.36 |

Notes (reported plainly):
- **The reading passes cleanly.** The interval [0.78, 1.09] contains 1 and is far from 0.5 and 2. It comes from
  28 landscapes over 4 settings.
- **P1a's own slope (0.65) is the lowest, and its landscapes scatter most.**
  - Seed 4 falls monotonically (27.0, 25.6, 24.2).
  - Seed 7 is not monotone.
  - Seeds 7 and 10 have c_l about 31-39 against about 9-16 for the rest.
- **The settings ordered by intercept** are P1a > P3a > P1b ≈ P3b, which is the order of the a_star step (z_star 0.5
  vs 1.5). This is a pattern only, with no reading; item 2 tests one explanation.

## 4. Per-site clock (exploratory, labelled; no reading)

p = share of all sites with eps < -0.1 and |chi| > 0.5 sqrt(-eps). a_1^p = first saved epoch with p > 0, a_0.01^p = first with p > 0.01, in a_star, median [Q1, Q3] (n); "cens" = true at the first saved epoch, "never" = not by the last. Measured-clock a_1 alongside (same runs).

| setting | amp | a_1^p | cens/never | a_0.01^p | cens/never | measured a_1 |
|---|---|---|---|---|---|---|
| P1a | 1e-2 | 0.748 [0.738, 0.757] (n 3) | 4/0 | 0.762 [0.753, 0.765] (n 7) | 0/0 | 0.770 [0.757, 0.770] (n 7) |
| P1a | 1e-4 | 0.753 [0.747, 0.761] (n 4) | 3/0 | 0.768 [0.764, 0.770] (n 5) | 2/0 | 0.766 [0.763, 0.772] (n 7) |
| P1a | 1e-8 | 0.764 [0.764, 0.770] (n 5) | 2/0 | 0.776 [0.768, 0.780] (n 5) | 2/0 | 0.772 [0.767, 0.779] (n 7) |
| P3a | 1e-2 | 0.836 [0.834, 0.846] (n 5) | 2/0 | 0.855 [0.853, 0.859] (n 6) | 1/0 | 0.856 [0.848, 0.859] (n 7) |
| P3a | 1e-4 | 0.850 [0.848, 0.858] (n 5) | 2/0 | 0.858 [0.855, 0.869] (n 7) | 0/0 | 0.862 [0.861, 0.870] (n 7) |
| P3a | 1e-8 | 0.874 [0.869, 0.878] (n 7) | 0/0 | 0.880 [0.877, 0.891] (n 7) | 0/0 | 0.880 [0.880, 0.891] (n 7) |
| P3b | 1e-8 | 1.050 [1.050, 1.060] (n 7) | 0/0 | 1.060 [1.055, 1.070] (n 7) | 0/0 | 1.070 [1.060, 1.070] (n 7) |

Notes:
- **The eps < -0.1 restriction does not remove the left-censoring at amp 1e-2 and 1e-4 in P1a** (3-4 of 7 runs are
  already above 0 at the window start).
  - The window starts 0.03 a_star before a_1, so the per-site clock fires earlier than the measured clock.
  - So p > 0 is not a clean "first site" clock even with the deep restriction.
- **a_0.01^p is within about one fine epoch (0.002-0.01 a_star) of the measured a_1** wherever both exist.

