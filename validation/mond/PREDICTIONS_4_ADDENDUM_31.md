# Thirty-first addendum to PREDICTIONS_4.md: orbits in the 1.93 a0 table do not keep their energy (FAILED), and the field that replaces the reader in the simulations

Written 13:35 EST, 27 December 2026, ruling of 27 December. Simulated orbits only. No force or boost value. The released table files are unchanged.

## 1. Energy check of the table as read, `simple`, 1.93 a0: FAILED

Mark, written down before the run in a private record: 95 % of orbits keep their energy within 2 % over 10 periods, at every amplitude alpha of the departure from Newton and in each of 32 cells of mass ratio and separation per alpha.
Energy: the line integral of the force that the orbits feel. n = 192,000 orbits per alpha, SE from 5 seeds.

| alpha | share within 2 % | cells below the mark, of 32 |
|---|---|---|
| -0.5 | 0.8210 +- 0.0010 **FAILED** | 16 |
| 0 (Newton, control) | 1.0000 +- 0.0000 passed | 0 |
| 0.5 | 0.8789 +- 0.0007 **FAILED** | 15 |
| 1 | 0.8251 +- 0.0004 **FAILED** | 19 |
| 1.5 | 0.7948 +- 0.0002 **FAILED** | 20 |

## 2. Cause

- **The radial and tangential entries do not come from one potential.** They disagree by up to 0.0215; 98 to 100 % of this, by mass ratio, lies within the quoted errors. It is largest at s = 5.58, where the body radius of the table changes from s/16 to s/8. A body radius that follows s may cause the rest; that was not tested.
- Not the time step and not the interpolation between entries: four times finer steps, or a four times finer grid, leave the share at 0.8260 (n = 38,400, alpha = 1, one seed). The same interpolation of entries that do come from one potential gives 0.9982.

## 3. The potential fit, used by the simulations from now on

- One potential per mass ratio is fitted to both columns, weighted by their quoted errors. The force is its exact gradient. By the ruling it is used as it stands: no refit and no new mark. This choice was made after the result of section 1 was known. The table as read stays in the analysis as a systematic row.
- **Fit:** no entry moves by more than its own quoted error. The largest change is 0.0053, 0.0051 and 0.0066 at 1.80, 1.93 and 2.06 a0 (5096 entries each).
- **Off-grid check: FAILED.** Against 16 direct solver points between the entries at 1.93 a0, mark 0.003: largest 0.0035, **2 of 16 above**, mean 0.00084 +- 0.00027. The table as read passes: largest 0.0007, 0 of 16, mean 0.00010 +- 0.00004.
  Those points have the body radius s/8 of the table, so they may carry the same departure from a potential. The check stays FAILED.

## 4. The same energy check with the fitted field, `simple`: passed at all three fields

Same mark, amplitudes, seeds and n. The starting speeds come from the fitted field itself, so 1.93 a0 was repeated.

| alpha | 1.80 a0 | 1.93 a0 | 2.06 a0 |
|---|---|---|---|
| -0.5 | 0.9996 +- 0.0001 passed | 0.9996 +- 0.0000 passed | 0.9996 +- 0.0001 passed |
| 0 (control) | 1.0000 +- 0.0000 passed | 1.0000 +- 0.0000 passed | 1.0000 +- 0.0000 passed |
| 0.5 | 0.9991 +- 0.0000 passed | 0.9992 +- 0.0000 passed | 0.9992 +- 0.0001 passed |
| 1 | 0.9986 +- 0.0001 passed | 0.9987 +- 0.0001 passed | 0.9988 +- 0.0001 passed |
| 1.5 | 0.9982 +- 0.0001 passed | 0.9982 +- 0.0001 passed | 0.9983 +- 0.0001 passed |

No cell is below the mark; the lowest is 0.9925 +- 0.0010 (n = 6,000).

- **Orbits that escape.** At alpha = 1, 202, 184 and 172 of 192,000 orbits start with energy at or above zero (1.80, 1.93, 2.06 a0). They all escape, and the integration drops them. They count as failures above.
- A further 144, 144 and 141 go beyond 3 times their starting Kepler apocentre. All of these are bound.

## 5. Not made

The energy check of the 1.80 and 2.06 a0 tables as read; the off-grid check of the fitted field at 1.80 and 2.06 a0; any of this for `standard`.
