"""f sigma8(z) likelihood: the Gold-2017 compilation (Nesseris, Pantazis & Perivolaropoulos 2017, PRD 96, 023542).

Each point is corrected for its fiducial cosmology as in that paper: V_i = fs8_i - ratio(z_i) fs8_model(z_i),
chi2 = V C^-1 V. Data and source notes: cosmology_sims/data/fsigma8_gold2017.csv.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np

TABLE = Path(__file__).resolve().parents[1] / "data" / "fsigma8_gold2017.csv"
WIGGLEZ = 1e-3 * np.array([[6.400, 2.570, 0.000], [2.570, 3.969, 2.540], [0.000, 2.540, 5.184]])


@lru_cache(maxsize=1)
def gold2017():
    """(z, fs8, inverse covariance, om_fid) of the 18 Gold-2017 points."""
    import csv
    rows = list(csv.DictReader(l for l in TABLE.read_text().splitlines() if not l.startswith("#")))
    d = {c: [r[c] for r in rows] for c in rows[0]}
    z, fs8, err, omf = (np.asarray(d[c], float) for c in ("z", "fs8", "err", "om_fid"))
    cov = np.diag(err**2)
    w = np.flatnonzero(np.char.startswith(np.asarray(d["survey"], str), "WiggleZ"))
    cov[np.ix_(w, w)] = WIGGLEZ
    return z, fs8, np.linalg.inv(cov), omf


def _hda(e_of_z, z, n=2001):
    """H(z) d_A(z) in units of c (H0 cancels): E(z) * int_0^z dz'/E / (1 + z)."""
    zz = np.linspace(0, z.max(), n)
    inv = 1 / np.asarray(e_of_z(zz), float)
    cum = np.concatenate([[0.0], np.cumsum(0.5 * (inv[1:] + inv[:-1]) * np.diff(zz))])
    return np.asarray(e_of_z(z), float) * np.interp(z, zz, cum) / (1 + z)


def growth_fs8(e_of_z, om0, sigma8, z, matter=None, g_eff=None, n=3000, decay_nu: float = 0.0):
    """f sigma8(z) for E(z), Omega_m0 and today's sigma8; optional matter(a) and scale-independent g_eff(a).

    D'' + (2 + dlnE/dlna) D' - 3/2 Om0 m(a) g_eff(a) / (a^3 E^2) D = 0 (' = d/dln a), from D = 1, D' = 1 at a = 1e-3.
    decay_nu != 0: homogeneous vacuum decay into matter (running vacuum, Gomez-Valent & Sola, Psi = 3 nu H): friction
    + 3 nu, source - (6 nu + 3 nu dlnE/dlna), starting from D' = 1 - 3 nu (the matter-era growing mode).
    """
    x = np.linspace(np.log(1e-3), 0.0, 2 * n + 1)        # nodes and midpoints of n RK4 steps
    a = np.exp(x)
    zg = 1 / a - 1
    e = np.asarray(e_of_z(zg), float)
    dlne = np.gradient(np.log(e), x, edge_order=2)
    m = 1.0 if matter is None else np.asarray(matter(a), float)
    g = 1.0 if g_eff is None else np.asarray(g_eff(a), float)
    s = 1.5 * om0 * m * g / (a**3 * e * e) * np.ones_like(a)
    fr = 2 + dlne
    y0, y1 = 1.0, 1.0                                      # D, dD/dlna on the matter-era growing mode (per a)
    if decay_nu != 0.0:
        fr = fr + 3 * decay_nu
        s = s - 6 * decay_nu - 3 * decay_nu * dlne
        y1 = 1.0 - 3 * decay_nu
    h = x[2] - x[0]
    ds, fs = [y0], [y1]
    for i in range(0, 2 * n, 2):
        f = lambda j, d, v: (v, -fr[j] * v + s[j] * d)
        k1 = f(i, y0, y1)
        k2 = f(i + 1, y0 + 0.5 * h * k1[0], y1 + 0.5 * h * k1[1])
        k3 = f(i + 1, y0 + 0.5 * h * k2[0], y1 + 0.5 * h * k2[1])
        k4 = f(i + 2, y0 + h * k3[0], y1 + h * k3[1])
        y0 += h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
        y1 += h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
        ds.append(y0); fs.append(y1)
    xs = x[::2]
    ds, fs = np.array(ds), np.array(fs)
    lz = np.log(1 / (1 + np.asarray(z, float)))
    return sigma8 * np.interp(lz, xs, fs) / ds[-1]           # f sigma8 = sigma8 dD/dlna / D(1)


def chi2_fs8(e_of_z, om0, sigma8, matter=None, g_eff=None, decay_nu: float = 0.0) -> float:
    z, fs8, icov, omf = gold2017()
    model = growth_fs8(e_of_z, om0, sigma8, z, matter, g_eff, decay_nu=decay_nu)
    fid = [lambda zz, o=o: np.sqrt(o * (1 + zz) ** 3 + 1 - o) for o in omf]
    ratio = _hda(e_of_z, z) / np.array([_hda(f, np.array([zi]))[0] for f, zi in zip(fid, z)])
    v = fs8 - ratio * model
    return float(v @ icov @ v)
