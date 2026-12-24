# Sixth addendum to PREDICTIONS_4.md, 24 December 2026: A2b, J1-J4, A1b, check 3, resolution error

Written, committed and published before any solve below. Everything up to and including A2 had been scored and seen (TEST_RECORD.md). No earlier mark or
result changes. Stage 2 stays closed. All marks are on the main (self-force subtracted) file, with the unsubtracted file beside it.

**Matched source edge.** The outer layers of nodes carry no source. Until now there were always six, so the source ended at a different distance on each
mesh. From here on, runs that are differenced end the source at the same distance m from the box edge. The number of layers is a setting of
the run script; the solver is unchanged, and the setting is tested against the solver's own source set to zero in the extra layers.
The solver takes N = 2^k only. For N = 384 the bodies' Newtonian field is made on N = 512 at the same spacing and the middle is cut out; tested.

"88 points" means s = 3, 4.3, 10; theta = 0, 45, 90, 135; q = 0.1, 0.25, 0.5, 1 (no q = 1 at s = 4.3); `simple` and `standard`. Two components each.

| runs | box | body radius: cells, N, empty layers | m |
|---|---|---|---|
| A2b | 4 s | r/8: 4, 128, 6 (exists); 8, 256, 12; 16, 512, 24 | 0.1875 s |
| J, small box | 2 s | r/8: 8, 128, 6; r/16: 8, 256, 12; r/32: 8, 512, 24; r/32: 4, 256, 12 | 0.09375 s |
| J, 4 s box | 4 s | r/8: 8, 256, 6 (exists); r/12: 8, 384, 9; r/16: 8, 512, 12 | 0.09375 s |
| A1b | 4 s | r/8: 4, 128, 6 (exists); r/16: 4, 256, 12 | 0.1875 s |
| A1b | 8 s | r/8: 4, 256, 6 (exists); r/16: 4, 512, 12 | 0.1875 s |

**A2b, resolution** (88 points). The marks of A2, unchanged: (i) abs(16 - 8 cells) at most 0.005; (ii) abs(16 - 8) at most 0.5 times abs(8 - 4), no floor,
values that are zero by symmetry left out of (ii). If (i) is missed anywhere, work stops. If only (ii) is missed, A2b is recorded as FAILED on (ii) and
J1-J4 and A1b still run. This rule was set before A2b was run, but after A2 had missed (ii). No extrapolation in resolution is made anywhere in this work.

**Resolution error.** err_res = max(abs(8 - 4 cells), F). F is the largest abs(16 - 8) of A2b, main file, rounded up to the next 0.0005, and at least 0.001.
Spot check, because A2b covers three separations only: 8 against 16 cells (the A2b runs) at s = 0.3, 1, 30; q = 0.1, 1; theta = 0, 45, 90; both functions.
If a value exceeds F, F is raised to it, rounded up the same way. F applies to every grid point.
A total error of 0.005 for s <= 5 is a target, not a mark; where the sum of the three error columns exceeds it is reported.

**J1-J4, body size** (88 points). s = 10 with q = 0.1 is scored and reported with its momentum residual, but is not required.

- **J1:** abs(r/32 - r/16) at most 0.005; 8 cells, 2 s box; s = 3 and 4.3.
- **J2:** abs(r/32 - r/16) at most 0.6 times abs(r/16 - r/8), or both below 0.0005; 8 cells, 2 s box; all s.
- **J3:** (r/16 - r/8) in the 2 s box and in the 4 s box agree within 0.002. If J3 fails, the 2 s results are not used and work stops.
- **J4:** order p from (r/8 - r/12) / (r/12 - r/16) = (8^-p - 12^-p) / (12^-p - 16^-p), 4 s box, per component where abs(r/16 - r/8) is at least 0.0005. Where the
  two steps have opposite signs there is no order; such a value counts as below the mark in the median. Mark: median at least 0.74. The spread, the number
  without an order and the median of the others are reported.
- The mesh effect at r/32 (4 against 8 cells) is reported, no mark.

**A1b, box and body size.** (r/16 - r/8) in the 4 s box and in the 8 s box agree within 0.002, at 4 cells per radius on both sides; theta = 0, 45, 90 of the
88 points. It replaces A1, which compared 8 cells with 4 cells. If A1b fails, work stops.

**Source edge in the 8 s box, no mark.** Stage 1's 8-cell points (310 per file) with 12 empty layers against the same with 6.

**Check 3, one body.** eta is the acceleration of a massless body towards M = 1, in units of GM/r^2, as the q -> 0 limit of the table, at total field 1.8 a0; s = 0.1,
0.3, 1, 3, 4.3, 10; theta = 0, 45, 90, 135, 180; both functions. It is compared with an independent one-body solve by the table's user, within 0.010, or that
solve's stated accuracy if larger. Neither side sees the other's values before both are fixed. Values used: 8 s box, r/8, 8 cells, 12 empty layers;
plus (r/16 - r/8) of the 4 s box at s = 3, 4.3, 10 if J1, J3 and A1b all pass, since the table would then be made the same way; otherwise without it.
Both parts are fixed at the same time.

**Order:** check 3 values, A2b, J1-J4, A1b, spot check, source edge. Then stop and report. Stage 2 needs A1b, J1, J3 and check 3 to pass and A2b (i) to be met.
