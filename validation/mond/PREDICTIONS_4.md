# QUMOND solver: three-dimensional force table, marks

Written and committed on 23 December 2026, before any run of this step. A missed mark is FAILED; no mark is loosened afterwards. These marks
were written after the static pair table had been seen. None of them uses an expected boost, and this file gives no force or boost value.
In the first round test c (`simple`, `total`) and test e (`simple`, `arg`) FAILED; they stay FAILED and are named in the table's metadata.

## The table

- QUMOND, `simple` and `standard`, total external field 1.8 a0. Two bodies, M = m1 + m2, q = m2/m1 <= 1. Lengths in sqrt(GM/a0).
- s: 49 log-spaced values from 0.03 to 60. theta: 0 to 180 deg in steps of 15. q = 0.1, 0.25, 0.5, 1.
- Final values at 8 cells per body radius (N = 512), box 8 s, body radius s/8. The same grid at 4 cells (N = 256) gives the error columns.
- Working conventions, to be confirmed: r points from body 1 to body 2; theta is the angle from the external acceleration to r;
  eta = (a2 - a1) / (GM/r^2), Newtonian part included; eta_r is positive inward, eta_t positive towards increasing theta;
  com_resid = |m1 a1 + m2 a2| / (G m1 m2 / r^2), external field removed; err_r, err_t = |8-cell value - 4-cell value|.
  The vectors a1 and a2 are stored for every solve, so a change of convention needs no new run.

**Self-force.** A single body must not accelerate itself; on the mesh it does slightly (tests e, e2). This cancels in the relative acceleration
of equal masses, not of unequal ones. Each body is therefore also run alone, at the same mesh position, body radius, box and field direction,
and its self-acceleration is subtracted. Subtraction assumes that the two errors add. The solver is nonlinear, so that is an assumption;
M4b is its test. Where single-body values are interpolated, 16 points are checked against direct runs and the worst difference is stated.
Both files, unsubtracted and subtracted, are always delivered.

**Body size.** The body radius is s/8 at every separation. The problem depends on s, theta, q and nu only, so it holds for every total mass.
Whether a body of radius s/8 acts like a point mass has not been shown; M6 tests it.

## Pass marks

| | question | pass mark |
|---|---|---|
| M1 | small separation | abs(eta_r - 1) and abs(eta_t) at most 0.003 for s <= 0.036, all theta and q |
| M2 | far field, s >= 40, all theta and q | each component within 0.010 of eta_r = nu_e (1 + (K/2) sin^2 theta), eta_t = nu_e K sin theta cos theta, with nu_e = nu(y_e), K = dln nu/dln y at y_e, y_e the Newtonian external field. Leading order; the next term falls as 1/s and is reported against theta |
| M3a | static pair table, total reading, q = 1 | the 4-cell table interpolated to the same directions gives each of the 512 static radial values within 0.003. Same solver: this tests grid and interpolation, not physics |
| M3b | the same | the angle average of the 8-cell table is within 0.003 + 3 SE of the static mean at all 8 separations |
| M4a | momentum, **unsubtracted** values, 8 cells | com_resid at most 0.02 for q = 0.1, 0.25, 0.5, every s and theta |
| M4b | momentum, **subtracted** values, 8 cells | com_resid at most 0.005 for q = 0.1, 0.25, 0.5, every s and theta |
| M5 | cells per body | err_r and err_t at most 0.010 everywhere |
| M6 | body size: radius s/8 against s/16, both at 4 cells, box 8 s | eta_r and eta_t change by at most 0.005 |
| M7 | box: 8 s against 16 s, same spacing and radius | eta_r and eta_t change by at most 0.005 |
| M8 | symmetry | abs(eta_t) at most 0.001 at theta = 0 and 180; at q = 1, theta and 180 - theta agree within 0.001 on the subsample |
| M9 | off the grid | 16 new solver points per variant: interpolated table within 0.003, each component |

**Which file is scored.** If M4b passes, the subtracted file is the main one. If it fails, the unsubtracted file is the main one and work stops for a
ruling. M1-M3 and M5-M9 are scored on the main file; the same numbers for the other file are reported beside them.

## Order

Stage 1, subsample: s = 0.03, 0.3, 1, 3, 10, 30, 60; theta = 0, 45, 90, 135; q = 0.1, 0.25, 0.5, 1; theta = 180 added for M8. Single bodies
are run directly, not interpolated. It gives M4a, M4b, M6, M7 and M8, and an early reading of M1, M2 and M5 at the subsample's points. A miss in any
of them stops the work before the full grid. Stage 1 is reported in any case.

Stage 2: the full grid at 4 and 8 cells. Limit for everything: 12 hours; if the first 20 solves at N = 512 project past it, the run stops.
If any mark fails, the table is not used until that is ruled on.
