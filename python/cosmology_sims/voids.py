"""Spherical-underdensity voids, following Padilla, Ceccarelli & Lambas 2005 (MNRAS 363, 977; arXiv:astro-ph/0508297),
Sec. 2.2 "Void finding algorithm":
  1. candidate centres; 2. the integrated density contrast Delta(<r) of spheres around each; 3. the void radius is the
  largest r with Delta(<r) < delta_v (they use -0.9); 4. spheres overlapping a larger void are removed.
Here the candidate centres are grid cells (theirs are random points): every cell of the (optionally smoothed) density
grid with delta below `seed_delta`, so the result is deterministic. Voids below r_min (default two cells) are dropped. Delta(<r) is summed over the cells whose centres lie
within r of the candidate; the radius is interpolated between cell shells in the equal-volume radius
r_eff = (3 N_cells / 4 pi)^(1/3) dx. Overlap: |c_i - c_j| < R_i + R_j (periodic) with a larger accepted void.

    voids = cs.find_voids(sim)                 # a Gravity run: its particle density on an n^3 grid
    voids = cs.find_voids(halos, n=128)        # FoF haloes (number density, nearest grid point)
    voids.R, voids.centre; voids.size_function(bins); voids.profile(grid)
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class Voids:
    centre: np.ndarray   # (N, 3) Mpc/h
    R: np.ndarray        # (N,) Mpc/h, largest first
    box: float
    delta_v: float

    def size_function(self, bins):
        """dn/dlnR [(h/Mpc)^3], its Poisson error and the counts, in radius bins (edges in Mpc/h)."""
        c, _ = np.histogram(self.R, bins)
        dln = np.diff(np.log(bins))
        v = self.box**3
        return c / v / dln, np.sqrt(c) / v / dln, c

    def profile(self, grid, r_over_R=np.linspace(0, 3, 31)):
        """Stacked 1 + delta in shells of r / R_v (edges r_over_R) around all voids, from a density grid of this box.
        Returns (bin centres, mean 1 + delta)."""
        n = grid.shape[0]
        dx = self.box / n
        rho = grid / grid.mean()
        s, w = np.zeros(len(r_over_R) - 1), np.zeros(len(r_over_R) - 1)
        for c, R in zip(self.centre, self.R):
            m = int(np.ceil(r_over_R[-1] * R / dx)) + 1
            ax = np.arange(-m, m + 1)
            ic = np.floor(c / dx).astype(int)
            off = (ic[:, None] + ax[None, :]) % n
            d = [((ic[j] + ax + 0.5) * dx - c[j]) for j in range(3)]
            r = np.sqrt(d[0][:, None, None] ** 2 + d[1][None, :, None] ** 2 + d[2][None, None, :] ** 2) / R
            sub = rho[np.ix_(off[0], off[1], off[2])]
            b = np.digitize(r.ravel(), r_over_R) - 1
            ok = (b >= 0) & (b < len(s))
            s += np.bincount(b[ok], sub.ravel()[ok], len(s))
            w += np.bincount(b[ok], minlength=len(s))
        return 0.5 * (r_over_R[1:] + r_over_R[:-1]), s / np.maximum(w, 1)


def _grid_from(source, n, r_s):
    from .halos import Halos
    if isinstance(source, np.ndarray):
        raise ValueError("pass a grid as find_voids(grid, box=...)")
    if isinstance(source, Halos):
        box = source.box
        n = n or 128
        idx = np.floor(np.asarray(source.centre) / box * n).astype(int) % n
        g = np.zeros((n, n, n))
        np.add.at(g, (idx[:, 0], idx[:, 1], idx[:, 2]), 1.0)
        g /= g.mean()
        if r_s:
            g = _smooth(g, box, r_s)
        return g, box
    n = n or source.n
    return source.density(n, r_s), source.box


def _smooth(g, box, r_s):
    n = g.shape[0]
    k = 2 * np.pi * np.fft.fftfreq(n, box / n)
    kz = 2 * np.pi * np.fft.rfftfreq(n, box / n)
    k2 = k[:, None, None] ** 2 + k[None, :, None] ** 2 + kz[None, None, :] ** 2
    return np.fft.irfftn(np.fft.rfftn(g) * np.exp(-0.5 * k2 * r_s**2), s=g.shape)


def find_voids(source, box: float | None = None, n: int | None = None, r_s: float = 0.0, delta_v: float = -0.9,
               seed_delta: float | None = None, r_max: float | None = None, r_min: float | None = None,
               chunk: int = 512) -> Voids:
    """Voids in a density grid (1 + delta, with box=), a Gravity run (density on an n^3 grid, TSC, Gaussian r_s), or
    Halos. delta_v: the integrated contrast that defines the void radius (Padilla et al. 2005: -0.9). seed_delta: the
    candidate centres are cells with delta below it (default delta_v). r_max: the largest radius searched
    (default box / 4). r_min: smaller voids are dropped before the overlap step (default two cells: smaller spheres
    are not resolved, and rim cells of a larger void otherwise give ~1-cell spheres beside it)."""
    if isinstance(source, np.ndarray):
        if box is None:
            raise ValueError("box= is needed with a grid")
        grid = source.astype(float)
        if r_s:
            grid = _smooth(grid, box, r_s)
    else:
        grid, box = _grid_from(source, n, r_s)
    ng = grid.shape[0]
    dx = box / ng
    rho = grid / grid.mean()
    seed_delta = delta_v if seed_delta is None else seed_delta
    cand = np.argwhere(rho - 1 < seed_delta)
    if len(cand) == 0:
        return Voids(np.zeros((0, 3)), np.zeros(0), box, delta_v)
    # candidates in order of density (lowest first): deterministic order
    cand = cand[np.lexsort((cand[:, 2], cand[:, 1], cand[:, 0], rho[tuple(cand.T)]))]
    m = int(np.ceil((r_max or box / 4) / dx))
    ax = np.arange(-m, m + 1)
    o = np.stack(np.meshgrid(ax, ax, ax, indexing="ij"), -1).reshape(-1, 3)
    d2 = (o**2).sum(1)
    keep = d2 <= m * m
    o, d2 = o[keep], d2[keep]
    srt = np.argsort(d2, kind="stable")
    o, d2 = o[srt], d2[srt]
    # cumulative counts at the end of each distinct distance (cell shells)
    ends = np.flatnonzero(np.r_[d2[1:] != d2[:-1], True])
    cnt = ends + 1
    r_eff = (3 * cnt / (4 * np.pi)) ** (1 / 3) * dx
    radii = np.zeros(len(cand))
    for i in range(0, len(cand), chunk):
        c = cand[i:i + chunk]
        idx = (c[:, None, :] + o[None, :, :]) % ng
        vals = rho[idx[..., 0], idx[..., 1], idx[..., 2]]
        cum = np.cumsum(vals, axis=1)[:, ends]
        dl = cum / cnt - 1
        below = dl < delta_v
        has = below.any(1)
        last = np.where(has, below.shape[1] - 1 - np.argmax(below[:, ::-1], axis=1), -1)
        for j in np.flatnonzero(has):
            l = last[j]
            if l + 1 < len(cnt):   # interpolate Delta(r_eff) to delta_v between shells l and l + 1
                a, b = dl[j, l], dl[j, l + 1]
                t = (delta_v - a) / (b - a) if b != a else 0.0
                radii[i + j] = r_eff[l] + t * (r_eff[l + 1] - r_eff[l])
            else:
                radii[i + j] = r_eff[l]
    ok = radii >= (2 * dx if r_min is None else r_min)
    cen = (cand[ok] + 0.5) * dx
    R = radii[ok]
    order = np.lexsort((cen[:, 2], cen[:, 1], cen[:, 0], -R))
    acc_c, acc_r = [], []
    for k in order:
        c, r = cen[k], R[k]
        if acc_c:
            d = np.abs(np.array(acc_c) - c)
            d = np.minimum(d, box - d)
            if np.any(np.sqrt((d**2).sum(1)) < np.array(acc_r) + r):
                continue
        acc_c.append(c)
        acc_r.append(r)
    return Voids(np.array(acc_c).reshape(-1, 3), np.array(acc_r), box, delta_v)
