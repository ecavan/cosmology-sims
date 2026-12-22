"""Friends-of-friends haloes (Davis et al. 1985) and the Watson 2013 and Sheth-Tormen 1999 mass functions."""
from __future__ import annotations

import functools
from dataclasses import dataclass

import numpy as np

from . import _core
from .constants import RHO_CRIT


@dataclass
class Halos:
    """FoF groups with at least `min_members` particles: member counts, masses (M_sun/h) and centres of mass."""
    members: np.ndarray
    mass: np.ndarray
    centre: np.ndarray
    particle_mass: float
    box: float
    labels: np.ndarray

    def mass_function(self, bins):
        """dn/dlnM [(Mpc/h)^-3] and Poisson error in mass bins (edges in M_sun/h); also counts."""
        c, _ = np.histogram(self.mass, bins)
        dln = np.diff(np.log(bins))
        v = self.box**3
        return c / v / dln, np.sqrt(c) / v / dln, c


def find_halos(positions, box: float, b: float = 0.2, min_members: int = 20, omega_m: float = 0.315,
               weights=None, n_lattice: int | None = None) -> Halos:
    """FoF with linking length b x mean interparticle spacing of the initial lattice (n_lattice^3 particles; default:
    the current count). min_members counts particles. With `weights` (mass in units of an initial particle), a group's
    mass is omega_m rho_crit box^3 x (group weight / total weight); without, sizes x box^3 omega_m rho_crit / n."""
    x = np.ascontiguousarray(positions, dtype=np.float32)
    n = len(x)
    nl = n ** (1 / 3) if n_lattice is None else float(n_lattice)
    labels, sizes = _core.fof(x, float(box), b * box / nl)
    labels, sizes = np.asarray(labels), np.asarray(sizes)
    keep = np.flatnonzero(sizes >= min_members)
    if weights is None:
        gw, tot = sizes.astype(float), float(n)
    else:
        w = np.asarray(weights, float)
        gw, tot = np.bincount(labels, w, len(sizes)), float(w.sum())
    mp = omega_m * RHO_CRIT * box**3 / tot           # mass per unit weight
    # periodic centre of mass: mean of the offsets from the group's first particle, wrapped
    first = np.full(len(sizes), -1)
    idx = np.arange(n)
    first[labels[::-1]] = idx[::-1]
    off = x - x[first[labels]]
    off -= box * np.round(off / box)
    cen = (x[first] + np.stack([np.bincount(labels, off[:, k], len(sizes)) for k in range(3)], 1) / sizes[:, None]) % box
    return Halos(sizes[keep], gw[keep] * mp, cen[keep], mp, float(box), labels)


# Sheth & Tormen 1999 (MNRAS 308, 119), eq. (10): nu f(nu) = A (1 + nu'^-p) (nu'/2)^(1/2) e^(-nu'/2) / sqrt(pi),
# nu' = a nu, nu = (delta_c / sigma)^2, a = 0.707, p = 0.3, A fixed by normalising f to unity.
# delta_c(z) is, as there (Sec. 2), the critical linear overdensity from the spherical collapse model, computed here for
# flat LCDM (`delta_c`); for Omega = 1 it gives 1.686459, the paper's 1.68647 to 7e-6 (DELTA_C_EDS, a check).
ST_A_SMALL, ST_P, DELTA_C_EDS = 0.707, 0.3, 1.68647


def _st_norm():
    """Sheth-Tormen amplitude A from the analytic normalisation integral."""
    from math import gamma, pi, sqrt
    return 1.0 / (1.0 + 2.0**-ST_P * gamma(0.5 - ST_P) / sqrt(pi))


ST_A = _st_norm()


@functools.lru_cache(maxsize=32)
def delta_c(om: float, a_c: float = 1.0) -> float:
    """Linear collapse threshold of a top hat collapsing at a_c in flat LCDM (spherical collapse)."""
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
