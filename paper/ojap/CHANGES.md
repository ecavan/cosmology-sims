# Software paper, OJAp revision (2026-12-15)

Rebuilt from the v2.1.4 draft PDF (the original LaTeX is not in the repo). Build: `latexmk -pdf main.tex`.
Class is revtex4-2; OJAp's template (openjournal.cls) is a revtex wrapper, a one-line switch.

## What changed, against the Astronomy and Computing desk rejection (ASCOM-D-26-00620)

1. "No clear advance over FML / MG-PICOLA / Hi-COLA": the introduction now says plainly what is integration of
   known methods and what is not (screened gravity solved on the force mesh; non-conserved matter, uniform
   creation and removal being the new reading; a dated test record with failures). New Sec. III on energy
   exchange (readings A, B1, B2, C, C_BC) with its Stage 0/1 tests. New Sec. V: capability table + slot for the
   head-to-head benchmark.
2. "Limited validation": Sec. IV is now a claim-to-test table (about 45 tests from STATUS.md, failures in bold)
   plus a "What is not validated" list that narrows claims and proposes the missing tests.
3. Fig. 7 (duplicated Table 1) dropped.

## Marked slots (orange, bracketed in the PDF)

Filled (2026-12-18):
- [BENCH] FML head-to-head, from branch claude/project-thread-uf2bkc (a45e76a), scripts and logs in
  paper/benchmark_fml/: abstract, intro, Sec. V text and Table VI, conclusions. GR agrees to 5e-6; the frozen TSC
  setting failed (FML's f(R)/DGP solvers stop at the first step), so CIC was run after that failure and is labelled
  as such; f(R) within 0.005; nDGP 0.015 low with FML's default stopping rule, within 0.004 with its relative rule.
  Cost 1.3x (GR), 3.2x (f(R)), 8.8x (nDGP) FML's wall time; memory 0.6-0.8x.
- [V2] extra tests, marks in V2_TESTS.md, scripts and logs in validation/v2x/ (see its README): results in the
  gravity, time-stepping and symmetron rows, Sec. IV.B, the not-validated list and the Scope paragraph.

Still open:
- [P3] first production round of paper 3: Sec. III.D figure and text, performance cost per run.
- [REL] the energy-exchange code (reading B, C_BC) is only on paper3-stage0; the paper needs a release (v2.2).
- [CHECK] Table V cells against each code's current documentation.

## Open points

- OJAp posts on arXiv first: an arXiv endorsement (astro-ph.IM) is needed.
- OJAp's author page could not be read from here (blocked); template and AI policy unverified.
- Novelty of reading B ("not in any public N-body code, to our knowledge") needs a literature check.
- Several bib entries were written from memory; check DOIs before submission.
- Record inconsistency: the B7.2/B8.3 scripts use a 3 % mark, STATUS.md and the paper's earlier draft say 2 %.
  The paper uses 2 % (the stricter); both results pass either way (1.32 %, 0.83 %).
