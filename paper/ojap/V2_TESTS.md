# Extra validation tests for the OJAp revision (V2): pass marks

Fixed 2026-12-15, before any of these tests was run. Not run yet. Each result, pass or fail, goes into
Table III/IV or the "What is not validated" list of paper/ojap/main.tex; a failure stays recorded.

| Test | What | Setup | Pass mark |
|---|---|---|---|
| V2.1 | screened f(R) boost P_fR/P_GR vs e-MANTIS, \|f_R0\| = 1e-4 and 1e-6, z = 0 and 1 | as B7.2: 256^3, 512 Mpc/h, seed 1, 100 PM steps from a = 0.02, one realisation, GR run from the same ICs; only parameter values inside e-MANTIS's stated range (log10 fR0 in [4, 7], a >= 1/3: all cases inside) | max \|diff\| <= 2 % for k <= 0.5 h/Mpc, each case |
| V2.2 | F5 boost vs e-MANTIS at z = 1 | as V2.1 | 2 %, k <= 0.5 |
| V2.3 | nDGP boost P/P_GR vs nDGPemu, r_cH0 = 0.5 and 2, z = 0 and 1; r_cH0 = 1 at z = 1 | as B8.3; only values inside nDGPemu's stated range | 2 %, k <= 0.5 |
| V2.4 | COLA-20 with the screened solvers vs PM-200 from the same Zel'dovich start, F5 and r_cH0 = 1, z = 0 | as D4: 128^3, 256 Mpc/h, 3 seeds | P(k) within 1 % for k <= 0.5 h/Mpc (mean over seeds) |
| V2.5 | symmetron, homogeneous: field in a uniform density through symmetry breaking vs the background ODE | the package's solver (crates/fields Symmetron) on 8^3, uniform density, homogeneous start chi = 1e-4 at a = 0.1, L_C = 1 Mpc/h, z_* = 1, dx = 0.5 L_C, dt = 0.4 dx; reference: RK4 of the same ODE at 1/50 of the step; compared at a = 0.6, 0.8, 1 | max rel. diff of phi(a) <= 1e-3 after breaking |
| V2.6 | symmetron, static planar wall in vacuum vs tanh(a x / (2 L_C)) (= phi0 tanh(x_phys / (sqrt(2) lambda))) | wall pair (planar, along x) on a 128^3 lattice, dx = L_C / 2 (box 64 L_C, walls 32 L_C apart; 4 cells per wall width 2 L_C / a at a = 1), L_C = 1 Mpc/h, eps = -1, dt = 0.4 dx, started at rest on the profile at a = 0.5, evolved to a = 1; compared at a = 0.75 and 1 with the product of the two tanh profiles | profile within 1 % of phi0 |
| V2.7 | symmetron, free oscillation of a homogeneous field about its minimum in vacuum vs the linear frequency omega = a / L_C (conformal) | homogeneous chi = 1 + 1e-3 at a = 0.5, eps = -1, other settings as V2.5; period from successive zero crossings of chi - 1 over ~20 periods | period within 2 % |

Amended 2026-12-15 (commit 0f7643a, 16:11 UTC), after the V2.1 runs had started but before any result: the V2.1 setup said "PM-200",
which is not B7.2's setup (100 steps); corrected to B7.2's. V2.5-V2.7 setups made specific (the default z_* = -0.3
never breaks before z = 0). No pass mark changed. Amended again (commit 673107c, 16:13 UTC), before V2.6 ran: the first V2.6 box (64 cells of L_C/8 = 8 L_C) is
narrower than two wall widths (2 L_C / a = 4 L_C at a = 0.5), so it was enlarged; then, before running, the spacing was raised to L_C / 2 so that the walls are 8 widths apart
and do not attract over the run.

Any parameter outside an emulator's range is dropped before running and listed as not tested.
