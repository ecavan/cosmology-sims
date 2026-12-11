# Friends-of-friends haloes and mass functions

```python
h = cs.find_halos(sim.positions(), box=256, b=0.2, min_members=20)
h.members, h.mass, h.centre                      # members, M_sun/h, Mpc/h
dn, err, counts = h.mass_function(edges)         # dn/dlnM [(h/Mpc)^3], Poisson error
from cosmology_sims.halos import watson13, sheth_tormen, delta_c
```

The FoF groups (Davis et al. 1985) use a linking length of b times the mean interparticle spacing, with periodic
boundaries. The search is a cell list with union–find (`analysis::fof`): 14 s for 256³ particles, 5 min for 512³.
The particle mass is Ω_m ρ_crit (L/N)³. At 512³ in a 256 Mpc/h box it is 1.092800×10¹⁰ M_sun/h, against
1.092656×10¹⁰ from ρ_crit = 2.775×10¹¹ h² M_sun/Mpc³. The 1.3×10⁻⁴ difference is the 4-digit rounding of ρ_crit;
the code computes ρ_crit = 3H₀²/(8πG) from CODATA G.

Predictions:
- `watson13`: Watson et al. 2013 (MNRAS 433, 1230), eq. (12), the universal FoF (b = 0.2) fit,
  f(σ) = A[(β/σ)^α + 1] e^(−γ/σ²), with A = 0.282, α = 2.163, β = 1.406, γ = 1.210. It is valid for
  −0.55 ≤ ln σ⁻¹ < 1.31, and dN/dM = (ρ_m/M²) f dlnσ⁻¹/dlnM (their eq. 5). It agrees with colossus to 0.1 %.
- `sheth_tormen`: Sheth & Tormen 1999, eq. (10), with a = 0.707 and p = 0.3. A = 0.32218 comes from the analytic
  normalisation. δc is computed from spherical collapse in flat ΛCDM (`delta_c`, 1.67598 for Ω_m = 0.315). For Ω = 1
  the same code gives 1.686459, against the paper's 1.68647. It agrees with colossus to 0.2 %.

Tests:
- **B2.1 (PASS):** on Plummer spheres plus background, the membership equals a brute-force O(N²) search at three
  linking lengths.
- **B2.3 (PASS):** 512³ particles in a 256 Mpc/h box at z = 0, against Watson et al. 2013, within 20 % in every bin
  up to 3×10¹⁴ M_sun/h with at least 25 haloes. n/n_Watson = 0.92, 0.96, 1.03, 1.11, 1.11, 1.12, 1.08, 1.09, 1.14 from
  2.4×10¹² to 2.4×10¹⁴ M_sun/h.
- **B2.2 (FAIL, recorded):** against Sheth–Tormen (mark 20 %), the PM haloes have more massive haloes than predicted.
  The measured excess, with δc from spherical collapse:
  - 256³, seeds 1 / 3 / 4: n/n_ST = 1.26 / 1.16 / 1.21 at 1.2×10¹⁴, 1.24 / 1.46 / 1.22 at 2.1×10¹⁴, and
    1.42 / 1.47 / 1.65 at 3.7×10¹⁴ M_sun/h. The low-mass bins are 0.88–0.90.
  - 512³, seed 1: 0.89, 0.93, 1.00, 1.09, 1.11, 1.16, 1.16, 1.21, 1.31, 1.43 from 2.4×10¹² to 4.3×10¹⁴ M_sun/h.

  The excess appears in every seed and barely changes with resolution. Watson's FoF fit describes these haloes within
  14 % over the same range.
