# Twenty-eighth addendum to PREDICTIONS_4.md: the rebuild at 1.8 a0, late runs at 1.93 a0, status of 2.06 a0

Written 12:35 EST, 25 December 2026, ruling of 25 December. No force or boost value.

## 1. Results at 1.8 a0 that the rebuild was waiting for

- **Settling run (addenda 22 and 23): met for both functions.** Direct r/32 run in the 8 s box, box error beyond 8 s removed, against the independent one-body solve, s = 1, theta = 0, radial: 0.0012 (`simple`) and 0.0004 (`standard`), limit 0.002.
  Beside it, without a mark, r/8 with 4 cells and the same box step: 0.0057 and 0.0045. By addendum 23 the 0.0055 minimum is replaced by the measured column, for both functions.
  The column was measured for q = 0.1 to 1. For a massless second body, r/8 differs from r/32 there by up to 0.0048, so the column does not cover values carried below q = 0.1.
- **Direct check of the body-size correction, s = 1.5 to 6 (addenda 13 and 14): the table stands.** 0 of 468 points replaced for either function; largest difference 0.0001, limit 0.002. Recomputed by this session from the raw rows.
  The check shows that the correction carries over from the 4 s to the 8 s box. It does not test r/16 against smaller bodies.

## 2. Body-size column at 1.8 a0, q = 1, s = 15, 30 and 60

The steps abs(r/16 - r/8) + abs(r/32 - r/16) are taken from runs with **16 cells per radius** instead of 8. **This rule was made after the runs had been seen, and it lowers an error column.** The reason: with 8 cells the r/16 and r/32 bodies are under-resolved. For
`simple` at theta = 90 deg single steps reach 0.012 (s = 15) and 0.021 (s = 30), and with 16 cells at most 0.0015. The table's own value, r/8, moves by at most 0.00003 between 8 and 16 cells.

Readings of this session, the stricter one in each case: the rule applies to the main file only; the unsubtracted file keeps the 8-cell steps. It applies at 1.8 a0 only.

## 3. The 1.8 a0 files are rebuilt once

With sections 1 and 2 above and addendum 27, section 5 (at 6 < s <= 10 the larger of the two body-size columns). Table values and the resolution and box columns do not change. A trial build, made before this text, gives a summed error above 0.01 at 434
(`simple`) and 141 (`standard`) of 2548 points; before, 580 and 162. No point is newly above. The files of 24 December, 18:07 EST, are kept. **M4b (`simple`), M5, Q3 and Q4 stay FAILED.**

## 4. 1.93 a0: A1 and A2 finished after the deadline (**deviation**)

- By 08:30 EST on 25 December only s = 5.58 and 6.54 were complete. The other five separations of A1 were completed later that morning. **A2 was still running when this was written.**
- **Rule.** At every separation completed after the deadline, the body-size error of each entry is the **larger** of the old column and the late measurement. The late runs can therefore only raise it. An incomplete separation keeps its old column.
- The rule was made without knowing its effect on the table. The scores and the largest steps of A1 were on file by then.
- A1, all seven separations, reported without a new mark: **Q3 FAILED, 196 of 560; Q4 FAILED, 9 of 280.**
- **Second deviation:** the 1.93 a0 table was assembled on a laptop and not on the machine that made the runs. This was arithmetic on finished rows, without a solve.

## 5. 2.06 a0: incomplete and unused

The table stopped on M4b, which **FAILED** for both functions (`simple` 73 of 1911, `standard` 1 of 1911). M5 **FAILED** too. It has values and a resolution error only. Its box and body-size columns are owed before the freeze, and it is not used until then.
Its resolution floor is F = 0.0025, as at 1.93 a0.
