# Record of every test, with its outcome

Kept from 24 December 2026. Differences only; no force or boost value. A FAILED test stays FAILED, also when a later version replaces it.
"Main" is the self-force subtracted file, "unsub." the other. The metadata of the force table lists the same tests.

| test | marks | outcome | what followed |
|---|---|---|---|
| Round 1, test c (`simple`, total) | PREDICTIONS.md | **FAILED** | stays FAILED, not replaced |
| Round 1, test e (`simple`, arg) | PREDICTIONS.md | **FAILED** | stays FAILED; the self-force subtraction was introduced because of it |
| Round 1, the other 22; follow-up, 16 | PREDICTIONS.md, _2 | passed | |
| M4a momentum, unsub. | PREDICTIONS_4 | **FAILED** 0.0390 vs 0.02, 8/240 | the subtracted file is the main one, by the registered rule |
| M4b momentum, main | PREDICTIONS_4 | passed 0.0047 vs 0.005 | |
| M5 early, 4 to 8 cells | PREDICTIONS_4 | **FAILED** 0.0133 vs 0.010, 3/310 (unsub. 0.0615, 61/310) | stays FAILED; the full grid scores M5 afresh |
| M6 body size, r/8 to r/16 | PREDICTIONS_4 | **FAILED** 0.0162 vs 0.005, 21/248 (unsub. 0.1657, 90/248) | body-size tests K and J. M6 changed the mesh together with the radius |
| M7 box, 8 s to 16 s | PREDICTIONS_4 | passed 0.0012 vs 0.005 (unsub. 0.0013) | |
| M7b (i) box at small s | addenda 2, 3 | passed 0.0024, 0.0005 (unsub. 0.0008, 0.0001) | |
| M7b (ii) box, convergence | addenda 2, 3 | **FAILED** 1/112, 0.00054 vs 0.0005 (unsub. passed) | stays FAILED, no further test |
| M8 symmetry | PREDICTIONS_4 | passed | |
| M1, M2 early | PREDICTIONS_4 | passed 0.0006 vs 0.003; 0.0038 vs 0.010 | the full grid scores them again |
| K1 size, r/16 to r/32 | addendum 4 | **FAILED** 0.0165 vs 0.005, 8/176 (unsub. 0.5741, 49/176) | replaced by J1: r/32 had 4 cells per radius, r/16 had 8 |
| K2 rate | addendum 4 | **FAILED** 93/176 (unsub. 112/176) | replaced by J2 and J4, for the same reason |
| K3 explanation, r/16 to r/32 | addendum 4 | passed 0/56 (unsub. **FAILED** 9/56) | |
| A1, first wording | not run as a test | **FAILED** 0.0146 vs 0.002, 30/66 | scored from runs already seen. Confounded because the two sides had different cells (8 and 4 per radius). Replaced by A1b |
| A2 (i) resolution, 8 to 16 cells | addendum 5 | met 0.0019 vs 0.005 (unsub. 0.0044) | |
| A2 (ii) resolution, halving | addendum 5 | **FAILED** 31/150 (unsub. 11/150) | replaced by A2b: the source ended at different distances on the three meshes |
| A2b (i) resolution, 8 to 16 cells, matched edge | addendum 6 | passed 0.0017 vs 0.005, 0/176 (unsub. 0.0042) | |
| A2b (ii) resolution, halving | addendum 6 | **FAILED** 27/150 (unsub. 6/150) | stays FAILED; by the rule set before the run, work went on. No extrapolation in resolution is made |
| J1 size, r/16 to r/32, s = 3, 4.3 | addendum 6 | passed 0.0016 vs 0.005, 0/112 (unsub. **FAILED** 0.0059, 3/112) | |
| J2 rate | addendum 6 | **FAILED** 39/160, of which 36 at s = 10 (unsub. **FAILED** 62/160) | the rate is not established; the body-size error is doubled |
| J3 size step in the 2 s and 4 s boxes | addendum 6 | passed 0.0005 vs 0.002, 0/160 (unsub. **FAILED** 0.00201, 2/160) | |
| J4 order | addendum 6 | **FAILED** median -0.10 vs 0.74; 26 of 83 have no order (unsub. **FAILED** -9.2; 46 of 101) | as J2 |
| A1b size step in the 4 s and 8 s boxes, 4 cells | addendum 6 | passed 0.0001 vs 0.002, 0/132 (unsub. 0.0001) | |
| Check 3, one body, official (corrected at s = 3, 4.3, 10) | addenda 6, 7 | passed 0.0055 vs 0.010, 0/60 | our values were fixed before the reference was seen; the reference's stated accuracy is 0.001 |
| Check 3, as the table is delivered (corrected at s = 1.5 to 6): the gate | addendum 7 | passed 0.0094 vs 0.010, 0/60 | gate met at every s. The largest is at s = 10, where the table is not corrected. Without any correction: the same 0.0094 |
| Range of the body-size correction, main file | addendum 7 | s = 1.5, 2, 3, 4.3, 6 pass for both functions; 8 misses for `standard`; 10 is out | the correction applies at grid points from s = 1.5 to 6, nowhere else. Fixed before the check 3 reference was seen |
| Body-size changes at s = 0.3 to 2, existing runs, main file | addendum 9 | met 0.0021 vs 0.005 (unsub. 0.0035) | applied again to new runs |
| The same at s = 0.5, 0.75, 1, down to r/32, main file | addendum 9 | met 0.0017 vs 0.005 (unsub. 0.0025) | Stage 2 went on |
| Bodies alone by a spline in x, 4 cells | addendum 8 (no mark) | **not usable**: up to 0.028 from direct runs | replaced by direct runs in the peak, addendum 11: within 0.00005 |
| Stage 2, 4 cells: M1, M2, M3a, M8, main file | PREDICTIONS_4 | passed 0.0009 vs 0.003; 0.0044 vs 0.010; 0.0011 vs 0.003; 0.00002 vs 0.001 (unsub. passed too) | |
| One-body value at r/32 against the reference, s = 1, theta = 0 | addendum 12 | **not met** in the strict reading: 0.0022 vs 0.002 (`simple`, box error taken off); 0.0017 without that step | the 0.0055 minimum of the body-size column stays at q = 0.1 |
| Q0 port check, second machine | addendum 13 | passed 1.6e-15 vs 1e-6, 20/20 | run before its mark was published |
| Rule for direct r/16 values, s above 6 | addendum 14 | set before the results were seen | stated by the second session: at publication 1903 of 2520 solves of step 2 were on file, none opened; only row counts and timings had been looked at |
| Stage 2, 8 cells: M4b momentum, main file | PREDICTIONS_4 | **FAILED** `simple` 0.0110 vs 0.005, 88/1911 (86 at s = 0.17 to 0.28, 2 at s = 8.97); `standard` passed 0.0039 | runs stopped for a ruling, as registered |
| Stage 2, M4a momentum, unsub. | PREDICTIONS_4 | **FAILED** 0.085 vs 0.02, 189/1911 (`simple`); 0.075, 50/1911 (`standard`) | |
| Stage 2, M5 4 to 8 cells, main file | PREDICTIONS_4 | **FAILED** 0.0165 vs 0.010, 4/2548 (`simple`); 0.0128, 4/2548 (`standard`) | recorded, does not stop the work (addendum 10) |
| Stage 2, M5, unsub. | PREDICTIONS_4 | **FAILED** 0.112, 376/2548 (`simple`); 0.080, 239/2548 (`standard`) | |
| Stage 2, 8 cells: M1, M2, M3b, M8, main file | PREDICTIONS_4 | passed 0.0009 vs 0.003; 0.0044 vs 0.010; 0.0003 vs 0.003; 0.00001 vs 0.001 (unsub. passed too: 0.0010, 0.0034, 0.0002, 0.00001) | M8 on direct runs alone also passed |
| Stage 2, M9 off the grid | PREDICTIONS_4 | main passed 0.0013 vs 0.003; unsub. **FAILED** 0.0125, 2/16 (`simple`), passed 0.0022 (`standard`) | |
| Bodies alone, 8 cells, 16 new points | addendum 12 | passed 0.00003 vs 0.001 | |
| Main file after the M4b miss | addendum 18 | **deviation** from PREDICTIONS_4: the subtracted file stays the main one, by ruling | M4b stays FAILED |
| Box 8 s to 16 s near s = 0.2, main file | addendum 18 | passed 0.0022 vs 0.005 (`simple`), 0.0010 (`standard`) | the change is the box error column there |
| Box 8 s to 16 s at 7 values of s, main file, no mark | PREDICTIONS_4 | at most 0.0009 (`simple`), 0.0004 (`standard`); unsub. 0.0013, 0.0007 | without the runs near s = 0.2 the column would have been too small there |
| 16 against 8 cells at all 42 points above 0.01 where it can help | addenda 10 and 12 | passed: at most 0.0020 vs 0.005 (`simple`, 32 points), 0.0017 (`standard`, 10) | err_res there is max(abs(16 - 8), F) |
| Body size at s = 0.65, 0.85, 0.95, theta = 0, 15, 30, no mark | addendum 12 | A + B at most 0.0017 (`simple`), 0.0011 (`standard`), all q | the 0.0055 minimum still stands at q = 0.1, by the strict reading of addendum 12 |
| Body size at s = 15, 30, 60, no mark | addendum 12 | steps up to 0.0211 (`simple`, q = 1), 0.0034 (`standard`) | column larger than before for `simple` |
| M4b at 1.93 a0, expected misses | addendum 19 | set at 16:53 EST, before any score at 1.93 a0 | stated by the second session at 16:56: step 1 not scored, no value opened |
| Box error between measured s, 1.8 a0 | addendum 20 | **changed after the result was seen**: larger neighbour in place of the straight line | entries above 0.01 unchanged: 580 (`simple`), 162 (`standard`) |
| M4b at 1.93 a0, step 1, `simple` | addenda 18, 19 | **FAILED**, among others 0.0064 and 0.0098 vs 0.005 at s = 7.658, where no miss was expected | second session stopped; as reported with the ruling, full score to follow |
| Rule for M4b at 5 < s < 8, 1.93 and 2.06 a0 | addendum 21 | **made after that score was seen**, before any 16-cell run there | decided by 16 cells at each point |
| M4b at 2.06 a0, expected misses | addendum 22 | set before any score at 2.06 a0 known to this session | same terms as at 1.93 a0 |
| Condition for dropping the 0.0055 minimum | addenda 12 and 22 | **NOT MET** 0.0022 vs 0.002 (`simple`) | the minimum stays; one direct r/32 run in the 8 s box decides, row and limit fixed before it |
| Rule for the 0.0055 minimum | addendum 23 | **corrected** before the run: decided per function, not for both together | addendum 22 had misread the ruling; r/8 with 4 cells reported beside it |
| Body-size minimum at 1.93 a0 | addendum 24 | set before check 3 at 1.93 a0 is compared and before the settling run | taken from check 3 at 1.93 a0, not from 1.8 a0; settled per function |
| Extra one-body points at 1.93 a0, s = 0.6 to 1.3, theta = 0, 15, 30 | addendum 25 | set before the comparison, mark 0.010 | the body-size minimum is taken over them if the reference is fixed in time |
| Place of the settling run at 1.93 a0 | addendum 26 | set before the check 3 values at 1.93 a0 are committed | at s = 1, theta = 0 and at the point of the largest difference; all must pass, per function |
| Q1 8 to 16 cells, 8 s box, second machine, 1.8 a0, main file | addendum 13 | passed 0.0017 vs 0.005, 0/416 at s = 3 and 4.3; 0.0020, 0/150 at 75 points above 0.01 (unsub. 0.0042 at s = 3 and 4.3) | entered late, addendum 27 |
| Q2 size, r/16 to r/32, s up to 4.3, 1.8 a0 | addendum 13 | passed 0.0015 vs 0.005, 0/320 (unsub. 0.0060, 5/320 above) | entered late |
| Q3 rate, 1.8 a0 | addendum 13 | **FAILED** 98/560: 3 at s = 4.3, 12 at 6, 30 at 8, 53 at 10 (unsub. 151/560) | entered late; missing from the table files of 18:07 EST. As J2: no rate is used |
| Q4 momentum at r/32, 1.8 a0 | addendum 13 | **FAILED** 0.0080 vs 0.005, 11/280: 8 at s = 1 (`simple`), 3 at s = 8, q = 0.1 (unsub. 257/280) | entered late; missing from the same files. At s = 1 the 4 s box makes it: at most 0.0004 in an 8 s box, where eta changes by up to 0.0041; the table uses 8 s there |
| Body-size column at 6 < s <= 10, 1.8 a0 | addendum 14 | **deviation**, an error of this session: built from the 2 s box runs instead of the registered 4 s runs | registered column larger by at most 0.0022 (`simple`), 0.0009 (`standard`); no further point above 0.01. Next build: the larger of the two (addendum 27) |
| Direct check of the body-size correction, s = 1.5 to 6, 1.8 a0 | addenda 13, 14 | **not made** when the table was called final | result goes into the rebuild |
| Status of the 1.8 a0 table | addendum 27 | **not final** until rebuilt | one rebuild, after the r/32 comparison and the 16-cell runs at q = 1; the files of 18:07 EST are kept |
| Body-size runs A1 and A2 at the grid s from 5.58 to 60, 1.93 a0 | addendum 27 | set after the errors at 1.8 a0 had been seen, before any of these runs | replaces a bound by measurements; can lower an error column. No new mark |
| r/8 at s = 1.572 and 1.842; r/16 error doubled at s = 4.3 and 6; F = 0.0025, 1.93 a0 | addendum 27 | set after the body-size scores at 1.93 a0 had been seen | F is measured at 1.93 a0, not borrowed |
| A stop inside the 2.06 a0 table | addendum 27 | ends that table only | 8 and 16 cells at its missed points |
| Settling run, one body at r/32 in the 8 s box, s = 1, theta = 0, 1.8 a0 | addenda 22, 23 | **met** for both functions: 0.0012 (`simple`), 0.0004 (`standard`) vs 0.002; r/8 with 4 cells beside it 0.0057, 0.0045 | the 0.0055 minimum is replaced by the measured column, which does not cover values carried below q = 0.1 |
| Direct check of the body-size correction, s = 1.5 to 6, 1.8 a0 | addenda 13, 14 | passed 0.0001 vs 0.002, 0/468 for each function; without the correction r/8 differs by up to 0.0147 (`simple`), 0.0076 (`standard`) | the table stands; does not test r/16 against smaller bodies |
| Body-size column at q = 1, s = 15, 30, 60, 1.8 a0, main file | addendum 28 | **changed after the result was seen**: steps from 16 cells per radius in place of 8. It lowers the column | with 8 cells the r/16 and r/32 bodies are under-resolved; the r/8 table value moves by at most 0.00003 |
| The 1.8 a0 table files | addenda 27, 28 | rebuilt once, 25 December; summed error above 0.01 at 434 (`simple`), 141 (`standard`) of 2548, before 580 and 162 | table values unchanged; the files of 24 December, 18:07 EST, are kept. M4b (`simple`), M5, Q3 and Q4 stay FAILED |
| Body-size runs A1 at 1.93 a0, Q3 and Q4, no new mark | addenda 13, 27 | **FAILED** Q3 196/560, Q4 9/280 | five of the seven separations were completed after the deadline |
| Late A1 and A2 separations, 1.93 a0 | addendum 28 | **deviation**: deadline of 25 December, 08:30 EST, missed. The larger of the old column and the late measurement counts | set without knowing its effect on the table; A2 still running when it was written |
| Where the 1.93 a0 table was assembled | addendum 28 | **deviation**: on a laptop, not on the machine that made the runs | arithmetic on finished rows, no solve |
| M4b and M5 at 2.06 a0, main file | addenda 22, 27 | **FAILED** M4b 0.0091 vs 0.005, 73/1911 (`simple`), 0.0069, 1/1911 (`standard`); M5 0.0178 vs 0.010, 5/2548, and 0.0168, 7/2548 | table stopped, **incomplete and unused**; box and body-size columns owed before the freeze. F = 0.0025 |
| **1.93 a0, full scores.** M4b momentum, 8 cells, main file | PREDICTIONS_4, addenda 16 to 21 | **FAILED** `simple` 0.0098 vs 0.005, 86/1911: 84 at s = 0.17 to 0.24, 2 at s = 7.66; `standard` passed 0.0044, 0/1911 | runs stopped, as registered; went on by addendum 21: at the 2 points 16 cells bring the residual to at most 0.0015, eta changes by at most 0.0020. Stays FAILED |
| M5 4 to 8 cells, 1.93 a0, main file | PREDICTIONS_4 | **FAILED** 0.0217 vs 0.010, 9/2548 (`simple`); 0.0132, 2/2548 (`standard`) | recorded, does not stop the work (addendum 10) |
| M4a and M5, 1.93 a0, unsub. | PREDICTIONS_4 | **FAILED** M4a 0.087 vs 0.02, 180/1911 (`simple`), 0.071, 44/1911 (`standard`); M5 0.087 vs 0.010, 365/2548, and 0.065, 228/2548 | |
| M1, M2, M8, 1.93 a0, 8 cells, main file | PREDICTIONS_4 | passed 0.0009 vs 0.003; 0.0040 vs 0.010; 0.00001 vs 0.001 (unsub. passed too: 0.0010, 0.0031, 0.00001) | the 4-cell grid passed the same marks, both files |
| M9 off the grid, 1.93 a0 | PREDICTIONS_4 | main passed 0.0017 vs 0.003; unsub. **FAILED** 0.0084, 2/16 (`simple`), passed 0.0027 (`standard`) | |
| Bodies alone outside the direct range, 1.93 a0, no mark | addendum 16 | at most 0.00004 with 8 cells, 0.0002 with 4 | |
| Box 8 s to 16 s, 1.93 a0, main file | addenda 17, 18 | passed 0.0020 vs 0.005 (`simple`), 0.0009 (`standard`) | sets the box error column |
| Q2 size, r/16 to r/32, s up to 4.3, 1.93 a0 | addendum 13 | passed 0.0028 vs 0.005, 0/320 (unsub. 0.0062, 6/320 above) | |
| Q3 rate, 1.93 a0 | addendum 13 | **FAILED** 101/560: 1 at s = 4.3 (`standard`), 15 at 6, 38 at 8, 47 at 10 (unsub. 161/560) | r/16 error doubled at s = 4.3 and 6 |
| Q4 momentum at r/32, 1.93 a0 | addendum 13 | **FAILED** 0.0061 vs 0.005, 8/280, all at s = 1 (`simple`) (unsub. 256/280) | r/8 kept at s = 1.572 and 1.842 |
| Where r/16 may be used, 1.93 a0 | addendum 14 | s = 6 passes; 8 misses for `standard`, 10 for both | r/8 kept above s = 6 |
| Body-size runs A1 and A2 complete, 16 separations from s = 5.58 to 60, 1.93 a0, Q3 and Q4, no new mark | addenda 13, 27, 28 | **FAILED** Q3 419/1280, Q4 0.0109, 13/640 (unsub. 639/1280, 580/640) | includes the A1 counts above. 14 separations completed after the deadline; rule of addendum 28 applied once |
| Resolution floor, 1.93 a0, no mark | addenda 6, 18 | 16 against 8 cells at most 0.0023 at 88 points | F = 0.0025 |
| 16 against 8 cells at 36 points above 0.01 where it can help, 1.93 a0 | addenda 10, 12 | passed: at most 0.0020 vs 0.005 (`simple`, 20 points; `standard`, 16) | |
| Check 3, one body against the independent solve, 1.93 a0 | addenda 18, 25 | passed 0.0098 vs 0.010, 0/82 (`simple`, at s = 10, **a small margin**); `standard` 0.0045 | our values were fixed before the reference was seen |
| Settling run, 1.93 a0, s = 1, theta = 0 | addenda 24 to 26 | **met** for both functions: 0.0007 (`simple`), 0.0003 (`standard`) vs 0.002 | no minimum in the body-size column; it does not cover values carried below q = 0.1 |
| The 1.93 a0 table | addenda 27, 28 | summed error above 0.01 at 683 (`simple`), 281 (`standard`) of 2548; 18 and 0 of them at s <= 5; largest 0.039, 0.034 | before the late separations 655 and 192. M4b (`simple`), M5, Q3 and Q4 stay FAILED. Not frozen |
| The 1.8 a0 table, second build | addendum 28 | accepted by ruling of 25 December as the final 1.8 a0 table, with 434 (`simple`) and 141 (`standard`) points above 0.01 | the failed marks stay FAILED. Confirmed: the 16-cell steps at q = 1 go into the main file only, and at 1.8 a0 only |
| Entries of a table with summed error above 0.01 | addendum 29 | **changed after the counts were known**: flagged and counted, not refused; the value is used unchanged | refusing runs only as a labelled robustness variant. The same at 1.80, 1.93 and 2.06 a0 |
| Box 8 s to 16 s, 2.06 a0, main file | addenda 18, 28 | passed 0.0019 vs 0.005 (`simple`), 0.0008 (`standard`) | sets the box error column |
| Q2 size, r/16 to r/32, s up to 4.3, 2.06 a0 | addendum 13 | passed 0.0029 vs 0.005, 0/320 (unsub. 0.0068, 6/320 above) | |
| Q3 rate, 2.06 a0 | addendum 13 | **FAILED** 106/560: 1 at s = 3 and 3 at 4.3 (`standard`), 18 at 6, 38 at 8, 46 at 10 (unsub. 176/560) | r/8 is used at every s |
| Q4 momentum at r/32, 2.06 a0 | addendum 13 | **FAILED** 0.0053 vs 0.005, 3/280, all at s = 1 (`simple`) (unsub. 257/280) | |
| M1, M2, M8, M9, 2.06 a0, 8 cells, main file | PREDICTIONS_4 | passed 0.0009 vs 0.003; 0.0037 vs 0.010; 0.00001 vs 0.001; 0.0020 vs 0.003 | the 4-cell grid passed M1, M2 and M8 too |
| M4a, M5 and M9, 2.06 a0, unsub. | PREDICTIONS_4 | **FAILED** M4a 0.113 vs 0.02, 166/1911 (`simple`), 0.095, 42/1911 (`standard`); M5 0.089 vs 0.010, 352/2548, and 0.062, 211/2548; M9 0.0097 vs 0.003, 2/16 (`simple`), passed 0.0025 (`standard`) | |
| Error columns of the 2.06 a0 table | addendum 29 | **deviation** from addendum 18: measured at 2.06 a0, not borrowed from 1.93 a0 | rules set before the table was assembled. Its values have no body-size correction, unlike the other two fields; not ruled yet |
| Check 3, one body against the independent solve, 2.06 a0 | addendum 30 | **FAILED** `simple` 0.01002 vs 0.010, 1/41, at s = 10, theta = 180; `standard` passed 0.0064, 0/41 | stays FAILED. Addendum 29 says that the check was not made; it was made after it. Body size: 0.0008 there with the step to r/16, no mark |
| Body-size minimum at 2.06 a0 | addendum 30 | **set after that result was seen**: at least 0.0077 at q = 0.1, theta below 45 deg, s = 0.5 to 1.5, both functions | can only raise the error; a later settling run may lift it |
| The 2.06 a0 table | addenda 29, 30 | summed error above 0.01 at 687 (`simple`), 261 (`standard`) of 2548; before the minimum 666 and 240 | flagged and counted. M4b, M5, Q3, Q4 and check 3 (`simple`) stay FAILED. Not frozen |
| Energy of orbits in the table as read, `simple`, 1.93 a0, 95 % within 2 % | addendum 31 | **FAILED** at every alpha but 0: 0.8210 +- 0.0010 (-0.5), 0.8789 +- 0.0007 (0.5), 0.8251 +- 0.0004 (1), 0.7948 +- 0.0002 (1.5); control 1.0000; n = 192,000 each | the radial and tangential entries do not come from one potential; 98 to 100 % of it within the quoted errors |
| Off-grid check of the potential fit, `simple`, 1.93 a0 | addendum 31 | **FAILED** 0.0035 vs 0.003, 2/16, mean 0.00084 +- 0.00027 | used in the simulations as it stands, by ruling. The table as read passes, 0.0007, 0/16 |
| Energy of orbits in the potential fit, `simple`, 1.80, 1.93 and 2.06 a0 | addendum 31 | passed at every alpha and in every cell; lowest alpha 0.9982 +- 0.0001 (1.80, 1.93), 0.9983 +- 0.0001 (2.06); n = 192,000 each | `standard` not checked |

