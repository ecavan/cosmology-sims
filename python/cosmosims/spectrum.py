"""Power spectra of density grids."""
from __future__ import annotations

import os
from dataclasses import dataclass

import numpy as np

from . import _core


def power_spectrum(grid, box: float, order: int = 0, threads: int | None = None):
    """(k [h/Mpc], P [(Mpc/h)^3], modes) of a cubic grid (1 + delta or delta; the mean is removed), shells one
    fundamental wide. order = 1, 2, 3 divides out the NGP / CIC / TSC assignment window."""
    k, p, m = _core.power_spectrum(np.ascontiguousarray(grid, dtype=float), float(box), order, threads or os.cpu_count())
    return np.array(k), np.array(p), np.array(m)


@dataclass
class PowerSpectrum:
    k: np.ndarray
    P: np.ndarray
    modes: np.ndarray
    z: float
    cosmo: object = None

    def linear(self):
        """Linear theory at this redshift on the same k."""
        return self.cosmo.linear_pk(self.k, self.z)

    def plot(self, vs: str | None = "linear", ax=None, path=None):
        from .plotting import plot_spectrum
        return plot_spectrum(self, vs=vs, ax=ax, path=path)
