# Paper 3 first draft: methods and results (2026-12-20)

`main.tex`: methods and registered results only. No introduction, discussion or conclusions. Compiles with
tectonic (`tectonic main.tex`, from this directory so that `figures/` resolves); the PDF is not committed. Each figure
is included with `\IfFileExists`, so the PDF compiles without it.

Built from `paper3/` on branch paper3-draft after the merge of paper3-stage0 at ead59275 (STAGE10). Every number
is copied from the committed file named after it (STAGE2-STAGE10, REPORT_B1PRIME, PREDICTIONS*.md, `out/`), at that
file's rounding, except the arithmetic listed below.

Contents:
1. Methods: readings (A, B1, B1p, B2, uniform-G C, C_BC, twin), quoted from linear.py, STAGE0/1, PREDICTIONS.md or
   PREDICTIONS_B1PRIME.md; linear equations in linear.py's (s_B, s_D, g) form; statistics (mean ± SE, ddof 1; pairing;
   the band estimator as STAGE8's clarification states it; the 2-SE rules; the delta method for rho); run settings
   (codes and builds, grids, boxes, spacings, seeds, outputs, couplings, fa/s8) and the per-round settings table.
2. Results: (2.1) B1p and its mesh convergence (1c and round 6's g at 2 Mpc/h both quoted, difference not
   resolved); (2.2) mesh spacing and box size of B/A, with the systematic stated as the files support it; (2.3) mesh
   and box evidence side by side: B1/A for every s8 configuration in git (11 rows), the fa B1/A in their own table
   (2 rows, computed in this draft, beside the linear [D_B1/D_A]^2 at z = 0; ruling D2) and the three measured
   corrections, no combined systematic; (2.4) the large-scale offset at fixed sigma8 (STAGE6 item 2 is the standing
   reading; STAGE5's post hoc attribution only in 2.8.4 and the notes); (2.5) round 7 (E(nu), rho, sign flip, gate,
   deviation 1, estimator clarification; the E(nu) table also carries round 8's rows); (2.6) round 8 (STAGE9: gate,
   B1 = B2 check, item 1 "linear in nu (negative side)", item 2 E(+0.035) and the registered positive-side fit,
   and a post hoc fit E = a nu + b nu^2 over all seven nu points, `fit_enu.py`, output `fit_enu.txt`, rule in
   FIGURE_NOTES.md written before fitting); (2.7) the halo mass function
   ratio, computed for this draft from saved outputs (not registered; counts per bin, n, and the weighted halo mass
   definition with code lines); (2.8) every other registered
   reading, by round (rounds 1-6).
3. Registered tests that failed: A (pass/fail marks; 73 rows), B (negative outcomes and INVALID; 15), C (STAGE1; 8).
   Rounds 7 and 8 have none.
4. Registered items with no result. 5. Registration-status notes.
6. Not final: E(z) pending linear and shot-noise checks (ruling D1). The E(z) table, the linear ratio L_X(z),
   E_nl(z), the k <= 0.05 cross-check and the shot-noise check (`ez_checks.py`, output `ez_checks.txt`;
   one-realisation rerun by `rerun_weights.py`, outputs outside git in ~/p3local/). Rules in FIGURE_NOTES.md,
   "Rulings D1, D2 and the E(z) checks", written before computing. The local rerun failed its gate and is not used; the
   shot-noise numbers are STAGE10's pod rerun (build 3a56623; gate PASS; unregistered diagnostic, n 1;
   `out/round9/shot.txt`), with STAGE10's "E_nl" labelled as given (it is band(P_B/P_A) - 1, no 1/L_X).
   E_nl per k bin (40 bins with centre k <= 1, z = 2, 1, 0.5, 0, n 96): `ez_k.py`, output `ez_k.txt`, table at four
   bins and fig 6 (`figures/make_fig6_enl_k.py`); rule in FIGURE_NOTES.md, "E_nl as a function of k", written before
   computing. Run: `nice -n 15 python ez_k.py > ez_k.txt`, then `python figures/make_fig6_enl_k.py` from `figures/`.
   E_nl per k bin for B1 by configuration (256^3/512 n 64, 512^3/512 n 16, 256^3/256 n 96, 128^3/128 n 192; z = 2, 0):
   `ez_configs.py`, output `ez_configs.txt`, table at four bins and fig 7 (`figures/make_fig7_enl_configs.py`); rule in
   FIGURE_NOTES.md, "E_nl(k) for B1 by configuration", written before computing. Run: `nice -n 15 python ez_configs.py >
   ez_configs.txt`, then `python figures/make_fig7_enl_configs.py` from `figures/`.
   Fraction of E_nl reproduced by the growth-history runs (round4/item3 hist4_* seeds 25-32 and round3/hist_v2
   histv2_* seeds 1-8, each n 16, 256^3/512, with A and B1 of the same seeds; z = 2, 1, 0.5, 0; band and per k):
   `ez_hist.py`, output `ez_hist.txt`, band table and fig 8 (`figures/make_fig8_hist_fraction.py`); rule in
   FIGURE_NOTES.md, "Fraction of E_nl reproduced by the growth-history runs", written before computing. Run: `nice -n
   15 python ez_hist.py > ez_hist.txt`, then `python figures/make_fig8_hist_fraction.py` from `figures/`.
