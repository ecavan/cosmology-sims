# Paper 3, Stage 0: linear theory

Branch `paper3-stage0` off `main` (c900d67). Code: `paper3/linear.py`; tests: `paper3/test_linear.py`;
tables: `paper3/stage0_tables.py` -> `paper3/out/`.

## Pass marks (fixed 2026-12-14, before any test was run)

| Test | What | Pass mark |
|---|---|---|
| L1 | nu = 0: A, B1, B2, C (both backgrounds) equal the LCDM solution | max rel. diff of D, f_delta, f_theta < 1e-10 |
| L2 | proposal's second-order ODEs (sec. 3.2) for A, B1, B2, integrated as written, vs this module's first-order (delta, theta) system; constant nu = 0.05 from a_init, no switch | max rel. diff of D(z), z in [0, 3], < 1e-6 |
| L3 | constant nu = 0.02 from a_init vs `cs.growth(model="rvm")`: A vs `rvm_growth="local"`, B1 vs `"homogeneous"` | max rel. diff of D(z)/D(0) and f(z), z in [0, 3], < 1e-3 |
| L4 | paper one's flipped best fit (switches 1.22, 2.16, velocity rate) vs the published curve `paper/fig_p1_growth_paper.csv` (both its velocity and its density f sigma8) | max rel. diff over its 403 z in [0, 2] < 1e-3 |
| L5 | C's own background, constant nu = 0.05 from a_init: the module (g from the history integral 1/g = 1 + int nu dlnE^2) vs an independent solve_ivp of dE^2/dlna = -3 Om a^-3 g with the algebraic g = 1/(1 + nu ln E^2) | max rel. diff of E(z) and g(z), z in [0, 3], < 1e-6 |
