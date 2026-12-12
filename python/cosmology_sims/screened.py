"""Chameleon and dilaton fields on a density grid, quasi-static or dynamic.

  chameleon (Khoury & Weltman 2004): params (n, lam, kappa), dV_eff/dphi = -n lam phi^-(n+1) + kappa rho
  dilaton (Brax et al. 2010): params (vc, a2, s), dV_eff/dphi = s [-vc e^-dphi + (rho + 4 vc e^-dphi) a2 dphi]
  custom: params (phi, dV, dA), tables of V'(phi) and A'(phi); dV_eff/dphi = V' + A' rho
Lengths in units of dx; pass rho_bar to scale 1 + delta. See docs/custom_models.md.
"""
from __future__ import annotations

import os

import numpy as np

from . import _core
from .constants import default_threads


class ScreenedField:
    def __init__(self, n: int, dx: float, kind: str, params: tuple, threads: int | None = None):
        self.n, self.dx, self.kind = n, dx, kind
        if kind == "custom":
            phi, dv, da = (np.asarray(x, float).tolist() for x in params)
            self.params = None
            self._core = _core.ScreenedField.custom(n, dx, phi, dv, da, threads or default_threads())
        else:
            self.params = tuple(params)
            self._core = _core.ScreenedField(n, dx, kind, *self.params, threads or default_threads())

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
