# kz3d: do domains follow the voids in three dimensions?

Written 2026-11-28. The 3D version of `kz1d`'s lumpy-landscape experiment, set up to resemble the
symmetron picture of Llinares & Pogosian (2014, arXiv:1410.2857): low regions of a smooth random
landscape ("voids") cross the transition first, and the ramp stops so that high regions never
cross. No external crates. Results do not depend on the thread count.

    cargo test --release -p kz3d              # 16 tests, under a minute
    cargo run  --release -p kz3d --bin voids -- --n 96 --ell 8 --runs 1

## Tests (known answers)

| Test | Checks |
|---|---|
| `ripple_decays_at_k2_plus_eps` | linear dynamics, to 0.1% |
| `thermal_variance_matches_lattice_sum` | noise strength, against the exact lattice sum, to 3% |
| `round_domain_shrinks_by_curvature` | wall motion: R^2 = R0^2 - 4t, to 4% |
| `result_does_not_depend_on_thread_count` | bit-identical with 1 or 5 threads |
| `landscape_statistics` | unit variance and the requested correlation length |
| `watershed_finds_two_wells` | basin labelling |
| `components_and_links_on_a_hand_made_field` | domain and wall counting |
| `void_condenses_only_above_critical_radius` | the size cutoff below: a void 1 site under R_c stays empty, 1 site over fills |
| `condensed_count_ignores_unsettled_voids` | the settled-only wall count drops sign flips of noise |
| `flat_landscape_is_an_ordinary_quench_that_coarsens` | the `--flat` control: one settled piece, more wall after a fast quench, walls shrink while waiting |

## What `voids` prints (changed 2026-11-29)

One row per threshold `c`, quench time `tau_q`, landscape `run` and waiting time `hold`:

* `broken_frac`: share of the box that broke symmetry
* `minima_below`: landscape minima inside the broken region
* `void_pieces`, `largest_piece_frac`: connected pieces of the broken region, and the biggest one's share
* `pieces_condensed`: pieces where the field has settled (mean phi^2 above a quarter of its equilibrium value)
* `basin_links`: lattice links between different landscape basins inside the broken region
* `wall_links`: links across which the field changes sign, anywhere in the broken region (the 28 Nov count)
* `wall_links_condensed`: the same, only inside settled pieces. **Use this one.**
* `domains`, `domains_condensed`: same-sign connected domains, all / settled pieces only

`--holds 100,400,1600` measures at several waiting times in one simulation. `--save DIR` writes the
landscape (`g_*.f32`, little-endian f32) and the field at each waiting time (`phi_*.i8`, one signed
byte per site = round(100 phi), x fastest), so counts can be redefined later without rerunning.

## Size cutoff: how big must a void be? (`onevoid`)

The field at zero inside a void is unstable only if the operator -lap + eps(x) has a negative
eigenvalue. For a round void (eps = -e0 inside radius R, +eout outside) that is the bound-state
condition of a spherical well, k cot(kR) = -kappa with k = sqrt(e0), kappa = sqrt(eout):

    R_c = (pi - atan(k / kappa)) / k

Between pi/(2k) (gentle surroundings) and pi/k (steep surroundings). Checked on the lattice:

| e0 | eout | predicted R_c | largest R that stays empty | smallest R that fills |
|---|---|---|---|---|
| 0.1 | 0.1 | 7.45 | 7 | 7.5 |
| 0.1 | 1.0 | 8.97 | 9 (growing very slowly) | 9.5 |

## Why the 28 Nov counts need correcting

96^3, bump size 8, one landscape (same seed as before; `wall_links` reproduces the old numbers exactly):

| c | tau_Q | hold | wall_links (old count) | wall_links_condensed |
|---|---|---|---|---|
| -2.0 | 64 | 100 / 400 / 1600 | 994 / 1022 / 975 | 0 / 10 / 0 |
| -1.5 | 16 | 100 / 400 | 619 / 565 | 336 / 310 |
| -1.5 | 64 | 100 / 400 | 663 / 458 | 346 / 79 |
| -1.0 | 16 | 100 / 400 | 1567 / 1570 | 1385 / 1373 |
| -1.0 | 64 | 100 / 400 | 1393 / 1280 | 1224 / 1096 |

At c = -2 every void is isolated; 6 of 14 are big enough to fill, each fills with a single sign, and
there are no walls. The old count there was sign flips of noise in voids below the size cutoff, which
is why it looked independent of quench time. At c = -1.5 about half the old count was noise, and one
of the real walls disappeared between hold 100 and 400. At c = -1.0 nearly all of it is real.
One small box; the 192^3 rerun decides.

## `symm`: wave dynamics on an expanding background (added 2026-11-30)

    chi'' + 2 Hc chi' = lap(chi) - a^2 mu^2 [ eps(x, a) chi + chi^3 ],   mu^2 = 1 / (2 L_C^2)
    eps = rho_m / rho_* - 1 = (a_* / a)^3 (1 + delta) - 1,   1 + delta = exp(D(a) G - D^2 s^2 / 2)

Conformal time, comoving Mpc/h, flat LCDM, leapfrog. The density is prescribed (lognormal of a linear
field G that grows with D(a)); the field does not act back on the matter. eps is capped from above.

| Test (`tests/cosmo.rs`) | Checks |
|---|---|
| `ripple_oscillates_at_lattice_frequency` | wave dispersion, against the exact lattice-leapfrog frequency |
| `static_wall_keeps_its_profile` | a wall tanh(x / (2 L_C)) stays put |
| `energy_is_conserved_without_expansion` | bounded error, 2e-3 at dt = 0.05, 2e-5 at dt = 0.0125 |
| `hubble_friction_scales_as_a_minus_two` | chi' ~ a^-2 with no force |
| `growth_factor` | D = a in a matter-only universe; LCDM against the growth ODE |
| `uniform_universe_follows_the_minimum` | chi tracks sqrt(1 - (a_*/a)^3) to 2% |

First runs (48 Mpc/h box, 96^3, L_C = 1 Mpc/h) are smoke tests only. With z_* >= 0.1 the box ends as a
single domain with no walls, as in published simulations of similar size. Not yet run at sizes where
wall statistics mean anything.

## Control: flat landscape (`voids --flat 1`, added 2026-12-01)

`--flat 1` replaces the landscape by a constant, so every site is ramped from eps = +1 to eps = -c at rate
1/tau_q (`--cs` are then positive depths, e.g. 0.25,0.5,1.0). This is the ordinary uniform quench. It is the
comparison the landscape runs need: with nothing to pin them, walls keep shrinking while waiting, which by
itself erases the memory of the quench speed. First look at 64^3, depth 0.5 (one run each, not a result):
tau_q = 16 gives 25,056 / 14,976 / 8,592 / 8,200 wall links at holds 25 / 100 / 400 / 1600 (ending as flat walls
that span the box); tau_q = 256 gives 13,096 / 11,858 / 0 / 0 (one domain takes over).
