# Paper 3 first draft: methods and results (2026-12-20)

`main.tex`: methods and registered results only. No introduction, discussion or conclusions. Compiles with
tectonic (`tectonic main.tex`, from this directory so that `figures/` resolves); the PDF is not committed. Each figure
is included with `\IfFileExists`, so the PDF compiles without it.

Built from `paper3/` on branch paper3-draft after the merge of paper3-stage0 at fdf86f2 (STAGE8 final). Every number
is copied from the committed file named after it (STAGE2-STAGE8, REPORT_B1PRIME, PREDICTIONS*.md, `out/`), at that
file's rounding, except the arithmetic listed below.

Contents:
1. Methods: readings (A, B1, B1p, B2, uniform-G C, C_BC, twin), quoted from linear.py, STAGE0/1, PREDICTIONS.md or
   PREDICTIONS_B1PRIME.md; linear equations in linear.py's (s_B, s_D, g) form; statistics (mean ± SE, ddof 1; pairing;
   the band estimator as STAGE8's clarification states it; the 2-SE rules; the delta method for rho); run settings
   (codes and builds, grids, boxes, spacings, seeds, outputs, couplings, fa/s8) and the per-round settings table.
2. Results: (2.1) B1p and its mesh convergence; (2.2) mesh spacing and box size of B/A, with the systematic stated as
   the files support it; (2.3) the large-scale offset at fixed sigma8; (2.4) round 7 (E(nu), rho, sign flip, gate,
   deviation 1, estimator clarification); (2.5) every other registered reading, by round (rounds 1-6).
3. Registered tests that failed: A (pass/fail marks; 73 rows), B (negative outcomes and INVALID; 15), C (STAGE1; 8).
   Round 7 has none.
4. Registered items with no result. 5. Registration-status notes.

Figures (made separately; see FIGURE_NOTES.md): fig1_ba_spacing, fig2_excess_nu, fig3_g_spacing, fig4_offset_k.

## Arithmetic in this draft (inputs from the files named)

- B1p 1d SE, n 2: |(-1.16) - (-0.92)| / 2 = 0.12 % (REPORT_B1PRIME.md, 1d).
- Round 7 gate SE, n 2: |a - b| / 2 of the per-phase values (out/round7/gate.txt), e.g. B1 z = 0:
  |0.00226 - (-0.00660)| / 2 = 0.443 %. (Done in the skeleton; caption now says so.)
- Mean ± 2 SE intervals (STAGE6/STAGE7 values): B1 c2 -0.054 ± 0.459 % -> [-0.972, +0.864]; B1 c3 -0.922 ± 0.430 % ->
  [-1.782, -0.062]; B1p c -0.077 ± 0.458 % -> [-0.993, +0.839]; B2 c +0.569 ± 0.619 % -> [-0.669, +1.807]; round 5
  item 3 +0.01 ± 0.30 % -> [-0.59, +0.61]; round 6 item 1 -0.05 ± 0.41 % -> [-0.87, +0.77].
- No other number is computed. No systematic on B/A is combined or estimated.
