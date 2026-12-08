# Likelihoods and MCMC

```python
from cosmosims import likelihoods as L
L.fetch_all()                       # downloads pinned public data to $COSMOSIMS_DATA (default ~/.cache/cosmosims/data)
d = L.load_data("pantheon+")        # or "desy5", "union3", "dovekie"
x, chi2 = L.best_fit("cpl", d)      # Nelder–Mead with restarts
chain, x0, tau = L.sample("cpl", d, nwalkers=24, nsteps=3000)   # emcee
```

Data: DESI DR2 BAO (Gaussian, 13 points), an SN Ia sample with the absolute magnitude profiled analytically, and the
compressed CMB prior (θ*, ω_b, ω_bc) from DESI DR2 App. A. Early-universe r_*, z_*, r_d come from a CAMB table
shipped with the package. Models and parameters: `L.PARAMS`; flat priors: `L.PRIORS`.

This is paper one's code (tag v1.0.1, python/p1); test A6 checks that χ² at paper one's best fits is unchanged
(bitwise).
