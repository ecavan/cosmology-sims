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

## Rulings D1, D2 and the E(z) checks (written 2026-12-21 16:05 UTC, before any linear ratio, k <= 0.05 ratio or weight was computed)

Rulings (Eli): D1, the E(z) table leaves the results and goes into a section titled "Not final: E(z) pending linear and
shot-noise checks", with the two checks below. D2, the two fa B1/A rows leave the s8 configuration table and get
their own table, "computed in this draft", with the linear [D_B1/D_A]^2 at z = 0 beside each. HMF: ratios stay; add
the counts per bin and n, and the definition of halo mass for weighted particles (quoted code lines).

All computed by `paper3/draft_2026-12/ez_checks.py` (linear part and cross-check: committed files only) and
`paper3/draft_2026-12/rerun_weights.py` (the one-realisation rerun). Same 96 realisations as (i) above
(seeds 101-148 x 2 phases, 256^3 in 256 Mpc/h, nu = +0.05 onset, s8; A and B1 from out/round5/item3, B2 from
out/round7/ref). SE = sd/sqrt(n), ddof 1, over per-realisation values.

### Linear ratio L_X(z), X = B1, B2

- L_X(z) = [D_X(z)/D_A(z)]^2 at fixed sigma8 today, i.e. L_X(z) = [(D_X(z)/D_X(0)) / (D_A(z)/D_A(0))]^2, so
  L_X(0) = 1 by construction. This is what the s8 runs are normalised to: `production.s8_scale` sets
  extra_scale = [D_t(0)/D_t(a_i)] / [D_m(0)/D_m(a_i)] for every reading (A included), so each run's linear
  delta today equals the twin's.
- D from `linear.solve(bg, r, [2, 1, 0.5, 0, z_i], start=(sim.A_INIT, f_core))`, with exactly s8_scale's inputs:
  bg = `production._onset_bg(L, 0.05)` (= `linear.onset(0.31 * 4**(3 * 0.05), 0.05, 3.0)`), tw = `linear.twin(bg)`,
  base = `cs.Cosmology(omega_m=tw.om0, sigma8=0.811)`, f_core = `cs.Gravity(sim.cosmo_for(bg, r, base), n=16,
  box=256, a_init=sim.A_INIT, steps=200).pm.growth(sim.A_INIT)[1]`, z_i = 1/sim.A_INIT - 1 = 49; r = "A", "B1",
  "B2". P3_BOX = 256 as in round 5 item 3. The script also recomputes s8_scale for A, B1, B2 and checks it against
  the committed `extra_scale` of s101p (bitwise or not, stated).
- linear.py's system is sub-horizon and has no k: L_X(z) is scale-independent. The same L_X(z) is used for every k.
- E_nl(z) = R_X(z)/L_X(z) - 1, R_X = band(P_X, P_A) over 0.5 < k <= 1 (score_production.band), per realisation,
  then mean ± SE, n 96.
- Cross-check: C_X(z) = mode-weighted P_X/P_A over bins with centre 0 < k <= 0.05 (the rule of score_production.lsr
  and sim.large_scale_ratio; in a 256 Mpc/h box with this binning that is ONE bin, centre k = 0.0313 h/Mpc,
  18 modes, as read from the k row of pk_0.0000 of A s101p before writing this rule), per realisation, mean ± SE,
  n 96, compared with L_X(z) as C_X/L_X - 1.

### fa B1/A rows: linear [D_B1(0)/D_A(0)]^2

- Same linear.solve call with norm fa: both start at delta = A_INIT (same delta at a_init, as sim.run's
  ic_growth rescaling gives for A and B1 on the same bg) on the core's f_core; value = [D_B1(z=0)/D_A(z=0)]^2,
  box = 512 (BOX of those runs). linear.py has no N, so the 256^3 and 512^3 rows get the same linear value.

### Shot noise

- Saved? Checked first: committed result.json `stats` per output have total_weight (= sum w), particles, injected,
  n0, m_init, intended_weight, misplaced; no sum w^2; result.npz holds no weights (keys pk_*, tpi_*, rsd_0.5000,
  halo_*). Weight snapshots exist only for seed 1 phase p (not in git, not this set). So sum w^2 is not saved:
  rerun.
- Rerun: ONE realisation, seed 101 phase p (s101p), of A, B1, B2 (`A_nu+0.05_s8_s101p` etc.), P3_N = 256,
  P3_BOX = 256, split 4, by `production.run_job` UNCHANGED, called from `rerun_weights.py`, which only wraps
  `sim.run` so that the returned Gravity object's `run_to` records, after each call, sum(w) and sum(w^2) (float64,
  from `pm.weights()`) and the particle count. Output to ~/p3local/ (not git). Package built from this worktree
  (HEAD 6197896; the committed runs used 3a56623; pm.rs differs only by B1p mode 3 and a refactor of remove()
  that does not change modes 1-2 creation). 4 threads, nice 15, one run at a time.
- GATE (fixed now): for each of A, B1, B2, the rerun's z = 0 band power, Pb = sum_i N_i P_i / sum_i N_i over
  0.5 < k <= 1 of pk_0.0000, must equal the committed s101p value bitwise (float equality). Also reported, not
  gating: whether the whole pk_0.0000 array is bitwise equal, and the relative difference. Gate FAILED => the
  weights are not used and no shot-noise number enters the draft.
