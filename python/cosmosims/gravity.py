"""Particle-mesh gravity in a periodic box (flat LCDM, Zel'dovich start)."""
from __future__ import annotations

import math
import os

import numpy as np

from . import _core, memory
from .spectrum import PowerSpectrum, power_spectrum


def _core_mg(mg, cosmo):
    """(kind, p1, p2) for _core from the public mg tuple."""
    if mg[0] == "hs":
        return ("hs_linear", float(mg[1]), cosmo.omega_m)
    return (mg[0], *map(float, mg[1:]))


class Gravity:
    """n^3 particles in a box of side `box` Mpc/h, force mesh n^3, started with the Zel'dovich approximation at
    a_init from a Gaussian linear field (seed) with the Cosmology's spectrum.

    steps: number of kick-drift-kick steps from a_init to a = 1, uniform in ln a (a run ending earlier takes its
    share, as the `pm` command does). deconv: 0, 1, 2 = power of the TSC window divided out of the force (2 is the default
    of the validated runs); 3 = the exact linear response of deposit + interpolation (best large-scale growth). smooth: optional Gaussian filter (Mpc/h) on the linear field.
    lpt: 1 = Zel'dovich start (default; the validated runs), 2 = second-order LPT start.
    mg: modified gravity in the Poisson equation, G_eff(k, a) / G, no screening: None (GR), ("yukawa", beta, mu):
        1 + beta (a mu)^2 / (k^2 + (a mu)^2) with mu the physical mass in h/Mpc (MOG weak field: beta = alpha), or
        ("fr", m): 1 + (1/3) k^2 / (k^2 + a^2 m^2), or ("hs", fr0): the same form with the scale-factor-dependent mass
        of linearised Hu-Sawicki f(R) (n = 1), m^2(a) = R(a) / (6 |f_R(a)|). See docs/modified_gravity.md (B4.1, B4.3, B4.4).
    """

    def __init__(self, cosmo, n: int = 128, box: float = 256.0, seed: int = 1, a_init: float = 0.02,
                 steps: int = 200, deconv: int = 2, smooth: float = 0.0, threads: int | None = None,
                 lpt: int = 1, mg: tuple | None = None):
        cosmo.require_lcdm()
        if n & (n - 1):
            raise ValueError("n must be a power of two")
        self.cosmo, self.n, self.box, self.seed = cosmo, n, float(box), seed
        self.a_init, self.steps, self.deconv, self.smooth, self.lpt = a_init, steps, deconv, smooth, lpt
        self.threads = threads or os.cpu_count()
        if cosmo.pk_table is not None:
            self.delta0 = _core.linear_field_table(n, self.box, seed, list(cosmo.pk_table[0]), list(cosmo.pk_table[1]),
                                                   smooth, self.threads)
        else:
            self.delta0 = _core.linear_field(n, self.box, seed, smooth, cosmo.omega_m, cosmo.omega_b, cosmo.h, cosmo.ns,
                                             cosmo.sigma8, self.threads)
        if mg is not None and mg[0] not in ("yukawa", "fr", "hs"):
            raise ValueError("mg must be None, ('yukawa', beta, mu), ('fr', m) or ('hs', fr0)")
        self.mg = tuple(mg) if mg is not None else None
        self._pm = None
        self._done = 0

    @property
    def settings(self) -> dict:
        return {"kind": "gravity", "n": self.n, "box": self.box, "seed": self.seed, "a_init": self.a_init,
                "steps": self.steps, "deconv": self.deconv, "smooth": self.smooth, "lpt": self.lpt, "mg": self.mg, "a": self.a,
                "cosmology": self.cosmo.to_dict()}

    @property
    def pm(self) -> "_core.Pm":
        if self._pm is None:
            memory.check("gravity", self.n)
            self._pm = _core.Pm(self.delta0, self.box, self.cosmo.omega_m, self.a_init, self.threads, self.deconv, self.lpt)
            if self.mg is not None:
                self._pm.set_mod_gravity(*_core_mg(self.mg, self.cosmo))
            if self.mg is not None:
                self._pm.set_mod_gravity(*_core_mg(self.mg, self.cosmo))
        return self._pm

    @property
    def a(self) -> float:
        return self._pm.a if self._pm is not None else self.a_init

    @property
    def z(self) -> float:
        return 1 / self.a - 1

    def run_to(self, z: float = 0.0, a: float | None = None):
        """Advance to redshift z (or scale factor a). Returns self."""
        a = a if a is not None else 1 / (1 + z)
        pm = self.pm
        if a <= pm.a:
            return self
        span = math.log(1 / self.a_init)
        target = max(round(self.steps * math.log(a / self.a_init) / span), self._done + 1)
        r = (a / pm.a) ** (1 / (target - self._done))
        for i in range(self._done, target):
            pm.step_to(a if i + 1 == target else pm.a * r)
        self._done = target
        return self

    def positions(self) -> np.ndarray:
        return self.pm.positions()

    def density(self, n: int | None = None, r_s: float = 0.0) -> np.ndarray:
        """1 + delta on an n^3 grid (TSC deposit), optionally Gaussian-filtered with radius r_s Mpc/h."""
        return self.pm.density(n or self.n, r_s)

    def power_spectrum(self) -> PowerSpectrum:
        """P(k) of the particles: TSC deposit on the n^3 grid with the window divided out."""
        k, p, m = power_spectrum(self.pm.deposit(self.n, 3), self.box, order=3, threads=self.threads)
        return PowerSpectrum(k, p, m, self.z, self.cosmo)

    def plot_slice(self, ax=None, path=None, r_s: float = 1.0, title: str | None = None):
        from .plotting import plot_slice
        return plot_slice(self.density(self.n, r_s), self.box, ax=ax, log=True, cmap="magma",
                          title=title or f"log10(1 + delta), z = {self.z:.2f}", path=path)

    def particle_mass(self) -> float:
        """Particle mass in M_sun/h (Omega_m rho_crit box^3 / n^3)."""
        from .constants import RHO_CRIT
        return self.cosmo.omega_m * RHO_CRIT * self.box**3 / self.n**3

    def save_gadget(self, path):
        """Gadget-2 snapshot (format 1; kpc/h, km/s with u = v / sqrt(a), 1e10 M_sun/h; IDs 1..n^3 in grid order)."""
        self.pm.write_gadget(str(path), self.particle_mass() / 1e10, self.cosmo.h)
        return path

    def save(self, path):
        from .io import save
        return save(path, {"positions": self.positions(), "momenta": self.pm.momenta()}, self.settings)
