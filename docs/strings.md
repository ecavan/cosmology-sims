# Global cosmic strings

```python
s = cs.Strings(96, dx=0.5, lam=2.0, eta=1.0, amp=0.1, seed=3).evolve(40, damping=0.5)
s.strings()      # (N, 5): normal axis, x, y, z of the pierced plaquette, winding ±1
s.length()       # pierced plaquettes × dx
r, f = cs.Strings.profile(m=1.0)    # straight static string: |φ| = η f(r)
```

A complex scalar with V = (λ/4)(|φ|² − η²)² obeys φ'' + damping·φ' = ∇²φ − (λ/2)(|φ|² − η²)φ on a periodic lattice
(`fields::strings`, leapfrog). Strings are found plaquette by plaquette: the four phase differences, each wrapped into
(−π, π], sum to 2πw. The straight static string has radial profile f'' + f'/r − f/r² = m²(f² − 1)f, with
m² = λη²/2; it is found by shooting.

Tests (B6, all **PASS**):
- 2D lattice relaxation of a straight string (dx = 0.1/m) against the radial ODE: max ||φ| − f| = 2.0×10⁻⁴ for
  0.5 ≤ mr ≤ 8 (mark 10⁻³).
- Winding finder on an analytic two-string field (one string along x, an anti-string along z): exactly the 48
  expected plaquettes and signs.
- Four periodic strings with 1 % noise, damped evolution to t = 20/m: every z-plane keeps one string of the right
  sign in each quadrant at all five outputs.

## Radiation era and scaling

`s.evolve_radiation(tau0, tau1, tau_ref)` solves the physical radiation-era equation in conformal time,
φ'' + (2/τ)φ' = ∇²φ − a²(λ/2)(|φ|² − η²)φ with a = τ/τ_ref, so string cores shrink as 1/a in comoving units.
`s.xi(tau)` returns the scaling parameter ξ = (length/volume) t² (Hiramatsu et al. 2011, eq. 2), where
t = τ²/(2τ_ref) and the length is (2/3) × pierced plaquettes × dx (the orientation average).

At 512³ (run B6.4, `validation/v2/b6_4_strings_512.py`, the network shown in example 11; 25 min, 16 GB), ξ sits
near 0.53 from t ≈ 25 to 45 and then rises steadily, to 0.78 at the end (t = 128). The last five outputs are 0.706,
0.728, 0.746, 0.768 and 0.777 (the last three inside 0.73-1.01): the bottom of Hiramatsu et al.'s 0.87 ± 0.14 (from their 512³ runs), but still rising, not
a plateau. At 192³ it settled near 0.56. This is a comparison, not a pass mark, and nothing was tuned to it.
**Open item:** whether ξ levels off inside the band needs a longer dynamic range than 512³ gives here.