- P_shot,X(z) = V sum w^2 / (sum w)^2, V = 256^3 (Mpc/h)^3, from the rerun (one realisation). No window
  correction (the deposit is CIC with the CIC window divided out; the formula is the stated one, flat in k).
- S_X(z) = band-weighted P_shot,X / P_X over 0.5 < k <= 1 (band with P_shot in the numerator), per realisation on
  the committed P (n 96), mean ± SE; P_shot from the one rerun realisation (stated).
- E_nl,sub(z) = band(P_X - P_shot,X, P_A - P_shot,A)/L_X - 1, per realisation (n 96, the committed P), P_shot from
  the one rerun realisation; reported beside E_nl(z) without subtraction.

### After computing (2026-12-21 16:55 UTC)

- Linear: f_core = 0.99998 for A, B1, B2 (same cosmo_for inputs). s8_scale recomputed from these inputs matches the
  committed extra_scale of s101p to 3-4e-15 relative, not bitwise (arm64 build of HEAD 6197896 vs the committed
  runs' build). L_B1 = 1.26338, 1.15471, 1.08827, 1; L_B2 = 1.39039, 1.23114, 1.12935, 1 at z = 2, 1, 0.5, 0.
  fa linear [D_B1/D_A]^2 at z = 0 = 0.73298 (box 512; also 0.73298 with box 256: f_core does not depend on box).
- Cross-check bin: one bin, k = 0.0313, 18 modes (as stated in the rule). C_X/L_X - 1 from -0.15 % (z = 2) to
  -0.78 % (z = 0); the z = 0 values equal round 7's twin offsets (B over A) to the printed digits.
- Rerun (A, B1, B2 s101p; 4 threads, nice 15, sequential): wall 510, 1318, 997 s. GATE: A PASS, B1 FAIL (band power
  477.56760616661984 vs committed 477.56760616662, rel -3.3e-16), B2 PASS; no variant's whole pk_0.0000 is bitwise
  equal (max rel diff 4-7e-16). Gate FAILED => weights not used; no shot-noise number computed or reported
  (ez_checks.py stops section (d) before reading weights.json values when any gate fails).
- Side note: production.py's peak_rss_gb is ru_maxrss / 2^20, correct for Linux (KiB) but not macOS (bytes), so the
  local reruns' result.json shows thousands of "GB" (outside git; no committed file affected).

## Continuum extrapolation: registered method (before any spectrum is loaded) (written 2026-12-21 19:35 UTC)

Analysis only, files already in git, no runs. Not registered on pods; it changes no registered reading. Before
writing this I read: main.tex (tables tab:ba_spacing, tab:b1a_conf, tab:b1a_fa), results_extra.py, ez_checks.py,
`crates/analysis/src/spectrum.rs` (the binning code), the list of committed `result.npz` under `paper3/out/`, the
`result.json` metadata (job, reading, norm, n, box, steps, split, seeds) and the npz key names and shapes
(`pk_*` arrays are 3 x N/2). No P(k), k row, mode count or ratio was loaded. Script: `fit_continuum.py` (this
directory), output `fit_continuum.txt`, figure `figures/fig5_continuum_resid.pdf`. It reads only committed files and
types in no number except the constants stated here.

### Data

- z = 0 (`pk_0.0000`), nu = +0.05 onset, s8 normalisation, variants B1, B1p, B2, each over A. Rows of `pk_*`:
  centre k (mean |k| of the shell), P, N modes. Shells are one fundamental k_f = 2 pi / L wide; shell index
  b = round(k / k_f) (spectrum.rs: b = round(|m|)).
- Ratio per realisation per bin: r = P_B / P_A, B and A from the same seed and phase in the same configuration
  (asserted: same n, box, norm in both result.json). Bins: the configuration's own bins with centre k <= 1.5 h/Mpc.
- Per (configuration, bin): Rbar = mean of r over realisations, SE = sd / sqrt(n) (ddof 1); weight 1/SE^2.
  Bins are treated as independent (no covariance between bins). Small n (8, 16, 18) is used as is, no SE floor;
  their weights are noisier, which the bootstrap carries.
- Configurations = the N^3/box rows of the draft's tables tab:ba_spacing and tab:b1a_conf (s8 only). Where the
  table lists several seed sets for one configuration, the union of the listed sets is used (every realisation in
  git for it). fa rows (tab:b1a_fa) are excluded (not fixed sigma8). h = L/N.

| N^3 / L | h | B1 (seeds, n; dirs) | B1p | B2 |
|---|---|---|---|---|
| 256^3 / 512 | 2 | 1-32, n 64 (production 1-4, round3/x2_s8 5-8, round3/x13_s8 9-24, round4/item3 25-32) | 1-4, n 8 (round6/b1p_512box; A production) | 1-24, n 48 (production 1-4, round3/x14_s8 5-24; A production, x2_s8, x13_s8) |
| 512^3 / 512 | 1 | 1-8, n 16 (round3/b_512 1-6, round5/item4 7-8) | not available, excluded | 1-4, n 8 (round5/item1; A round3/b_512) |
| 256^3 / 256 | 1 | 101-148, n 96 (round5/item3) | not available, excluded | 101-148, n 96 (round7/ref; A round5/item3) |
| 128^3 / 128 | 1 | 201-296, n 192 (round6/item1) | 201-296, n 192 | 201-296, n 192 |
| 512^3 / 256 | 0.5 | 1-9, n 18 (round4/box256 1-4, round6/item3 5-9) | not available, excluded | not available (cut, round 4), excluded |
| 256^3 / 128 | 0.5 | 201-400, n 400 (round6/item2) | 201-400, n 400 | 201-400, n 400 |

  Seeds x 2 phases (p, m). The B1p 256^3/512 s8 seed-1 runs in `b1prime/` and `round6/item0b/` (Mac and pod
  builds of the B1p gate) are duplicates of round6/b1p_512box seed 1 and are excluded.

### Model M1 (primary; the author's model)

- R(k, h) = R0(box, b) [1 + a (k h)^p]: R0 free per (box, shell index b), so configurations in the same box share
  R0 per shell (same modes; matched by b) and different boxes have separate R0; a and p are shared across all k,
  boxes and spacings of one variant. k is the configuration's own bin centre.
- "R0 band" per box = band() of R0 over 0.5 < k <= 1 with that box's mode counts (score_production.band:
  sum N_b R0_b / sum N_b over shells with centre in (0.5, 1]); centres and modes taken from the configuration with
  the largest n in that box (mode counts of a shell do not depend on N; checked in the script, a mismatch is a
  deviation). Reported per box per variant.