Appendix A. Continuum extrapolation (analysis, not registered on pods; not used as a correction; short note):
   B/A(k, h) = R0(L, k)[1 + a (k h)^p] fitted to the committed spectra, hold-out test predicting h = 0.5 from h = 2
   and 1, box term [1 + b/L] labelled post hoc (author's ruling). Fig 5 is not in the PDF (file kept). Method
   registered in FIGURE_NOTES.md (commit 17b07550) before any spectrum was loaded; `fit_continuum.py` (scipy; output
   `fit_continuum.txt`, `fit_continuum.npz` for fig 5), run `OMP_NUM_THREADS=4 nice -n 15 python fit_continuum.py >
   fit_continuum.txt` (~6 min).

Figures (made separately; see FIGURE_NOTES.md): fig1_ba_spacing, fig2_excess_nu, fig3_g_spacing, fig4_offset_k, fig5_continuum_resid (not in the PDF), fig6_enl_k, fig7_enl_configs, fig8_hist_fraction (Not final section).

## Arithmetic in this draft (inputs from the files named)

- B1p 1d SE, n 2: |(-1.16) - (-0.92)| / 2 = 0.12 % (REPORT_B1PRIME.md, 1d).
- Round 7 gate SE, n 2: |a - b| / 2 of the per-phase values (out/round7/gate.txt), e.g. B1 z = 0:
  |0.00226 - (-0.00660)| / 2 = 0.443 %. (Done in the skeleton; caption now says so.)
- Mean ± 2 SE intervals (STAGE6/STAGE7 values): B1 c2 -0.054 ± 0.459 % -> [-0.972, +0.864]; B1 c3 -0.922 ± 0.430 % ->
  [-1.782, -0.062]; B1p c -0.077 ± 0.458 % -> [-0.993, +0.839]; B2 c +0.569 ± 0.619 % -> [-0.669, +1.807]; round 5
  item 3 +0.01 ± 0.30 % -> [-0.59, +0.61]; round 6 item 1 -0.05 ± 0.41 % -> [-0.87, +0.77].
- Computed from committed outputs (2026-12-21) by `results_extra.py` (output `results_extra.txt`; rules in
  FIGURE_NOTES.md, "Rules for added results", written before computing): (i) E(z) for B1 and B2 at z = 2, 1, 0.5, 0
  (256^3/256 Mpc/h, s8, n 96; z = 0 reproduces out/round7/scores.txt); (ii) n(M) ratio B/A at z = 0 in five bins
  (same set); (iii) B1/A for 13 configurations: the 11 s8 values reported in STAGE/out files are reproduced at their
  rounding; round4/item3 (1.0288 ± 0.0021, n 16; the file gives E_B1 = +0.0288 ± 0.0021) and the two fa rows
  (0.6561 ± 0.0005, n 8; 0.6576 ± 0.0008, n 4) are reported in no other file.
- Run with: `OMP_NUM_THREADS=1 nice -n 15 python results_extra.py` (numpy only).
- `ez_checks.py` needs cosmology_sims (linear.solve's start uses the core's IC growth rate): run with a venv that
  has the package built from this tree (`maturin develop --release`), `OMP_NUM_THREADS=1 nice -n 15 python
  ez_checks.py > ez_checks.txt`. `rerun_weights.py`: see its docstring (production.run_job unchanged; only
  sim.run's returned run_to is wrapped to read sum w, sum w^2).
- Post hoc fit of E(nu) (`fit_enu.py`, output `fit_enu.txt`; scipy for the p-value): run `nice -n 15 python
  fit_enu.py > fit_enu.txt`. Inputs are the 14 table values copied from STAGE8/STAGE9.
- Round 8 gate SE, n 2: |a - b| / 2 of the per-phase values (out/round8/gate.txt).
- No other number is computed. No systematic on B/A is combined or estimated.
