# Vacuum-matter energy exchange

If the vacuum decays into matter, the expansion history does not say where the new matter appears or how it moves. The
package has two treatments.

- **Local (default).** `Cosmology(model="rvm", nu=...)` rescales every particle mass with m(a) = a³ρ_m(a)/ρ_m0. New matter
  appears in proportion to the matter already there.
- **Homogeneous (since 2.3.0).** Matter appears, or disappears, uniformly in space. Switch it on before the first step:

```python
import cosmology_sims as cs

nu = 0.02
cosmo = cs.Cosmology(model="rvm", nu=nu)
sim = cs.Gravity(cosmo, n=64, box=128, seed=1)
sim.pm.set_exchange(1, lambda a: a ** (3 * nu))     # target: the background's a^3 rho_m(a) / rho_m0
sim.run_to(z=0)
print(sim.pm.exchange_stats())
```

| mode | rule |
|---|---|
| 1 | created particles move with the local mass-weighted flow (geodesic matter, an unperturbed vacuum) |
| 2 | created particles start at rest, which acts as a drag |
| 3 | the rule of mode 1, with the mass given to existing particles, uniformly per volume; no new particles |

After each step the total particle weight is brought to `target(a)`:

- **Creation (modes 1 and 2)** adds particles at the points of a low-discrepancy sequence. `split` sets how many per unit weight.
- **Removal** takes the same mass from every non-empty mesh cell, for all modes. Mass that cannot be taken locally is taken from all
  particles in proportion to weight, and is reported as `misplaced`.

**Analysis.** `sim.pm.weights()` gives the particle weights. `sim.pm.deposit` and `cs.rsd_multipoles` use them; pass them to
`cs.find_halos(..., weights=..., n_lattice=n)`.

**Limits.**

- Plain PM only, not COLA. Checkpoints do not save the exchange state, so a run cannot be resumed.
- The start uses the growth rate of the local rule. The two rules agree at the start when the exchange begins later.
- Do not take the ratio of two rules at one mesh spacing as converged: `paper3/` measures how it changes with the mesh spacing.

**Tests:** STATUS X1-X6. **Results:** the records in [`paper3/`](https://github.com/ecavan/cosmology-sims/tree/main/paper3), with the
tests that failed.
