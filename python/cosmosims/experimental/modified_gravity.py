"""EXPERIMENTAL (failed B4.2, see STATUS.md): scale-dependent modified gravity in the particle mesh, no screening.

    G_eff(k, a) / G = 1 + beta (a mu)^2 / (k^2 + (a mu)^2)     kind "yukawa", mu = physical mass in h/Mpc
                      1 + (1/3) k^2 / (k^2 + a^2 m^2)          kind "fr"
The Yukawa form is the Fourier transform of the MOG weak-field potential (Moffat & Rahvar 2013, eq. 32; beta = alpha;
their fit alpha = 8.89 +- 0.34, mu = 0.042 +- 0.004 kpc^-1). beta = 0 is bitwise GR (B4.1, PASS). The linear-growth
check B4.2 missed its 2 % mark (Yukawa 2.2 %, f(R) 3.7 %; GR control 1.85 %); at sigma8 / 10 all three are within
1.25-1.46 %, so the excess is mode coupling at the test amplitude plus the PM's own ~1 % large-scale growth deficit.
"""
from __future__ import annotations

from .. import _core
from ..gravity import Gravity


class ModifiedGravity(Gravity):
    """Gravity with G_eff(k, a): mg = ("yukawa", beta, mu) or ("fr", m)."""

    def __init__(self, cosmo, mg: tuple, **kw):
        super().__init__(cosmo, **kw)
        if mg[0] not in ("yukawa", "fr"):
            raise ValueError("mg must be ('yukawa', beta, mu) or ('fr', m)")
        self.mg = tuple(mg)

    @property
    def pm(self):
        new = self._pm is None
        pm = super().pm
        if new:
            pm.set_mod_gravity(self.mg[0], *self.mg[1:])
        return pm


def linear_growth(cosmo, mg: tuple, k, a_init: float, a: float):
    """D(k, a) / D(k, a_init) from the growth ODE with G_eff(k, a), starting on the GR growing mode."""
    return _core.mg_linear_growth(cosmo.omega_m, mg[0], [float(x) for x in k], a_init, a, *mg[1:])
