# Second addendum to PREDICTIONS_4.md, 23 December 2026: mark M7b

Written, committed and published before M7b runs. Stage 1 was already running; none of its results had been read. No earlier mark changes.

M7 compares a box of 8 s with one of 16 s. At small s the edge of both boxes lies near sqrt(GM/a0), where the field changes regime, so M7 is not
sufficient there.

**M7b, box convergence where the edge crosses sqrt(GM/a0).**

- s = 0.06, 0.1, 0.15, 0.2, 0.3; theta = 45 and 90; q = 1 and 0.1; `simple` and `standard`: 40 points.
- Boxes 8 s, 16 s, 32 s (N = 128, 256, 512), all at 2 cells per body radius, body radius s/8. Single bodies run directly in the same boxes.
- Marks, for each component of eta at every point:
  (i) abs(16 s - 8 s) at most 0.005 **and** abs(32 s - 16 s) at most 0.002;
  (ii) abs(32 s - 16 s) at most 0.5 times abs(16 s - 8 s), **or** both below 0.0005.
- Scored on the main file as defined in PREDICTIONS_4.md; the other file's numbers are reported beside it.
- The three values and a Richardson estimate for an infinite box are kept with the results.
- 2 cells per radius is coarse. M7b tests the box only; resolution is tested by M5.

Cost: 360 solves, a few minutes, inside the 12 hour limit. If M7b fails, work stops for a ruling and the box is not changed.
