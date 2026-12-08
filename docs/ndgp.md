# nDGP with Vainshtein screening (experimental)

```python
from cosmosims.experimental.ndgp import NDGPGravity
sim = NDGPGravity(cosmo, rc_h0=1.0, n=128, box=256).run_to(z=0)
```

Normal-branch DGP: the brane-bending mode obeys, in the quasi-static limit (Koyama & Silva 2007, as written in
Winther et al. 2015, eqs. 15–17),

∇²ϕ + r_c²/(3βa²) [(∇²ϕ)² − (∇_i∇_jϕ)²] = 8πG a² δρ/(3β),  Φ = Φ_N + ϕ/2,  β = 1 + 2Hr_c(1 + Ḣ/(3H²)).

In the PM's variable ψ = aϕ/2 this becomes ∇²ψ + α[(∇²ψ)² − ψ_ij²] = s, with α = 2r_c²/(3βa³) and
s = H₀²Ω_m δ/(2β). The force follows ∇²φ̃ = (3/2)Ω_m H₀² δ + ∇²ψ, so the linear limit is
G_eff/G = 1 + 1/(3β).

The solver (`fields::ndgp`) takes Newton steps. Each linear solve uses BiCGSTAB, right-preconditioned with the exact
FFT inverse of the lattice Laplacian, followed by a backtracking line search. It is warm-started from the previous
force calculation.

Tests (B8):
1. Top hat (R = 10 cells, r_V = 3R) against the spherical solution, which comes from integrating the equation once
   (as their eqs. 18–19): within 1.4 %, where screening reduces the gradient to 0.32 of its linear value (mark 5 %).
   **PASS.**
2. r_c H₀ = 1, large scales (k < 0.05 h/Mpc, z = 0) against the linear form 1 + 1/(3β): see STATUS.md.
3. Published comparison (Winther et al. 2015): **PENDING**. The DGP power-spectrum ratios are shown only in figures,
   with no tabulated values.