- Consequence, stated now: under M1, a and p are identified only by boxes with two or more spacings in the fitted
  set. Full fit: B1 boxes 512 (h 2, 1) and 256 (h 1, 0.5) and 128 (h 1, 0.5); B1p box 128 only; B2 boxes 512 and 128.

### Fit procedure

- Weighted least squares, chi^2 = sum over (configuration, bin) of ((Rbar - model) / SE)^2. Variable projection:
  for given (a, p) the model is linear in R0, so R0 is solved in closed form (weighted linear least squares) and
  chi^2(a, p) is minimised over (a, p) with scipy.optimize.least_squares (method trf, finite-difference Jacobian,
  bounds a in [-10, 10], p in [0.1, 8], ftol = xtol = 1e-12, max_nfev 2000).
- Starting values (full-sample fit): every pair from p0 in {0.5, 1, 2, 3, 4, 6} x a0 in {-0.01, +0.01}; the
  solution with the lowest chi^2 is kept. Converged = least_squares status > 0 and finite chi^2. A solution with
  p within 1e-3 of a bound is reported as "at bound" (kept).
- dof = number of points - number of R0 - number of shared parameters.

### Bootstrap

- B = 1000 resamples, numpy default_rng(20261221). Each resample draws, independently in each configuration,
  n realisations with replacement from that configuration's n; Rbar is recomputed; weights stay at the full-sample
  1/SE^2. Each fit (full, training, M2a, M2b) is refitted on every resample (the same resample indices for all fits),
  started at the full-sample solution. SE of any reported quantity = sd (ddof 1) of its bootstrap values. Failed
  refit = not converged (rule above); failed refits are dropped and their fraction is reported per fit and variant;
  the fraction at a p bound is reported too.

### Test (fixed before fitting)

- Training fit: M1 on the h = 2 and h = 1 configurations only. Prediction at h = 0.5, per box separately:
  128 Mpc/h box (256^3/128) and 256 Mpc/h box (512^3/256): pred = band over 0.5 < k <= 1 of
  R0(box, b) [1 + a (k 0.5)^p], with the h = 0.5 configuration's own bin centres and mode counts, a and p from the
  training fit, and R0(box, b) the training fit's R0 for that box (from the h = 1 configuration in the same box:
  128^3/128 for box 128, 256^3/256 for box 256). SE_pred = bootstrap sd of pred (training resamples).
- Measured: per-realisation band ratio band(P_B, P_A) over 0.5 < k <= 1 at the h = 0.5 configuration (all its
  bins, the existing estimator), mean ± SE (ddof 1) over realisations.
- Verdict: "model predicts the fine mesh" iff |pred - meas| <= 2 sqrt(SE_pred^2 + SE_meas^2); else
  "does not predict" (a FAIL, stated as a fail). Per variant per box.
- "not possible" (stated, nothing invented) when: (i) there is no h = 0.5 measurement in that box for the variant
  (B1p box 256, B2 box 256); (ii) the training set has no data in that box; (iii) a and p are not identified by the
  training set (no box with both h = 2 and h = 1 in it). By (iii), B1p (training: 256^3/512 at h 2 and 128^3/128 at
  h 1, different boxes) has no M1 prediction: "not possible under M1". B1 boxes 128 and 256 and B2 box 128 are
  testable.
- Secondary test (reported beside, labelled secondary, same verdict rule): the same training/prediction with M2a
  (below), where R0 is shared across boxes, so B1p gets a prediction. The primary verdict is M1's.

### Residuals ("one curve")

- From the M1 full fit (all spacings): residual = (Rbar - model) / SE per (configuration, bin), against k h.
- Printed: chi^2 / dof and its chi^2 p-value for the full fit; per spacing, chi^2 / (points at that spacing) and
  its p-value (chi^2 with that many points, no parameter subtraction). Statement rule (descriptive, no mark): if
  every p-value >= 0.05, the text says "all spacings are consistent with one curve in k h at the 5 % level";
  otherwise it names the spacings (and the full fit) with p < 0.05. Also printed: mean residual per spacing in
  k h bins of width 0.25.
