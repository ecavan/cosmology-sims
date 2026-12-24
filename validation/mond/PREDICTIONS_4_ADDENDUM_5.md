# Fifth addendum to PREDICTIONS_4.md, 24 December 2026: mark A2, resolution

Written, committed and published before any solve of this test. Stage 1, M7b and the body-size test had been scored and seen. That includes the change
from 4 to 8 cells at this body radius in a box of 8 s, and the 8-cell runs used here. **No run with 16 cells per radius has ever been made.**
No earlier mark or result changes. Stage 2 stays closed and nothing is corrected.

**Question.** Does eta converge with the mesh at fixed body radius?

1. **Runs.** Body radius s/8, box of full side 4 s, at 4, 8 and 16 cells per radius (N = 128, 256, 512). s = 3, 4.3, 10; theta = 0, 45, 90, 135;
   q = 0.1, 0.25, 0.5, 1 (no q = 1 at s = 4.3, as before); `simple` and `standard`: 88 points. The 8-cell runs exist (P of the fourth addendum) and are
   used as they are. New: 528 solves, about 10 minutes.
2. **Mark A2**, on the main (self-force subtracted) file, with the unsubtracted file beside it. For each component of eta at every point:
   - (i) abs(16 cells - 8 cells) at most 0.005, **and**
   - (ii) abs(16 cells - 8 cells) at most 0.5 times abs(8 cells - 4 cells).
   There is no lower floor. eta_t is zero by symmetry at theta = 0, and at theta = 90 for q = 1, so its changes there are rounding error; those values
   are left out of (ii) and their largest change is reported. That leaves 176 values for (i) and 150 for (ii).
3. **A known side effect, stated beforehand.** The six outer layers of nodes carry no source. They get thinner as the mesh is refined, so the source
   reaches further out. By the linear estimate that alone changes unsubtracted eta by up to 0.0021 from 4 to 8 cells and 0.0009 from 8 to 16, a ratio of
   0.42. That is below the 0.5 of (ii), so where the mesh error itself is small this effect alone could make (ii) pass. A pass there says little about
   the mesh error. The mark is scored as written; the estimate is reported beside the result and not removed from it.
4. Two changes give one ratio and no independent test of the order of convergence.

A miss is FAILED. The work stops when the mark is scored, pass or fail.
