# Twenty-seventh addendum to PREDICTIONS_4.md: body-size runs at 1.93 a0, and corrections to the 1.8 a0 record

Written 21:14 EST, 24 December 2026, ruling of 21:20 EST.

## 1. Runs A1 and A2, 1.93 a0

**What was known.** This rule was set **after the list of errors at 1.8 a0 had been seen** and before any A1 or A2 run: the second session's files of 21:13 EST hold the code for them and no result, and its notes say that they wait for this text. A1 and A2 replace a bound by
measurements. **This can lower an error column.** There is no new mark; Q3 and Q4 of addendum 13 are reported.

- **A1:** r/8, r/16 and r/32 at 8 cells per radius, 4 s box; theta = 0, 45, 90, 135, 180; all q; both functions; the 7 grid values of s from 5.58 to 14.43.
- **A2:** the same at the 9 grid values from 16.9 to 60.
- **Body-size column there.** Where r/8 is kept: abs(r/16 - r/8) + abs(r/32 - r/16). Where r/16 is used (s = 5.58 only): abs(r/32 - r/16), doubled if Q3 fails at that s. Between tested angles: the larger neighbour.
- At s = 15 to 60, where runs in the 2 s box exist too, the larger value counts.
- An s that is not complete by 08:30 EST on 25 December keeps its old column.

## 2. Other rules at 1.93 a0

- **r/8 is kept at s = 1.572 and 1.842.** This follows from addendum 14: they lie between a tested s that did not pass (1, by Q4) and one that did (2).
- **The r/16 error is doubled at s = 4.3 and 6 for both functions,** because Q3 failed there (at 4.3 for `standard` only).
- **The resolution floor is F = 0.0025,** the value measured at 1.93 a0. It is not borrowed from 1.8 a0 (0.0020), although addendum 18, item 5, would have allowed that.

## 3. 2.06 a0

A stop inside the 2.06 a0 table ends that table only. Runs with 8 and 16 cells (4 s box) are then made at its missed points, and nothing else for it.

## 4. The 1.8 a0 record: what was missing

- **Marks of addendum 13, scored by the second session at 1.8 a0 and never entered here** (main file): Q1 passed, Q2 passed, **Q3 FAILED (98 of 560), Q4 FAILED (11 of 280)**. They are now in TEST_RECORD.md. The table files of 18:07 EST do not name them.
- **A third deviation from the registration, an error of this session.** Addendum 14 says that the body-size column at 6 < s <= 10 comes from the 4 s box runs of addendum 13. The column was built from the 2 s box runs of addenda 6 and 7
  instead. From runs on file, at the grid values s = 6.54, 7.66 and 8.97, the registered column is larger by at most 0.0022 (`simple`) and 0.0009 (`standard`), and smaller by at most 0.0003. No further point goes above 0.01. Table values do not change.
- **The direct check of the body-size correction at s = 1.5 to 6 (addenda 13 and 14) had not been made when the table was called final.** The second session's direct r/16 runs in the 8 s box are that check. They are not complete.

## 5. The 1.8 a0 files are rebuilt once

- At 6 < s <= 10 each entry of the body-size column takes the **larger** of the two: the 2 s box runs and the 4 s box runs. This was ruled after both had been compared. It differs from addendum 14, and no entry is below the registered column.
- The files are rebuilt **once**, when the r/32 comparison of addenda 22 and 23 and the 16-cell runs at q = 1 are in. The result of the direct check goes into the same build, by the rule of addendum 14.
- The new files get new SHA-256 sums. The files of 18:07 EST are kept, and both sets are listed with what changed.
- The metadata must carry everything in section 4. **Until then the 1.8 a0 table is not final.**