- Figure 5 (`figures/fig5_continuum_resid.pdf/.png`, `make_fig5_continuum_resid.py`, figures/style.py):
  three stacked panels sharing x (top to bottom B1, B1p, B2), x = k h (linear), y = residual (dimensionless).
  All points in the variant's colour; spacing by marker style: h = 2 open variant marker, h = 1 filled variant
  marker, h = 0.5 '+'; marker size 2.5. Grey line at 0, dotted grey at ±2. Values read from `fit_continuum.npz`
  (written by fit_continuum.py; not committed by me). Caption states n per configuration and that these are the
  M1 full-fit residuals.

### Box term

- M1 cannot carry a box term (R0 per box absorbs any function of L), so the box test uses M2, with R0 shared
  across boxes: R(k, h, L) = R0(k) [1 + a (k h)^p] [1 + b / L], L in Mpc/h.
- R0(k) is piecewise linear in k on nodes k_j = j 2 pi / 128, j = 1..30 (the 128 box's nominal shell k; 30 nodes,
  k_30 = 1.473); points with centre outside [k_1, k_30] are excluded from M2 (so M2 uses fewer points than M1;
  counts printed).
- M2a: b = 0. M2b: b free (bounds [-100, 100] Mpc/h, start 0). Both fitted on all spacings, same procedure and
  bootstrap. Reported: b ± SE (bootstrap), chi^2/dof of M2a and M2b, and Delta chi^2 = chi^2(M2a) - chi^2(M2b)
  (1 extra parameter) with its chi^2_1 p-value. Descriptive, no mark. Also reported for M2b: a, p ± SE.
- M2a is also the secondary test model (above).

### Output and reporting

- Every number printed as estimate ± SE with n (realisations per configuration, B and failed refits per fit).
  Results go into main.tex in a section "Continuum extrapolation (analysis, not registered on pods)", before the
  "Not final" section. If anything here proves impossible once data is loaded, a dated "Deviation" entry is
  appended below; nothing is changed silently.

### After computing (2026-12-21 ~20:00 UTC): no deviation from the registered method

- Spectra were first loaded after the registration commit 17b07550 was pushed. `fit_continuum.py` ran with B = 1000
  (output `fit_continuum.txt`). The only addition to the script is an environment override `FC_B` of B, used for
  smoke tests (B = 5, 10) while debugging the print format; the reported run uses the registered B = 1000.
- Every configuration loaded as registered; the per-configuration band values reproduce the draft's tables where
  the draft has the same seed set (the B1 256^3/512 union, seeds 1-32, n 64, is new: 1.0306 ± 0.0010). Mode counts per
  shell agree within each box (checked). No refit failed (failed fraction 0.000 in every fit).
- Reported as found, not a deviation: under M1 a box fitted at one spacing only is fitted exactly by its R0 (B1p
  box 512 at h = 2, 122 points; B2 box 256 at h = 1, 61 points); the residual table counts them. The secondary B1p
  training fit (M2a) has p at its lower bound 0.1 (full sample; 61 % of refits).
- Fig 5, presentation only: the per-configuration n is in the caption, not in the panels (the panel text overflowed).

## Post hoc fit E(nu) = a nu + b nu^2 over all nu points (written 2026-12-22 00:55 UTC, before fitting; not registered)

Author's ruling (round 8 edits): fit E(nu) = a nu + b nu^2 for B1 and B2 over all nu points of the E(nu) table,
labelled "post hoc (not registered)". STAGE9 reports a registered fit of the same form (item 2), but over the four
positive points only, by OLS with paired-bootstrap SEs; it is not this fit, so both are reported, each labelled.

- Points, per variant: the mean E (as a fraction) and its SE (n 96) at nu = -0.05, -0.02, -0.01, +0.01, +0.02,
  +0.035, +0.05, copied from the E(nu) table of main.tex (sources: STAGE8 / out/round7/scores.txt for -0.05, +0.01,
  +0.02, +0.05; STAGE9 / out/round8/scores.txt for -0.02, -0.01, +0.035). 7 points per variant.
- B2 at nu < 0: B2's values are B1's (bitwise equal P(k): round 7 at -0.05; round 8 on seed 101 at -0.02 and -0.01,
  where B2 was run on seed 101 only). They are used as B2's points as the table gives them.
- Model: no intercept, design columns [nu, nu^2]. Weighted least squares, weights 1/SE^2. a, b from the normal
  equations; SE(a), SE(b) and corr(a, b) from the unscaled covariance (X^T W X)^-1. chi^2 = sum ((E - model)/SE)^2,
  dof = 7 - 2 = 5, with its p-value.
- The seven means share realisations (seeds 101-148 x 2 at every nu), so the points are not independent; the fit
  treats them as independent (diagonal weights). Stated in the caption, not corrected.
- Script `fit_enu.py`, output `fit_enu.txt`. No other fit form is tried. Reported in main.tex beside STAGE9's
  registered fit, with "post hoc (not registered)" in the caption.

### Presentation change (2026-12-22, author's ruling): continuum extrapolation not used as a correction

- The main-text section is replaced by a short appendix note in main.tex (method, M1 a and p, chi^2/dof, the
  hold-out verdicts, and the box term labelled post hoc by the author's ruling). The numbers are unchanged
  (`fit_continuum.txt`). Fig 5 is not included in the PDF; the file is kept.

## E_nl as a function of k (written 2026-12-22 ~02:55 UTC, before any per-k value was computed or plotted; not registered)

Author's ruling (round 9 edits): E(z) stays in "Not final" for one more check, from the committed spectra only (no
runs). Before writing this rule I read only the k row (bin centres) of `pk_0.0000` of A s101p; no ratio was formed.

