# Seventh addendum to PREDICTIONS_4.md, 24 December 2026: where the body-size correction applies, and the check 3 gate

Written, committed and published before the runs below and before the check 3 reference has been seen. All of addendum 6 had been scored and seen
(TEST_RECORD.md), including that at s = 10 adding (r/16 - r/8) mostly moves the value away from r/32. J2 and J4 stay FAILED: there is no extrapolation to zero
body size. No earlier mark or result changes.

**Runs.** 2 s box, 8 cells per radius, matched source edge: r/8, r/16, r/32 (J8, J16, J32 of addendum 6) at s = 1.5, 2, 6, 8;
theta = 0, 45, 90, 135; q = 0.1, 0.25, 0.5, 1; `simple` and `standard`. s = 3, 4.3 and 10 exist.

**Range of the correction, main file.** Let A = abs(r/16 - r/8) and B = abs(r/32 - r/16) per component, 2 s box. A tested s passes if, for `simple` and for `standard`,
rms(r/32 - r/16) is smaller than rms(r/32 - r/8), over all theta, q and both components; q = 0.1 is left out at s >= 8. The correction (r/16 - r/8), taken
from the 4 s box, is added at the grid points inside the unbroken run of passing tested s that contains 3 and 4.3, ends included, and nowhere else. s = 10 is out.

**Body-size error column.** Corrected points: 2 B. Points not corrected: A + B. Linear in ln s between tested s.
Details fixed here because the ruling leaves them open:
- s above 10: the largest A + B seen at any tested s and theta, for the same function, q and component.
- s below 1.5: A + B at s = 1.5. The effect falls towards small s: in Stage 1, main file, r/8 to r/16 at 4 cells changes at most 0.0010 at s = 1, 0.0002 at 0.3, 0.00001 at 0.03.
- theta between tested angles: the larger of the two neighbours. Above 135 deg: the largest of the four angles.

**Unsubtracted file.** No body-size correction; its metadata says "body-size error not bounded".

**Check 3 and the gate for Stage 2.** The official score stays as registered: corrected values at s = 3, 4.3 and 10. The comparison without the correction
is reported beside it. Stage 2 may open if check 3 passes at each s in the configuration the delivered table uses at that s. If the official score
fails at s = 10 and the comparison without the correction passes there, check 3 is recorded as FAILED at s = 10 with that explanation, and Stage 2 may still open.
If it fails at any s <= 4.3 in the delivered configuration, work stops.

**Order:** these runs, report, stop. Then the check 3 comparison, once the reference is fixed.
