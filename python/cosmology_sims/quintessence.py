"""Quintessence: a scalar field with potential V(phi) as the dark energy.

    cosmo = cs.Cosmology(omega_m=0.3, V=lambda p: np.exp(-0.7 * p), dV=lambda p: -0.7 * np.exp(-0.7 * p), phi_i=0.0)
    cosmo.E(z), cosmo.quintessence.w(a)

Units M_pl = H0 = 1, no radiation. V is rescaled so that E(a = 1) = 1; a constant V gives LCDM.
The field starts at a = 1e-4 with phi = phi_i and phi' = dphi_i.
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
