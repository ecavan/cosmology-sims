# Changelog

Earlier versions: [docs/history.md](docs/history.md) and the GitHub releases. Test records: [STATUS.md](STATUS.md).

## 2.2.0 (unreleased; branch v2.2-dev)

- **Initial conditions per Fourier mode (`ic_mode="fourier"`, now the default for `Gravity`).**
  - Each mode of the white noise is drawn from a counter-based generator keyed on (seed, kx, ky, kz), so the same seed
    gives the same large-scale modes at any resolution and in a Gadget export.
  - Nyquist-plane modes are zero.
  - **This changes the realisation for a given seed.** Pass `ic_mode="legacy"` to reproduce results from 2.1.4 and
    earlier bit for bit. Old checkpoints resume in legacy mode.
  - STATUS I1. Pass-mark change: I1a measures round-off against the typical mode amplitude,
    max |a−b| / rms(|a|) < 1e-12, instead of per mode (which failed at 1.05e-12 because of the smallest modes).
- **Memory.** Removed three copies (STATUS I3):
  - the start grid is no longer copied into Rust, and is freed after the start;
  - COLA's per-kick LPT-force arrays are gone;
  - checkpoints are written one array at a time.

  At 256³ the peak falls by 8 % for PM and 31 % for COLA. `memory_estimate` "gravity" and "cola" are refitted to the
  new measurements (Apple M4 Pro).

## 2.1.4 (2026-12-12)

Linear growth with energy exchange between the vacuum and matter (paper one's growth test,
`paper/P1_GROWTH_REPORT.md`).

- **Homogeneous vacuum decay for the running vacuum.** `cs.growth`, `Cosmology.linear_pk` and the f σ8 likelihood now
  use it by default for `model="rvm"`: the vacuum decays uniformly into matter and stays unperturbed
  (Gómez-Valent & Solà, Ψ = 3νH):
  D'' + (2 + dlnH/dlna + 3ν) D' − (3/2 Ω_m(a) − 6ν − 3ν dlnH/dlna) D = 0.
  The previous equation, in which matter is created in proportion to the existing matter as in the simulations,
  stays available as `rvm_growth="local"`. The simulations are unchanged (docs/custom_models.md). STATUS D1d.
- **General exchange for any matter function** m(a), with ψ = dln m/dln a, in the f σ8 likelihood
  (`likelihoods.fsigma8.growth_path_psi`). For the flipped RVM, ψ jumps at the switches, and D' jumps by −Δψ D
  there (from continuity, θ continuous). This is applied explicitly and checked against smooth switches. f σ8 for
  `model="flipped"` is new. STATUS D1e.
- **Velocity growth rate.** Under homogeneous exchange the matter velocity and density grow at different rates,
  f_θ = −θ/δ = f_δ + ψ. Redshift-space distortions measure f_θ, so f σ8 uses it by default (`growth_rate="velocity"`
  in `fit`, `chi2_fs8`, `growth_fs8` and `cs.growth`); `growth_rate="density"` gives f_δ. `Growth.f_theta` is new.
  Without exchange (ΛCDM, w0wa, "local") nothing changes. STATUS D1f.
- **`fit(seed=...)` now seeds emcee's sampler as well,** so a seed reproduces a chain exactly. Chains from earlier
  versions differ from 2.1.4's by Monte Carlo noise. STATUS D1g.
- **`fit(fixed={...})`** holds parameters fixed (e.g. the flipped switches).
- **Pass-mark change:** the ψ = 0 equality test is 1e-12 relative, not bitwise (2 ulp on macos-15-intel; STATUS).
- **Paper:** `paper/` holds the scripts, results and figures of the growth test (Parts 1-3).
