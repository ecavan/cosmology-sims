# Modified gravity: Yukawa and linear f(R)

```python
from cosmology_sims.modified_gravity import linear_growth
sim = cs.Gravity(cosmo, n=128, box=512, mg=("yukawa", 1.0, 0.05)).run_to(z=0)
```

The particle mesh's Poisson equation uses G_eff(k, a) (`gravity::mg`). There is no screening.

**Yukawa convention:** Newtonian inside 1/μ, G(1 + β) beyond it (a long-range enhancement, not a short-range force).

- `("yukawa", beta, mu)`: 1 + β μ_c²/(k² + μ_c²), with μ_c = a μ and μ the physical mass in h/Mpc. This is a generic
  Yukawa fifth force with a strength β and a mass μ that you choose. A point mass has the potential
  −G M (1 + β − β e^(−μr)) / r: Newtonian well inside 1/μ, G(1 + β) well beyond it. The tests use β = 1,
  μ = 0.05 h/Mpc.
- `("fr", m)`: 1 + (1/3) k²/(k² + a² m²), the linear f(R)-type form.

`linear_growth(cosmo, mg, k, a_init, a)` solves the scale-dependent linear growth ODE per k.

**Status: main API (since B4.3).** β = 0 is bitwise GR (B4.1). B4.2 (absolute growth vs linear theory at σ8 = 0.811,
mark 2 %) stays FAIL: at that amplitude nonlinear damping puts GR itself outside 2 % (a flaw of the test design). B4.3 (σ8/10, paired P_MG/P_GR vs the linear-theory ratio, k < 0.05 h/Mpc, a ≤ 0.5, mark 0.5 %): Yukawa
0.065 % / 0.056 % and f(R) 0.21 % / 0.08 % with deconv 2 / 3: PASS.

Also available: `mg=("hs", fr0)`, the linearised Hu–Sawicki form with its scale-factor-dependent scalaron mass,
m²(a) = R̄(a)/(6|f̄_R(a)|) (test B4.4). Screened Hu–Sawicki is `cs.FofRGravity`.
`cosmology_sims.modified_gravity.g_eff(cosmo, mg, k, a)` returns G_eff/G. Example 09 draws the Yukawa force law for two choices of (β, μ)
and simulates the two Hu–Sawicki cases.

## MOG cosmology is not covered

The Yukawa option has the same form as the weak-field limit of MOG (scalar-tensor-vector gravity; Moffat & Rahvar
2013, MNRAS 436, 1439, eq. 32, with β = α). It is **not** a model of MOG cosmology, and setting β, μ to MOG's galaxy fit
(α = 8.89, μ = 0.042 kpc⁻¹) does not give MOG structure formation: it only multiplies G by 9.9 on every mesh scale,
on a ΛCDM background with cold dark matter. MOG's own papers treat structure formation differently, and none of them
maps onto a G_eff(k, a) on that background:

- Moffat & Toth 2013 (Galaxies 1, 65; arXiv:1104.2957) use G_eff(k, a) = G_N{1 + α[1 − (1 + μa/k) e^(−μa/k)]}
  (their eq. 76) in the growth equation (eq. 77), but for a universe of baryons only (no cold dark matter), with
  α = 19 and μ = 5 h/Mpc in their power-spectrum figure, and with baryon pressure in the transfer function.
- Moffat 2014 (arXiv:1409.0853) uses G_N in the growth equation (eqs. 33, 36) and lets a pressureless vector particle
  (the "phion") play the role of cold dark matter in the early universe, with its own background (eq. 31).
- Jamali, Roshan & Amendola 2020 (Phys. Lett. B 802, 135238; arXiv:1811.04445) solve MOG's linear perturbations
  with a dynamical G and no dark matter. Their growth coupling (eq. 42) depends on MOG's own background, and the two
  metric potentials differ (η ≈ 1.04, eq. 36). They find growth slower than in ΛCDM and a high σ8, which contradicts
  the earlier claims.

Simulating MOG cosmology would need its background expansion, its matter content and (for the 2020 treatment) an
anisotropic stress, none of which this module has.
