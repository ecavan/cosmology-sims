# V2: extra validation tests for the OJAp revision

Pass marks and setups: paper/ojap/V2_TESTS.md (committed before each test ran). Package under test:
cosmology-sims 2.1.4 from PyPI (main after v2.1.4 changes only paper files); Rust tests from this branch's crates.
Machine: 4-core cloud VM, 15 GB.

| Test | Script | Output |
|---|---|---|
| V2.1, V2.2 f(R) vs e-MANTIS | v2_1_emantis.py | v2_1_emantis.out.txt, v2_1_pk_*.csv |
| V2.3 nDGP vs nDGPemu | v2_3_ndgpemu.py | v2_3_ndgpemu.out.txt, v2_3_ndgpemu_N1.out.txt, v2_3_pk_*.csv |
| V2.4 COLA with screened solvers | v2_4_cola_screened.py | v2_4_cola_screened.out.txt |
| V2.5-V2.7 symmetron | crates/fields/tests/v2_symmetron.rs | v2_5_v2_7_symmetron.out.txt, v2_6_symmetron.out.txt |

## V2.5 result and diagnosis

FAIL at the marked step (dt = 0.4 dx, the package's default CFL): after symmetry breaking the homogeneous field
settles in the opposite vacuum (chi = -0.94 against the ODE's +0.94 at a = 1), and its oscillation about the
minimum is out of phase (|chi| 0.842 against 0.921 at a = 0.8). Before breaking, the field oscillates with tiny
amplitude at a^2 mu^2 eps with eps capped at 30, so the leapfrog's phase error accumulates over many periods and
sets the sign of chi at breaking. Diagnostic, not a mark: dt = 0.1 dx gives the right vacuum and 1.1-6.5 %;
dt = 0.04 dx gives 0.06-0.85 %. So the solver converges to the ODE, but at the default step the vacuum chosen by a
homogeneous region and the phase of its oscillation are not converged. In a cosmological run the initial field is
noise and the sign of each domain is random anyway; quantities that depend on the oscillation phase after
breaking are not validated at the default step.
