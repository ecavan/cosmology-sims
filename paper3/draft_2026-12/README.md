# Paper 3 draft skeleton (2026-12-20)

`main.tex`: methods and registered results only. No introduction, discussion or conclusions. Compiles with
pdflatex or tectonic (`tectonic main.tex`); the PDF is not committed.

Built from `paper3/` on branch paper3-stage0 at 5c30b51. Every table row is copied from the committed file named under
the table (STAGE2-STAGE7, REPORT_B1PRIME, `out/`), at that file's rounding. No number was computed for this draft.

Contents:
1. Methods: the readings (A, B1, B1p, B2, uniform-G C, C_BC, twin), each quoted from linear.py, STAGE0/1,
   PREDICTIONS.md or PREDICTIONS_B1PRIME.md; the linear equations in linear.py's form; statistics; a run-settings
   table per round (N, box, mesh spacing, seeds, normalisation, split, code commit).
2. Results: one table (or block) per registered item, rounds 1-6 and B1p. Round 7 (STAGE8, in progress at 121633c): the
   item-2 gate table (PASS) and an empty slot for items 1-3, the reference and the offset.
3. Registered tests that failed: A (pass/fail marks), B (negative outcomes of registered readings; INVALID validity
   checks), C (STAGE1 pre-production code tests).
4. Registered items with no result, and why.
5. Registration-status notes: where the order of registration and data, or the rule applied, is not plain.
