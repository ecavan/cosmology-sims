# Particle-mesh gravity code: draft and findings (Claude Fable 5.2, 2026-12-04)

Moved 2026-12-04: the code now lives in rust/kz3d (src/fft.rs, src/pm.rs, tests/pm.rs, src/bin/pm.rs; symm --density pm).
PM_DECONV is now the field `Pm::deconv`.

Draft only. Written and tested at small sizes (32^3 to 128^3) in a cloud workspace, not on the Mac.
Nothing here is wired into the crate yet.

## Files
- `fft.rs`  -> rust/kz3d/src/fft.rs. Complex 3D FFT, radix 2, no external crates, threaded.
- `pm.rs`   -> rust/kz3d/src/pm.rs. Particle-mesh N-body, Zel'dovich start, kick-drift-kick in scale factor.
- `tests_pm.rs` -> rust/kz3d/tests/pm.rs.
- lib.rs needs `pub mod fft; pub mod pm;` after `pub mod cosmo;`.

## State when work stopped
With `PM_DECONV=2` in the environment all 8 tests in tests_pm.rs pass. With the default (0) the linear-growth
test fails its 3 % tolerance in the third shell, for the reason in finding 4.

## Findings (each measured, small sizes)
1. Force mesh must equal the particle grid (nm = np). With nm = 2 np the particle lattice sits at the mesh
   Nyquist frequency; its sidebands give a spurious force while displacements are below a cell.
   Plane wave, 32 particles per wavelength, initial force error: up to 49 % at nm = 2 np.
2. Cloud-in-cell assignment is not accurate enough from a lattice start. Plane-wave position error after
   evolving to D A = 0.63: 0.28 cells at every resolution (first-order convergence). Triangular-shaped cloud:
   0.048 cells at np = 32, 0.024 at np = 64; 100 and 400 steps agree. The force now uses TSC for deposit and
   interpolation.
3. Dividing the cloud-in-cell window out twice at nm = 2 np is unstable (power grew ~1000x too fast).
4. With TSC at nm = np, linear growth of P(k) relative to linear theory, 64^3, shells 1-4 of the box, a = 0.25:
   - no window correction: 0.989, 0.971, 0.940, 0.916 (force smoothed below ~2 cells)
   - window divided out once: 0.994, 0.984, 0.968, 0.958
   - window divided out twice: 0.999, 0.998, 0.996, 1.002; at a = 1: 0.999, 1.002, 1.006, 1.050
   Twice is the most accurate here and was stable in this linear test. It has NOT been tested in a nonlinear
   run, where it amplifies the modes near the mesh Nyquist frequency by up to ~3000x. That test decides the default.
5. Measuring P(k) from particles: use TSC with its window divided out. Cloud-in-cell on a barely displaced
   lattice is off by up to 28 % in shells with little power. Initial conditions then match the input spectrum
   to 0.1-0.6 % (64^3).
6. Momentum imbalance ~1e-16. Results are identical for 1 and 3 threads.
7. The pass mark "plane wave to 1e-3 of a cell" in the first prompt was unrealistic for a mesh code.
   Measured: 0.016-0.024 cells at 64 particles per wavelength.

## Still to do
- Replace the `PM_DECONV` environment variable with a `deconv: i32` field on `Pm` (0, 1, 2) and a symm option.
- Couple to symm: hold 1 + delta at the previous and next PM step, interpolate linearly in a inside
  `Symmetron::eps_into`; `symm --density pm`. Test: grids holding the lognormal density reproduce the
  lognormal eps exactly, and the midpoint is the linear interpolation.
- Deposit is serial; parallelise by slabs if it dominates at 512^3.
- Consequence for the science runs: a mesh code resolves structure only above about two cells. To resolve the
  density below L_C = 1 Mpc/h the particle grid needs cells of 0.25 Mpc/h (1024^3 in a 256 Mpc/h box).
