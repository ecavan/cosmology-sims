# Release check 2.3.0 (registered before the build and the runs)

Not a science run. Question: does release-2.3.0 (4a97f4e3, head of PR 2) reproduce committed spectra?

- Build: a fresh clone at 4a97f4e3 in its own environment; same compiler installation, numpy and scipy versions as the
  environment used for rounds 4 to 10. The release's own production.py is run, unmodified.
- Jobs: A_nu+0.05_s8_s101p and B1_nu+0.05_s8_s101p (256^3, box 256, split 4, 200 steps, 8 threads).
- Reference: paper3/out/round5/item3/<job>/result.npz (core 3a56623, scripts 950543b, 8 threads).
- Mark, per file: PASS if every z = 0 spectrum (pk_0.0000 and tpi_0.0000) is bitwise equal; otherwise FAIL, with the
  largest relative difference. Expectation: PASS for both. Other arrays are listed as descriptive.
- On FAIL: report; change nothing.

Comparison: release_check_230.py.
