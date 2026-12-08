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
