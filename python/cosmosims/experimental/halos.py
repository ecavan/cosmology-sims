"""EXPERIMENTAL (failed B2.2, see STATUS.md): friends-of-friends haloes and the Sheth-Tormen mass function. FoF membership
is exact (B2.1); the 256^3 PM mass function is 25-50 % above Sheth-Tormen above 1e14 M_sun/h (mark: 20 %)."""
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
# mean matter density: rho_crit = 3 H0^2 / (8 pi G) with H0 = 100 h km/s/Mpc, in (M_sun/h) / (Mpc/h)^3
_G, _MPC, _MSUN = 6.67430e-11, 3.0856775814913673e22, 1.98841e30  # CODATA 2018 G; IAU 2012 au-based Mpc; IAU M_sun
RHO_CRIT = 3 * (1e5 / _MPC) ** 2 / (8 * np.pi * _G) * _MPC**3 / _MSUN


def _st_norm():
    """A from the normalisation integral done analytically (y = a nu / 2):
    int nu f dln nu = [Gamma(1/2) + 2^-p Gamma(1/2 - p)] A / sqrt(pi)  ->  A = 1 / (1 + 2^-p Gamma(1/2 - p) / sqrt(pi))."""
    from math import gamma, pi, sqrt
    return 1.0 / (1.0 + 2.0**-ST_P * gamma(0.5 - ST_P) / sqrt(pi))


ST_A = _st_norm()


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


def find_halos(positions, box: float, b: float = 0.2, min_members: int = 20, omega_m: float = 0.315) -> Halos:
    """FoF with linking length b x mean interparticle spacing."""
    x = np.ascontiguousarray(positions, dtype=np.float32)
    n = len(x)
    labels, sizes = _core.fof(x, float(box), b * box / n ** (1 / 3))
    sizes = np.asarray(sizes)
    keep = np.flatnonzero(sizes >= min_members)
    mp = omega_m * RHO_CRIT * box**3 / n
    # periodic centre of mass: mean of the offsets from the group's first particle, wrapped
    first = np.full(len(sizes), -1)
    idx = np.arange(n)
    first[labels[::-1]] = idx[::-1]
    off = x - x[first[labels]]
    off -= box * np.round(off / box)
    cen = (x[first] + np.stack([np.bincount(labels, off[:, k], len(sizes)) for k in range(3)], 1) / sizes[:, None]) % box
    return Halos(sizes[keep], sizes[keep] * mp, cen[keep], mp, float(box), labels)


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
