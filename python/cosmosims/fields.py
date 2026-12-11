"""Scalar fields: the symmetron on the particle-mesh density, and a noisy phi^4 lattice."""
from __future__ import annotations

import os

import numpy as np

from . import _core, memory
from .constants import default_threads


class Symmetron:
    """The symmetron field chi = phi / phi_0 on the evolving particle-mesh density of a Gravity setup (the field does
    not act on the matter):

        chi'' + 2 Hc chi' = lap chi - a^2 mu^2 [eps(x, a) chi + chi^3],  mu^2 = 1 / (2 L_C^2),
        eps = clamp((a_*/a)^3 (1 + delta) - 1, -1, cap),  a_* = 1 / (1 + z_star)

    1 + delta is the PM density on an n^3 lattice, Gaussian-filtered with radius `smooth` Mpc/h. The particles are
    run again from the Gravity setup's initial conditions (same field, seed, steps), side by side with the field,
    with `steps` PM steps uniform in ln a from a_init to the final redshift z_end (default: the first run_to's z).
    Needs box / n <= 0.75 L_C. Same numbers as the `symm --density pm` command.
    """

    def __init__(self, sim, L_C: float = 1.0, z_star: float = -0.3, n: int | None = None, smooth: float = 0.5,
                 z_end: float | None = None, cap: float = 30.0, refresh: int = 4, amp: float = 1e-4, noise: int = 0,
                 steps: int | None = None):
        self.sim, self.L_C, self.z_star = sim, L_C, z_star
        self.n = n or sim.n
        self.smooth, self.z_end, self.cap, self.refresh, self.amp, self.noise = smooth, z_end, cap, refresh, amp, noise
        self.steps = steps or sim.steps
        if sim.box / self.n > 0.75 * L_C:
            raise ValueError(f"lattice too coarse: box / n = {sim.box / self.n} > 0.75 L_C; raise n or L_C")
        if getattr(sim, 'lpt', 1) != 1:
            raise ValueError('Symmetron reruns the particles from a Zel\'dovich start; use a Gravity setup with lpt=1')
        self._core = None

    @property
    def settings(self) -> dict:
        return {"kind": "symmetron", "L_C": self.L_C, "z_star": self.z_star, "n": self.n, "smooth": self.smooth,
                "z_end": self.z_end, "cap": self.cap, "refresh": self.refresh, "amp": self.amp, "noise": self.noise,
                "steps": self.steps, "a": self.a, "gravity": self.sim.settings}

    @property
    def a(self) -> float:
        return self._core.a if self._core is not None else float("nan")

    def run_to(self, z: float):
        """Evolve to redshift z (must not be later than z_end). Returns self."""
        if self._core is None:
            if self.z_end is None:
                self.z_end = z
            memory.check("symmetron", self.n, self.sim.n)
            s = self.sim
            if s.cosmo.pm_background() is not None or s.mg is not None:
                raise ValueError("the symmetron runs on flat LCDM GR gravity")
            self._core = _core.SymmetronPm(s.delta0, s.box, self.n, self.L_C, self.z_star, self.z_end, self.smooth,
                                           om=s.cosmo.omega_m, pmsteps=self.steps, pm_a_init=s.a_init,
                                           deconv=s.deconv, cap=self.cap, refresh=self.refresh, amp=self.amp,
                                           lseed=s.seed, noise=self.noise, threads=s.threads)
        if z < self.z_end - 1e-12:
            raise ValueError(f"z = {z} is after z_end = {self.z_end}; set z_end when constructing")
        self._core.run_to(z)
        return self

    @property
    def z(self) -> float:
        return 1 / self.a - 1

    def chi(self) -> np.ndarray:
        return self._core.chi()

    def eps(self) -> np.ndarray:
        return self._core.eps()

    def measure(self, deep: float = 0.1) -> dict:
        """Broken fraction, pieces, walls, domains and A/V (condensed wall links x dx^2 / box^3), as symm's CSV."""
        return self._core.measure(deep)

    def plot_slice(self, walls: bool = True, ax=None, path=None):
        from .plotting import plot_slice, plot_walls
        if walls:
            return plot_walls(self.chi(), self.eps(), self.sim.box, ax=ax, title=f"chi, z = {self.z:.2f}", path=path)
        return plot_slice(self.chi(), self.sim.box, ax=ax, cmap="RdBu_r", title=f"chi, z = {self.z:.2f}", path=path)

    def save(self, path):
        from .io import save
        return save(path, {"chi": self.chi(), "eps": self.eps()}, {**self.settings, "measure": self.measure()})


class Lattice:
    """Overdamped phi^4 with noise on a periodic n^3 lattice (spacing 1):
    d phi / dt = lap phi - eps(x) phi - phi^3 + noise, <noise noise> = 2 temp. Threads do not change the result."""

    def __init__(self, n: int, dt: float = 0.1, temp: float = 0.0, seed: int = 1, threads: int | None = None):
        self.n = n
        self._core = _core.Lattice(n, dt, temp, seed, threads or default_threads())

    def step(self, eps, steps: int = 1):
        e = np.broadcast_to(np.asarray(eps, dtype=float), (self.n,) * 3)
        self._core.step(np.ascontiguousarray(e).ravel(), steps)
        return self

    @property
    def phi(self) -> np.ndarray:
        return self._core.phi()

    @staticmethod
    def landscape(n: int, ell: float, seed: int = 1) -> np.ndarray:
        """Smooth Gaussian random field, zero mean, unit variance, correlation length ell sites."""
        return _core.landscape(n, ell, seed)

    @staticmethod
    def measure(g, phi, eps, deep: float = 0.1) -> dict:
        return _core.measure(np.ascontiguousarray(g, float), np.ascontiguousarray(phi, float),
                             np.ascontiguousarray(eps, float), deep)
