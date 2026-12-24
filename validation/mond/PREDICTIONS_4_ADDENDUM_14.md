# Fourteenth addendum to PREDICTIONS_4.md, 24 December 2026: where direct r/16 values may replace the table's

Ruling of 11:50 EST. It replaces the rule of addendum 13 ("direct check of the correction") for s above 6, which would have brought back a change that addendum 7 had rejected there. Neither the
author of the ruling nor this session had seen a result of the runs at N = 1024 other than Q0, and none had been posted; whether solves had already started is not known here. Known were the 2 s box runs of addendum 7: with the test below, s = 6 passes, 8 misses for `standard`, 10 misses for both.

**s = 1.5 to 6.** As in addendum 13: where the direct r/16 values (8 s box, N = 1024) agree with the corrected table within 0.002 in both components, the table stands, confirmed directly. Where not, the
direct values replace it, and that is reported first.

**s above 6, up to 10.** Nothing is replaced on the 0.002 rule. The 4 s box runs of addendum 13 decide (r/8, r/16, r/32, all at 8 cells). A tested s (6, 8, 10) passes if, for `simple` and for `standard`,
rms(r/32 - r/16) is smaller than rms(r/32 - r/8), over all theta, q and both components with q = 0.1 left out at s >= 8, as in addendum 7, **and** Q4 passes at that s. The direct r/16 values are then used over
the unbroken run of tested s that pass and at grid points between them. Elsewhere the table keeps r/8.

**s above 10.** No replacement: nothing at r/32 is run there in the 4 s box. The 2 s box runs of addendum 12 at s = 15, 30, 60 serve the error column only.

**Body-size error column, s above 6 up to 10, from the same runs.** Where r/16 is used: abs(r/32 - r/16), doubled if Q3 fails at that s. Where r/8 is kept: abs(r/16 - r/8) + abs(r/32 - r/16).
