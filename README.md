# cosmology-sims

**Documentation: https://ecavan.github.io/cosmology-sims/** · v2.1.0 DOI [10.5281/zenodo.25109114](https://doi.org/10.5281/zenodo.25109114) · `pip` name `cosmology-sims`, import `cosmology_sims`, command `cosmology-sims` (short: `csims`)

Gravity and fields-on-gravity simulations on a laptop: particle-mesh N-body, scalar fields evolving on the
particle-mesh density (with walls and domains measured), background cosmology and BAO / SN / CMB likelihoods.
Rust core, Python front, no MPI.

It is a lab bench, not a supercomputer code: try an idea in an afternoon at 64³–256³, run the same call at 1024³ on
one large machine, and move to Gadget or RAMSES when the idea needs them.

## Quickstart

```bash
pip install "git+https://github.com/ecavan/cosmology-sims"   # builds the Rust core (needs Rust); wheels: GitHub releases
```

```python
import cosmology_sims as cs
sim = cs.Gravity(cs.Cosmology(), n=64, box=128).run_to(z=0)   # 64^3 particles in a 128 Mpc/h box, to today
ps = sim.power_spectrum()                                     # ps.k [h/Mpc], ps.P [(Mpc/h)^3], ps.linear()
ps.plot(path="pk.png")                                        # P(k) against linear theory
sim.plot_slice(path="slice.png")                              # a slice of the density field
```

From the command line:

```bash
cosmology-sims demo                                                  # a 64^3 run in a few seconds
cosmology-sims compare --models gr,yukawa,fofr,ndgp --out compare.png
cosmology-sims estimate --model fofr --n 512                         # memory and time on this machine
cosmology-sims new mymodel; cosmology-sims fit mymodel.py --data bao sn cmb fsigma8 --chain
cosmology-sims simulate mymodel.py --n 128 --box 256 --paired; cosmology-sims report mymodel.py   # docs/tutorial.md
```

Plug in your own model ([how](docs/custom_models.md)): a force law `Gravity(cosmo, mg=lambda k, a: ...)`, an
expansion history `Cosmology(E=lambda a: ...)`, a scalar potential `ScreenedField(n, dx, "custom", (phi, dV, dA))`, or
a background to fit to DESI + SN + CMB with `likelihoods.fit(factory, params)`.

**Docs:** [index](docs/index.md) · [gravity](docs/gravity.md) · [fields](docs/fields.md) ·
[modified gravity](docs/modified_gravity.md) · [haloes](docs/halos.md) · [likelihoods](docs/likelihoods.md) ·
[which model does what](docs/models.md) · [write your own model](docs/custom_models.md) · [tutorial](docs/tutorial.md) ·
[validation and test status](STATUS.md) · [related codes](docs/landscape.md)

| Gravity | Modified gravity | Scalar fields | Haloes, data, export |
|---|---|---|---|
| <img src="docs/gallery/01_first_gravity_run.png" width="200"><br>PM density slice | <img src="docs/gallery/09_modified_gravity.png" width="200"><br>Yukawa and linear f(R) | <img src="docs/gallery/03_symmetron_walls.png" width="200"><br>symmetron domain walls | <img src="docs/gallery/07_fof_halos.png" width="200"><br>FoF haloes, mass function |
| <img src="docs/gallery/02_power_spectrum_vs_linear.png" width="200"><br>P(k) vs linear theory | <img src="docs/gallery/12_fofr.png" width="200"><br>screened Hu-Sawicki f(R) | <img src="docs/gallery/10_chameleon_on_pm.png" width="200"><br>chameleon on the PM density | <img src="docs/gallery/04_fit_w0wa_to_desi.png" width="200"><br>w0wa fit to DESI + SN + CMB |
| <img src="docs/gallery/06_2lpt_vs_zeldovich.png" width="200"><br>2LPT vs Zel'dovich starts | <img src="docs/gallery/13_ndgp.png" width="200"><br>nDGP with Vainshtein | <img src="docs/gallery/11_cosmic_strings.png" width="200"><br>global string network | <img src="docs/gallery/08_gadget_export.png" width="200"><br>Gadget-2 snapshot |

<img src="docs/gallery/14_compare_models.png" width="790"><br>Four laws of gravity from the same start: `cs.compare` (example 14; [which model does what](docs/models.md)).

Each picture is made by the example of the same number in `examples/` (each about a minute or less on a laptop); captions in [docs/gallery.md](docs/gallery.md).

```python
import cosmology_sims as cs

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
maturin develop --release          # builds cosmology_sims._core into the current environment
pip install matplotlib emcee       # optional: plotting, MCMC
```

## What is in it

| Part | Where | What |
|---|---|---|
| Background | `crates/background`, `cs.Cosmology` | E(z), distances, sound horizon for ΛCDM, w0wa, running vacuum or your own E(a), also in the simulations; the observer's effective w(z) and its CPL fit |
| Gravity | `crates/gravity`, `cs.Gravity` | own FFT; Zel'dovich starts from a Gaussian field with the Eisenstein–Hu spectrum; kick-drift-kick PM, TSC; checkpoints |
| Fields | `crates/fields`, `cs.Symmetron`, `cs.Lattice` | the symmetron on the PM density; a noisy φ⁴ lattice |
| Analysis | `crates/analysis` | power spectra; pieces, walls and domains of a field |
| Likelihoods | `cosmology_sims.likelihoods` | DESI DR2 BAO, Pantheon+ / DES-Y5 / Union3 / DES-Dovekie, compressed CMB; best fits and emcee |
| 2LPT | `Gravity(..., lpt=2)` | second-order Lagrangian initial conditions |
| Cosmic strings | `cs.Strings` | global strings on a lattice, plaquette winding finder |
| Gadget export | `Gravity.save_gadget` | Gadget-2 format-1 snapshots |
| Modified gravity | `Gravity(mg=...)`, `cs.FofRGravity`, `cs.NDGPGravity` | your own G_eff(k, a); generic Yukawa and linear f(R); screened Hu-Sawicki f(R); nDGP with Vainshtein screening |
| Screened fields | `cs.ScreenedField` | chameleon and dilaton, quasi-static and dynamic |
| Haloes | `cs.find_halos`, `cosmology_sims.halos` | friends-of-friends; Watson 2013 and Sheth-Tormen mass functions |
| Command line | `cosmology-sims`, `crates/cli` | `cosmology-sims demo / run / compare / estimate`; `pm`, `symm`, `linfield` |
| Comparison | `cs.compare` | runs side by side: density, density relative to the first, P/P_first |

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
