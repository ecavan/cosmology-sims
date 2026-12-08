"""EXPERIMENTAL: halo mass-function predictions to compare FoF haloes (cosmosims.halos, main API) against: Sheth & Tormen
1999 (B2.2 FAILS: PM haloes exceed it by 15-65 % above 1e14 M_sun/h) and Watson et al. 2013 (B2.3). See STATUS.md."""
from __future__ import annotations

import functools

from dataclasses import dataclass

import numpy as np

from .. import _core

# Sheth & Tormen 1999 (MNRAS 308, 119), eq. (10): nu f(nu) = A (1 + nu'^-p) (nu'/2)^(1/2) e^(-nu'/2) / sqrt(pi),
# nu' = a nu, nu = (delta_c / sigma)^2, a = 0.707, p = 0.3, A fixed by normalising f to unity.
# delta_c(z) is, as there (Sec. 2), the critical linear overdensity from the spherical collapse model, computed here for
# flat LCDM (`delta_c`); for Omega = 1 it gives 1.686459, the paper's 1.68647 to 7e-6 (DELTA_C_EDS, a check).
ST_A_SMALL, ST_P, DELTA_C_EDS = 0.707, 0.3, 1.68647
from ..constants import RHO_CRIT  # noqa: E402
from ..halos import Halos, find_halos  # noqa: E402,F401


def _st_norm():
    """A from the normalisation integral done analytically (y = a nu / 2):
    int nu f dln nu = [Gamma(1/2) + 2^-p Gamma(1/2 - p)] A / sqrt(pi)  ->  A = 1 / (1 + 2^-p Gamma(1/2 - p) / sqrt(pi))."""
    from math import gamma, pi, sqrt
    return 1.0 / (1.0 + 2.0**-ST_P * gamma(0.5 - ST_P) / sqrt(pi))


ST_A = _st_norm()


@functools.lru_cache(maxsize=32)
def delta_c(om: float, a_c: float = 1.0) -> float:
    """Linear overdensity, extrapolated to a_c, of a top hat collapsing at a_c in flat LCDM (spherical collapse):
    delta'' + (2 + dlnE/dlna) delta' - (4/3) delta'^2 / (1 + delta) = (3/2) Om(a) delta (1 + delta),  ' = d/dln a,
    started on the growing mode at a = 1e-7; collapse = delta reaching 1e10."""
    from scipy.integrate import solve_ivp
    oma = lambda a: om / a**3 / (om / a**3 + 1 - om)

    def rhs(x, y, nonlin):
        a = np.exp(x); o = oma(a); fr = 2 - 1.5 * o
        d, dp = y
        if nonlin:
            return [dp, -fr * dp + 4 / 3 * dp * dp / (1 + d) + 1.5 * o * d * (1 + d)]
        return [dp, -fr * dp + 1.5 * o * d]
    ai = 1e-7
    blow = lambda x, y, nl: y[0] - 1e10
    blow.terminal = True

    def collapses(di):
        s = solve_ivp(rhs, [np.log(ai), np.log(a_c)], [di, di], args=(True,), events=blow, rtol=1e-10, atol=1e-14, method="LSODA")
        return s.status == 1
    lo, hi = 1e-8, 1e-5
    for _ in range(80):
        mid = np.sqrt(lo * hi)
        lo, hi = (lo, mid) if collapses(mid) else (mid, hi)
    lin = solve_ivp(rhs, [np.log(ai), np.log(a_c)], [hi, hi], args=(False,), rtol=1e-11, atol=1e-16)
    return float(lin.y[0, -1])


def sigma_r(cosmo, r):
    """rms linear density contrast today in top-hat spheres of radius r (Mpc/h)."""
    k = np.geomspace(1e-4, 1e2, 6000)
    pk = cosmo.linear_pk(k)
    out = []
    for R in np.atleast_1d(r):
        x = k * R
        w = 3 * (np.sin(x) - x * np.cos(x)) / x**3
        out.append(np.sqrt(np.trapezoid(k**3 * pk * w * w / (2 * np.pi**2), np.log(k))))
    return np.array(out)


def sheth_tormen(cosmo, mass, z: float = 0.0):
    """dn/dlnM [(Mpc/h)^-3] at masses in M_sun/h (Sheth & Tormen 1999 eq. 10, the D(z)-scaled linear sigma)."""
    rho = cosmo.omega_m * RHO_CRIT
    m = np.atleast_1d(mass)
    r = (3 * m / (4 * np.pi * rho)) ** (1 / 3)
    s = sigma_r(cosmo, r) * cosmo.growth(1 / (1 + z))[0]
    nu = (delta_c(round(cosmo.omega_m, 12)) / s) ** 2
    # d ln nu / d ln M by a centred difference at each mass (np.gradient is one-sided at the array ends)
    eps = 1e-3
    sp = sigma_r(cosmo, r * np.exp(eps / 3)); sm = sigma_r(cosmo, r * np.exp(-eps / 3))
    dlnnu_dlnm = -2 * (np.log(sp) - np.log(sm)) / (2 * eps)
    nf = ST_A * (1 + (ST_A_SMALL * nu) ** -ST_P) * np.sqrt(ST_A_SMALL * nu / 2) * np.exp(-ST_A_SMALL * nu / 2) / np.sqrt(np.pi)
    return rho / m * nf * dlnnu_dlnm


# Watson et al. 2013 (MNRAS 433, 1230; arXiv:1212.0095), the universal FoF (b = 0.2) fit, eq. (12):
#   f(sigma) = A [(beta / sigma)^alpha + 1] exp(-gamma / sigma^2), A = 0.282, alpha = 2.163, beta = 1.406, gamma = 1.210,
# valid for -0.55 <= ln(1/sigma) < 1.31 (1.8e12 to 7.0e15 M_sun/h at z = 0); dN/dM = (rho_m / M^2) f d ln(1/sigma) / d ln M
# (their eq. 5).
WATSON_A, WATSON_ALPHA, WATSON_BETA, WATSON_GAMMA = 0.282, 2.163, 1.406, 1.210


def watson13(cosmo, mass, z: float = 0.0):
    """dn/dlnM [(Mpc/h)^-3] at masses in M_sun/h, Watson et al. 2013 eq. (12) with the D(z)-scaled linear sigma."""
    rho = cosmo.omega_m * RHO_CRIT
    m = np.atleast_1d(mass)
    r = (3 * m / (4 * np.pi * rho)) ** (1 / 3)
    g = cosmo.growth(1 / (1 + z))[0]
    s = sigma_r(cosmo, r) * g
    eps = 1e-3
    sp = sigma_r(cosmo, r * np.exp(eps / 3)); sm = sigma_r(cosmo, r * np.exp(-eps / 3))
    dlninv_dlnm = -(np.log(sp) - np.log(sm)) / (2 * eps)
    f = WATSON_A * ((WATSON_BETA / s) ** WATSON_ALPHA + 1) * np.exp(-WATSON_GAMMA / s**2)
    return rho / m * f * dlninv_dlnm
