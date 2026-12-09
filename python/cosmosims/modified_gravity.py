"""Scale-dependent modified gravity without screening: G_eff(k, a) / G in the particle mesh (Gravity(..., mg=...)).

    ("yukawa", beta, mu): 1 + beta (a mu)^2 / (k^2 + (a mu)^2), mu the physical mass in h/Mpc: a generic Yukawa fifth
        force with user-chosen strength beta and range 1/mu. Not MOG cosmology (docs/modified_gravity.md).
    ("fr", m):            1 + (1/3) k^2 / (k^2 + a^2 m^2), the linear f(R)-type form.
    ("hs", fr0):          the same with the background scalaron mass of Hu-Sawicki f(R), n = 1:
                          m^2(a) = R(a) / (6 |f_R(a)|), R(a) = 3 H0^2 (Om a^-3 + 4 (1 - Om)), f_R(a) = f_R0 (R0 / R(a))^2.
"""
from __future__ import annotations

from . import _core


def linear_growth(cosmo, mg: tuple, k, a_init: float, a: float):
    """D(k, a) / D(k, a_init) from the growth ODE with G_eff(k, a), starting on the GR growing mode."""
    from .gravity import _core_mg
    kind, *p = _core_mg(mg, cosmo)
    return _core.mg_linear_growth(cosmo.omega_m, kind, [float(x) for x in k], a_init, a, *p)


def g_eff(cosmo, mg: tuple, k, a: float):
    """G_eff(k, a) / G for the mg tuple (k in h/Mpc, comoving)."""
    import numpy as np
    k = np.atleast_1d(np.asarray(k, float))
    if mg[0] == "yukawa":
        beta, mu = mg[1], mg[2]
        return 1 + beta * (a * mu) ** 2 / (k**2 + (a * mu) ** 2)
    if mg[0] == "fr":
        m = mg[1]
        return 1 + k**2 / (3 * (k**2 + a * a * m * m))
    if mg[0] == "hs":
        h0 = 1 / 2997.92458
        om = cosmo.omega_m
        r = 3 * h0**2 * (om / a**3 + 4 * (1 - om)); r0 = 3 * h0**2 * (om + 4 * (1 - om))
        fr = mg[1] * (r0 / r) ** 2
        return 1 + k**2 / (3 * (k**2 + a * a * r / (6 * fr)))
    raise ValueError(mg)
