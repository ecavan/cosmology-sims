# Write your own model

Four places take your own physics: the force law G_eff(k, a), the expansion history E(a), a screened scalar field's
potential and coupling, and a background model to fit to data. Each was tested against a built-in model it can
reproduce (STATUS.md, tests C1a-C1d).

## A force law: G_eff(k, a) / G

```python
import cosmology_sims as cs

def my_g(k, a):              # k: numpy array (comoving h/Mpc), a: float
    return 1 + 0.3 * (a * 0.05) ** 2 / (k**2 + (a * 0.05) ** 2)

sim = cs.Gravity(cs.Cosmology(), n=128, box=256, mg=my_g).run_to(z=0)
```

The Poisson equation becomes ∇²φ = 4πG_eff(k, a) a² ρ̄ δ, a multiplication in Fourier space (no screening). Your
function is sampled once on a grid uniform in ln k (1024 points over the mesh's wavenumbers) and ln a (512 points
from a_init/1.1 to 4) and interpolated with cubic Lagrange polynomials in the Rust core, so it costs nothing per step.
A table works too: `mg=("table", k, a, G)` with `G.shape == (len(a), len(k))` (interpolated cubically in ln k, ln a;
held at its edge values outside them).

- `lambda k, a: 1.0` gives GR **bitwise** (the table holds G − 1, all zeros).
- The built-in Yukawa written as a function reproduces `mg=("yukawa", 1, 0.05)` to 3e-8 of the particle spacing (C1a).
- Linear growth for your G_eff: `cosmology_sims.modified_gravity.linear_growth` takes the built-in forms; for your own,
  integrate D'' + (2 + dlnE/dlna) D' − (3/2) Ω_m(a) G_eff/G D = 0 (the ODE in `gravity::mg::linear_growth`).

Screened theories (f(R), nDGP) need a field solved on the mesh; those are `cs.FofRGravity` and `cs.NDGPGravity`.

## An expansion history: E(a)

```python
import math
om = 0.315
cosmo = cs.Cosmology(omega_m=om, E=lambda a: math.sqrt(om / a**3 + (1 - om) * a ** (-3 * 0.1)))   # w = -0.9
sim = cs.Gravity(cosmo, n=128, box=256).run_to(z=0)
```

`E(a) = H(a)/H0` must be 1 at a = 1 and matter dominated at a = 1e-4 (no radiation: the particle mesh's background is
matter + dark energy). If matter is not conserved (energy exchange with the dark energy), also pass
`matter=lambda a: a**3 * rho_m(a) / rho_m0`; it multiplies the Poisson source. What follows E(a):

- the kick and drift factors ∫da/(a²H) and ∫da/(a³H) of every step (your function is called from the core);
- the linear growth D(a) and rate f(a) for the initial conditions: the ODE
  D'' + (2 + dlnE/dlna) D' − (3/2) Ω_m m(a)/(a³E²) D = 0 from the matter era, normalised to D(1) = 1 (the amplitude is
  your σ8 today);
- `cosmo.E(z)`, `cosmo.comoving_distance(z)` and `cosmo.luminosity_distance(z)` (numerical integrals).

Built-in models reach the simulation the same way: `Cosmology(model="cpl", w0=..., wa=...)` (w0wa) and
`Cosmology(model="rvm", nu=...)` (running vacuum; matter dilutes as a^(−3(1−ν))).

**Running vacuum: two treatments of the decay.**
- **Simulations use local (mass-proportional) decay:** each particle's mass scales with m(a) = a^(3ν), so new matter
  appears where matter already is and δ is not diluted. The simulation's linear limit is the equation above.
- **Linear growth (`cs.growth`, `linear_pk`, the f σ8 likelihood) uses homogeneous decay by default**: the vacuum
  decays uniformly into matter and stays unperturbed (Gómez-Valent & Solà; matter source Ψ = 3νH):

  D'' + (2 + dlnE/dlna + 3ν) D' − (3/2 Ω_m(a) − 6ν − 3ν dlnE/dlna) D = 0, with Ω_m(a) = Ω_m a^(−3(1−ν))/E².

  In the matter era this gives D ∝ a^(1−3ν). The local equation is still available as `rvm_growth="local"` in
  `cs.growth` and `L.fit`; it was the only option up to 2.1.3.

So for ν ≠ 0 a simulation's large-scale growth follows the local equation, not the `cs.growth` default. To simulate
homogeneous transfer instead, see [Vacuum-matter energy exchange](exchange.md) (2.3.0).

