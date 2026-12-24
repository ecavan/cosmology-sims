# Third addendum to PREDICTIONS_4.md, 23 December 2026: two more points for M7b

Written, committed and published before M7b runs. Stage 1 was still running; none of its results had been read. No mark changes.

1. **Box sizes, read from the code.** "Box 8 s" is the full side: side = N h with h = 8 s / N, and the bodies stand at -s/2 and +s/2 from the middle.
   The half-width is 4 s, so the edge crosses sqrt(GM/a0) at s = 0.25 (box 16 s: 0.125; box 32 s: 0.0625). The phantom source is set to zero in
   the six outer layers of nodes and beyond the box.
2. **Points added to M7b:** s = 0.5 and 0.75, with the same angles, mass ratios, functions, boxes and marks. M7b now has 56 points and 504 solves.
3. **The box is below the user's format at every s**, since the format asks for at least 10 r. The metadata records this for the whole table.
4. **Box error.** The metadata gives abs(16 s - 8 s) per s from M7 and M7b, and the Richardson estimate where three boxes exist. The table values are
   not corrected with it.
5. **An estimate to compare with, not a mark.** Where the external field dominates, the part of the phantom source outside radius R should change eta by
   about (K/3) (s/R)^3 times an angular factor, the same at every s. The measured change for s >= 0.5 is reported against it.