- Realisations: exactly those of `ez_checks.py`: nu = +0.05 onset, s8, 256^3 in 256 Mpc/h, seeds 101-148 x 2 phases
  (s101p ... s148m), n 96; A and B1 from `out/round5/item3/`, B2 from `out/round7/ref/`, `result.npz` keys
  `pk_2.0000`, `pk_1.0000`, `pk_0.5000`, `pk_0.0000`.
- Definition: E_nl(k, z) = [P_X(k, z) / P_A(k, z)] / L_X(z) - 1, X = B1, B2, with L_X(z) exactly as in
  `ez_checks.py` section (a) (`linear.solve` with s8_scale's inputs; L_X(z) = [(D_X(z)/D_X(0)) / (D_A(z)/D_A(0))]^2,
  scale-independent, the same L_X(z) at every k; L_B1 = 1.26338, 1.15471, 1.08827, 1 and L_B2 = 1.39039, 1.23114,
  1.12935, 1 at z = 2, 1, 0.5, 0, recomputed by the script, not typed in).
- Bins: the spectrum's own bins (the k row of `pk_*`), every bin with centre k <= 1 h/Mpc: 40 bins, k = 0.0313 to
  0.9819 h/Mpc. The script asserts that the k row is identical across variants, realisations and z.
- Per realisation: the ratio P_X/P_A in each bin on the same seed and phase; then mean and SE = sd/sqrt(n) (ddof 1)
  over the 96 realisations, per bin, per z, per variant. No smoothing, no rebinning, no mode weighting across bins.
- Figure `figures/fig6_enl_k.pdf` / `.png`, style from `figures/style.py`: two stacked panels sharing x, (a) B1 in
  B1's colour and marker (`#0072B2`, circle), (b) B2 in B2's (`#009E73`, triangle). One line + marker set per z:
  z = 0 solid, filled; z = 0.5 dashed, open; z = 1 dash-dot, filled; z = 2 dotted, open. Error bars ±1 SE.
  x: log k (h/Mpc), fixed now, 0.03 to 1; y: linear, E_nl in %. Grey line at E_nl = 0. No horizontal offsets, no fit,
  no reference curve.
- Table in main.tex ("Not final" section): E_nl(k) mean ± SE (%) at the four bins nearest k = 0.1, 0.2, 0.5, 1.0
  h/Mpc (centres 0.0997, 0.1970, 0.4913, 0.9819; chosen from the k row before computing), z = 2, 1, 0.5, 0, B1 and B2.
- Full values (all 40 bins x 4 z x 2 variants, mean, SE, n, plus mode count per bin) to `ez_k.txt`, by `ez_k.py`;
  the figure script reads `ez_k.txt` (no number typed in).
- Caption describes what is plotted only.

### After computing (2026-12-22 ~03:00 UTC): no deviation from the rule above

- `ez_k.py` ran on the committed spectra (k row identical across variants, realisations and z: asserted). L_X(z)
  as in `ez_checks.txt`. Check: the mode-weighted average over 0.5 < k <= 1 of the per-bin means reproduces the
  band E_nl of `ez_checks.txt` (a') to the printed digits (B1 z = 1: 13.122 from the 3-decimal per-bin values vs
  13.121). Fig 6 as specified; most bars are smaller than the markers (caption says so).
