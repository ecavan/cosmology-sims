"""Quintessence: a minimally coupled scalar field phi with potential V(phi) as the dark energy, on a flat matter background.

    cosmo = cs.Cosmology(omega_m=0.3, V=lambda p: np.exp(-0.7 * p), dV=lambda p: -0.7 * np.exp(-0.7 * p), phi_i=0.0)
    cosmo.E(z), cosmo.quintessence.w(a)          # and Gravity, growth, workflows as for any E(a)

Units: reduced Planck mass M_pl = 1 and H0 = 1. With N = ln a and ' = d/dN (no radiation, as the simulations' background):
    3 H^2 = 3 Om a^-3 + H^2 phi'^2 / 2 + A V(phi)   ->  H^2 = (3 Om a^-3 + A V) / (3 - phi'^2 / 2)
    phi'' + (3 + dlnH/dN) phi' + A V'(phi) / H^2 = 0,   dlnH/dN = -(3 Om a^-3 + H^2 phi'^2) / (2 H^2)
    w = (H^2 phi'^2 / 2 - A V) / (H^2 phi'^2 / 2 + A V)
from a = 1e-4 with phi = phi_i, phi' = dphi_i (default 0: a thawing field frozen by Hubble friction). The amplitude A
multiplying your V is found so that E(a = 1) = 1 (flatness with today's Omega_m), so V's normalisation does not matter.
A constant V gives LCDM. Tests: STATUS.md E3.
"""
from __future__ import annotations

import numpy as np


class Quintessence:
    def __init__(self, V, dV, phi_i: float, omega_m: float, dphi_i: float = 0.0, a_i: float = 1e-4):
        from scipy.integrate import solve_ivp
        from scipy.optimize import brentq
        self.V, self.dV, self.om = V, dV, omega_m
        n0 = np.log(a_i)

        def run(A, dense=False):
            def rhs(n, y):
                phi, dphi = y
                rm = 3 * omega_m * np.exp(-3 * n)
                h2 = (rm + A * V(phi)) / (3 - 0.5 * dphi * dphi)
                dlnh = -(rm + h2 * dphi * dphi) / (2 * h2)
                return [dphi, -(3 + dlnh) * dphi - A * dV(phi) / h2]
            return solve_ivp(rhs, (n0, 0.0), [phi_i, dphi_i], method="DOP853", rtol=1e-12, atol=1e-14,
                             dense_output=dense)

        def e2_today(A):
            s = run(A)
            phi, dphi = s.y[:, -1]
            return (3 * omega_m + A * V(phi)) / (3 - 0.5 * dphi * dphi) - 1.0

        v0 = V(phi_i)
        if not v0 > 0:
            raise ValueError("V(phi_i) must be > 0")
        guess = 3 * (1 - omega_m) / v0
        lo, hi = 0.05 * guess, 50 * guess
        self.A = brentq(e2_today, lo, hi, xtol=1e-15, rtol=1e-15, maxiter=200)
        self._sol = run(self.A, dense=True)

    def _state(self, a):
        n = np.log(np.asarray(a, float))
        phi, dphi = self._sol.sol(n)
        rm = 3 * self.om * np.exp(-3 * n)
        h2 = (rm + self.A * self.V(phi)) / (3 - 0.5 * dphi * dphi)
        return phi, dphi, h2, rm

    def E(self, a):
        """H / H0 at scale factor a (a >= 1e-4)."""
        return np.sqrt(self._state(a)[2])

    def w(self, a):
        _, dphi, h2, _ = self._state(a)
        kin = 0.5 * h2 * dphi * dphi
        pot = self.A * self.V(self._state(a)[0])
        return (kin - pot) / (kin + pot)

    def omega_phi(self, a):
        phi, dphi, h2, rm = self._state(a)
        return 1 - rm / (3 * h2)
