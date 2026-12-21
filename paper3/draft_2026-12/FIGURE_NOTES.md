# Paper 3 draft: figure notes

Scripts and outputs are in `figures/`: `style.py` holds the shared settings, there is one `make_figN_*.py` per figure,
and each figure is saved as a vector PDF and a 300 dpi PNG. Each script reads the committed scorer output named
below (paths relative to `paper3/`) with a regular expression. No number is typed in by hand. Each script prints
every plotted value as mean ± SE (n). No new number is computed from `result.npz`; the plotted values are the
scorers' own values, at the rounding the scorer printed.

## Rules (written 2026-12-21 02:25 UTC, before any plotted number was loaded)

Before writing these rules I read only the STAGE3-8 and PREDICTIONS text, the scorers' code (estimator and print
format), and one `result.json` header (box and normalisation of round 5 item 2).

### Common to all four figures

- **Error bars: ±1 SE** (SE = sd/sqrt(n) over realisations, as the scorers print it). Every registered reading uses
  a 2 SE mark, so the 2 SE extent can be read off as twice the bar. When a bar is smaller than its marker, the
  caption says so.
- **Estimator (figs 1-3):** R = sum_k N_k (P_B/P_A)_k / sum_k N_k over bins whose centre satisfies 0.5 < k <= 1 h/Mpc,
  at z = 0. N_k is the mode count. This is the `band` convention used since round 1, which STAGE8 restates. Every
  source used is nu = +0.05 onset with sigma8 ("s8") normalisation, except fig 2, which varies nu (also s8).
- **Colour and marker per variant, fixed across all figures** (Okabe-Ito):
  A black (never plotted itself; it is the denominator); **B1 `#0072B2` blue, circle `o`**;
  **B1p `#E69F00` orange, square `s`**; **B2 `#009E73` green, triangle `^`**. g (fig 3) is a B1p quantity and
  uses B1p's colour and marker. Reference lines are grey `#777777`.
- Style: DejaVu Sans, mathtext `dejavusans`, font size 8, pdf.fonttype 42, axes linewidth 0.6, single column
  3.4 in wide.

### Fig 1, `fig1_ba_spacing`: B/A against mesh spacing

- **Points: the round-6 spacing ladder only.** Each spacing uses one realisation set for all three variants:
  - spacing 2 Mpc/h = 256^3 in 512 Mpc/h, seeds 1-4 x 2 phases, n 8;
  - spacing 1 = 128^3 in 128 Mpc/h, seeds 201-296 x 2, n 192;
  - spacing 0.5 = 256^3 in 128 Mpc/h, seeds 201-400 x 2, n 400.
- **Sources (which line and column):**
  - B1/A and B1p/A at all three spacings: `out/round6/g.txt`, the table's "B1/A" and "B1p/A" columns, row = spacing.
  - B2/A at spacing 1: `out/round6/item1.txt`, line `B2/A (128^3/128 Mpc/h): m ± s (n 192)`.
  - B2/A at spacing 0.5: `out/round6/item2_3.txt`, the "## Item 2" table, row B2, column "R item 2 (n 400)".
  - B2/A at spacing 2: `out/round5/item1_4.txt`, line `B2/A at 256^3 (same realisations) = m ± s (n 8)`
    (seeds 1-4, production directory, same estimator in round5_score_14.py).
- **Excluded:** the B1 points from the 256 and 512 Mpc/h boxes (round 4 X13 at 2 Mpc/h with n 48; round 5 item 3 at
  1 Mpc/h with n 96; 512^3/512 at 1 Mpc/h with n 16; round 6 item 3 at 0.5 Mpc/h with n 18) and the 512^3/512 B2
  point. They use the same estimator and normalisation, but they come from other boxes and other realisation sets,
  and none has B1p. The figure shows the one ladder in which all three variants share realisations at each spacing.
  The excluded points stay in the tables.
- Box size is printed under each spacing tick ("512", "128", "128" Mpc/h): the ladder changes box between 2 and 1
  Mpc/h. Round 5 item 3 and round 6 item 1 found the box converged at 1 % at fixed spacing, and the caption says so.
- Layout: two stacked panels sharing x. (a) is B2; (b) is B1 and B1p. The y ranges differ by about 0.08, so one
  panel would hide the B1 to B1p gap. Each panel has its own linear y range. x is log2 (0.5, 1, 2), with no
  horizontal offsets. Points of one variant are joined by a thin line to guide the eye. No reference line.

### Fig 2, `fig2_excess_nu`: E(nu) = B/A - 1 against nu

- **Source:** `out/round7/scores.txt`, table "E(nu) = R - 1 ...", columns E(B1) and E(B2), rows nu = +0.05, +0.02,
  +0.01, -0.05. n 96 each (seeds 101-148 x 2, 256^3/256 Mpc/h). Values are in percent.
