# Extra validation tests for the OJAp revision (V2): pass marks

Fixed 2026-12-15, before any of these tests was run. Not run yet. Each result, pass or fail, goes into
Table III/IV or the "What is not validated" list of paper/ojap/main.tex; a failure stays recorded.

| Test | What | Setup | Pass mark |
|---|---|---|---|
| V2.1 | screened f(R) boost P_fR/P_GR vs e-MANTIS, \|f_R0\| = 1e-4 and 1e-6, z = 0 and 1 | as B7.2: 256^3, 512 Mpc/h, PM-200, one realisation, GR run from the same ICs; only parameter values inside e-MANTIS's stated range | max \|diff\| <= 2 % for k <= 0.5 h/Mpc, each case |
| V2.2 | F5 boost vs e-MANTIS at z = 1 | as V2.1 | 2 %, k <= 0.5 |
| V2.3 | nDGP boost P/P_GR vs nDGPemu, r_cH0 = 0.5 and 2, z = 0 and 1; r_cH0 = 1 at z = 1 | as B8.3; only values inside nDGPemu's stated range | 2 %, k <= 0.5 |
| V2.4 | COLA-20 with the screened solvers vs PM-200 from the same Zel'dovich start, F5 and r_cH0 = 1, z = 0 | as D4: 128^3, 256 Mpc/h, 3 seeds | P(k) within 1 % for k <= 0.5 h/Mpc (mean over seeds) |
| V2.5 | symmetron, homogeneous: field in a uniform density through symmetry breaking vs the background ODE | 32^3, uniform density, default couplings | max rel. diff of phi(a) <= 1e-3 after breaking |
| V2.6 | symmetron, static planar wall vs phi0 tanh(x / (sqrt(2) lambda)) in vacuum | 1D-like box, wall resolved by >= 8 cells | profile within 1 % of phi0 |
| V2.7 | symmetron, free oscillation of a homogeneous field about its minimum vs the linear frequency | as V2.5 | period within 2 % |

Any parameter outside an emulator's range is dropped before running and listed as not tested.
