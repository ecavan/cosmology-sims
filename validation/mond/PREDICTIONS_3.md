# QUMOND solver, step 4a: orbits and projection, marks

Written and committed on 23 December 2026, before any code or run of this step. A missed mark is FAILED; no mark is loosened afterwards.
These marks were written after the static pair table had been seen. None of them uses an expected MOND boost, and this file gives none.
In the first round test c (`simple`, `total`) and test e (`simple`, `arg`) FAILED; they stay FAILED.

Purpose: an independent cross-check of a separate orbit code. It runs after the solver's three-dimensional force table, which it uses.

## Assumptions

- Two bodies of 1 solar mass, QUMOND, external field 1.8 a0, `simple` and `standard`. Main reading: total field.
- **Orbit size and shape.** a is the separation where v^2 = -r.g; e = |cos(angle between r and v)| there. Exact in Newtonian gravity; the
  definition of Banik & Zhao 2018, eqs 18-20. Orbits are launched at that point.
- **The distributions below are a fallback, not yet approved.** The cross-check has to use the eccentricity, inclination and separation
  distributions of the analysis it checks. The ones used will be recorded in a new file before any run.
  - Eccentricity: p(e) = 2.3 e^1.3 for 0 < e < 0.99 (index from Hwang et al. 2022). Beside it: thermal (index 1) and uniform (index 0).
  - Inclination: isotropic. Orbit orientation and line of sight are both isotropic, and independent, relative to the external field.
  - Size: dN/da ~ a^-1.6, 0.8 to 200 kau (slope of the projected separations in El-Badry & Rix 2018, assumed to hold for a). Beside it: a^-1.
- 50 Newtonian periods per orbit, sampled at 32 random times, uniform in time.
- Observable: v~ = v_sky / sqrt(G M_total / r_p). **Boost = median v~ in MOND / median v~ in Newtonian gravity**, in bins of r_p centred on
  2, 3, 5, 7, 10, 14, 20, 30 kau, each +/- 0.1 in ln r_p. The ratio of rms values and the 16, 84 and 95 percentiles are given beside it.
- SE by bootstrap over orbits, not over times. The number of orbits is quoted.

The alternatives in e and a are reweightings of the same orbits. For the orbit integration the force table is fitted as the gradient of one
potential, so that orbits conserve energy. The table itself holds the raw solver values; the fit's residual (F1, F2) goes in its metadata.

## Pass marks

| | question | pass mark |
|---|---|---|
| N1 | Newtonian sampling and projection: orbits placed with Kepler's equation, thermal e from 0 to 1, a^-1 and a^-1.6, against the exact phase-space result by quadrature with the same limits on a | median and rms of v~ within 0.5 % in every bin, SE at most 0.125 %. The quadrature must return <v~^2> = pi/8 to 1e-4 for thermal e, a^-1 and no limits on a |
| N2 | Newtonian integrator: the same orbits integrated with no MOND term, against Kepler's equation, main p(e) | median and rms within 0.5 % in every bin |
| E | energy | relative error below 1e-4 for 99.9 % of orbits, every MOND case |
| F1 | force map against the radial values of the static pair table, not used in the fit | every one within 0.003 of the Newtonian acceleration |
| F2 | force map against 16 new solver points per case, off the grid | radial and tangential each within 0.003 of the Newtonian acceleration |
| F3 | join to the leading-order far-field form at 64 kau | within 0.01, same units |
| C1 | number of orbits: two independent halves | boosts within 0.010 of each other in every bin and case, and the SE of the full-sample boost at most 0.00125 |

The marks cover the cases for which there is a force table. That is now the total reading only, so F1 tests 512 of the 1,024 static values.
If any mark fails, the projected table is not quoted until that is ruled on. The number of orbits is fixed from a Newtonian pilot and
recorded before any MOND orbit is run.

## Reported without a mark

- Boost for periods 0-50 against 50-100. The external field can change e slowly, so a dependence on age would be physics, not an error.
- Orbits that come within 5 au or go beyond 500 kau: dropped, and counted.

## Not included

Mass spread, hidden third stars, chance pairs, measurement errors, passing stars, Galactic tide, and the slow turning of the external
field. The last matters most for the widest pairs, whose 50 periods last over 100 Myr.
