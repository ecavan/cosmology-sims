"""Normal-branch DGP with Vainshtein screening, solved on the force mesh (Winther et al. 2015, eqs. 15-17)."""
from __future__ import annotations

from .gravity import Gravity


class NDGPGravity(Gravity):
    """Gravity in nDGP with crossover scale rc_h0 = r_c H0 (e.g. 1 or 5)."""
    _mem_kind = "ndgp"

    def __init__(self, cosmo, rc_h0: float, **kw):
        super().__init__(cosmo, **kw)
        if not rc_h0 > 0:
            raise ValueError("rc_h0 must be > 0")
        self.rc_h0 = rc_h0

    def _attach(self, pm, compute: bool = True):
        super()._attach(pm, compute)
        pm.set_ndgp(self.rc_h0, compute)

    @classmethod
    def _from_settings(cls, cosmo, st, kw):
        return cls(cosmo, st["ndgp"]["rc_h0"], **kw)

    @property
    def settings(self) -> dict:
        return {**super().settings, "ndgp": {"rc_h0": self.rc_h0}}

    def solver_stats(self):
        """Per force calculation: (a, Newton steps, Krylov iterations, residual)."""
        return self.pm.ndgp_stats()
