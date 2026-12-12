# 2LPT initial conditions

`cs.Gravity(..., lpt=2)` starts the particles with second-order Lagrangian perturbation theory:

x = q + D1 ψ1 + D2 ψ2,  ψ1 = −∇φ1, ∇²φ1 = δ0;  ψ2 = ∇φ2, ∇²φ2 = Σ_{i<j}(φ1,ii φ1,jj − φ1,ij²)

(Scoccimarro 1998; Crocce, Pueblas & Scoccimarro 2006). D2 comes from its ODE in flat ΛCDM (`cs._core.growth2`), and
the momenta use f1 and f2. The first-order part is the same as the Zel'dovich start, and the default (`lpt=1`) is
bitwise unchanged.

Tests (`STATUS.md`, B1):
- D2 from the ODE against −(3/7) D1² Ω_m(a)^(−1/143): within 1.8×10⁻⁴ for a = 0.02–1 (mark 1 %).
- P(k) at z = 0, 2LPT against Zel'dovich starts: the largest difference for k ≤ k_Nyq/2 falls from 10.3 % to 5.4 %
  to 2.2 % for starts at z = 9, 19, 49. A 2LPT start at z = 9 is within 0.7 % of a z = 99 start; a Zel'dovich start
  at z = 9 is 8.9 % off.
- `lpt=1` is bitwise equal to the reference solver (positions, momenta, P(k), symm CSV).

Example: `examples/06_2lpt_vs_zeldovich.py`. The symmetron reruns its particles from a Zel'dovich start, so it
refuses a `lpt=2` setup.
