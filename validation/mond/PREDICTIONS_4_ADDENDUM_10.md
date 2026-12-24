# Tenth addendum to PREDICTIONS_4.md, 24 December 2026: M5 on the full grid, and 16-cell runs

Rulings of 09:55 and 10:15 EST, published before the full-grid M5 is scored and before any 8-cell Stage 2 result exists. Known: the addendum 6 runs, where three of 112 components at s = 3
and 4.3 changed by more than the 0.010 of M5, and where 8 to 16 cells changed no tested value by more than 0.0017 (176 values).

**M5.** The mark stays 0.010. A miss is recorded as FAILED, but does not stop the work; the box and correction runs go on. Every other mark still stops it.

**16-cell runs.** At every grid point of the main file whose err_r + err_t exceeds 0.01, each being the sum of its resolution, body-size and box columns: 16 against 8 cells,
4 s box, r/8, matched source edge (24 and 12 empty layers), bodies alone run directly. There err_res = max(abs(16 - 8), F). The table still quotes the 8-cell value of the 8 s box. The metadata
lists every such point with abs(8 - 4) and abs(16 - 8), and says why: abs(8 - 4) measures the error of the 4-cell value, which is larger than that of the 8-cell value it stands in for.
If any abs(16 - 8) exceeds 0.005, work stops. If not all fit into the 12 hours (17:19 EST), s <= 5 comes first; the rest keep abs(8 - 4) and are listed. Nothing is relaxed to make them fit.

**Body-size column above theta = 135 deg:** the largest value over the tested angles at that s and q, as in addendum 7. If time remains after everything else: r/8, r/16, r/32 at theta = 180, s = 1, 2, 3.

**Two files at q = 1:** they agree to 0.0010, not exactly; the metadata says so.