- STAGE10 shot noise folded into main.tex as an unregistered diagnostic (n 1). STAGE10's column "E_nl" is
  band(P_B/P_A) - 1 by `round9_shot.py` (no division by L_X), i.e. this draft's E for s101p, not this draft's E_nl;
  it is quoted under STAGE10's label with that statement. STAGE10's gate compares the pk_0.0000 rows over
  0.5 < k <= 1 (not the whole array, and not the band power as a float as in this draft's local gate).

## E_nl(k) for B1 by configuration (written 2026-12-22 ~13:49 UTC, before any ratio of these configurations was computed or plotted; not registered)

Author's ruling (round 9 edits, item 2): E_nl check across configurations, existing spectra only (no runs). Before
writing this rule I read only file presence (A and B1 at every seed and phase), the `pk_*` key list of one B1 file
per configuration, and the k row (bin centres) of `pk_2.0000` of one A file per configuration; no ratio was formed.

- Definition: E_nl(k, z) for B1 = [P_B1(k, z) / P_A(k, z)] / L_B1(z) - 1, at z = 2 (`pk_2.0000`) and z = 0
  (`pk_0.0000`). B1 and A from the same seed and phase in the same configuration; ratio per realisation per bin, then
  mean and SE = sd / sqrt(n) (ddof 1) over the configuration's n realisations. No smoothing, no rebinning, no mode
  weighting across bins.
- L_B1(z) exactly as `ez_checks.py` section (a) / `ez_k.py`: L_B1(z) = [(D_B1(z)/D_B1(0)) / (D_A(z)/D_A(0))]^2 from
  `linear.solve(bg, r, [2, 1, 0.5, 0, 49], start=(1/50, f_core))`, bg = `production._onset_bg(L, 0.05)`, base =
  `cs.Cosmology(omega_m = twin's Omega_m, sigma8 = 0.811)`, f_core = `cs.Gravity(sim.cosmo_for(bg, r, base), n=16,
  box=box, a_init=1/50, steps=200).pm.growth(1/50)[1]`. Scale-independent (linear.py has no k), the same L_B1(z) at
  every k. How N and box enter: N does not enter (f_core always uses an n = 16 mesh; linear.py has no N). The box
  enters only through f_core's `box=` argument (= production.BOX, i.e. P3_BOX, in s8_scale); each configuration's L
  is computed with its own box (512, 512, 256, 128). L_B1(0) = 1 by construction. The script also recomputes
  `production.s8_scale` with each box and compares it with the committed `extra_scale` of the first B1 file, as
  `ez_checks.py` does.
- Configurations (s8, nu = +0.05 onset, A and B1). Every one saved `pk_2.0000` and `pk_0.0000` (key list checked),
  and has A and B1 at every seed and phase listed. Seed sets = the union used by the continuum rule above (every
  realisation in git for that N^3/box):

| N^3 / box (Mpc/h) | seeds x phases p, m (n) | dirs (out/) | bins with centre <= 1 h/Mpc |
|---|---|---|---|
| 256^3 / 512 | 1-32 (n 64) | production 1-4, round3/x2_s8 5-8, round3/x13_s8 9-24, round4/item3 25-32 | 81, k = 0.0157-0.9941 |
| 512^3 / 512 | 1-8 (n 16) | round3/b_512 1-6, round5/item4 7-8 | 81, k = 0.0157-0.9941 |
| 256^3 / 256 | 101-148 (n 96) | round5/item3 | 40, k = 0.0313-0.9819 |
| 128^3 / 128 | 201-296 (n 192) | round6/item1 | 20, k = 0.0626-0.9827 |

  Files: `<dir>/B1_nu+0.05_s8_s<seed><p|m>/result.npz` and `<dir>/A_nu+0.05_s8_s<seed><p|m>/result.npz`. Not used:
  round9b/b256 (256^3/256, seeds 41-42, n 4) and round9/shot (s101p rerun), which are not in the continuum rule's
  union; round2_step2 (no A). None of the four configurations is "not saved".
- Bins: each configuration's own bins (one fundamental k_f = 2 pi / L wide), centre <= 1 h/Mpc; they differ by box
  (k_f = 0.0123, 0.0245, 0.0491 h/Mpc for L = 512, 256, 128). The script asserts the k row and mode counts are
  identical across A, B1, realisations and z within a configuration.
- Table in main.tex ("Not final" section, next to E_nl(k)): per configuration, the bins nearest k = 0.1, 0.2, 0.5,
  1.0 h/Mpc (chosen from the k rows above before computing: L = 512: 0.0985, 0.1964, 0.5033, 0.9941; L = 256:
  0.0997, 0.1970, 0.4913, 0.9819; L = 128: 0.1095, 0.1993, 0.4955, 0.9827), z = 2 and 0, mean ± SE (%), n.
- Full values (every bin, both z, every configuration: k, modes, mean, SE, n, plus L_B1(z) per configuration) to
  `ez_configs.txt` by `ez_configs.py`; the figure script reads `ez_configs.txt` (no number typed in).
- Figure `figures/fig7_enl_configs.pdf` / `.png`, style from `figures/style.py`: two stacked panels sharing x,
  (a) z = 2, (b) z = 0. One colour and marker per configuration (Okabe-Ito, not the variant colours, since all points
  are B1): 256^3/512 `#D55E00` square; 512^3/512 `#0072B2` circle; 256^3/256 `#CC79A7` diamond; 128^3/128 `#56B4E9`
  triangle; thin solid line per configuration, filled markers. Error bars ±1 SE. x: log k (h/Mpc), 0.014 to 1.1;
  y: linear, E_nl in %. Grey line at 0. No offsets, no fit, no reference curve. Caption describes what is plotted only.

### After computing (2026-12-22 ~13:55 UTC): no deviation from the rule above

- `ez_configs.py` ran on the committed spectra (n, box of A and B1 asserted equal per realisation; k row and mode
  counts identical across A, B1, realisations and z within each configuration: asserted). f_core = 0.9999768809506907
  for A and B1 in all three boxes, so L_B1(2) = 1.26338 and L_B1(0) = 1 in every configuration (the box argument does
  not change f_core at the printed precision). s8_scale(B1) recomputed per box: relative -4.1e-15 from the committed
  extra_scale (not bitwise; as ez_checks.py).
- Check: the 256^3/256 rows equal `ez_k.txt` (B1, z = 2 and 0) in every bin, to the printed digits.
- Fig 7 as specified (`figures/make_fig7_enl_configs.py`, reads `ez_configs.txt`).

## Fraction of E_nl reproduced by the growth-history runs (written 2026-12-22 ~14:35 UTC, before any ratio of these runs was computed or plotted; not registered)

Author's ruling: "E(z) test, existing runs only, definition fixed in FIGURE_NOTES first: from the growth-history runs
(round 3 (c) / round 4 item 3), compute the fraction of E_nl reproduced at z = 2, 1, 0.5 and 0, in the band and
versus k, if those runs saved those redshifts. Mean ± SE and n. No interpretation." Before writing this rule I read
only file presence, the `result.npz` key lists and `result.json` metadata (n, box, extra_scale, ic_f); no P value
was loaded and no ratio was formed.

- What the run is (PREDICTIONS.md "Round 3" (c) and its clarification; round 4 item 3; `round3_hist.py`): an LCDM
  run on the onset twin's background (twin's Omega_m and expansion, no exchange, matter conserved) whose linear D(a)
  is made equal to B1's (nu = +0.05 onset, s8) by a scale-independent growth source g(a) = G_eff/G (reading C's
  mechanism), plus a momentum impulse x 0.8433 at onset (a = 0.25), where B1's dD/dln a jumps. Initial delta = B1
  s8's (extra_scale 1.19419, same phases), initial growth rate ic_f = B1's f_delta(a_init) = 0.9999769. Velocities
  are LCDM's; only the linear growth history is B1's. Linear check of the construction: max |D_hist/D_B1 - 1| =
  1.5e-5 (stored per run as `max_rel_D_mismatch`).
