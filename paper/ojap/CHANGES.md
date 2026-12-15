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

- [BENCH] head-to-head with FML / MG-PICOLA: abstract sentence, intro, Sec. V table and text, conclusions.
- [P3] first production round of paper 3: Sec. III.D figure and text, performance cost per run.
- [V2] proposed extra tests, not yet run (need numpy/scipy/cosmology-sims installed, or a pod / the Mac):
  - F4 and F6, r_cH0 = 0.5 and 2, against e-MANTIS / nDGPemu at z = 0 and 1 (B7.2/B8.3 setup, 2 % mark);
  - COLA-20 vs PM-200 with the screened solvers (D4 setup, 1 % mark);
  - symmetron: homogeneous field vs background ODE; static planar wall vs tanh; wall oscillation frequency.
- [REL] the energy-exchange code (reading B, C_BC) is only on paper3-stage0; the paper needs a release (v2.2).
- [CHECK] Table V cells against each code's current documentation.

## Open points

- OJAp posts on arXiv first: an arXiv endorsement (astro-ph.IM) is needed.
- OJAp's author page could not be read from here (blocked); template and AI policy unverified.
- Novelty of reading B ("not in any public N-body code, to our knowledge") needs a literature check.
- Several bib entries were written from memory; check DOIs before submission.
