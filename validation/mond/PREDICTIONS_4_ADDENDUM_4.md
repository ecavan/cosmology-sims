# Fourth addendum to PREDICTIONS_4.md, 24 December 2026: body-size test

Written, committed and published before any solve of this test. **Stage 1 and M7b had been scored and seen**, including the comparison of radius s/8 with
s/16 (M6), and the explanation in item 4 was formed after seeing it. The step from s/16 to s/32 has never been run. No earlier mark or result changes.
Stage 2 stays closed, and no body-size correction is applied to the table.

**Question.** Does eta converge as the bodies shrink, and at what rate?

1. **Runs.** s = 3, 4.3, 10; theta = 0, 45, 90, 135; q = 0.1, 0.25, 0.5, 1 (no q = 1 at s = 4.3, as in Stage 1); `simple` and `standard`: 88 points.
   Pair and both single bodies at three radii, all in a box of full side 4 s: 792 solves.

   | name | body radius | cells per radius | N | spacing |
   |---|---|---|---|---|
   | P | s/8 | 8 | 256 | s/64 |
   | Q | s/16 | 8 | 512 | s/128 |
   | R | s/32 | 4 | 512 | s/128 |

2. **Marks**, for each component of eta at every point (176 values), on the main (self-force subtracted) file, with the unsubtracted file beside it:
   - **K1, size:** abs(R - Q) at most 0.005, the limit of M6.
   - **K2, rate:** abs(R - Q) at most 0.5 times abs(Q - P), or both below 0.0005. The form of M7b (ii).
   - The rate is reported as log2(rms(Q - P) / rms(R - Q)) by s, function and q. Three radii give one rate and no test of it.
3. **Mesh and radius.**
   - Q to R: same mesh, only the radius changes; but the cells per radius fall from 8 to 4, and no run here separates that part.
   - P to Q: same cells per radius; radius and spacing both halve, so the two are mixed.
   - With Stage 1: s/8 at 4 and 8 cells (A, B) gives the mesh alone at s/8. B and P have the same mesh and radius, so they give the box alone, 8 s to 4 s.
     s/16 at 4 cells in the box 8 s (C) and Q differ in mesh and box; taking the box part from B and P leaves the mesh at s/16, if the box part does not
     depend on the radius. There is no mesh test at s/32.
   - Six outer layers of nodes carry no source. They are thicker in P than in Q and R, so the source ends at different distances. The size of this
     effect in Q - P is estimated and reported, not removed.
4. **The proposed explanation.** Let d_i = sqrt(m_i / y_e) be the distance at which a body's own Newtonian field equals the external one y_e
   (lengths in sqrt(GM/a0), accelerations in a0, m1 + m2 = 1), and x_i = (body radius) / d_i. For x_i > 1 that place lies inside the body.
   - **K3:** wherever x_i <= 1 for both bodies at the larger radius of a step, that step changes eta by at most 0.005.
     The blind test is the step Q to R, on the main file. The step P to Q is reported beside it, with less weight since a similar step had been seen.
   - Before the runs: in the step Q to R a body has x_i > 1 only at s = 10 with q < 1 (`simple`), and at s = 10 with any q or s = 4.3 with q = 0.1
     (`standard`). So K1 may fail there and should hold everywhere else. If changes above 0.005 appear elsewhere, the explanation fails.
   - K3 holding does not prove the explanation. It is also reported whether the changes above 0.005 do occur where it allows them.

A miss is FAILED. The work stops when the test is scored, whatever the outcome. Expected cost: about 20 minutes on 7 threads.
