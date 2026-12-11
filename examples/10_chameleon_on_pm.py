"""Chameleon and dilaton on a particle-mesh density (tests B5 in STATUS.md): 64^3 particles in a 128 Mpc/h box at
z = 0, density smoothed over 2 Mpc/h, quasi-static solve (about 15 s). Illustrative units: rho = 1 + delta; both
models are set to a 4 Mpc/h Compton length at the mean density (chameleon n = 1, kappa = 1; dilaton A2 = 50, Vc = 1).
Left: the field relative to its value at the mean density. Right: relative to the minimum for the local density
(1 = screened). One colour bar per quantity, shared by both models. Writes 10_chameleon_on_pm.png."""
import matplotlib
matplotlib.use("Agg")
import numpy as np
import cosmology_sims as cs
from cosmology_sims.plotting import subplots

sim = cs.Gravity(cs.Cosmology(), n=64, box=128, seed=1, steps=100).run_to(z=0)
m_bg = 1 / 4.0
lam = (2 / m_bg**2) ** 2                       # chameleon n = 1, kappa = 1: m^2 = 2 / sqrt(lam) at rho = 1
unit = cs.ScreenedField(8, 1.0, "dilaton", (1.0, 50.0, 1.0))
s_dil = m_bg**2 / unit.mass(1.0) ** 2           # dilaton: scale s so that m(rho = 1) = m_bg
models = [("chameleon", (1.0, lam, 1.0)), ("dilaton", (1.0, 50.0, s_dil))]
rho = sim.density(64, 2.0)
rows = []
for kind, params in models:
    f = cs.ScreenedField.on_gravity(sim, kind, params)
    it, cg, res = f.solve(rho, tol=1e-10 * f._core.mass2(1.0))
    pmin = np.vectorize(f.phi_min)(rho)
    rows.append((kind, f.phi / f.phi_min(1.0), f.phi / pmin))
    print(f"{kind}: {it} Newton steps, {cg} CG iterations, residual {res:.1e}; "
          f"screened (|phi / phi_min(local) - 1| < 5 %): {np.mean(np.abs(f.phi / pmin - 1) < 0.05):.2f} of the volume")
sl = 32
lim1 = np.percentile(np.abs(np.log10(np.concatenate([r[1][sl].ravel() for r in rows]))), 99)
lim2 = np.percentile(np.abs(np.log10(np.concatenate([r[2][sl].ravel() for r in rows]))), 99)
fig, ax = subplots(2, 2, height=3.6, sharex=True, sharey=True)
for i, (kind, q1, q2) in enumerate(rows):
    im1 = ax[i, 0].imshow(np.log10(q1[sl]), origin="lower", extent=[0, 128, 0, 128], cmap="PuOr", vmin=-lim1, vmax=lim1)
    im2 = ax[i, 1].imshow(np.log10(q2[sl]), origin="lower", extent=[0, 128, 0, 128], cmap="coolwarm", vmin=-lim2, vmax=lim2)
    ax[i, 0].set_ylabel(f"{kind}\ny [Mpc/h]")
ax[1, 0].set_xlabel("x [Mpc/h]"); ax[1, 1].set_xlabel("x [Mpc/h]")
ax[0, 0].set_title("log10 phi / phi(mean density)"); ax[0, 1].set_title("log10 phi / phi_min(local density)")
fig.colorbar(im1, ax=ax[:, 0], shrink=0.8, location="bottom", label="< 0: denser than mean")
fig.colorbar(im2, ax=ax[:, 1], shrink=0.8, location="bottom", label="0: screened")
fig.suptitle("Screened where the field sits at its local minimum (right, 0);\nthe chameleon lags in voids, the dilaton in compact knots")
fig.savefig("10_chameleon_on_pm.png")
print("wrote 10_chameleon_on_pm.png")