- Plotted at the exact nu, with no offsets. At nu = -0.05, B1 and B2 are bitwise equal. B1 is drawn as a filled
  circle and B2 as a larger open triangle at the same point, and a text label reads "B1 = B2 (bitwise)".
- **Reference (decided now):** a dashed line per variant, in that variant's colour, for exact proportionality through
  its own nu = +0.05 point: E_prop(nu) = E(0.05) nu / 0.05, drawn over -0.05 <= nu <= +0.05. It is a reference only,
  not a fit. It is the line on which rho = 0.4 and 0.2, the centres of the registered linear windows. Also drawn:
  thin grey lines at E = 0 and nu = 0.
- No nu = 0 point (not run in round 7). Axes: linear x (nu) and linear y (E in %).
- STAGE8's large-scale offsets per nu are **not** in this figure or in fig 4 (see fig 4).

### Fig 3, `fig3_g_spacing`: g = P_B1p/P_B1 - 1 against spacing

- **Source:** `out/round6/g.txt`, column "g = P_B1p/P_B1 - 1", the three spacing rows, n from its "n" column
  (8, 192, 400). Same ladder and box labels as fig 1. Paired per realisation, 0.5 < k <= 1, z = 0. The STAGE7 values
  (+2.137, +0.274, +0.252 %) are checked against the file. Any mismatch is reported, and the file wins.
- Axes: log2 x (0.5, 1, 2) and linear y in %. **Reference lines:** grey line at g = 0; dotted grey at the registered
  marks for spacing 0.5, |g| + 2 SE = 1.0 % ("numerical" below) and g - 2 SE = 1.5 % ("persists" above), labelled as
  applying to spacing 0.5 only. No line through the points (no trend reading was registered).

### Fig 4, `fig4_offset_k`: fixed-sigma8 large-scale offset per k bin

- **Source:** `out/round5/item2.txt`, the line after "s8 offset per k bin, P_s8/(A^2 P_fa(1x)) - 1" in each of the
  "## B1" and "## B2" blocks, as `k: mean ± SE` pairs in percent (printed to 0.01 %; this rounding is kept). n 8 per
  bin (seeds 5-8 x 2 phases, 256^3 in 512 Mpc/h, nu = +0.05; A = extra_scale per variant). Bins are 0 < k <= 0.1 h/Mpc,
  plotted at the bin centre the scorer printed.
- B1 and B2 are drawn with a horizontal offset of ±0.0008 h/Mpc (plot only, stated in the caption) so their bars do
  not overlap. Axes: linear x (k) and linear y in %. Reference lines: grey line at 0; dotted vertical line at
  k = 0.05, the edge of the k <= 0.05 band in which item 2's reading was made.
- **STAGE8's offsets per nu are excluded.** They are a different quantity: a band average over k <= 0.05, relative to
  a twin run times the ODE growth, from another box and seed set, and not per k bin.

### Captions (error bars and n)

- Fig 1: "B/A over 0.5 < k <= 1 h/Mpc at z = 0 against PM mesh spacing (nu = +0.05, sigma8 normalisation). Box
  (Mpc/h) under each tick. n = 8, 192, 400 realisations at spacings 2, 1, 0.5 (the same realisations for all
  variants at a spacing). Bars ±1 SE; where not visible they are smaller than the marker. (a) B2; (b) B1 and B1p."
- Fig 2: "Small-scale excess E = B/A - 1 (0.5 < k <= 1 h/Mpc, z = 0) against the coupling nu, 256^3 in 256 Mpc/h,
  n = 96 per point. Bars ±1 SE (smaller than the markers). Dashed: exact proportionality through each variant's
  nu = +0.05 point (reference, not a fit). At nu = -0.05 B1 and B2 are bitwise equal."
- Fig 3: "g = P_B1p/P_B1 - 1 over 0.5 < k <= 1 h/Mpc, z = 0, paired per realisation, against mesh spacing; n = 8, 192,
  400. Bars ±1 SE (smaller than the markers). Dotted: the registered marks at spacing 0.5 (1.0 % 'numerical',
  1.5 % 'persists')."
- Fig 4: "Offset of the sigma8-normalised run's power from A^2 times the fa run's, per k bin, z = 0, 256^3 in 512 Mpc/h,
  nu = +0.05, n = 8 per bin. Bars ±1 SE. B1 and B2 are offset by ±0.0008 h/Mpc for legibility. Dotted: k = 0.05, the
  upper edge of round 5 item 2's band."

## After plotting (2026-12-21 ~02:40 UTC): no deviation from the rules above

- Every source file named above is in git and parsed as stated. The g values in `g.txt` match STAGE7 (+2.137, +0.274,
  +0.252 %). The scripts check the n per point: fig 1 n 8/192/400; fig 2 n 96; fig 4 n 8.
- Presentation only, with no change to the data: fig 3 prints each g value and its n beside the point; fig 2 uses
  matplotlib's default nu ticks, because hand-set ticks at 0.01 and 0.02 overlapped. In figs 2 and 3 the ±1 SE bars
  are hidden by the markers, as the captions say. In fig 1 and fig 4 they are visible.