- Sets (both 256^3 in 512 Mpc/h, 200 steps; i.e. not the 256^3/256 configuration of `ez_checks.py` / `ez_k.py`, so
  A and B1 are those of the same seeds and phases in 256^3/512, not ez_k's):

| set | history runs | A and B1 (s8, nu = +0.05) | seeds x phases (n) | registered status |
|---|---|---|---|---|
| R4 (round 4 item 3) | out/round4/item3/hist4_s<seed><p,m> | out/round4/item3 | 25-32 x p, m (n 16) | valid (re-registered check) |
| R3 (round 3 (c)-v2 + X2-v2) | out/round3/hist_v2/histv2_s<seed><p,m> | out/production (1-4), out/round3/x2_s8 (5-8) | 1-8 x p, m (n 16) | INVALID (round 3's check vs P_B1) |

  R3 and R4 are reported separately, not pooled. Not used: round 3's first `hist_*` runs (amplitude bug, INVALID),
  X5 `hist512_*` (512^3, n 4), X8 `histB2*` (B2's history, not B1's).
- Saved redshifts: every history run's `result.npz` has `pk_2.0000`, `pk_1.0000`, `pk_0.5000`, `pk_0.0000` (plus
  0.0202, 0.0408, 0.4703, 0.5303, not used); A and B1 have the same four. None of z = 2, 1, 0.5, 0 is "not saved".
- L_X(z) = [(D_X(z)/D_X(0)) / (D_A(z)/D_A(0))]^2, X = B1, hist. L_B1 exactly as `ez_configs.py` (box 512 in f_core).
  L_hist from the history run's own linear D(a) as built in `round3_hist.background()`: `linear.solve(bg, "B1",
  zs, start=(1/50, f0))`, f0 = `linear.solve(bg, "B1", [49]).f_delta[0]` (= ic_f), divided by the same D_A as L_B1.
  So L_hist(z) = L_B1(z) up to the start-value difference f0 vs f_core (printed by the script, with both L's);
  L_hist(0) = 1. The history run is not normalised to L = 1 at z > 0 (it carries B1's growth history), so it is
  divided by its own L_hist.
- Definitions, per realisation i (same seed and phase for hist, B1 and A):
  E_nl,B1,i(z) = [P_B1/P_A]_i / L_B1(z) - 1 and E_nl,hist,i(z) = [P_hist/P_A]_i / L_hist(z) - 1, where [.] is
  `score_production.band` (mode-weighted mean of the per-bin ratio over 0.5 < k <= 1 h/Mpc) for the band, or the
  per-bin ratio for the per-k values.
  F(z) = mean_i(E_nl,hist,i) / mean_i(E_nl,B1,i) (ratio of means). SE by the paired delta method: u_i =
  (E_nl,hist,i - F E_nl,B1,i) / mean(E_nl,B1), SE(F) = sd(u, ddof 1) / sqrt(n). E_nl means with SE = sd/sqrt(n) (ddof
  1). Beside the band F, the mean ± SE of the per-realisation ratio E_nl,hist,i / E_nl,B1,i is printed (at z = 0,
  L = 1, it is the registered q of round 4 item 3 / round 3 (c), a check of the script).
- Per k: every bin with centre k <= 1 h/Mpc (the spectrum's own bins; 256^3/512: 81 bins, k = 0.0157-0.9941); the
  script asserts identical k rows and mode counts across hist, A, B1, realisations and z. Both E_nl values (mean ± SE)
  are reported in every bin; F(k) is reported only where |mean E_nl,B1(k)| > 2 SE(E_nl,B1(k)), otherwise "masked".
- Output: `ez_hist.py` -> `ez_hist.txt` (L's, band rows, per-k rows: set, z, k, modes, E_nl,B1 mean SE, E_nl,hist
  mean SE, F, SE(F) or masked, n). Table in main.tex "Not final" section: band F(z) mean ± SE, n, with the two E_nl
  values, z = 2, 1, 0.5, 0, both sets.
- Figure `figures/fig8_hist_fraction.pdf` / `.png`, style from `figures/style.py`: two stacked panels sharing x,
  (a) R4, (b) R3; one curve per z (F(k) on unmasked bins), line and marker style as fig 6 (z = 0 solid, filled;
  0.5 dashed, open; 1 dash-dot, filled; 2 dotted, open), one Okabe-Ito colour per z (z = 0 `#000000`, 0.5 `#0072B2`,
  1 `#009E73`, 2 `#D55E00`). Error bars ±1 SE. x: log k (h/Mpc), 0.014 to 1.1; y: linear F. Grey lines at F = 0 and 1.
  No offsets, no fit. Caption describes what is plotted only. The figure script reads `ez_hist.txt`.

