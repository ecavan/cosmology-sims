# Chameleon and dilaton fields

```python
from cosmology_sims import ScreenedField
f = ScreenedField.on_gravity(sim, "chameleon", (n, lam, kappa))
f.solve(rho, tol)            # quasi-static: lap phi = dV_eff/dphi (Newton steps, CG inner solves)
f.step(rho, dt, damping)     # dynamic: phi'' = lap phi - dV_eff/dphi - damping phi'
```

Models (`fields::scalar`):

- Chameleon (Khoury & Weltman 2004, PRD 69, 044026, eqs. 7–8). V = λφ⁻ⁿ and the coupling is taken to first order in
  βφ/M_Pl: dV_eff/dφ = −nλφ^−(n+1) + κρ. The minimum φ_min = (nλ/κρ)^(1/(n+1)) and the mass m² = n(n+1)λφ_min^−(n+2)
  are analytic.
- Dilaton (Brax, van de Bruck, Davis & Shaw 2010, PRD 82, 063519, eq. 31, with A = 1 + A₂δφ²/2):
  dV_eff/dδφ = s[−V_c e^−δφ + (ρ + 4V_c e^−δφ)A₂δφ]. The minimum (their eq. 35) is found by Newton's method.

Tests (B5):

1. Relaxation to φ_min in uniform density, quasi-static and dynamic, both models: exact to rounding (mark 10⁻⁴).
   **PASS.**
2. Small-amplitude response to a Gaussian density bump against the continuum Yukawa solution with mass m(ρ): within
   0.36 % for both models (mark 1 %). **PASS.**
3. Thin-shell profile of a sphere against KW04 eqs. (27)–(28) (R = 24 cells, ΔR/R = 0.073, m∞R = 1.2; mark 15 %):
   the lattice is 0.62–0.65 × KW04 near the surface. **FAIL.** A radial ODE solve of the same problem gives the
   same numbers as the lattice (0.638 against 0.640 at r = 27.5). So the solver is right, and the gap is the
   approximation: KW04 match the exterior using the massless solution, eq. (25), which needs m∞R ≪ 1.
4. Lattice against the exact radial ODE for the same sphere (B5.4, the instructor's replacement for B5.3). The ODE is
   converged: Newton on a radial grid, residual below 10⁻¹², and dr = 0.05 and 0.025 agree to 1.0×10⁻⁶. The lattice
   is a 256³ periodic box. The two agree within 0.18 % for r in [R+3, 3R] (mark 2 %). **PASS.**

**Status: main API (since B5.4).** B5.3 stays a recorded FAIL: KW04's approximation does not hold at m∞R = 1.2.

Fixed on 2026-12-08: the dilaton's φ_min sometimes stepped away from an exact root, returning e.g. a value 260× too
large at ρ = 5. A regression test now checks φ_min over six decades of density for both models. The B5 test results
are unchanged.
