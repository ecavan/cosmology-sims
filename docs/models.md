# Which model does what

![Four laws of gravity from the same initial conditions](gallery/14_compare_models.png)

Example 14 (`cs.compare`): 64³ particles, 128 Mpc/h, the same initial conditions, z = 0. Top: density; middle:
density relative to GR (red = more matter); bottom: P(k)/P_GR(k).

| Model | Call | What changes | Screening | On large scales | On small scales | Tests |
|---|---|---|---|---|---|---|
| GR (ΛCDM) | `cs.Gravity(cosmo)` | — | — | — | — | A3, P(k) vs halofit |
| Yukawa fifth force | `mg=("yukawa", β, μ)` | G → G(1 + β) beyond 1/μ | none | stronger by up to 1 + β | Newtonian inside 1/μ | B4.1, B4.3 |
| Linear f(R) | `mg=("fr", m)` or `mg=("hs", f_R0)` | G → 4G/3 inside the Compton length | none | GR | 4/3 stronger | B4.3, B4.4 |
| Hu-Sawicki f(R) | `cs.FofRGravity(cosmo, f_R0)` | scalaron solved on the mesh | chameleon: dense regions GR | GR beyond the Compton length | up to 4/3 stronger where unscreened | B7.1, B7.2 |
| nDGP | `cs.NDGPGravity(cosmo, r_c H0)` | brane-bending mode solved on the mesh | Vainshtein: near masses GR | stronger by 1 + 1/(3β(a)) | screened inside haloes | B8.1-B8.3 |
| Your G_eff(k, a) | `mg=f` or `mg=("table", k, a, G)` | your force law | none | yours | yours | C1a |
| Your E(a) | `cs.Cosmology(E=f)`; w0wa `model="cpl"`; running vacuum `model="rvm"` | expansion, growth, matter dilution | — | growth follows E | — | C1b |

In example 14, P/P_GR at k = 0.1, 0.3 and 1 h/Mpc: Yukawa (β = 0.3, 1/μ = 20 Mpc/h) 1.023, 1.005, 1.005; F5 1.044,
1.123, 1.235; nDGP (r_c H0 = 1) 1.133, 1.13, 1.172. Each model leaves its own trace: the Yukawa force changes only the
largest scales, f(R) grows towards small scales until screening stops it, and nDGP is nearly scale-independent.

Fields that live on the matter but do not act on it: the symmetron (`cs.Symmetron`, domain walls), the chameleon and
dilaton (`cs.ScreenedField`, or your own potential), global strings (`cs.Strings`).
See [Write your own model](custom_models.md) to add your own, and the [tutorial](tutorial.md) for the whole loop from a
model to data to simulations. Example 15 compares the void size function of GR, f(R) and nDGP (`cs.find_voids`;
`cs.compare(..., voids=True)` adds the panel).
