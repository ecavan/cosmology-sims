# Fifteenth addendum to PREDICTIONS_4.md, 24 December 2026: tables at other external fields

Published before any solve of the force table at a field other than 1.8 a0. The main table stays the one at 1.8 a0. The tables below are **sensitivity tables: scored and reported, they gate nothing** and
replace nothing. They are computed on a second machine.

**1. Total external field 1.93 a0**, the solar acceleration from Gaia EDR3, 2.32e-10 m/s^2, over a0 = 1.2e-10 m/s^2 (1.933, taken as 1.93). `simple` and `standard`; the full grid of Stage 2 (49 s, 13 theta,
4 q; q = 1 above 90 deg from the mirror angle), 8 cells per body radius, body radius s/8, box 8 s, 12 empty layers, bodies alone by the rule of addendum 11. The same grid at 4 cells is run too, for M5.

**2. If time allows, 1.5 and 2.1 a0**, 4 cells, box 8 s, 6 empty layers. This takes back the cut of addendum 8.

**Marks.** The M marks of PREDICTIONS_4.md with the changes of addenda 8 to 12, unchanged numbers, for the subtracted and the unsubtracted values. At 1.93 a0: M1, M2, M3a, M3b, M4a, M4b, M5, M8, M9 and the 16
new points for bodies alone. At 1.5 and 2.1 a0: M1, M2, M3a and M8, as for the 4-cell score at 1.8 a0; the others need 8 cells. A miss is recorded as FAILED and stops nothing. M2 uses the far limit at the
table's own field. M3 needs static pairs at the same field: pair.py is run again there (total field, same 32 directions). Without them M3 is "not scored". M8 at q = 1 is also scored on direct runs at
s = 0.03, 0.3, 1, 3, 10, 30, 60 and theta = 0, 45, 135, 180, at 1.93 a0.

**Not measured at these fields:** the body-size correction and its range, the body-size and box error columns, 16 cells. The tables are therefore uncorrected and are compared with the uncorrected table at 1.8 a0 of
the same number of cells. Their files must say so, and that the error columns of 1.8 a0 do not belong to them.

**Check of the code, before the runs:** with the field set to 1.8 a0 it must give the existing rows within 1e-6; at the other field the solver's slab sum must agree with the unchanged solver functions within 1e-10.

**Known when this was written:** the score of the 8-cell grid at 1.8 a0 (TEST_RECORD.md): M4b failed for `simple`, M5 for both functions, and M4a, M5 and M9 (`simple`) for the unsubtracted values. The same misses are to
be expected here.

**Where 1.8 a0 came from:** the value was given in the request for this work, taken from the plan for the paper. The request named no source for it. It is being traced separately.
