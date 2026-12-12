# cosmology-sims documentation

Gravity and fields-on-gravity simulations on a laptop: particle-mesh N-body, scalar fields on the evolving matter
density, modified gravity, haloes, background cosmology and likelihoods. Rust core, Python front.
Source: [github.com/ecavan/cosmology-sims](https://github.com/ecavan/cosmology-sims). Cite v2.1.0 as DOI [10.5281/zenodo.25109114](https://doi.org/10.5281/zenodo.25109114) (`CITATION.cff`).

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

Next: [install and first run](install.md), [tutorial](tutorial.md), [write your own model](custom_models.md).

## Gallery

| Gravity | Modified gravity | Scalar fields | Haloes, data, export |
|---|---|---|---|
| ![](gallery/01_first_gravity_run.png)<br>PM density slice | ![](gallery/09_modified_gravity.png)<br>Yukawa and linear f(R) | ![](gallery/03_symmetron_walls.png)<br>symmetron domain walls | ![](gallery/07_fof_halos.png)<br>FoF haloes, mass function |
| ![](gallery/02_power_spectrum_vs_linear.png)<br>P(k) vs linear theory | ![](gallery/12_fofr.png)<br>screened Hu-Sawicki f(R) | ![](gallery/10_chameleon_on_pm.png)<br>chameleon on the PM density | ![](gallery/04_fit_w0wa_to_desi.png)<br>w0wa fit to DESI + SN + CMB |
| ![](gallery/06_2lpt_vs_zeldovich.png)<br>2LPT vs Zel'dovich starts | ![](gallery/13_ndgp.png)<br>nDGP with Vainshtein | ![](gallery/11_cosmic_strings.png)<br>global string network | ![](gallery/08_gadget_export.png)<br>Gadget-2 snapshot |

![](gallery/14_compare_models.png)
Four laws of gravity from the same start (`cs.compare`, example 14): [which model does what](models.md).

Each picture is made by the example of the same number in `examples/`; captions in [the gallery](gallery.md).

## Pages

- [Which model does what](models.md)
- [Write your own model](custom_models.md)
- [Tutorial: model to data to simulation](tutorial.md)
- [Install and first run](install.md)
- [Cosmology and background](background.md)
- [Gravity (particle mesh)](gravity.md)
- [Fields: symmetron and lattice](fields.md)
- [Likelihoods and MCMC](likelihoods.md)
- [Saving runs and memory](io_memory.md)
- [2LPT initial conditions](lpt2.md)
- [Global cosmic strings](strings.md)
- [Friends-of-friends haloes and mass functions](halos.md)
- [Gadget-2 export](gadget.md)
- [Modified gravity: Yukawa and linear f(R)](modified_gravity.md)
- [Chameleon and dilaton](screened_fields.md)
- [Hu-Sawicki f(R) with screening](fofr.md)
- [nDGP with Vainshtein screening](ndgp.md)
- [Landscape: related codes and v2.1 plan](landscape.md)
- [Validation](validation.md)
- [Gallery](gallery.md)
- [Dated history of v2](history.md)