### After computing (2026-12-22 ~14:45 UTC): no deviation from the rule above

- `ez_hist.py` ran on the committed spectra (seed and phase of hist, A, B1 asserted equal per realisation; n = 256 and
  box 512 asserted for A and B1; k row and mode counts identical across hist, A, B1, realisations and z: asserted).
  f0 (hist start) = 0.9999768809485723 vs f_core = 0.9999768809506907; L_hist = L_B1 = 1.263383, 1.154711,
  1.088266, 1 at z = 2, 1, 0.5, 0 (six digits).
- Check: at z = 0 (L = 1) the mean of the per-realisation ratio is 0.2687 ± 0.0169 (R4) and 0.2623 ± 0.0155 (R3),
  the registered q of round 4 item 3 (0.269 ± 0.017) and of round 3 X2-v2 n 16 (0.262 ± 0.016).
- Masked per-k values (|mean E_nl,B1| <= 2 SE): 8 bin-z pairs in R4, 5 in R3, all at 0.11 <= k <= 0.20 h/Mpc.
- Fig 8 as specified, except the panel labels are "(a) R4" and "(b) R3" (set and seeds given in the caption).

## Article figures of the prose rewrite (written 2026-12-22, before any value was computed or drawn)

### fig9_rk (Figure 1 of the article): R(k)

- Data: 256^3 in 256 Mpc/h, nu = +0.05, fixed sigma8, z = 0, seeds 101-148 x 2 phases (n 96). A and B1 from out/round5/item3,
  B2 from out/round7/ref (the same realisations). Committed spectra only.
- Per bin: r = P_B/P_A for each realisation (same seed and phase), then mean and SE = sd/sqrt(n) (ddof 1). No rebinning, no smoothing.
- Range: every bin whose centre is at or below half the Nyquist wavenumber, k <= pi N / (2 L) = 1.571 h/Mpc.
- Drawing: line = mean, band = +-1 SE, colours of the other figures (B1 blue, B2 green, dashed for B2). Log k axis, linear R axis.
  Grey line at R = 1; the band 0.5 < k <= 1 shaded. No fit, no mark.
- Gate: the mode-weighted band mean per realisation, averaged, must give round7/scores.txt's +4.012 +- 0.201 % and
  +13.011 +- 0.272 %. If not, no figure.

### fig10_excess_nu7: E(nu), all seven couplings

- As fig 2, with nu = -0.02, -0.01 (out/round8/scores.txt, item 1 table) and +0.035 (item 2 table) added. Same symbols, same
  dashed reference lines (proportional through each rule's own nu = +0.05 point; not a fit). fig 2 stays as it is, for the Supplement.
- Article versions of figs 1, 3 and 4 are not redrawn; only captions change.

## R(k) and resolution (rulings on round 17; written 2026-12-22 before any 128 Mpc/h spectrum was loaded for this)

Already seen: R(k) of the headline configuration up to k = 1.571 (fig9_rk) and the band ratios of STAGE7. Not seen: R(k) per bin in the
128 Mpc/h box. Committed spectra only; no new runs; not a registered test. Script r_of_k.py, output r_of_k.txt.

- Configurations, z = 0, nu = +0.05, fixed sigma8, B1 and B2 over A:
  H = 256^3 in 256 Mpc/h (spacing 1, seeds 101-148 x 2, n 96; round5/item3, B2 from round7/ref);
  L1 = 128^3 in 128 Mpc/h (spacing 1, seeds 201-296 x 2, n 192; round6/item1);
  L05 = 256^3 in 128 Mpc/h (spacing 0.5, seeds 201-400 x 2, n 400; round6/item2).
- r = P_B/P_A per realisation and bin (same seed and phase); mean, SE = sd/sqrt(n), ddof 1. No rebinning, no smoothing.
- Agreement of L1 and L05, per rule: paired on the 192 common realisations, d = r(L05)/r(L1) - 1 per bin, mean and SE. Both have
  the same box and so the same bins (checked in the script). Two limits, both counted from the lowest k without a break:
  (a) k_2SE = the last bin before the first one with |mean d| > 2 SE; (b) k_1% = the last bin before the first with |mean d| > 1 %.
  About 1 bin in 20 exceeds 2 SE by chance and bins are correlated, so all bins that fail (a) are listed too. Also (c), stricter:
  the last bin before the first with |mean d| + 2 SE > 1 %.
- R at k = 1.0, 1.25, 1.5, 2.0: linear interpolation in k between the two neighbouring bin centres, per realisation, then mean and
  SE. Values above half the Nyquist wavenumber of a mesh (1.571 at spacing 1, 3.142 at spacing 0.5) are marked.
- Gates: the mode-weighted band means must reproduce STAGE7/8: H +4.012, +13.011 %; L1 1.0396, 1.1268; L05 1.0339, 1.1247.
- Figure 1 (fig9_rk, redrawn): H as before (solid lines, +-1 SE bands), L05 overlaid as thinner dotted lines with +-1 SE bands,
  same colour per rule; band shaded; k to half the Nyquist wavenumber of the headline mesh. L1 is not drawn.
