# cosmosims

Gravity and fields-on-gravity simulations on a laptop: particle-mesh N-body, scalar fields evolving on the
particle-mesh density (with walls and domains measured), background cosmology and BAO / SN / CMB likelihoods.
Rust core, Python front, no MPI.

It is a lab bench, not a supercomputer code: try an idea in an afternoon at 64³–256³, run the same call at 1024³ on
one large machine, and move to Gadget or RAMSES when the idea needs them.

```bash
pip install "git+https://github.com/ecavan/cosmology-sims"     # builds the Rust core: needs a Rust toolchain
```

**Docs site:** https://ecavan.github.io/cosmology-sims/ · **Docs:** [index](docs/index.md) · [gravity](docs/gravity.md) · [fields](docs/fields.md) ·
[modified gravity](docs/modified_gravity.md) · [haloes](docs/halos.md) · [likelihoods](docs/likelihoods.md) ·
[validation and test status](STATUS.md) · [related codes](docs/landscape.md)

| | | |
|---|---|---|
| <img src="docs/gallery/01_first_gravity_run.png" width="260"><br>PM density slice | <img src="docs/gallery/02_power_spectrum_vs_linear.png" width="260"><br>P(k) vs linear theory | <img src="docs/gallery/03_symmetron_walls.png" width="260"><br>symmetron domain walls |
| <img src="docs/gallery/04_fit_w0wa_to_desi.png" width="260"><br>w0wa fit to DESI + SN + CMB | <img src="docs/gallery/06_2lpt_vs_zeldovich.png" width="260"><br>2LPT vs Zel'dovich starts | <img src="docs/gallery/07_fof_halos.png" width="260"><br>FoF haloes, mass function |
| <img src="docs/gallery/09_modified_gravity.png" width="260"><br>Yukawa and linear f(R) | <img src="docs/gallery/10_chameleon_on_pm.png" width="260"><br>chameleon on the PM density | <img src="docs/gallery/11_cosmic_strings.png" width="260"><br>global string network |
| <img src="docs/gallery/12_fofr.png" width="260"><br>screened Hu-Sawicki f(R) | <img src="docs/gallery/13_ndgp.png" width="260"><br>nDGP with Vainshtein | <img src="docs/gallery/08_gadget_export.png" width="260"><br>Gadget-2 snapshot |

Each picture is made by the example of the same number in `examples/` (each about a minute or less on a laptop); captions in [docs/gallery.md](docs/gallery.md).

```python
import cosmosims as cs

cosmo = cs.Cosmology(h=0.674, omega_m=0.315, sigma8=0.811)
sim = cs.Gravity(cosmo, n=128, box=256, seed=1).run_to(z=0)
sim.plot_slice(path="slice.png")
sim.power_spectrum().plot(vs="linear", path="pk.png")

field = cs.Symmetron(sim, L_C=2, z_star=-0.3, z_end=-0.2).run_to(z=-0.2)
print(field.measure())            # broken fraction, domains, wall area per volume
field.save("run")                 # run.npz + run.json (settings, version, git hash)
```

Lengths are comoving Mpc/h. Runs whose estimated memory exceeds 4 GB print the estimate before they start
(`cs.memory_estimate("symmetron", 1024)`).

## Install

From source (needs Rust and Python ≥ 3.9):

```bash
pip install maturin
maturin develop --release          # builds cosmosims._core into the current environment
pip install matplotlib emcee       # optional: plotting, MCMC
```

## What is in it

| Part | Where | What |
|---|---|---|
| Background | `crates/background`, `cs.Cosmology` | E(z), distances, sound horizon for ΛCDM, w0wa, running vacuum; the observer's effective w(z) and its CPL fit |
| Gravity | `crates/gravity`, `cs.Gravity` | own FFT; Zel'dovich starts from a Gaussian field with the Eisenstein–Hu spectrum; kick-drift-kick PM, TSC; checkpoints |
| Fields | `crates/fields`, `cs.Symmetron`, `cs.Lattice` | the symmetron on the PM density; a noisy φ⁴ lattice |
| Analysis | `crates/analysis` | power spectra; pieces, walls and domains of a field |
| Likelihoods | `cosmosims.likelihoods` | DESI DR2 BAO, Pantheon+ / DES-Y5 / Union3 / DES-Dovekie, compressed CMB; best fits and emcee |
| 2LPT | `Gravity(..., lpt=2)` | second-order Lagrangian initial conditions |
| Cosmic strings | `cs.Strings` | global strings on a lattice, plaquette winding finder |
| Gadget export | `Gravity.save_gadget` | Gadget-2 format-1 snapshots |
| Modified gravity | `Gravity(mg=...)`, `cs.FofRGravity`, `cs.NDGPGravity` | generic Yukawa and linear f(R); screened Hu-Sawicki f(R); nDGP with Vainshtein screening |
| Screened fields | `cs.ScreenedField` | chameleon and dilaton, quasi-static and dynamic |
| Haloes | `cs.find_halos`, `cosmosims.halos` | friends-of-friends; Watson 2013 and Sheth-Tormen mass functions |
| Command line | `crates/cli` | `pm`, `symm`, `linfield` |

Examples (`examples/`, each under 5 minutes on a laptop, each writes a PNG): first gravity run, power spectrum
against linear theory, symmetron walls, a w0wa fit to DESI, and a pod-sized run (memory estimate; runs with `--go`).

## Tests

```bash
cargo test --release               # Rust: physics and checkpoint tests
pytest tests                       # Python API
python3 validation/reproduce_published_lcdm.py
```

`STATUS.md` lists every validation test with its pass mark and result. `docs/` has one page per topic.

## Paper one

The code and results of *Can a running vacuum explain DESI's phantom crossing?* (E. Cavan, 2026) are archived at tag
**v1.0.1** of this repository, DOI [10.5281/zenodo.24347604](https://doi.org/10.5281/zenodo.24347604). That tag holds the scripts, chains, CLASS patch, Lean
proofs and results; v2 keeps only the general code (the background solver and the likelihoods).

## Licence

MIT; see `LICENSE`. The code was written with AI assistance (Anthropic's Claude); the author checked the results and
is responsible for them.
