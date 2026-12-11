"""B5.4 (instructor's ruling, 2026-12-08; B5.3 stays FAIL). The chameleon thin-shell sphere of B5.3 (n = 1, kappa = 1,
phi_inf = 1, R = 24 cells, rho_c / rho_inf = 14, m_inf = 0.05 per cell) on the lattice against the exact radial ODE
phi'' + 2 phi'/r = -lam / phi^2 + rho(r) for the same sphere (phi'(0) = 0, phi(r_max) = phi_inf).
ODE: finite differences on a uniform radial grid, Newton with a sparse solve, converged when max |residual| < 1e-12;
it counts only if it converges and two resolutions (dr = 0.05 and 0.025) agree to 1e-4 (relative, in phi_inf - phi,
over the comparison range). Lattice: 256^3 periodic box (dx = 1), Newton-PCG; the box is 256 cells so that periodic
images are ~1e-3 of the signal at r = 3R (at 128^3 they would dominate there).
Pass mark (fixed by the instructor before the run): lattice phi_inf - phi, averaged in unit shells, within 2 % of the
ODE for r in [R + 3, 3R]."""
import sys, time
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
import cosmology_sims as cs
from cosmology_sims.screened import ScreenedField

R, C, m_inf = 24.0, 14.0, 0.05
rho_inf = m_inf ** 2 / 2; lam = rho_inf; rho_c = C * rho_inf
phi_inf = 1.0


def ode(dr, r_max=24.0 + 40 / m_inf):
    r = np.arange(0.5 * dr, r_max, dr)        # cell centres: r = 0 is never a node; phi'(0) = 0 by symmetry
    nn = len(r)
    rho = np.where(r < R, rho_c, rho_inf)
    phi = np.where(r < R, np.sqrt(lam / rho_c), phi_inf - (phi_inf - np.sqrt(lam / rho_c)) * R / r * np.exp(-m_inf * (r - R)))
    rp, rm = r + 0.5 * dr, r - 0.5 * dr
    # (1/r^2) d/dr (r^2 dphi/dr), conservative form; inner face at r = 0 has zero area; outer boundary phi = phi_inf
    lo = rm ** 2 / (r ** 2 * dr ** 2); hi = rp ** 2 / (r ** 2 * dr ** 2); lo[0] = 0.0
    L = sp.diags([lo[1:], -(lo + hi), hi[:-1]], [-1, 0, 1], format="csc")
    bnd = np.zeros(nn); bnd[-1] = hi[-1] * phi_inf
    for it in range(100):
        res = L @ phi + bnd - (-lam / phi ** 2 + rho)
        if np.max(np.abs(res)) < 1e-12:
            return r, phi, it, True
        J = L - sp.diags(2 * lam / phi ** 3)
        d = spla.spsolve(J.tocsc(), -res)
        t = 1.0
        while np.any(phi + t * d <= 0):
            t *= 0.5
        phi = phi + t * d
    return r, phi, 100, False


t = time.time()
rb = np.arange(R + 3, 3 * R + 1e-9, 1.0)
sol = {}
for dr in (0.05, 0.025):
    r, phi, it, conv = ode(dr)
    sol[dr] = np.interp(rb + 0.5, r, phi_inf - phi)
    print(f"ODE dr = {dr}: converged = {conv} after {it} Newton steps", flush=True)
    if not conv:
        print("B5.4 FAIL: ODE did not converge"); sys.exit(1)
agree = float(np.max(np.abs(sol[0.025] / sol[0.05] - 1)))
print(f"ODE resolutions agree to {agree:.2e} (need 1e-4); {time.time() - t:.0f} s", flush=True)
if agree >= 1e-4:
    print("B5.4 FAIL: ODE not converged in resolution"); sys.exit(1)
ref = sol[0.025]

n = 256
c = n / 2.0
ax = np.arange(n) - c
z, y, x = np.meshgrid(ax, ax, ax, indexing="ij")
rad = np.sqrt(x * x + y * y + z * z)
rho = np.where(rad < R, rho_c, rho_inf)
f = ScreenedField(n, 1.0, "chameleon", (1.0, lam, 1.0))
t = time.time()
it, cg, res = f.solve(rho, tol=1e-10 * rho_c, max_newton=60)
print(f"lattice 256^3: {it} Newton steps, {cg} CG iterations, residual {res:.1e}, {time.time() - t:.0f} s", flush=True)
phi = f.phi
worst = 0.0
for i, r0 in enumerate(rb):
    sel = (rad >= r0) & (rad < r0 + 1)
    lat = float(np.mean(phi_inf - phi[sel]))
    d = lat / ref[i] - 1
    worst = max(worst, abs(d))
    if i % 8 == 0:
        print(f"  r = {r0 + 0.5:5.1f}: lattice / ODE = {1 + d:.4f}")
print(f"max |lattice / ODE - 1| for r in [R+3, 3R]: {worst:.4f}: B5.4 {'PASS' if worst < 0.02 else 'FAIL'}")
sys.exit(0 if worst < 0.02 else 1)
