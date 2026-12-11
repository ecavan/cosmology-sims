# Tutorial: from a model to data to simulations

The whole loop in four commands, on paper one's running vacuum (RVM): the vacuum energy runs with the expansion,
ρ_vac = ρ_vac0 + ν (ρ_crit(H) − ρ_crit0), and exchanges energy with matter, so matter dilutes as a^(−3(1−ν)).

```bash
cosmology-sims new rvm_demo --from rvm                                  # 1. the model file
cosmology-sims fit rvm_demo.py --data bao sn cmb fsigma8 --chain        # 2. fit to DESI DR2 + Pantheon+ + CMB + f sigma8
cosmology-sims simulate rvm_demo.py --n 128 --box 256 --paired \
                  --field symmetron --lc 3                         # 3. simulate the best fit and LCDM
cosmology-sims report rvm_demo.py                                       # 4. rvm_demo_report.html / .png
```

On an Apple M-series laptop the four steps take about 10 minutes together (test D5 in STATUS.md, mark 15 minutes).
`report` can run after step 2 too (constraints only) and again after step 3.

## 1. The model file

`cosmology-sims new NAME` writes `NAME.py`. With `--from rvm` it is set up for paper one's model:

- `BUILTIN = "rvm"`: the fits use the built-in theory (paper one's code, including its early-universe treatment);
- `PARAMS`: flat priors `(low, high, start)` for h, ω_b, ω_bc* (the CMB-era matter density), ν and σ8;
- `E(z, ...)` and `matter(a, ...)`: the late-time expansion and matter dilution (shown for reference here; with
  `BUILTIN = None` they define the model);
- `G_eff = None`: optionally a force law G_eff(k, a)/G for the simulation and the growth.

For your own model start from `cosmology-sims new mymodel` (a w0wa written by hand), set `BUILTIN = None`, and edit `E`.
Write it as a change to `L.lcdm_E(h, omega_b, omega_bc)` (ΛCDM with photons and neutrinos), so the early universe stays
ΛCDM's: the CMB and BAO sound horizons come from a CAMB table that assumes it. See
[Write your own model](custom_models.md) for the pieces.

## 2. Fit

`cosmology-sims fit` runs `likelihoods.fit`: a Nelder–Mead best fit, ΛCDM on the same data for comparison, and with
`--chain` a short emcee chain (16 walkers × 400 steps by default; raise `--nsteps` for real constraints). Data:

| name | what | source |
|---|---|---|
| `bao` | DESI DR2 BAO | DESI 2025 (downloaded once, `likelihoods.fetch_all`) |
| `sn` | Pantheon+ (M profiled); or `des-y5`, `union3`, `des-dovekie` | as in paper one |
| `cmb` | compressed CMB prior (θ*, ω_b, ω_bc) | DESI DR2 App. A |
| `fsigma8` | 18 RSD f σ8 points with the WiggleZ covariance, corrected for each survey's fiducial cosmology | "Gold-2017", Nesseris, Pantazis & Perivolaropoulos 2017 (PRD 96, 023542) |

The output `rvm_demo_fit.json` holds the best fit, χ² by data set, Δχ², ΔAIC and ΔBIC against ΛCDM (negative ΔAIC or
ΔBIC: the model is preferred after the penalty for its extra parameter), and the chain (`rvm_demo_chain.npy`).
f σ8 is computed from the model's own E(z) and matter dilution with the linear growth ODE (`cs.growth` for the
general, scale-dependent case).

## 3. Simulate

`cosmology-sims simulate` reads the best fits and runs the model and ΛCDM (its own best fit on the same data) from the same
seed: `--paired` uses paired-and-fixed initial conditions (Angulo & Pontzen 2016), which cancels most of the cosmic
variance in model/ΛCDM ratios. For each run it keeps a density slab, P(k), FoF haloes (b = 0.2) and spherical voids
(`cs.find_voids`). `--field symmetron` also runs the symmetron on the ΛCDM matter (needs box/n ≤ 0.75 L_C) and reports
its broken fraction, domains and wall area. Larger runs: `cosmology-sims estimate --n 256` first.

## 4. Report

One page (HTML with the figures embedded, and a PNG): the posterior samples and best fit, the comparison with ΛCDM,
w_eff(z), H/H_ΛCDM, f σ8(z) against the Gold-2017 points, and, after `simulate`, the density and density-ratio slices,
P/P_ΛCDM, the halo mass function and the void size function of both runs.

## The same in Python

```python
import cosmology_sims as cs
from cosmology_sims import likelihoods as L

res = L.fit("rvm", data=["bao", "sn", "cmb", "fsigma8"], chain=True)
print(res.summary())
b, bl = res.best, res.best_lcdm
om = (L.models.rvm_omega_c0(b["h"], b["omega_b"], b["omega_bc_star"], b["nu"]) + b["omega_b"]) / b["h"] ** 2
best = cs.Cosmology(h=b["h"], omega_m=om, sigma8=b["sigma8"], model="rvm", nu=b["nu"])
ref = cs.Cosmology(h=bl["h"], omega_m=bl["omega_bc"] / bl["h"] ** 2, sigma8=bl["sigma8"])
pair = cs.run_paired(cs.Gravity, cosmo=best, n=128, box=256)
lcdm = cs.run_paired(cs.Gravity, cosmo=ref, n=128, box=256)
cs.compare([lcdm.sims[0], pair.sims[0]], ["LCDM", "RVM"], voids=True, path="rvm_vs_lcdm.png")
```

Not included: the landscape-only wall predictor of paper two (unpublished).
