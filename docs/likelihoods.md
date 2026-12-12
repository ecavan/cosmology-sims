# Likelihoods and MCMC

```python
from cosmology_sims import likelihoods as L
L.fetch_all()                       # downloads pinned public data to $COSMOLOGY_SIMS_DATA (default ~/.cache/cosmology-sims/data)
d = L.load_data("pantheon+")        # or "desy5", "union3", "dovekie"
x, chi2 = L.best_fit("cpl", d)      # Nelder–Mead with restarts
chain, x0, tau = L.sample("cpl", d, nwalkers=24, nsteps=3000)   # emcee
```

Data: DESI DR2 BAO (Gaussian, 13 points), an SN Ia sample with the absolute magnitude profiled analytically, and the
compressed CMB prior (θ*, ω_b, ω_bc) from DESI DR2 App. A. Early-universe r_*, z_*, r_d come from a CAMB table
shipped with the package. Models and parameters: `L.PARAMS`; flat priors: `L.PRIORS`.

This is the v1.0.1 likelihood code; test A6 checks that χ² at its best fits is unchanged
(bitwise).

## Any model, any data: `likelihoods.fit`

`L.fit(model, params=None, data=["bao", "sn", "cmb", "fsigma8"], chain=False)`: `model` is a built-in name ("lcdm",
"cpl", "rvm", "flipped") or your own E(z) factory ([Write your own model](custom_models.md)). It returns the best fit,
χ² by data set, ΛCDM on the same data, Δχ², ΔAIC, ΔBIC, the chain and `corner()`.

`fsigma8`: the 18-point "Gold-2017" compilation (Nesseris, Pantazis & Perivolaropoulos 2017, PRD 96, 023542,
arXiv:1703.10538) with the WiggleZ covariance and their fiducial-cosmology correction (`likelihoods.fsigma8`; table in
`cosmology_sims/data/fsigma8_gold2017.csv`). f σ8 needs a `sigma8` parameter; the growth is the linear ODE for the model's
E(z), matter dilution and an optional scale-independent G_eff(a). Their ΛCDM numbers are reproduced (χ² 11.8 at the
best fit, 22.8 at Planck15; STATUS.md D1b). `cs.growth` gives D, f and f σ8 for scale-dependent models.
For "rvm", f σ8 uses homogeneous vacuum decay by default (Ψ = 3νH); `fit(..., rvm_growth="local")` gives the
equation without the ν terms, the one the simulations follow and the only one up to 2.1.3
([custom_models.md](custom_models.md)). "flipped" uses the same homogeneous exchange with ψ = dln m/dln a, which
jumps at the switches; D' jumps by −Δψ D there.
Under homogeneous exchange the matter velocity and density grow at different rates, f_θ = −θ/δ = f_δ + ψ
(ψ = dln m/dln a, 3ν for "rvm"). Redshift-space distortions measure f_θ, so f σ8 uses it by default
(`growth_rate="velocity"`); `growth_rate="density"` gives f_δ = dlnD/dlna. Without exchange (ΛCDM, w0wa, "local") the
two are the same. `cs.growth` exposes both (`Growth.f`, `Growth.f_theta`).

## Supernova sets and optional priors

`data=[..., "pantheon+" | "union3" | "des5y" | "dovekie"]` picks the SN sample (Pantheon+, Union3/UNITY1.5 of Rubin et
al. 2023, DES-SN5YR of DES Collaboration 2024; M profiled). Each reproduces its paper's SN-only flat-ΛCDM result
(STATUS.md E2a). Optional Gaussian priors, off by default: `priors=["h0_shoes"]` (H0 = 73.04 ± 1.04, Riess et al. 2022)
and `priors=["bbn"]` (ω_b = 0.02218 ± 0.00055, Schöneberg 2024 as used by DESI DR2; see STATUS.md E2c for its check).
**H0 from BAO alone (or BAO + SN) is set by the ω_b prior and should not be quoted.** `fit` samples (h, ω_b, ω_bc)
with a flat ω_b prior [0.0206, 0.0239] (the range of the CAMB early-universe table). That prior fixes r_d, and with it
H0, when no CMB or BBN data are used. BAO alone constrains only h r_d (DESI DR2 quotes no BAO-only H0). Quote H0 only
with `"cmb"` or `priors=["bbn"]`.
`fit` and the `cosmology-sims` report list every data set and prior used with its source. Cosmic chronometers are not
included: the published CC-only fit was not reproduced (E2b).
