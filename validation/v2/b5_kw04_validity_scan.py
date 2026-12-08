"""B5 diagnostic: accuracy of Khoury & Weltman 2004 eq. (27) (thin-shell exterior) against the exact radial ODE for an
isolated sphere, as a function of m_inf R and Delta R / R (chameleon n = 1, kappa = 1, phi_inf = 1). solve_bvp reports
status 1 (node limit) at these tolerances; its values agree with the 128^3 lattice solution to 0.3 % (B5.3)."""
import numpy as np
from scipy.integrate import solve_bvp
from scipy.optimize import brentq
def kw_ratio(mR, dRR, R=1.0):
    m = mR / R; rho_inf = m * m / 2; lam = rho_inf
    C = brentq(lambda C: (1 - C ** -0.5) / (C * rho_inf * R * R) - dRR, 2.25, 1e12)
    rho_c = C * rho_inf; phi_inf, phi_c = 1.0, np.sqrt(lam / rho_c)
    rmax = R + 25 / m
    r = np.concatenate([np.geomspace(1e-4 * R, R, 800)[:-1], R + np.geomspace(1e-5, rmax - R, 3000)])
    rho = lambda r: np.where(r < R, rho_c, rho_inf)
    f = lambda r, y: np.vstack([y[1], -lam / np.maximum(y[0], 1e-12) ** 2 + rho(r) - 2 * y[1] / r])
    bc = lambda ya, yb: np.array([ya[1], yb[0] - phi_inf])
    y0 = np.vstack([np.where(r < R, phi_c, phi_inf - (phi_inf - phi_c) * R / r * np.exp(-m * (r - R))), np.zeros_like(r)])
    sol = solve_bvp(f, bc, r, y0, tol=1e-7, max_nodes=3_000_000)
    out = [(phi_inf - sol.sol(x * R)[0]) / ((phi_inf - phi_c) * R * np.exp(-m * (x - 1) * R) / (x * R)) for x in (1.25, 1.5, 2.0, 3.0)]
    return sol.status, round(C, 1), round(np.sqrt(2 * lam * phi_c ** -3) * R, 1), np.round(out, 3)
for mR in (1.2, 0.5, 0.2, 0.1):
    for dRR in (0.07, 0.03):
        print(f"m_inf R = {mR}, dR/R = {dRR}: status, contrast, m_c R, (phi_inf - phi)/KW04 at r/R = 1.25, 1.5, 2, 3:", kw_ratio(mR, dRR), flush=True)
