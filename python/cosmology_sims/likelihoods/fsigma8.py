"""f sigma8(z) likelihood: the "Gold-2017" compilation (Nesseris, Pantazis & Perivolaropoulos 2017, PRD 96, 023542,
arXiv:1703.10538; 18 points, WiggleZ covariance; table and source notes in cosmology_sims/data/fsigma8_gold2017.csv).

Following that paper (their eqs. "ratio" and "chi2growth"), the model is corrected for each measurement's fiducial
cosmology: V_i = fs8_i - ratio(z_i) fs8_model(z_i), ratio = H d_A / (H_fid d_A,fid) with flat LCDM fiducials
(Omega_m from the table), chi2 = V C^-1 V. (Sagredo, Nesseris & Sapone 2018, arXiv:1806.10822, divide by the same
factor instead; the difference is second order in the fiducial offsets.)

Growth here: a vectorised RK4 of D'' + (2 + dlnE/dlna) D' - 3/2 Om m(a)/(a^3 E^2) G_eff(a)/G D = 0 in ln a from a = 1e-3
on the growing mode, the fast path for fits (scale-independent G_eff; cs.growth is the general one).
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


def growth_fs8(e_of_z, om0, sigma8, z, matter=None, g_eff=None, n=3000):
    """f sigma8(z) for E(z) (vectorised), Omega_m0, sigma8 today; matter(a) = a^3 rho_m / rho_m0 (default 1);
    g_eff(a) = G_eff / G (default 1). sigma8(z) = sigma8 D(z) / D(0)."""
    x = np.linspace(np.log(1e-3), 0.0, 2 * n + 1)        # nodes and midpoints of n RK4 steps
    a = np.exp(x)
    zg = 1 / a - 1
    e = np.asarray(e_of_z(zg), float)
    dlne = np.gradient(np.log(e), x, edge_order=2)
    m = 1.0 if matter is None else np.asarray(matter(a), float)
    g = 1.0 if g_eff is None else np.asarray(g_eff(a), float)
    s = 1.5 * om0 * m * g / (a**3 * e * e) * np.ones_like(a)
    fr = 2 + dlne
    h = x[2] - x[0]
    y0, y1 = 1.0, 1.0                                      # D, dD/dlna on the matter-era growing mode (per a)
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


def chi2_fs8(e_of_z, om0, sigma8, matter=None, g_eff=None) -> float:
    z, fs8, icov, omf = gold2017()
    model = growth_fs8(e_of_z, om0, sigma8, z, matter, g_eff)
    fid = [lambda zz, o=o: np.sqrt(o * (1 + zz) ** 3 + 1 - o) for o in omf]
    ratio = _hda(e_of_z, z) / np.array([_hda(f, np.array([zi]))[0] for f, zi in zip(fid, z)])
    v = fs8 - ratio * model
    return float(v @ icov @ v)
