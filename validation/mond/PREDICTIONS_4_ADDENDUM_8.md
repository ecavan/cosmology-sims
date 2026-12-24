# Eighth addendum to PREDICTIONS_4.md, 24 December 2026: check 3 result, and details of Stage 2

Written, committed and published before the first Stage 2 solve. All marks M1-M5, M8 and M9 stand as written in PREDICTIONS_4.md, scored on the main file.
A miss of any of them stops the work.

**Check 3 passed** (outcome in TEST_RECORD.md), and the gate of addendum 7 is met at every s. The correction applies from s = 1.5 to 6.

**Body-size error below s = 1.5: the rule of addendum 7 is too small near s = 1, and is raised.** The check 3 difference is largest at s = 1, theta = 0
(0.0055). Diagnosis after the fact, one body: not the box or the mesh; the change from r/8 to r/32 accounts for most of it. Near that point the light body
sits close to the place where the two Newtonian fields cancel. Therefore r/8, r/16 and r/32 (2 s box, 8 cells) are also run at s = 0.5, 0.75 and 1, theta = 0, 45, 90, 135,
all q, both functions. Below 1.5 the column is A + B, linear in ln s between tested s; at theta below 45 deg and s from 0.5 to 1.5 it is not less than 0.0055,
the one-body difference found. Below s = 0.5 it is A + B at s = 0.5. This can only raise the column relative to addendum 7 in that range; where it would lower it, the old value
is kept. These runs do not change the range of the correction.

**Configurations.** 8 s box, r/8: 4 cells with 6 empty layers, 8 cells with 12. Box: 16 s against 8 s at 4 cells, 6 empty layers in both, every fourth s (13), all theta and q,
linear in ln s between. Correction: 4 s box, r/8 with 6 layers and r/16 with 12, 8 cells, at the grid points from s = 1.5 to 6.

**Bodies alone.** The self-acceleration of a body of mass m at separation s depends on x = s / sqrt(m) and theta only. It is run for body 1 on 57 values of x (0.03 to 212) and all theta and
interpolated with a cubic spline in ln x. Body 2 is the mirror image (a_x changes sign, theta becomes 180 - theta); on existing runs this holds to 2e-5 GM/r^2.
If on the 4-cell runs leaving out every second x changes the others by less than 1e-4 GM/r^2, the 8-cell runs use every second x. The interpolated values are compared with
all direct single-body runs on disk (far more than the 16 points promised) and the worst difference is stated.

**M3.** The static values are the acceleration ratios of the first round (`total`). M3a uses the 4-cell table, M3b the 8-cell table. Interpolation is cubic in ln s and
theta. **M9.** 16 random points per function with s in 0.05 to 50 and theta in 2 to 178 deg off the grid, q on the grid, direct single bodies. Eight more
with q off the grid too are reported without a mark, since the table's user chooses the interpolation in q.

**Order and time.** 4 cells; score M1, M2, M3a, M8. Extra body-size runs; 8 cells; M9 points; score everything. Then box, correction, files. Limit 12 hours in all. The 4-cell tables at 1.5 and
2.1 a0 are cut now, being first in the order of cuts; next would be the box at 7 values of s. Never theta, q or a function.

**Known beforehand:** at s = 4.3 three of the 112 components tested changed by more than the 0.010 of M5 (addendum 6 runs, main file), so M5 may well miss. It is scored as written.
