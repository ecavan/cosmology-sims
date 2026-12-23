# QUMOND solver: tests and pass marks

Written and committed before the solver. A failed test is reported as FAILED; no mark is loosened afterwards.

## Method

Lengths in kau, masses in solar masses, accelerations in units of a0 = 1.2e-10 m/s^2.

1. Newtonian field g_N of the bodies: isolated FFT Poisson solve (zero padding to 2N per axis) on N^3 nodes of spacing h.
   Each body is a compact sphere, density (1 - r^2/R^2)^3 with R = 4 h, so its field is exactly GM/r^2 outside 4 cells.
   Gradients and divergences: sixth-order central differences.
2. Phantom source div[(nu(|g_N + g_e|/a0) - 1)(g_N + g_e)], with the constant far value subtracted; second isolated solve.
   Total field = g_N + phantom field. nu: `simple` 1/2 + sqrt(1/4 + 1/y); `standard` sqrt(1/2 + sqrt(1/4 + 1/y^2));
   `deep` y^(-1/2); `newton` 1.
3. The acceleration of a body is the phantom field averaged with the body's own density, plus the exact Newtonian pull.

**The external field, two readings.** In QUMOND the argument of nu is the Newtonian field. The request writes g_e = 1.8 a0
there directly. The field measured in the Galaxy is the total one. Both are run and reported:
`arg`: Newtonian external field 1.8 a0. `total`: total external field 1.8 a0, that is nu(y) y = 1.8.

## Tests

| | test | setup | pass mark |
|---|---|---|---|
| a | Newtonian limit, nu = 1 | one body, N = 128 | size of g within 1 % of GM/r^2 at **every** node with 4 h < r <= L/4 |
| b | isolated deep-MOND body | one body, `deep`, g_e = 0, N = 256 | radial g within 1 % of sqrt(GM a0)/r at **every** node with 8 h <= r <= L/4 |
| c | one body in an external field | 1 Msun, L = 200 kau, N = 256, both nu, both readings | radial g within 5 % of the published far-field form at every node with g_N <= 0.05 of the Newtonian external field and r <= L/4; the difference is reported whatever it is |
| d | resolution | pair, s = 10 kau, L = 8 s, one orientation (60 deg), N = 128, 256, 512, both nu, both readings | velocity boost changes by less than 0.01 from 256 to 512 |
| e | no self-force (added) | one body in the external field, L = 80 kau, N = 256 | phantom acceleration of the body below 0.005 a0 |
| f | deep-MOND pair (added) | two equal masses, isolated, `deep`, L = 8 s, N = 256 | mutual force within 2 % of (2/3) sqrt(G a0) [(m1+m2)^1.5 - m1^1.5 - m2^1.5] / s |
| g | box size (added) | pair, s = 2 and 10 kau, 60 deg, L = 16 s at N = 512 against L = 8 s at N = 256 (same h) | velocity boost changes by less than 0.01 |
| h | two ways to get a body's acceleration (added) | second solve against the reaction of the phantom source on the body's own field, N = 128 | equal to 1e-3 of the phantom acceleration |

Far-field form (Milgrom 2010, MNRAS 403, 886; Banik & Zhao 2018, MNRAS 480, 2660), with y_e the Newtonian external field / a0, K = dln nu/dln y at y_e and
theta the angle to the external field: Phi = -(G M nu(y_e) / r) (1 + (K/2) sin^2 theta).

## The pair

Two bodies of 1 solar mass each, s = 2, 3, 5, 7, 10, 14, 20, 30 kau, L = 8 s, N = 256, both nu, both readings, 32 directions of the
external field, isotropic, `numpy.random.default_rng(1)`. The pair lies along a mesh axis.

- acceleration boost: relative acceleration along the separation / (G (m1 + m2) / s^2);
- **velocity boost: its square root** (the circular-velocity ratio at fixed separation).

Mean, SE over the 32 directions, n = 32 for every number. These are predictions of QUMOND for a static pair at true three-dimensional
separation. No orbit, projection, eccentricity or data enter. There is no expected value to pass. If a test above fails, the table is
labelled with it.