- Fig 4: the k = 0.0498 bin centre lies just inside the k <= 0.05 line.

## Rules for added results (E(z), HMF, B1/A by configuration) (written 2026-12-21 15:30 UTC, before any value was computed)

Before writing these rules I listed which committed `result.json`/`result.npz` exist under `paper3/out/` (job name,
reading, norm, N, box, seed range, which npz keys are present). No P(k), ratio or halo mass was loaded. All three
results below are computed by `paper3/draft_2026-12/results_extra.py`, which reads only files tracked in git, prints
every value as mean ± SE (n), and uses no typed-in number except the bin rule constants stated here. No new runs.

Common: the band function is `score_production.band` (copied verbatim: R = sum_i N_i (P_B/P_A)_i / sum_i N_i over bins
whose centre satisfies 0.5 < k <= 1 h/Mpc; N_i = mode count, row 2 of `pk_*`). A realisation = one seed in one phase
(labels p, m). Every ratio is formed per realisation, model and A from the same seed and phase (paired), then averaged.
SE = sd / sqrt(n), ddof 1, over the per-realisation values. nu = +0.05 onset throughout.

### (i) E(z) = B/A - 1 at z = 2, 1, 0.5, 0

- Configuration: 256^3 in 256 Mpc/h (mesh spacing 1 Mpc/h), s8, seeds 101-148 x 2 phases, n 96: A and B1 from
  `out/round5/item3/`, B2 from `out/round7/ref/` (round 7's reference set at +0.05; the same realisations). Keys
  `pk_2.0000`, `pk_1.0000`, `pk_0.5000`, `pk_0.0000` (all present in every one of these npz files).
- Chosen because it is the one configuration where A, B1 and B2 share 96 realisations and the z = 0 value is a
  registered reference (round 7). Other configurations are not tabulated for E(z).
- Gate: the z = 0 values must reproduce `out/round7/scores.txt` (+0.05 row: E(B1) +4.012 ± 0.201 %, E(B2) +13.011 ±
  0.272 %) at that file's rounding; if not, nothing is reported and the mismatch is stated.
- A's row: E is relative to A, so A's E is 0 by definition; the table says so. A's own large-scale check (A/twin
  against the ODE) is scored only at z = 0 (round 7, +0.035 ± 0.003 %); its z > 0 values need the ODE and are not
  computed here.

### (ii) Halo mass function ratio B/A, five mass bins

- Same 96 realisations and files as (i). `halo_mass` is saved at z = 0 only (production.py writes it at tag 0.0000),
  so the HMF ratio is at z = 0 only; at z = 2, 1, 0.5 it is "not saved". Masses as stored (FoF b = 0.2 of the initial
  lattice spacing, >= 100 members, mass = weight fraction x Omega_m(today) rho_c V: the 'phys' convention).
- Bins fixed from the particle mass only: m_p = om0_today x 2.775e11 x box^3 / N^3 Msun/h (score_production's
  formula), taken from A's `result.json`. Edges 100 m_p x 10^(0.4 i), i = 0..4, the last bin open above
  10^3.6 x 100 m_p (half-open bins [lo, hi)). Below 100 m_p is excluded: A's catalogue (equal-mass particles) is
  complete only above 100 m_p. B's particles are no heavier than A's (originals carry n0 / total_weight of m_p, < 1,
  checked in the script from `stats["0.0000"]`; created ones are lighter), so B's catalogue is complete there too.
- Statistic per bin: per realisation N_B / N_A, mean ± SE over the realisations with N_A > 0 in that bin (n per bin
  printed; realisations with N_A = 0 are excluded from that bin and counted). Beside it, the ratio of pooled counts
  sum N_B / sum N_A with the counts (no SE).
- Excluded: s8 is the only normalisation (same set as (i)); the 2 Mpc/h production HMF (round 1 P4) is already in the
  draft; no other configuration.

### (iii) B1/A by configuration (z = 0, 0.5 < k <= 1)

- Every configuration in git with paired A and B1 at nu = +0.05, same normalisation, z = 0: s8 at 256^3/512
  (production seeds 1-4; production + round3/x2_s8 + round3/x13_s8 seeds 1-24; round4/item3 seeds 25-32), 512^3/512
  (round3/b_512 seeds 1-6; + round5/item4 seeds 7-8), 512^3/256 (round4/box256 seeds 1-4; + round6/item3 seeds 5-9),
  256^3/256 (round5/item3), 128^3/128 (round6/item1), 256^3/128 (round6/item2); fa at 256^3/512 (production seeds
  1-4) and 512^3/512 (round2_n512 seeds 1-2).
- Where a STAGE/out file reports the value, the draft copies the file's value and the script's recomputation is a
  check only (mismatches reported). The fa rows and round4/item3 (reported there as E_B1) are given from the script,
  labelled "computed in this draft".
