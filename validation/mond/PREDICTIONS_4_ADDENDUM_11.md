# Eleventh addendum to PREDICTIONS_4.md, 24 December 2026: bodies alone, corrected method

Published before any 8-cell Stage 2 value has been looked at (46 solves existed, unread). No mark changes.

**What failed.** The rule of addendum 8 for bodies alone, a spline in x = s / sqrt(m), was compared with 620 direct runs at 4 cells and missed them by up to 0.028 GM/r^2 (over 0.002 at 40).
Leaving out every second x changed the others by up to 0.14, so that saving was refused. The cause: near x = 7 a body's own field at its surface equals the external field, and its self-force on the
mesh has a sharp peak there, which 57 values of x do not follow. The 4-cell marks M1, M2, M3a and M8 had passed with it and pass again, unchanged, with the method below.

**Method now.** Every body of the table with x from 3 to 20 is run directly. The peak has the symmetry of the mesh, so theta = 0, 15, 30, 45 deg give the other angles; what the box adds is
smooth in x and comes from runs at all 13 angles at 20 values of x. Outside 3 to 20 the spline in x stays. At 4 cells this agrees with direct runs within 0.00005 (410 runs, all angles at every x) and, with the
reduced set of runs used at 8 cells, within 0.0003 on the table's grid. For the 16 s box only the difference from the 8 s box is interpolated, where the peak cancels. At 8 cells the rule
is checked against the direct runs on disk and 16 more random grid points, half of them with a body in the peak; the worst difference is stated.

**Box runs: 7 values of s** (every eighth) instead of 13, the next cut in the ruled order, to stay inside the 12 hours.
