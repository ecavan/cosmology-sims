# Record of every test, with its outcome

Kept from 24 December 2026. Differences only; no force or boost value. A FAILED test stays FAILED, also when a later version replaces it.
"Main" is the self-force subtracted file, "unsub." the other. The metadata of the force table lists the same tests.

| test | marks | outcome | what followed |
|---|---|---|---|
| Round 1, test c (`simple`, total) | PREDICTIONS.md | **FAILED** | stays FAILED, not replaced |
| Round 1, test e (`simple`, arg) | PREDICTIONS.md | **FAILED** | stays FAILED; the self-force subtraction was introduced because of it |
| Round 1, the other 22; follow-up, 16 | PREDICTIONS.md, _2 | passed | |
| M4a momentum, unsub. | PREDICTIONS_4 | **FAILED** 0.0390 vs 0.02, 8/240 | the subtracted file is the main one, by the registered rule |
| M4b momentum, main | PREDICTIONS_4 | passed 0.0047 vs 0.005 | |
| M5 early, 4 to 8 cells | PREDICTIONS_4 | **FAILED** 0.0133 vs 0.010, 3/310 (unsub. 0.0615, 61/310) | stays FAILED; the full grid scores M5 afresh |
| M6 body size, r/8 to r/16 | PREDICTIONS_4 | **FAILED** 0.0162 vs 0.005, 21/248 (unsub. 0.1657, 90/248) | body-size tests K and J. M6 changed the mesh together with the radius |
| M7 box, 8 s to 16 s | PREDICTIONS_4 | passed 0.0012 vs 0.005 (unsub. 0.0013) | |
| M7b (i) box at small s | addenda 2, 3 | passed 0.0024, 0.0005 (unsub. 0.0008, 0.0001) | |
| M7b (ii) box, convergence | addenda 2, 3 | **FAILED** 1/112, 0.00054 vs 0.0005 (unsub. passed) | stays FAILED, no further test |
| M8 symmetry | PREDICTIONS_4 | passed | |
| M1, M2 early | PREDICTIONS_4 | passed 0.0006 vs 0.003; 0.0038 vs 0.010 | the full grid scores them again |
| K1 size, r/16 to r/32 | addendum 4 | **FAILED** 0.0165 vs 0.005, 8/176 (unsub. 0.5741, 49/176) | replaced by J1: r/32 had 4 cells per radius, r/16 had 8 |
| K2 rate | addendum 4 | **FAILED** 93/176 (unsub. 112/176) | replaced by J2 and J4, for the same reason |
| K3 explanation, r/16 to r/32 | addendum 4 | passed 0/56 (unsub. **FAILED** 9/56) | |
| A1, first wording | not run as a test | **FAILED** 0.0146 vs 0.002, 30/66 | scored from runs already seen. Confounded because the two sides had different cells (8 and 4 per radius). Replaced by A1b |
| A2 (i) resolution, 8 to 16 cells | addendum 5 | met 0.0019 vs 0.005 (unsub. 0.0044) | |
| A2 (ii) resolution, halving | addendum 5 | **FAILED** 31/150 (unsub. 11/150) | replaced by A2b: the source ended at different distances on the three meshes |

After the fact, not marks: with a floor of 0.0005 on both changes, A2 (ii) would miss 6/150 (main) and 7/150 (unsub.); scored as one value per point, 14/88 and 3/88.
It fails under each of these readings.