Tests: w0wa (w0 = −0.75, wa = −0.8) at σ8/10 follows its growth ODE to 0.003 % (mark 0.5 %, C1b). ΛCDM written as a
function is **not bitwise** ΛCDM (recorded FAIL, C1b(i)): your E(a) takes its growth from the ODE, which agrees with
ΛCDM's closed form to 2e-10, and the particle positions differ by up to 7e-5 Mpc/h at 32³ in a 64 Mpc/h box at z = 0.

2LPT starts and the symmetron take flat ΛCDM only.

### Quintessence

```python
lam = 0.8
cosmo = cs.Cosmology(omega_m=0.3, V=lambda p: np.exp(-lam * p), dV=lambda p: -lam * np.exp(-lam * p), phi_i=0.0)
cosmo.quintessence.w(a), cosmo.E(z)          # then Gravity, cs.growth, compare as for any E(a)
```

The background scalar field is solved from a = 1e-4 (frozen there unless `dphi_i` is given) with matter, in units
M_pl = H0 = 1; your V is rescaled so that E(1) = 1, so only its shape matters. A constant V is ΛCDM to 1e-15; the
thawing case above follows Scherrer & Sen's (2008) analytic w(a) to 0.003 (STATUS.md E3). For a fit, write the model
file's E(z) as `sqrt(L.lcdm_E(h, omega_b, omega_bc)(z)**2 + E_q(z)**2 - (om (1+z)^3 + 1 - om))` so the early universe
keeps its radiation and neutrinos.

## A screened scalar field: V'(φ) and A'(φ)

```python
import numpy as np
phi = np.geomspace(1e-3, 1e2, 4000)
field = cs.ScreenedField(64, 1.0, "custom", (phi, -1.0 / phi**2, np.ones_like(phi)))   # a chameleon by hand
field.solve(rho, tol=1e-10)
```

The field equation is ∇²φ = dV_eff/dφ = V'(φ) + A'(φ) ρ. Give V' and A' at increasing φ (any spacing); they are
interpolated with cubic Lagrange polynomials, whose derivative gives V'' and A'' for the Newton solver. If φ[0] > 0 the
field is kept positive. Cover the range the solve will reach: from φ_min at the highest density to φ_min at the lowest.
A chameleon given this way reproduces the built-in one to 1e-6 (C1c).

## A background model to fit: E(z) against DESI, SN and the CMB

```python
from cosmology_sims import likelihoods as L

def w0wa(h, omega_b, omega_bc, w0, wa):
    e, ode = L.lcdm_E(h, omega_b, omega_bc), L.omega_de(h, omega_b, omega_bc)
    return lambda z: np.sqrt(e(z)**2 + ode * ((1 + z)**(3 * (1 + w0 + wa)) * np.exp(-3 * wa * z / (1 + z)) - 1))

res = L.fit(w0wa, {"h": (0.5, 0.9, 0.675), "omega_b": (0.0206, 0.0239, 0.02223), "omega_bc": (0.121, 0.164, 0.1414),
                   "w0": (-3, 1, -0.85), "wa": (-3, 2, -0.6)}, chain=True)
res.best, res.chi2, res.dchi2, res.daic
res.corner("corner.png")
```

The factory gets your parameters by name (flat priors `(lo, hi, start)`) and returns E(z) (numpy in, numpy out).
h, omega_b and omega_bc (physical densities) are required: the early-universe quantities (sound horizons, z_*, z_d)
come from the CAMB table on (ω_b, ω_bc), which assumes your E(z) is ΛCDM's before recombination. `L.lcdm_E` is that
ΛCDM with photons and neutrinos, so a late-time model is best written as a change to it, as above.
Data: `data=("desi", "pantheon+", "cmb")` by default; any subset. The result has the best fit, χ² and its parts, the
ΛCDM best fit on the same data, Δχ² (= χ²_ΛCDM − χ²), ΔAIC (= AIC − AIC_ΛCDM, AIC = χ² + 2k), the emcee chain and
`corner()`. The w0wa above reproduces the v1.0.1 best fit: parameters within 2e-6, χ² within 1e-4 (C1d).

## Long runs

```python
sim.run_to(z=0, progress=True, checkpoint_dir="ck", checkpoint_every=10)   # ck/checkpoint.npz, replaced each time
sim = cs.Gravity.resume("ck")      # any gravity class; pass cosmo= / mg= again if they were your own functions
```

A resumed run continues bitwise as if it had not stopped, for GR, built-in and user G_eff, f(R) and nDGP (the
screened solvers' fields are saved with the particles) (C4). `cosmology-sims estimate --model fofr --n 512` prints the
memory and a time measured on your machine; `COSMOLOGY_SIMS_THREADS=8` limits the default number of threads.
