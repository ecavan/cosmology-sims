"""Global cosmic strings: a complex scalar with V = (lambda/4)(|phi|^2 - eta^2)^2 on a periodic lattice."""
from __future__ import annotations

import os

import numpy as np

from . import _core


class Strings:
    """phi'' + damping phi' = lap phi - (lambda/2)(|phi|^2 - eta^2) phi on an n^3 periodic lattice of spacing dx.
    Started from Gaussian noise (rms amp per component): the Kibble mechanism makes a string network.
    `strings()` lists pierced plaquettes (normal axis, x, y, z, winding); `length()` is the string length."""

    def __init__(self, n: int, dx: float = 0.5, lam: float = 2.0, eta: float = 1.0, amp: float = 0.1, seed: int = 1,
                 threads: int | None = None):
        self.n, self.dx = n, dx
        self._core = _core.Strings(n, dx, lam, eta, amp, seed, threads or os.cpu_count())
        self.t = 0.0

    def evolve(self, t: float, dt: float | None = None, damping: float = 0.0):
        """Advance by time t (dt default 0.2 dx). Returns self."""
        dt = dt or 0.2 * self.dx
        steps = max(1, round(t / dt))
        self._core.step(t / steps, damping, steps)
        self.t += t
        return self

    def strings(self) -> np.ndarray:
        return self._core.strings()

    def length(self) -> float:
        """Total string length: pierced plaquettes x dx."""
        return len(self.strings()) * self.dx

    @property
    def modulus(self) -> np.ndarray:
        return self._core.modulus()

    @property
    def phase(self) -> np.ndarray:
        return self._core.phase()

    @staticmethod
    def profile(m: float = 1.0, r_max: float = 8.0):
        """(r, f) of a straight static string, |phi| = eta f(r), m^2 = lambda eta^2 / 2."""
        r, f = _core.string_profile(m, r_max, 8000)
        return np.array(r), np.array(f)
