"""Chameleon field on a particle-mesh density (EXPERIMENTAL, see STATUS.md B5): 64^3 particles in a 128 Mpc/h box at
z = 0, density smoothed over 2 Mpc/h; quasi-static solve. Units are illustrative: rho = 1 + delta, kappa = 1, n = 1,
lam chosen so that the background Compton length is 4 Mpc/h. Dense regions are screened (phi near phi_min of the
local density); voids are not. About 20 s. Writes 10_chameleon_on_pm.png."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import cosmosims as cs
from cosmosims.experimental.screened import ScreenedField

sim = cs.Gravity(cs.Cosmology(), n=64, box=128, seed=1, steps=100).run_to(z=0)
m_bg = 1 / 4.0                           # background mass, h/Mpc
lam = (2 / m_bg**2) ** 2                 # n = 1, kappa = 1, rho = 1: m^2 = 2 / sqrt(lam)
fld = ScreenedField.on_gravity(sim, "chameleon", (1.0, lam, 1.0))
rho = fld.density_from(sim, rho_bar=1.0, r_s=2.0)
it, cg, res = fld.solve(rho, tol=1e-10)
print(f"{it} Newton steps, {cg} CG iterations, residual {res:.1e}")
phi = fld.phi
pmin = np.sqrt(lam / rho)
fig, ax = plt.subplots(1, 3, figsize=(13, 4))
for a, g, t in zip(ax, (np.log10(rho), phi / fld.phi_min(1.0), phi / pmin), ("log10 rho / rho_bar", "phi / phi_min(rho_bar)", "phi / phi_min(local rho)")):
    im = a.imshow(g[32], origin="lower", extent=[0, 128, 0, 128]); a.set_title(t); fig.colorbar(im, ax=a, shrink=0.8)
fig.savefig("10_chameleon_on_pm.png", dpi=110, bbox_inches="tight")
print("wrote 10_chameleon_on_pm.png")
