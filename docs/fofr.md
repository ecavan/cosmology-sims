# Hu–Sawicki f(R) with screening (experimental)

```python
from cosmosims.experimental.fofr import FofRGravity
sim = FofRGravity(cosmo, 1e-5, n=128, box=256).run_to(z=0)
```

Hu & Sawicki (2007), n = 1. The field equations follow Oyaizu (2008), in the PM's comoving units with c = 1 and
φ = −f_R:

- ∇²φ = (a²/3)[R(ρ) − R(φ)], with R(φ) = R₀ (|f_R0|/φ)^½, R(ρ) = 3H₀²(Ω_m a⁻³ (1 + δ) + 4(1 − Ω_m)) and
  R₀ = 3H₀²(Ω_m + 4(1 − Ω_m)).
- The force follows ∇²φ̃ = 2Ω_m H₀² δ − (a³/6) δR, where δR = R(φ) − R̄(a).

f_R is solved on the force mesh at every force calculation. The solver takes Newton steps, each a
Jacobi-preconditioned conjugate-gradient solve (`fields::scalar::newton_cg`). It is warm-started from the previous
solution scaled by the background, and a positivity guard keeps φ > 0. The PM core takes the solution through a
source hook (`gravity::pm::Pm::source`). With no hook, GR is bitwise unchanged, which is checked against kz3d.

Tests (B7):
1. |f_R0| = 10⁻⁴: P(k) on large scales (k < 0.05 h/Mpc) against B4's linear form with the background scalaron mass,
   m²(a) = R̄(a)/(6|f̄_R(a)|); mark 2 %. See STATUS.md for the result.
2. P_fR/P_GR at z = 0 for |f_R0| = 10⁻⁵ and 10⁻⁶ against the code comparison of Winther et al. 2015 (MNRAS 454,
   4208): **PENDING**. Their power-spectrum ratios appear only in their Fig. 3, with no table, and values read off a
   figure are not used as references. The paper states the codes agree to better than 1 % for k ≲ 7 h/Mpc at
   z = 0. A PM run at this resolution does not reach those scales anyway.