After the fact, not marks: with a floor of 0.0005 on both changes, A2 (ii) would miss 6/150 (main) and 7/150 (unsub.); scored as one value per point, 14/88 and 3/88.
It fails under each of these readings.

Without a mark (addendum 6): resolution error floor F = 0.0020, from A2b; the spot check at s = 0.3, 1, 30 gives at most 0.0004 and leaves it there.
12 against 6 empty layers in the 8 s box: at most 0.0001, both files. At s = 10 with q = 0.1 (reported, not required) the r/16 to r/32 step is at most
0.0046 (unsub. 0.055) and misses the rate at 10 of 16 values (unsub. 13 of 16).

After the fact, not marks: at s = 10 the step from r/16 to r/32 often has the opposite sign to the step from r/8 to r/16. There the r/16 value is closer to
r/32 than the r/8 value at only 13 of 48 values (main, q = 0.1 left out); at s = 3 and 4.3 at 105 of 112.

After the fact, not marks: where the M4b misses come from (`simple`, small extra runs). Near s = 0.2 the imbalance does not fall from 4 to 8 cells, but in a box
of 16 s instead of 8 s (4 cells) it is at most 0.0031 at the 24 points tested between s = 0.17 and 0.28, against up to 0.0072; eta changes by at most 0.0023 there. At s = 8.97 it falls from
0.0110 to 0.0005 with 16 instead of 8 cells (4 s box); eta changes by at most 0.0019. So the first group is box size and the second mesh spacing.

After the fact, not marks: the largest body-size steps at s = 15 and 30 (`simple`, q = 1, theta = 90) are single jumps of the runs with a smaller body, at the same body radius in units of r_M (0.94). At s = 15 the step from r/8 to r/16 is
0.0120 with 8 cells per radius and 0.0007 with 16, so it is the mesh of the finer-body run and not the body size of the table. At s = 30 the same is likely but was not tested (it needs N = 1024). The registered column keeps the larger number.
At theta = 180 deg, s = 1, 2, 3, the measured body-size error exceeds the table's column by at most 0.0004.
