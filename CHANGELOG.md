# Changelog

Earlier versions: [docs/history.md](docs/history.md) and the GitHub releases. Test records: [STATUS.md](STATUS.md).

## 2.4.0 (2026-12-24)

The code, pre-registrations and result tables of paper two, on symmetron domains (`paper2/`).

- **`crates/kz3d`**: the paper's field code (symmetron on particle-mesh density, with the fifth force and density
  dumps), built as `kz-symm` and `kz-pm`. It is separate from `cs.Symmetron`, which is unchanged. It has to be built from
  source; the wheels do not contain these programs.
- **`cosmology_sims.kz`**: the flood-fill domain predictor, the mode partition and the scores (purity, adjusted Rand
  index, two baselines). `import cosmology_sims` does not load it. Example 16.
  See [docs/symmetron_domains.md](docs/symmetron_domains.md).
- **`paper2/`**: every pre-registration, the block definition and scoring, the per-landscape tables, and the script
  that reads every number of the paper from them. Failed tests are included. Raw field files are not.
- Nothing else in the package changed since 2.3.0.

## 2.3.0 (2026-12-23)

Homogeneous energy exchange between the vacuum and matter in the N-body code (paper three, `paper3/`).

- **`Gravity.pm.set_exchange(mode, target)`** (plain PM only). Matter appears or disappears uniformly in space, so that the
  comoving matter mass follows `target(a)`: mode 1, created with the local flow; mode 2, created at rest; mode 3, the rule of
  mode 1 with the mass given to existing particles. Before, a simulated running vacuum could only rescale every particle
  mass (local exchange), which stays the default. `pm.weights()`, `pm.exchange_stats()` and `pm.scale_momenta(s)` are new.
  See [docs/exchange.md](docs/exchange.md). STATUS X1-X6.
- **Particle weights in the analysis.** `find_halos` takes `weights` and `n_lattice`; `rsd_multipoles` uses the
  simulation's weights. Without weights the results are unchanged.
- **Paper three:** `paper3/` holds the registrations, the records of every round and the scripts. The spectra (1.0 GB) are not
  included; they are available on request.
- **Default realisations are unchanged:** a seed gives the same start as in 2.1.4.
- There is no 2.2.0 release. That number was used by an unreleased development branch.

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
