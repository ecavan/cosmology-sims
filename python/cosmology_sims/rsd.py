"""Redshift-space power spectrum multipoles from a snapshot, plane-parallel (distant observer along one axis).

    r = cs.rsd_multipoles(sim, los=2)        # r.k, r.P0, r.P2, r.P_real, r.modes; r.kaiser(f)

Each particle moves along the line of sight by its peculiar velocity over aH: s = x + v_los / (a H) = x + p_los / (a^2 H)
(p = a^2 dx/dt, the code's momentum; H in h/Mpc). Real- and redshift-space densities use the same cloud-in-cell deposit
on an n^3 grid (window divided out). Multipoles per shell (one fundamental wide):
    P_l(k) = (2 l + 1) < |delta_s(k)|^2 L_l(mu) >,  mu = k_los / k,
and `kaiser(f)` returns the linear prediction (Kaiser 1987) averaged over the same Fourier modes:
    P_s(k, mu) = (1 + f mu^2)^2 P_real(k)  ->  P0 / P_real, P2 / P_real.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


def _cic(pos, box, n):
    g = np.zeros((n, n, n))
    u = pos / box * n
    i0 = np.floor(u).astype(np.int64)
    d = u - i0
    for ox in (0, 1):
        wx = d[:, 0] if ox else 1 - d[:, 0]
        for oy in (0, 1):
            wy = d[:, 1] if oy else 1 - d[:, 1]
            for oz in (0, 1):
                wz = d[:, 2] if oz else 1 - d[:, 2]
                np.add.at(g, ((i0[:, 0] + ox) % n, (i0[:, 1] + oy) % n, (i0[:, 2] + oz) % n), wx * wy * wz)
    return g / g.mean() - 1


@dataclass
class Multipoles:
    k: np.ndarray
    P0: np.ndarray
    P2: np.ndarray
    P_real: np.ndarray
    modes: np.ndarray
    _mu2: list          # per shell: mu^2 of each mode
    _pr: list           # per shell: |delta_real|^2 of each mode

    def kaiser(self, f: float):
        """(P0 / P_real, P2 / P_real) of linear theory, averaged over this grid's modes in each shell."""
        r0, r2 = [], []
        for m2, pr in zip(self._mu2, self._pr):
            ps = pr * (1 + f * m2) ** 2
            r0.append(ps.sum() / pr.sum())
            r2.append(5 * (ps * 0.5 * (3 * m2 - 1)).sum() / pr.sum())
        return np.array(r0), np.array(r2)

    @staticmethod
    def kaiser_continuum(f: float):
        return 1 + 2 * f / 3 + f * f / 5, 4 * f / 3 + 4 * f * f / 7


def rsd_multipoles(sim, los: int = 2, n: int | None = None, k_max: float | None = None) -> Multipoles:
    """P0, P2 in redshift space and P in real space of a Gravity run's particles (plane-parallel along axis `los`)."""
    n = n or sim.n
    box = sim.box
    pm = sim.pm
    x = np.asarray(pm.positions(), float)
    p = np.asarray(pm.momenta(), float)
    a = pm.a
    hub = (1 / 2997.92458) * _E(sim, a)
    s = x.copy()
    s[:, los] = (s[:, los] + p[:, los] / (a * a * hub)) % box
    dr, ds = _cic(x, box, n), _cic(s, box, n)
    kf = 2 * np.pi / box
    fq = np.fft.fftfreq(n, 1 / n)
    kx, ky, kz = np.meshgrid(fq, fq, fq, indexing="ij")
    km = np.sqrt(kx**2 + ky**2 + kz**2)
    kl = (kx, ky, kz)[los]
    w = (np.sinc(kx / n) * np.sinc(ky / n) * np.sinc(kz / n)) ** 2   # CIC window
    Fr = np.abs(np.fft.fftn(dr) / w) ** 2
    Fs = np.abs(np.fft.fftn(ds) / w) ** 2
    norm = box**3 / n**6
    sh = np.rint(km).astype(int).ravel()
    mu2 = np.where(km > 0, (kl / np.maximum(km, 1e-30)) ** 2, 0).ravel()
    Fr, Fs = Fr.ravel() * norm, Fs.ravel() * norm
    top = n // 2 if k_max is None else min(n // 2, int(k_max / kf) + 1)
    ks, P0, P2, Pr, M, MU, PR = [], [], [], [], [], [], []
    for b in range(1, top):
        sel = sh == b
        m2, fs_, fr = mu2[sel], Fs[sel], Fr[sel]
        ks.append(kf * km.ravel()[sel].mean())
        P0.append(fs_.mean())
        P2.append(5 * (fs_ * 0.5 * (3 * m2 - 1)).mean())
        Pr.append(fr.mean())
        M.append(sel.sum())
        MU.append(m2)
        PR.append(fr)
    return Multipoles(np.array(ks), np.array(P0), np.array(P2), np.array(Pr), np.array(M), MU, PR)


def _E(sim, a):
    bg = sim.cosmo.pm_background()
    if bg is None:
        om = sim.cosmo.omega_m
        return np.sqrt(om / a**3 + 1 - om)
    return bg[0](a)
