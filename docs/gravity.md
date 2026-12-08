# Gravity (particle mesh)

```python
sim = cs.Gravity(cosmo, n=128, box=256, seed=1, a_init=0.02, steps=200, deconv=2).run_to(z=0)
```

- n³ particles, force mesh n³, periodic box of side `box` Mpc/h, flat ΛCDM with `cosmo.omega_m`.
- Initial conditions: a Gaussian linear field today with `cosmo`'s spectrum (`seed`; the same draws as numpy's
  `default_rng(seed).standard_normal`, so the Python script `make_density.py` of paper two gives the same field),
  displaced with the Zel'dovich approximation to `a_init`.
- Kick-drift-kick leapfrog with the exact time integrals per step; `steps` is the number of steps from `a_init` to
  a = 1, uniform in ln a.
- TSC deposit and interpolation, FFT Poisson solve; `deconv` divides the force by that power of the TSC window.
- Positions, momenta and forces are stored in f32 (arithmetic in f64).

Output: `positions()`, `density(n, r_s)` (1 + δ, Gaussian-filtered), `power_spectrum()` (TSC window divided out),
`plot_slice()`, `save(path)`.

Validated (see `STATUS.md` and paper two's validation): P(k) within 5 % of halofit to k = 1 h/Mpc at 256³; step-size
and start-time convergence under 1.1 %; checkpoint resume bit for bit.

Command line: `pm --glin FILE --np 256 --box 256 --steps 200 --outs 0.25,0.5,1`, `linfield --n 256 --box 256 --seed 1
--out FILE`.

## Force deconvolution

`deconv=2` (default) divides the Green's function by W² = Π sinc⁶(k_i h/2), the TSC deposit and interpolation
windows. For particles near their grid positions (the linear regime of a grid start) the actual response is
R = [Σ_i k_i sin(k_i h)/h Π_{j≠i} c(k_j)/k²] Π_j c(k_j), with c(k) = 0.75 + 0.25 cos(kh). W² agrees with R only to
O((kh)²), which leaves a large-scale growth deficit of 1.25 % in P at kh = 0.39. `deconv=3` divides by R itself. At
σ8/10 the PM then matches linear growth to 0.13 % for k < 0.05 h/Mpc at a ≤ 0.5 (box 1024, np 128). The default
stays 2 so that results remain bitwise equal to the validated kz3d runs.
