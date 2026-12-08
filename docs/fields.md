# Fields

## Symmetron on the particle-mesh density

```python
field = cs.Symmetron(sim, L_C=2, z_star=-0.3, n=None, smooth=0.5, z_end=-0.2).run_to(z=-0.2)
```

χ = φ/φ₀ obeys χ'' + 2𝓗χ' = ∇²χ − a²μ²[ε(x, a) χ + χ³], μ² = 1/(2L_C²), with
ε = clamp((a_*/a)³(1 + δ) − 1, −1, cap). 1 + δ is the PM density on the n³ lattice filtered with radius `smooth`
Mpc/h, interpolated in a between PM steps. The field does not act on the matter. The particles are rerun from the
Gravity setup's initial conditions side by side with the field. Requires box/n ≤ 0.75 L_C.

`measure()` returns the numbers the `symm` command writes: broken fraction, deep pieces and condensed pieces,
wall links, domains, wall area per volume (condensed wall links × dx² / box³). A piece of the deep region
(ε < −0.1) counts as condensed when Σχ² > ¼ Σ(−ε) over it. Near onset, A/V can jump when one percolating piece
crosses that mark.

## Lattice

`cs.Lattice(n, dt, temp, seed)`: overdamped φ⁴ with noise, dφ/dt = ∇²φ − εφ − φ³ + noise (spacing 1). `step(eps,
steps)`, `phi`, `Lattice.landscape(n, ell, seed)`, `Lattice.measure(g, phi, eps)`.
