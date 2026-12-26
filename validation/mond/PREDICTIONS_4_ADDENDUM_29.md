# Twenty-ninth addendum to PREDICTIONS_4.md: how flagged entries are read, the 2.06 a0 table, and limitations

Written 08:58 EST, 26 December 2026, rulings of 25 December (18:50 EST) and 26 December (08:50 EST). Published before the analysis is frozen. No force or boost value.

## 1. Entries with a large error are flagged and counted, not refused

- **Rule.** An entry of a force table whose summed error, err_r + err_t, is above 0.01 is **flagged and counted**. Its value is used unchanged, and the number of flagged entries is reported with the result.
- **Refusing** a file with such entries runs only as a robustness variant and is labelled as one.
- **This replaces an earlier rule, after the counts were known.** The reader was to refuse such files. When the ruling was made, the 1.8 a0 table had 434 (`simple`) and 141 (`standard`) such points of 2548, and the 1.93 a0 table 683 and 281.
- The metadata of the 1.8 a0 files still says that the reader refuses these entries. This addendum replaces that sentence; the files are not changed.

## 2. The three fields are read the same way

The tables at 1.80, 1.93 and 2.06 a0 get the same treatment of flagged entries, because the error from the external field is the difference between rows: half the change of the fitted amplitude between 1.80 and 2.06 a0 (addendum 18).
A different treatment of one row would enter that difference.

## 3. The 2.06 a0 table

The box and body-size runs owed since addendum 28 are made. The table gets **its own measured columns**; it does not borrow those of 1.93 a0, as addendum 18, item 6, had registered. **It had not been assembled when this was written, and no count of its flagged entries was known here.**

- **FAILED at 2.06 a0:** M4b (`simple` 73 of 1911, `standard` 1 of 1911), M5 (5 and 7 of 2548), **Q3 (106 of 560)** and **Q4 (3 of 280)**. They stay FAILED and are named in the files. Passed: M1, M2, M8, M9, the box runs and Q2. Check 3 and a settling run were not made at this field.
- **Values:** body radius r/8, 8 cells per radius, 8 s box, self-force subtracted, no body-size correction.
- **Resolution error:** the larger of abs(8 - 4 cells) and F = 0.0025. No 16-cell step is used.
- **Box error:** abs(16 s - 8 s box) at the measured s, the larger neighbour between them.
- **Body-size error:** abs(r/16 - r/8) + abs(r/32 - r/16), from the 2 s box at s = 0.3, 0.5, 0.75, 15, 30 and 60 and from the 4 s box at s = 1 to 10; linear in ln s; the larger neighbour in angle.
- Read here, not in the ruling: below s = 0.5 the body-size error is not less than at s = 1.5, as at 1.8 a0 (addenda 7 and 8). There is no minimum at q = 0.1, as at both other fields; there it was dropped after a settling run, and here none was made.

## 4. Limitations

- **One-body check at 1.93 a0.** It passed for `simple` with 0.0098 against a limit of 0.010, **98 % of the limit**, at s = 10 (`standard`: 0.0045).
- **Body radius differs between the rows.** Between about s = 1.5 and 6 the 1.80 a0 table is corrected to r/16 and the 1.93 a0 table uses r/16 (from s = 2.16), while the 2.06 a0 table has r/8 everywhere. Where it was measured, the step from r/8 to r/16 changes eta by up to 0.0147
  (`simple`) and 0.0076 (`standard`) at 1.80 a0, and by up to 0.0116 and 0.0051 at 1.93 a0. The difference between the 1.80 and 2.06 a0 rows therefore contains a body-size part besides the external field. **How this is handled is not ruled yet.**
- **The test of whether the result is limited by the table** (run at 1.93 a0 on the mock design; every flagged entry moved by plus and minus its own error; limit: a third of the statistical error). Its registered approximation: **the orbits are held fixed** and only the speeds along
  them are rescaled, to first order; **the change of the tangential part is not carried.**
- The body-size columns were measured for q = 0.1 to 1. They do not cover values carried below q = 0.1.
- The failed marks of all three tables stay in TEST_RECORD.md and in the files.
