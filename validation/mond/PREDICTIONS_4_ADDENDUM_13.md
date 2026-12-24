# Thirteenth addendum to PREDICTIONS_4.md, 24 December 2026: runs at N = 1024 (marks Q0 to Q4)

The same solver, run by a second session on a larger machine. Values-free. **Q0 had already been run and passed when this was published;** Q1 to Q4 and the comparison below had not been started. The results
of addenda 6 to 9 were known, among them that 8 to 16 cells in the 4 s box changed no tested value by more than 0.0017, and that J2 (the rate) FAILED.

All are scored on the main (self-force subtracted) values, with the unsubtracted ones beside them. eta components as in PREDICTIONS_4.md, in GM/r^2.

| | runs | pass mark |
|---|---|---|
| Q0 port check | 20 reference solves repeated on the other machine | every component within 1e-6. Run before publication: 20 of 20, largest difference 1.6e-15 |
| Q1 cells | r/8, 8 s box, 16 cells (N = 1024) against 8 (N = 512) | abs(16 - 8) at most 0.005 per component |
| Q2 body size | 4 s box, 8 cells per radius: r/16 (N = 512), r/32 (N = 1024) | abs(r/32 - r/16) at most 0.005 per component for s <= 4.3 |
| Q3 rate | the same with r/8 (N = 256) | abs(r/32 - r/16) at most 0.6 times abs(r/16 - r/8), or both below 0.0005 |
| Q4 momentum | r/32 of Q2 | abs(m1 a1 + m2 a2) / (G m1 m2 / r^2) at most 0.005, external field removed |

**Matched source edge**, as in addendum 6. 4 s box: 6, 12, 24 empty layers at N = 256, 512, 1024. 8 s box: 12 and 24 at N = 512 and 1024.

**Direct check of the correction, no mark.** Radius r/16, 8 cells, 8 s box, N = 1024, at the grid values of s from 1.5 to 15, all theta and q, both functions. Rule, fixed now: where these agree with the corrected
table within 0.002 in both components, the table stands and its metadata says that it was confirmed directly. Where they do not, these values replace the table's in that range, and that is
reported before it is done.

s = 3 and 4.3 are test points. They are not on the table's grid of 49 values.
