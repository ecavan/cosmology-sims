# cosmology-sims

Cosmology experiments on a laptop: write a model, fit it to data, simulate it, compare it with ΛCDM.
Rust core, Python front.

```bash
pip install cosmology-sims
```

```python
import cosmology_sims as cs

sim = cs.Gravity(cs.Cosmology(), n=64, box=128).run_to(z=0)   # 64³ particles, 128 Mpc/h box
sim.plot_slice(path="slice.png")                              # density slice
sim.power_spectrum().plot(path="pk.png")                      # P(k) against linear theory
```

![Four laws of gravity from the same initial conditions](gallery/14_compare_models.png)

## Where to go next

| I want to | Page |
|---|---|
| install it and run something | [Install and first run](install.md) |
| go from a model to a fit to a simulation | [Tutorial](tutorial.md) |
| see what it can produce | [Gallery](gallery.md) |
| pick a gravity or dark-energy model | [Which model does what](models.md) |
| plug in my own model | [Write your own model](custom_models.md) |
| know how far to trust it | [Validation](validation.md) |

Source: [github.com/ecavan/cosmology-sims](https://github.com/ecavan/cosmology-sims).
Cite: DOI [10.5281/zenodo.24347604](https://doi.org/10.5281/zenodo.24347604) (always the latest version).
