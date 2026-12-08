# Modified gravity: Yukawa and linear f(R) (experimental)

```python
from cosmosims.experimental.modified_gravity import ModifiedGravity, linear_growth
sim = ModifiedGravity(cosmo, ("yukawa", 1.0, 0.05), n=128, box=512).run_to(z=0)
```

The particle mesh's Poisson equation uses G_eff(k, a) (`gravity::mg`). There is no screening.

- `("yukawa", beta, mu)`: 1 + β μ_c²/(k² + μ_c²), with μ_c = a μ and μ the physical mass in h/Mpc. This is the
  Fourier transform of the MOG weak-field potential (Moffat & Rahvar 2013, MNRAS 436, 1439, eq. 32, with β = α). Their
  galaxy fit gives α = 8.89 ± 0.34 and μ = 0.042 ± 0.004 kpc⁻¹ (abstract; Sec. 4.1). A μ⁻¹ of ~24 kpc is far below a
  mesh cell, so on a cosmological mesh MOG is effectively G → (1 + α)G. Its modified background is not included.
- `("fr", m)`: 1 + (1/3) k²/(k² + a² m²), the linear f(R)-type form.

`linear_growth(cosmo, mg, k, a_init, a)` solves the scale-dependent linear growth ODE per k.

**Status: experimental.** β = 0 is bitwise GR (B4.1, PASS). The scale-dependent growth check (B4.2: box 1024 Mpc/h,
np 128, k < 0.05 h/Mpc, a ≤ 0.5, mark 2 %) gave Yukawa 2.2 % and f(R) 3.7 %, with the GR control at 1.85 %: FAIL. With
σ8 divided by 10 all three are within 1.25–1.46 %. So the excess comes from mode coupling at the test amplitude,
on top of the PM's own ~1 % large-scale growth deficit (the roadmap's open linear-growth item).
