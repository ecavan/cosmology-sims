# Gravity (particle mesh)

```python
sim = cs.Gravity(cosmo, n=128, box=256, seed=1, a_init=0.02, steps=200, deconv=2).run_to(z=0)
```

- n³ particles, force mesh n³, periodic box of side `box` Mpc/h, flat ΛCDM with `cosmo.omega_m` (or w0wa, the
  running vacuum or your own E(a): [Write your own model](custom_models.md)).
- Initial conditions: a Gaussian linear field today with `cosmo`'s spectrum (`seed`; the same draws as numpy's
  `default_rng(seed).standard_normal`, so a NumPy script with the same seed gives the same field),
  displaced with the Zel'dovich approximation to `a_init`.
- Kick-drift-kick leapfrog with the exact time integrals per step; `steps` is the number of steps from `a_init` to
  a = 1, uniform in ln a.
- TSC deposit and interpolation, FFT Poisson solve; `deconv` divides the force by that power of the TSC window.
- Positions, momenta and forces are stored in f32 (arithmetic in f64).

Stepping: `method="cola"` (Tassev, Zaldarriaga & Eisenstein 2013, JCAP 06, 036) keeps the LPT displacements and
steps only the motion relative to them (steps uniform in a); with the default Zel'dovich start, 20 COLA steps are
within 0.52 % of the 200-step PM run for k ≤ 0.5 h/Mpc at 128³ in 256 Mpc/h (STATUS.md D4, which records a FAIL
for the 2LPT-start configuration I first ran: 2.0 % against the Zel'dovich-start reference).
Initial conditions: `fixed=True` sets every Fourier mode to the mean power, `paired=True` flips all phases; together the
paired-and-fixed method of Angulo & Pontzen 2016 (MNRAS 462, L1), with `cs.run_paired` running the pair. It removes
the cosmic variance of the largest-scale modes, and the reduction fades with k as nonlinear mode coupling grows. Measured
(STATUS.md D2b: GR, 8 seeds, 128³, 512 Mpc/h, z = 0; std of P(k) over seeds, Gaussian / paired-and-fixed):

| k (h/Mpc) | 0.016 | 0.027 | 0.039 | 0.050 | 0.063 | 0.075 | 0.087 | 0.099 |
|---|---|---|---|---|---|---|---|---|
| reduction | 772× | 85× | 34× | 26× | 5.2× | 10× | 8.2× | 2.8× |

By k ≈ 0.1 at z = 0 it is down to about 3× (the pre-set mark, ≥ 3× in every shell, failed there: D2b FAIL, recorded).
For ratios of two models from the same start (P_MG/P_GR), which already cancel most of the variance, it gave no further
reduction at k < 0.2 (D2, FAIL).

Redshift space: `cs.rsd_multipoles(sim, los=2)` returns P0, P2 (plane-parallel, particles moved by v/(aH)) and the
real-space P, with `kaiser(f)` the linear prediction over the same modes (STATUS.md E4: within 0.7 % at σ8/10).

Long runs: `run_to(z, progress=True, checkpoint_dir="ck", checkpoint_every=10)` and `cs.Gravity.resume("ck")`
(bitwise, all gravity classes). Threads: all cores by default, or `threads=` / `COSMOLOGY_SIMS_THREADS`.

Output: `positions()`, `density(n, r_s)` (1 + δ, Gaussian-filtered), `power_spectrum()` (TSC window divided out),
`plot_slice()`, `save(path)`.

Validated (see `STATUS.md`): P(k) within 5 % of halofit to k = 1 h/Mpc at 256³; step-size
and start-time convergence under 1.1 %; checkpoint resume bit for bit.

Command line: `pm --glin FILE --np 256 --box 256 --steps 200 --outs 0.25,0.5,1`, `linfield --n 256 --box 256 --seed 1
--out FILE`.

## Initial conditions across resolutions (`ic_mode`, v2.2)

`Gravity(..., ic_mode="fourier")`, the default from v2.2, draws each Fourier mode of the white noise on its own from a
counter-based generator keyed on (seed, kx, ky, kz) as signed integers, as N-GenIC and monofonIC do.
- **Same large-scale modes at any n:** a mode's value does not depend on n, so the same seed and box at two
  resolutions share every mode below the coarser Nyquist frequency. A Gadget export of either run starts from the same
  large-scale universe.
- **Hermitian symmetry:** only half the modes are drawn and the rest set to their conjugates, so the field is real.
- **Zeroed modes:** the k = 0 mode and every mode on a Nyquist plane are zero. Those modes have no distinct partner on
  the grid.
- **Fixed and paired starts** work as before.

`ic_mode="legacy"` draws real-space white noise cell by cell, as every version up to 2.1.4 did. The field then depends
on n: seed 1 at 256³ and at 512³ are different universes. Use it to reproduce earlier results bit for bit. Checkpoints
from before v2.2 resume in legacy mode. `cs._core.linear_field` keeps "legacy" as its default.

Tests: `tests/test_ics_fourier.py`, STATUS.md I1.

## Force deconvolution

`deconv=2` (default) divides the Green's function by W² = Π sinc⁶(k_i h/2), the TSC deposit and interpolation
windows. For particles near their grid positions (the linear regime of a grid start) the actual response is
R = [Σ_i k_i sin(k_i h)/h Π_{j≠i} c(k_j)/k²] Π_j c(k_j), with c(k) = 0.75 + 0.25 cos(kh). W² agrees with R only to
O((kh)²), which leaves a large-scale growth deficit of 1.25 % in P at kh = 0.39. `deconv=3` divides by R itself. At
σ8/10 the PM then matches linear growth to 0.13 % for k < 0.05 h/Mpc at a ≤ 0.5 (box 1024, np 128). The default
stays 2 so that results remain bitwise equal to the validated reference runs.

## Input spectra

The default linear spectrum is Eisenstein & Hu no-wiggle, normalised to σ8, and it is bitwise unchanged. You can also
supply your own:

```python
cosmo = cs.Cosmology().with_camb()          # CAMB linear P(k) at z = 0, rescaled to sigma8 (needs camb)
cosmo = cs.Cosmology().with_class()         # the same with CLASS (needs classy)
cosmo = cs.Cosmology().with_pk_file("pk.dat")  # CAMB/CLASS text output: k [h/Mpc], P [(Mpc/h)^3]
cosmo = cs.Cosmology().with_pk_table(k, P)
```

Tables are interpolated in (ln k, ln P), with the end slopes continued. A table is used as given; CAMB and CLASS
results are rescaled to the Cosmology's σ8, and the two agree to 0.1 %. Test S1 (STATUS.md): the initial P(k) matches
the table within 0.58 % (mark 1 %). With the same seed, the CAMB/EH power ratio equals the table ratio to 7×10⁻¹⁶,
BAO included. Example 02 shows the wiggles.
