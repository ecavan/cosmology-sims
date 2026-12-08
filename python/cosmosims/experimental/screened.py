"""EXPERIMENTAL (B5.3 failed, see STATUS.md): chameleon and dilaton fields on a density grid, e.g. the particle-mesh
density. Quasi-static (Newton-CG solve of lap phi = dV_eff/dphi) or dynamic (damped leapfrog).

  chameleon (Khoury & Weltman 2004, eqs. 7-8; coupling to first order): params (n, lam, kappa),
      dV_eff/dphi = -n lam phi^-(n+1) + kappa rho
  dilaton (Brax et al. 2010, eq. 31, dphi = phi - phi_0): params (vc, a2, s),
      dV_eff/dphi = s [-vc e^-dphi + (rho + 4 vc e^-dphi) a2 dphi]
Lengths in the units of dx (Mpc/h for a PM density); rho in the model's units: pass rho_bar to scale 1 + delta.
B5.1 (relaxation to phi_min within 1e-4) and B5.2 (Yukawa response within 1 %) pass; B5.3 (thin shell vs KW04 eq. 27
within 15 %) fails: the lattice solution agrees with the radial ODE but is ~0.62 x KW04's approximation at m_inf R = 1.2.
"""
from __future__ import annotations

import os

import numpy as np

from .. import _core


class ScreenedField:
    def __init__(self, n: int, dx: float, kind: str, params: tuple, threads: int | None = None):
        self.n, self.dx, self.kind, self.params = n, dx, kind, tuple(params)
        self._core = _core.ScreenedField(n, dx, kind, *self.params, threads or os.cpu_count())

    @classmethod
    def on_gravity(cls, sim, kind: str, params: tuple, n: int | None = None):
        """A field on the lattice of a Gravity run (box / n spacing, Mpc/h)."""
        n = n or sim.n
        return cls(n, sim.box / n, kind, params, sim.threads)

    def density_from(self, sim, rho_bar: float, r_s: float = 0.0):
        """rho = rho_bar (1 + delta) from a Gravity run's particles."""
        return rho_bar * sim.density(self.n, r_s)

    def phi_min(self, rho: float) -> float:
        return self._core.phi_min(rho)

    def mass(self, rho: float) -> float:
        return float(np.sqrt(self._core.mass2(rho)))

    def solve(self, rho, tol: float, max_newton: int = 50, start_at_min: bool = True):
        rho = np.ascontiguousarray(rho, dtype=float)
        if start_at_min:
            self._core.init_min(rho)
        return self._core.solve(rho, tol, max_newton)

    def step(self, rho, dt: float, damping: float, steps: int = 1):
        self._core.step(np.ascontiguousarray(rho, dtype=float), dt, damping, steps)
        return self

    @property
    def phi(self) -> np.ndarray:
        return self._core.phi()
