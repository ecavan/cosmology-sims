# Hu–Sawicki f(R) with screening

```python
sim = cs.FofRGravity(cosmo, 1e-5, n=128, box=256).run_to(z=0)
```

Hu & Sawicki (2007), n = 1. The field equations follow Oyaizu (2008), in the PM's comoving units with c = 1 and
φ = −f_R:

- ∇²φ = (a²/3)[R(ρ) − R(φ)], with R(φ) = R₀ (|f_R0|/φ)^½, R(ρ) = 3H₀²(Ω_m a⁻³ (1 + δ) + 4(1 − Ω_m)) and
  R₀ = 3H₀²(Ω_m + 4(1 − Ω_m)).
- The force follows ∇²φ̃ = 2Ω_m H₀² δ − (a³/6) δR, where δR = R(φ) − R̄(a).

f_R is solved on the force mesh at every force calculation. The solver takes Newton steps, each a
Jacobi-preconditioned conjugate-gradient solve (`fields::scalar::newton_cg`). It is warm-started from the previous
solution scaled by the background, and a positivity guard keeps φ > 0. The PM core takes the solution through a
source hook (`gravity::pm::Pm::source`). With no hook, GR is bitwise unchanged, which is checked against the reference solver.

Tests (B7):
1. |f_R0| = 10⁻⁴: P(k) on large scales (k < 0.05 h/Mpc) against B4's linear form with the background scalaron mass,
   m²(a) = R̄(a)/(6|f̄_R(a)|): within 0.29 % (mark 2 %). **PASS.**
2. P_fR/P_GR at z = 0 for |f_R0| = 10⁻⁵ (box 512, np 256) against the e-MANTIS emulator, version 1.4.0
   (Sáez-Casares, Rasera & Li, MNRAS, doi:10.1093/mnras/stad3343; arXiv:2303.08899). The mark is
   max(2 %, 2 × reading uncertainty), which is 2 % for an emulator. Ours is within 1.32 % for 0.0385 ≤ k ≤ 0.5 h/Mpc
   (the largest absolute difference in the ratio is 0.013). **PASS.** The Winther et al. 2015 comparison is not used,
   because that paper tabulates no values.
**Open item: |f_R0| = 10⁻⁶ (F6) is not tested, and a small run disagrees with e-MANTIS.** In a 64³ run in a
128 Mpc/h box (2 Mpc/h cells), the F6 boost at k ≈ 1 h/Mpc is about 3 times the emulator's (0.08 against 0.027),
while F5 in the same run follows the emulator to k ≈ 0.3. Possible causes, not checked: screening of small haloes
unresolved at this cell size, or the small box. B7.2 tests F5 only. An F6 test at B7.2's size (256³, 512 Mpc/h) is a
candidate for v2.1. The gallery (example 12) shows the passing F5 comparison.
