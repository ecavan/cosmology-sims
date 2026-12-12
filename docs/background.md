# Cosmology and background

`cs.Cosmology(h, omega_m, omega_b, sigma8, ns, model, w0, wa, nu, z1, z2, m_nu, n_eff, t_cmb)` is shared by
everything. `omega_m` and `omega_b` are density fractions today (Ω, not Ωh²).

Background (from `crates/background`): `E(z)`, `comoving_distance`,
`luminosity_distance`, `angular_diameter_distance` (Mpc), `w_eff(z)` (the equation of state an observer infers with
matter anchored at high z), `fit_cpl()`. Models: `lcdm`, `cpl` (w0, wa), `rvm` (running vacuum, ν), `flipped`
(running only between z1 and z2). Radiation and neutrinos are included.

For the simulations: `growth(a)` (flat ΛCDM, D(1) = 1) and `linear_pk(k, z)` (Eisenstein & Hu 1998 no-wiggle
transfer function, normalised to σ8 at z = 0, and grown to z with the model's own D(z)/D(0) from the `cs.growth`
ODE; ΛCDM growth only for "lcdm", since 2.1.3).

The raw binding is `cosmology_sims._core.Background`.
