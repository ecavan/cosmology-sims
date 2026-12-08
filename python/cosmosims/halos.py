"""Friends-of-friends haloes (Davis et al. 1985) on particle positions: exact membership (test B2.1).
Mass-function predictions (Sheth & Tormen 1999, Watson et al. 2013) are in cosmosims.experimental.halos; the measured
mass function of PM runs exceeds Sheth-Tormen at high mass (see docs/halos.md and STATUS.md, B2.2)."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from . import _core
from .constants import RHO_CRIT


@dataclass
class Halos:
    """FoF groups with at least `min_members` particles: member counts, masses (M_sun/h) and centres of mass."""
    members: np.ndarray
    mass: np.ndarray
    centre: np.ndarray
    particle_mass: float
    box: float
    labels: np.ndarray

    def mass_function(self, bins):
        """dn/dlnM [(Mpc/h)^-3] and Poisson error in mass bins (edges in M_sun/h); also counts."""
        c, _ = np.histogram(self.mass, bins)
        dln = np.diff(np.log(bins))
        v = self.box**3
        return c / v / dln, np.sqrt(c) / v / dln, c


def find_halos(positions, box: float, b: float = 0.2, min_members: int = 20, omega_m: float = 0.315) -> Halos:
    """FoF with linking length b x mean interparticle spacing."""
    x = np.ascontiguousarray(positions, dtype=np.float32)
    n = len(x)
    labels, sizes = _core.fof(x, float(box), b * box / n ** (1 / 3))
    sizes = np.asarray(sizes)
    keep = np.flatnonzero(sizes >= min_members)
    mp = omega_m * RHO_CRIT * box**3 / n
    # periodic centre of mass: mean of the offsets from the group's first particle, wrapped
    first = np.full(len(sizes), -1)
    idx = np.arange(n)
    first[labels[::-1]] = idx[::-1]
    off = x - x[first[labels]]
    off -= box * np.round(off / box)
    cen = (x[first] + np.stack([np.bincount(labels, off[:, k], len(sizes)) for k in range(3)], 1) / sizes[:, None]) % box
    return Halos(sizes[keep], sizes[keep] * mp, cen[keep], mp, float(box), labels)
