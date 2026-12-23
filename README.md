# cosmology-sims

Cosmology experiments on a laptop: write a model, fit it to data, simulate it, compare it with ΛCDM.
Rust core, Python front, no MPI.

**Docs:** https://ecavan.github.io/cosmology-sims/ · **DOI (all versions):** [10.5281/zenodo.24347604](https://doi.org/10.5281/zenodo.24347604)

## Install

```bash
pip install cosmology-sims
```

Wheels for Linux and macOS, Python ≥ 3.9. Building from source needs Rust: see [install](docs/install.md).

## Quickstart

```python
import cosmology_sims as cs

sim = cs.Gravity(cs.Cosmology(), n=64, box=128).run_to(z=0)   # 64³ particles, 128 Mpc/h box
sim.plot_slice(path="slice.png")                              # density slice
sim.power_spectrum().plot(path="pk.png")                      # P(k) against linear theory
```

The whole loop from the command line ([tutorial](docs/tutorial.md)):

```bash
cosmology-sims new mymodel                                    # a model file: E(z), parameters, priors
cosmology-sims fit mymodel.py --data bao sn cmb fsigma8       # best fit, chains, Δχ², AIC, BIC vs ΛCDM
cosmology-sims simulate mymodel.py --n 128 --box 256          # N-body run of the best fit and of ΛCDM
cosmology-sims report mymodel.py                              # one page: constraints, spectra, haloes, voids
```

<img src="docs/gallery/14_compare_models.png" width="760">

Four laws of gravity from the same initial conditions (`cs.compare`). More in the [gallery](docs/gallery.md).

## What it does

- **Gravity:** particle-mesh N-body with Zel'dovich or 2LPT starts, COLA stepping, paired-and-fixed initial conditions.
- **Modified gravity:** Yukawa, linear and screened Hu-Sawicki f(R), nDGP with Vainshtein screening, or your own G_eff(k, a).
- **Dark energy:** ΛCDM, w0wa, running vacuum, quintessence from a potential V(φ), or your own E(z).
- **Vacuum-matter energy exchange:** matter created or removed uniformly in space, with the local flow or at rest ([docs](docs/exchange.md)).
- **Scalar fields on the evolving density:** symmetron domain walls, chameleon, dilaton, global cosmic strings.
- **Data:** DESI DR2 BAO, Pantheon+ / Union3 / DES supernovae, compressed CMB, f σ8; best fits and MCMC with model comparison.
- **Analysis:** power spectra, redshift-space multipoles, friends-of-friends haloes, voids, Gadget-2 export.

Lengths are comoving Mpc/h. A 256³ gravity run needs about 2 GB; `cosmology-sims estimate` gives memory and time for
any size before you run it.

## Validation

Every feature ships with a known-answer test against an analytic result, a published number or an independent code.
Summary: [docs/validation.md](docs/validation.md). Full record, including recorded failures: [STATUS.md](STATUS.md).

```bash
cargo test --release && pytest tests paper3
```

## Cite

See [`CITATION.cff`](CITATION.cff), or cite the DOI above.

The code for the paper *Would DESI's evolving dark energy look like a running vacuum?* is tag
[`v1.0.1`](https://github.com/ecavan/cosmology-sims/tree/v1.0.1), DOI [10.5281/zenodo.24347605](https://doi.org/10.5281/zenodo.24347605).

## Licence

MIT. Written with AI assistance; see the [AI disclosure](docs/ai_disclosure.md). The author is responsible for the
code and its results.
