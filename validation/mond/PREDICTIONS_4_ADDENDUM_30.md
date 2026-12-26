# Thirtieth addendum to PREDICTIONS_4.md: the one-body check at 2.06 a0 FAILED for `simple`

Written 11:52 EST, 26 December 2026, ruling of 26 December, 12:10 EST. No force or boost value. Addendum 29 is left as it stands; where the two differ, this one holds.

## 1. Correction of addendum 29

Addendum 29, section 3, says that check 3 was not made at 2.06 a0. It has been made since, on 26 December: one body against the independent solve, 82 points, mark 0.010.

- **`simple`: FAILED.** 0.01002 against 0.010, 1 of 41 points, at s = 10, theta = 180 deg. It is over by less than the reference's stated accuracy of 0.001. It stays FAILED.
- **`standard`: passed.** 0.0064, 0 of 41.
- The marks were written down before any run, in a private record. The solver values were fixed by their SHA-256 before the reference was run, and the two were compared once. The reference comes from code that shares nothing with the solver; it was run by the same session as the solver.
- Without a mark: with the step from r/8 to r/16 added, the difference at s = 10 is 0.0008. The miss comes from the body size r/8, for which the 2.06 a0 table has no correction. The table's own entries around that place, at q = 0.1, are flagged.

## 2. A minimum of the body-size error at 2.06 a0

Addendum 29 also says that this column has no minimum. **That is changed, after the result of the check had been seen.** At q = 0.1, theta below 45 deg and s = 0.5 to 1.5 the body-size error is at least **0.0077** for both functions. This is the largest difference of the check in that region
(s = 0.8, theta = 15 deg, `simple`), by the rule of addenda 24 to 26. The minimum can only raise the error. A settling run may lift it later, as at 1.93 a0; none has been made at 2.06 a0.

## 3. The 2.06 a0 table is rebuilt once

Only the error column and the metadata change, not the values. A trial build made before this text flags 687 (`simple`) and 261 (`standard`) of 2548 entries; without the minimum, 666 and 240. M4b, M5, Q3 and Q4 stay FAILED as well.
