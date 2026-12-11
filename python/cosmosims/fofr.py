"""Hu-Sawicki f(R) gravity (n = 1) with chameleon screening in the particle
mesh. f_R is solved on the force mesh at every force calculation (Newton steps with Jacobi-preconditioned CG,
warm-started), and the force uses lap(phi~) = 2 Om H0^2 delta - (a^3 / 6) delta_R (Oyaizu 2008)."""
from __future__ import annotations

from .gravity import Gravity


class FofRGravity(Gravity):
    """Gravity in Hu-Sawicki f(R), n = 1, |f_R0| = fr0 (e.g. 1e-5 for 'F5')."""

    def __init__(self, cosmo, fr0: float, **kw):
        super().__init__(cosmo, **kw)
        if not fr0 > 0:
            raise ValueError("fr0 is |f_R0| > 0")
        self.fr0 = fr0

    def _attach(self, pm, compute: bool = True):
        super()._attach(pm, compute)
        pm.set_hu_sawicki(self.fr0, compute)

    @classmethod
    def _from_settings(cls, cosmo, st, kw):
        return cls(cosmo, st["fofr"]["fr0"], **kw)

    @property
    def settings(self) -> dict:
        return {**super().settings, "fofr": {"model": "hu-sawicki n=1", "fr0": self.fr0}}

    def solver_stats(self):
        """Per force calculation: (a, Newton steps, CG iterations, residual, max |f_R| / |f_R background|)."""
        return self.pm.fofr_stats()
