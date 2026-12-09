# Modified gravity: Yukawa and linear f(R)

```python
from cosmosims.modified_gravity import linear_growth
sim = cs.Gravity(cosmo, n=128, box=512, mg=("yukawa", 1.0, 0.05)).run_to(z=0)
```

The particle mesh's Poisson equation uses G_eff(k, a) (`gravity::mg`). There is no screening.

- `("yukawa", beta, mu)`: 1 + β μ_c²/(k² + μ_c²), with μ_c = a μ and μ the physical mass in h/Mpc. This is the
  Fourier transform of the MOG weak-field potential (Moffat & Rahvar 2013, MNRAS 436, 1439, eq. 32, with β = α). Their
  galaxy fit gives α = 8.89 ± 0.34 and μ = 0.042 ± 0.004 kpc⁻¹ (abstract; Sec. 4.1). A μ⁻¹ of ~24 kpc is far below a
  mesh cell, so on a cosmological mesh MOG is effectively G → (1 + α)G. Its modified background is not included.
- `("fr", m)`: 1 + (1/3) k²/(k² + a² m²), the linear f(R)-type form.

`linear_growth(cosmo, mg, k, a_init, a)` solves the scale-dependent linear growth ODE per k.

**Status: main API (since B4.3).** β = 0 is bitwise GR (B4.1). B4.2 (absolute growth vs linear theory at σ8 = 0.811,
mark 2 %) stays FAIL: at that amplitude nonlinear damping puts GR itself outside 2 % (test design, accepted by the
instructor). B4.3 (σ8/10, paired P_MG/P_GR vs the linear-theory ratio, k < 0.05 h/Mpc, a ≤ 0.5, mark 0.5 %): Yukawa
0.065 % / 0.056 % and f(R) 0.21 % / 0.08 % with deconv 2 / 3: PASS.

Also available: `mg=("hs", fr0)`, the linearised Hu–Sawicki form with its scale-factor-dependent scalaron mass,
m²(a) = R̄(a)/(6|f̄_R(a)|) (test B4.4). Screened Hu–Sawicki is `cs.FofRGravity`.
`cosmosims.modified_gravity.g_eff(cosmo, mg, k, a)` returns G_eff/G. Example 09 uses the MOG galaxy-fit values only to
draw the force law; the extreme case (β = 1, μ = 0.05 h/Mpc) appears only in tests B4.2/B4.3.
