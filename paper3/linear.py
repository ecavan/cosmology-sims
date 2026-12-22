"""Paper 3, Stage 0: linear growth of the three readings of vacuum-matter exchange (PROPOSAL.md sec. 3.2), plus running G.

First-order sub-horizon system, ' = d/dln a, theta = div v / (aH):
    delta' = -theta - sB psi delta
    theta' = -(2 + dlnE/dlna + sD max(psi, 0)) theta - 3/2 Om_m(a) g(a) delta
    reading A  (local creation):                 sB = 0, sD = 0, g = 1
            B1 (uniform, created with the flow):    sB = 1, sD = 0, g = 1
            B2 (uniform, created at rest):          sB = 1, sD = 1, g = 1; the drag acts only where psi > 0:
                removed matter (psi < 0) leaves with the local velocity, i.e. B1 there (ruling 2026-12-14)
            C  (running G, matter conserved):        sB = 0, sD = 0, g = 1 / (1 + int nu dlnE^2)
Eliminating theta gives the proposal's second-order equations; there psi' appears, and at a switch it is a delta
function (D' jumps by -dpsi D). Here theta and delta are continuous, so a switch needs no special treatment: the
integration is only split there. f_delta = delta'/delta, f_theta = -theta/delta = f_delta + sB psi.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy.integrate import solve_ivp

A_INIT = 1e-3
READINGS = {"A": (0, 0), "B1": (1, 0), "B2": (1, 1), "C": (0, 0)}


@dataclass
class Background:
    e: callable                  # E(a), vectorised
    om0: float                   # Omega_m today (in units of G0)
    m: callable                  # m(a) = a^3 rho_m / rho_m0
    psi: callable                # dln m/dln a (piecewise constant here)
    nu: callable                 # nu(a), for running G
    cuts: tuple = ()             # a where psi or nu jumps
    g: callable = field(default=lambda a: 1.0)   # G/G0 of this background (1 unless running G)
    dlne_exact: callable = None  # dlnE/dlna if known in closed form

    def dlne(self, a, eps=1e-4):
        if self.dlne_exact is not None:
            return self.dlne_exact(a)
        return (np.log(self.e(a * np.exp(eps))) - np.log(self.e(a * np.exp(-eps)))) / (2 * eps)

    def om_a(self, a):
        return self.om0 * self.m(a) / (a**3 * self.e(a) ** 2)


def _step(nu, a_on):
    return lambda a: np.where(np.asarray(a) >= a_on, nu, 0.0) * 1.0


def lcdm(om):
    e = lambda a: np.sqrt(om / a**3 + 1 - om)
    return Background(e, om, lambda a: 1.0 + 0 * a, lambda a: 0 * a, lambda a: 0 * a,
                      dlne_exact=lambda a: -1.5 * om / a**3 / e(a) ** 2)


def onset(om, nu, z_on):
    """Constant nu for a >= a_on, LCDM before (sec. 3.1). om: Omega_m today. z_on = inf: exchange from a = 0."""
    a_on = 1 / (1 + z_on)
    x = -3 * (1 - nu)
    if a_on == 0:
        e = lambda a: np.sqrt(1 + om / (1 - nu) * (np.asarray(a, float) ** x - 1))
        return Background(e, om, lambda a: np.asarray(a, float) ** (3 * nu), lambda a: 3 * nu + 0 * np.asarray(a),
                          lambda a: nu + 0 * np.asarray(a), dlne_exact=lambda a: -1.5 * om * a**x / e(a) ** 2)
    e2on = 1 + om / (1 - nu) * (a_on**x - 1)
    m_on = a_on ** (3 * nu)
    def e(a):
        a = np.asarray(a, float)
        late = 1 + om / (1 - nu) * (a**x - 1)
        early = e2on + om * m_on * (a**-3 - a_on**-3)       # vacuum frozen, matter ~ a^-3
        return np.sqrt(np.where(a >= a_on, late, early))
    m = lambda a: np.where(np.asarray(a) >= a_on, np.asarray(a, float) ** (3 * nu), m_on)
    dlne = lambda a: -1.5 * om * np.where(np.asarray(a) >= a_on, np.asarray(a, float) ** x, m_on / np.asarray(a, float) ** 3) / e(a) ** 2
    return Background(e, om, m, _step(3 * nu, a_on), _step(nu, a_on), (a_on,) if a_on > A_INIT else (),
                      dlne_exact=dlne)


def flipped(h, omega_b, omega_bc_star, nu, z1, z2):
    """Paper one's flipped RVM with exactly the f sigma8 likelihood's inputs (likelihoods/fit.py _builtin_model)."""
    from cosmology_sims.likelihoods.models import theory, flipped_matter, flipped_psi
    c = theory("flipped", [h, omega_b, omega_bc_star, nu, z1, z2]).cosmo
    o = c.omegas()
    psi, jumps = flipped_psi(nu, z1, z2)
    a1, a2 = 1 / (1 + z1), 1 / (1 + z2)
    nu_a = lambda a: np.where(np.asarray(a) >= a1, nu, np.where(np.asarray(a) >= a2, -nu, 0.0))
    e = lambda a: np.asarray(c.e_of_z(list(np.atleast_1d(1 / np.asarray(a, float) - 1))), float).reshape(np.shape(a))
    return Background(e, o["b"] + o["c"], flipped_matter(nu, z1, z2), psi, nu_a, tuple(sorted(a for a, _ in jumps)))


def twin(bg):
    """LCDM with the same early matter density (same initial conditions); flat."""
    return lcdm(bg.om0 * float(bg.m(A_INIT)))


def _g_table(bg, n=20001):
    """ln a grid and g = 1 / (1 + int_1^a nu dlnE^2): this paper's extension of G = G0 / (1 + nu ln E^2) to a
    nu(a) that changes sign, not a published form (TODO: check against Bibiano & Croton 2016, Stage 1 test 5); midpoint rule on a grid that contains the cuts."""
    x = np.unique(np.concatenate([np.linspace(np.log(A_INIT), 0, n), np.log(bg.cuts)]))
    am = np.exp(0.5 * (x[1:] + x[:-1]))
    w = bg.nu(am) * 2 * bg.dlne(am)
    inv = np.concatenate([[0], np.cumsum(w * np.diff(x))])
    return x, 1 / (1 + inv - inv[-1])


def running_g_on(bg):
    """STRESS TEST ONLY, not a physical model: C on the exchange background (phenomenological head-to-head): E of bg, matter conserved, g = G/G0."""
    x, g = _g_table(bg)
    return Background(bg.e, bg.om0, lambda a: 1.0 + 0 * np.asarray(a), lambda a: 0 * np.asarray(a), bg.nu, bg.cuts,
                      lambda a: np.interp(np.log(a), x, g), bg.dlne)


def running_g_own(om, nu, cuts=()):
    """C's self-consistent background: matter conserved, w = -1 vacuum, G = G0 g. Raychaudhuri + Bianchi give
    dE^2/dlna = -3 Om a^-3 g, with 1/g = 1 + int_1^a nu dlnE^2; integrated back from a = 1 (E = g = 1)."""
    edges = sorted({0.0, np.log(5e-5), *(np.log(c) for c in cuts)}, reverse=True)   # the core tabulates growth from a = 1e-4
    segs, y = [], [1.0, 1.0]
    for hi, lo in zip(edges[:-1], edges[1:]):            # backwards from a = 1
        def rhs(x, y):
            de2 = -3 * om * np.exp(-3 * x) / y[1]
            return [de2, float(nu(np.exp(np.clip(x, lo + 1e-9, hi - 1e-9)))) * de2 / y[0]]
        r = solve_ivp(rhs, (hi, lo), y, method="DOP853", rtol=1e-13, atol=1e-16, dense_output=True)
        segs.append((lo, r.sol)); y = r.y[:, -1]
    nu_late = float(nu(1.0))                             # forward past a = 1 (the core tabulates growth to a = 4)
    r = solve_ivp(lambda x, y: [-3 * om * np.exp(-3 * x) / y[1], nu_late * (-3 * om * np.exp(-3 * x) / y[1]) / y[0]],
                  (0.0, np.log(4.5)), [1.0, 1.0], method="DOP853", rtol=1e-13, atol=1e-16, dense_output=True)
    late = r.sol

    def ev(a):                                           # (E^2, 1/g) from the dense output of a's segment
        x = np.log(np.asarray(a, float))
        out = np.empty((2,) + x.shape)
        for lo, sol in segs[::-1]:                       # increasing lo; later segments overwrite
            sel = x >= lo
            if sel.any():
                out[:, sel] = sol(x[sel]).reshape(2, -1)
        sel = x > 0
        if sel.any():
            out[:, sel] = late(x[sel]).reshape(2, -1)
        return out
    return Background(lambda a: np.sqrt(ev(a)[0]), om, lambda a: 1.0 + 0 * np.asarray(a),
                      lambda a: 0 * np.asarray(a), nu, tuple(cuts), lambda a: 1 / ev(a)[1],
                      lambda a: (lambda v: -1.5 * om / np.asarray(a, float) ** 3 / v[1] / v[0])(ev(a)))


def bc_delta_g(bg, a0=6e-5, n=20001):
    """Bibiano & Croton (2016) delta G on reading C's own background `bg` (running_g_own, no cuts): C_BC.
    Their Eq. 25 (third order, here in x = ln a) gives delta_m; their Eq. 23 then gives
    delta G/G = [delta_xx + (2 + dlnE/dlna) delta_x] / (3/2 Om~) - delta, with Om~ = g Om0 a^-3 / E^2.
    The flat sum rule Om~ + OL~ = 1 turns their Eq. 33 into f = (delta G/G) / delta, so G~ = G (1 + f) (Eq. 35).
    Their Eq. 24, d(delta G)/da = -G' delta, is integrated alongside as a check (L9). Their f(a) is a table we
    do not have; this rebuilds it by their recipe. Starts on the growing mode with frozen coefficients at a0.
    Returns (g_eff(a) = g (1 + f), table dict)."""
    if bg.cuts:
        raise ValueError("C_BC: constant nu only")

    def coef(x):
        a = np.exp(x)
        L, g, nu = float(bg.dlne(a)), float(bg.g(a)), float(bg.nu(a))
        om = float(bg.om_a(a)) * g
        aom = om * (-3 - 2 * g * nu * L - 2 * L)          # a dOm~/da
        return L, g, nu, om, 0.5 * (16 - 9 * om), 1.5 * (8 - 11 * om + 3 * om**2 - aom)

    def rhs(x, y):
        L, g, nu, om, c2, c1 = coef(x)
        d, d1, d2, yg = y
        d3 = 3 * d2 - 2 * d1 - c2 * (d2 - d1) - c1 * d1
        return [d1, d2, d3, 2 * g * g * nu * L * d]       # yg = delta G / G0: d yg/dx = -(dg/dx) delta

    def dg_over_g(x, d, d1, d2):
        L, g, nu, om, _, _ = coef(x)
        return (d2 + (2 + L) * d1) / (1.5 * om) - d

    x0 = np.log(a0)
    _, _, _, _, c2, c1 = coef(x0)
    p = max(np.roots([1, c2 - 3, 2 - c2 + c1, 0]).real)  # delta = a^p: p^3 = (3 - c2) p^2 + (c2 - 2 - c1) p
    y0 = [a0**p, p * a0**p, p * p * a0**p, 0.0]
    y0[3] = float(bg.g(a0)) * dg_over_g(x0, *y0[:3])
    xs = np.linspace(x0, 0.0, n)
    r = solve_ivp(rhs, (x0, 0.0), y0, method="DOP853", rtol=1e-12, atol=1e-30, t_eval=xs)
    d, d1, d2, yg = r.y
    f23 = np.array([dg_over_g(x, *v) for x, v in zip(xs, zip(d, d1, d2))]) / d
    f24 = yg / np.array([float(bg.g(np.exp(x))) for x in xs]) / d
    from scipy.interpolate import CubicSpline
    fs = CubicSpline(xs, f23)

    def g_eff(a):
        x = np.clip(np.log(np.asarray(a, float)), x0, 0.0)
        return bg.g(np.exp(x)) * (1 + fs(x))
    return g_eff, dict(x=xs, delta=d, f_eq23=f23, f_eq24=f24)


@dataclass
class Growth:
    z: np.ndarray
    D: np.ndarray        # delta(z) / delta(a_init) * a_init: same initial amplitude for every reading
    f_delta: np.ndarray
    f_theta: np.ndarray
    D0: float            # D at z = 0

    def sigma8(self, s8_today=None, s8_twin_today=None, twin_D0=None):
        """sigma8(z): fixed today (s8_today), or fixed primordial amplitude (twin's sigma8 today and D0)."""
        if s8_today is not None:
            return s8_today * self.D / self.D0
        return s8_twin_today * self.D / twin_D0


def solve(bg, reading, z, start=None):
    """Growth of `reading` on background `bg` at redshifts z, from the growing mode at A_INIT, or from
    start = (a0, f_delta0): delta = a0, theta = -(f_delta0 + sB psi) a0 (e.g. an N-body run's initial conditions)."""
    sB, sD = READINGS[reading]
    if reading != "C" and bg.g(0.5) != 1.0:
        raise ValueError("readings A, B1, B2 need g = 1")
    z = np.atleast_1d(np.asarray(z, float))
    xa = np.log(A_INIT)

    def rhs(x, y, lo, hi):
        a = np.exp(x)
        ps = float(bg.psi(np.exp(np.clip(x, lo + 1e-9, hi - 1e-9))))   # psi on this segment's side of a switch
        d, th = y
        return [-th - sB * ps * d,
                -(2 + float(bg.dlne(a)) + sD * max(ps, 0.0)) * th - 1.5 * float(bg.om_a(a)) * float(bg.g(a)) * d]

    # growing mode with frozen coefficients at a_init: q (q + 2 + L + (sD - sB) psi) = 3/2 Om g, theta = -q delta
    a0 = A_INIT
    ps0, L0, S0 = float(bg.psi(a0)), float(bg.dlne(a0)), 1.5 * float(bg.om_a(a0)) * float(bg.g(a0))
    b = 2 + L0 + sD * max(ps0, 0.0) - sB * ps0
    q = (-b + np.sqrt(b * b + 4 * S0)) / 2
    y = np.array([a0, -q * a0])
    if start is not None:
        a0, fd0 = start
        xa = np.log(a0)
        y = np.array([a0, -(fd0 + sB * float(bg.psi(a0))) * a0])
    edges = [xa, *sorted(np.log(c) for c in bg.cuts if np.exp(xa) < c < 1), 0.0]
    xz = np.log(1 / (1 + z))
    D, th = np.empty_like(z), np.empty_like(z)
    for lo, hi in zip(edges[:-1], edges[1:]):
        r = solve_ivp(rhs, (lo, hi), y, args=(lo, hi), method="DOP853", rtol=1e-11, atol=1e-16, dense_output=True)
        sel = (xz >= lo) & ((xz < hi) | (hi == 0.0))
        if sel.any():
            D[sel], th[sel] = r.sol(xz[sel])
        y = r.y[:, -1]
    D0 = y[0]
    ps = np.asarray(bg.psi(np.exp(xz)) * np.ones_like(z), float)
    f_theta = -th / D
    return Growth(z, D, f_theta - sB * ps, f_theta, D0)


def lensing_amplitude(bg, s8z_fn, zs=1.0, n=400):
    """sqrt of the linear convergence power for sources at zs with the P(k) shape ignored (Limber):
    int dchi [Om0 m g / a * chi (chi_s - chi) / chi_s]^2 / chi^2 sigma8(z)^2. Only ratios are meaningful."""
    zz = np.linspace(1e-4, zs, n)
    a = 1 / (1 + zz)
    ez = bg.e(a)
    chi = np.concatenate([[0], np.cumsum(0.5 * (1 / ez[1:] + 1 / ez[:-1]) * np.diff(zz))]) + zz[0] / ez[0]
    chis = chi[-1]
    w = bg.om0 * bg.m(a) * bg.g(a) / a * (chis - chi) / chis
    integrand = w**2 * s8z_fn(zz) ** 2 / ez
    return float(np.sqrt(np.trapezoid(integrand, zz)))
