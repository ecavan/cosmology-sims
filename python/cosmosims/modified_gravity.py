"""Scale-dependent modified gravity without screening: G_eff(k, a) / G in the particle mesh (Gravity(..., mg=...)).

    ("yukawa", beta, mu): 1 + beta (a mu)^2 / (k^2 + (a mu)^2), mu the physical mass in h/Mpc. The Fourier transform of
        the MOG weak-field potential (Moffat & Rahvar 2013, eq. 32; beta = alpha).
    ("fr", m):            1 + (1/3) k^2 / (k^2 + a^2 m^2), the linear f(R)-type form.
"""
from __future__ import annotations

from . import _core


def linear_growth(cosmo, mg: tuple, k, a_init: float, a: float):
    """D(k, a) / D(k, a_init) from the growth ODE with G_eff(k, a), starting on the GR growing mode."""
    return _core.mg_linear_growth(cosmo.omega_m, mg[0], [float(x) for x in k], a_init, a, *mg[1:])
