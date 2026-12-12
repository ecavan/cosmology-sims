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


def psi_from_matter(matter, eps: float = 1e-5, eps2: float = 1e-3):
    """(psi, dpsi) callables for a smooth matter function m(a) = a^3 rho_m / rho_m0: psi = dln m/dln a and
    psi' = dpsi/dln a by centred differences (steps eps and eps2 in ln a; eps2 larger so round-off in the nested
    difference stays below 1e-10). For a model whose psi jumps, pass psi, dpsi and `jumps` explicitly."""
    lm = lambda a: np.log(np.asarray(matter(a), float))
    psi = lambda a: (lm(a * np.exp(eps)) - lm(a * np.exp(-eps))) / (2 * eps)
    dpsi = lambda a: (psi(a * np.exp(eps2)) - psi(a * np.exp(-eps2))) / (2 * eps2)
    return psi, dpsi


def growth_path_psi(e_of_z, om0, matter, psi, dpsi=None, jumps=(), g_eff=None, n=3000, a_init=1e-3):
    """Homogeneous exchange between the vacuum and matter for any matter function m(a) (vacuum unperturbed):
        D'' + (2 + dlnE/dlna + psi) D' - (3/2 Om_m(a) g_eff - 2 psi - psi' - psi dlnE/dlna) D = 0,
    psi = dln m/dln a = Psi/H, Om_m(a) = Om0 m(a) / (a^3 E^2), ' = d/dln a. psi, dpsi: callables of a (dpsi None: 0).
    jumps: [(a_j, delta_psi)] where psi jumps; psi' there is delta_psi times a delta function. From the continuity
    equation D' + theta + psi D = 0 with theta (and D) continuous, D' jumps by -delta_psi D (applied explicitly).
    Starts on the growing mode D = 1, D' = 1 - psi(a_init). RK4 with n steps, split over the segments between jumps
    in proportion to their length in ln a. Returns (x_nodes, D, D') with D' the right-hand value at each jump node."""
    x0 = np.log(a_init)
    cuts = sorted(np.log(aj) for aj, _ in jumps)
    if any(not x0 < c < 0 for c in cuts):
        raise ValueError("jumps must lie between a_init and 1")
    dps = dict((np.log(aj), dp) for aj, dp in jumps)
    edges = [x0, *cuts, 0.0]
    y0, y1 = 1.0, 1.0 - float(np.asarray(psi(a_init)))
    xs_all, ds_all, fs_all = [x0], [y0], [y1]
    for xa, xb in zip(edges[:-1], edges[1:]):
        if xa in dps:                                      # D' -> D' - delta_psi D at the switch
            y1 = y1 - dps[xa] * y0
            xs_all.append(xa); ds_all.append(y0); fs_all.append(y1)
        k = max(1, int(round(n * (xb - xa) / -x0)))
        x = np.linspace(xa, xb, 2 * k + 1)
        xin = np.clip(x, xa + 1e-12, xb - 1e-12)          # psi on this segment's side of each switch
        a, ain = np.exp(x), np.exp(xin)
        e = np.asarray(e_of_z(1 / a - 1), float)
        dlne = np.gradient(np.log(e), x, edge_order=2)
        m = np.asarray(matter(a), float) * np.ones_like(a)
        g = 1.0 if g_eff is None else np.asarray(g_eff(a), float)
        ps = np.asarray(psi(ain), float) * np.ones_like(a)
        dp = 0.0 if dpsi is None else np.asarray(dpsi(ain), float)
        fr = 2 + dlne + ps
        s = 1.5 * om0 * m * g / (a**3 * e * e) - 2 * ps - dp - ps * dlne
        h = x[2] - x[0]
        for i in range(0, 2 * k, 2):
            f = lambda j, d, v: (v, -fr[j] * v + s[j] * d)
            k1 = f(i, y0, y1)
            k2 = f(i + 1, y0 + 0.5 * h * k1[0], y1 + 0.5 * h * k1[1])
            k3 = f(i + 1, y0 + 0.5 * h * k2[0], y1 + 0.5 * h * k2[1])
            k4 = f(i + 2, y0 + h * k3[0], y1 + h * k3[1])
            y0 += h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
            y1 += h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
            xs_all.append(x[i + 2]); ds_all.append(y0); fs_all.append(y1)
    return np.array(xs_all), np.array(ds_all), np.array(fs_all)


def growth_rates(e_of_z, om0, z, matter, psi, dpsi=None, jumps=(), g_eff=None, n=3000):
    """D(z)/D(1), f_delta = dlnD/dlna, f_theta = -theta/delta = f_delta + psi and psi at z, from `growth_path_psi`.
    At a switch the values are those on each side of it (the path stores both)."""
    xs, ds, fs = growth_path_psi(e_of_z, om0, matter, psi, dpsi, jumps, g_eff, n)
    lz = np.log(1 / (1 + np.asarray(z, float)))
    d = np.interp(lz, xs, ds)
    fd = np.interp(lz, xs, fs) / d
    ps = np.asarray(psi(np.exp(lz)), float) * np.ones_like(lz)
    return {"D": d / ds[-1], "f_delta": fd, "f_theta": fd + ps, "psi": ps}


GROWTH_RATES = ("velocity", "density")


def growth_fs8(e_of_z, om0, sigma8, z, matter=None, g_eff=None, n=3000, decay_nu: float = 0.0, psi=None, dpsi=None,
               jumps=(), growth_rate: str = "velocity"):
    """f sigma8(z) for E(z), Omega_m0 and today's sigma8; optional matter(a) and scale-independent g_eff(a).

    D'' + (2 + dlnE/dlna) D' - 3/2 Om0 m(a) g_eff(a) / (a^3 E^2) D = 0 (' = d/dln a), from D = 1, D' = 1 at a = 1e-3.
    decay_nu != 0: homogeneous vacuum decay into matter (running vacuum, Gomez-Valent & Sola, Psi = 3 nu H): friction
    + 3 nu, source - (6 nu + 3 nu dlnE/dlna), starting from D' = 1 - 3 nu (the matter-era growing mode).
    psi given: the general homogeneous exchange (`growth_path_psi`, with dpsi and jumps).
    growth_rate: "velocity" (default) returns sigma8 D f_theta / D(1) with f_theta = -theta/delta = f_delta + psi, the
    rate redshift-space distortions measure; "density" returns sigma8 D'/D(1) (f_delta = dlnD/dlna). With psi = 0
    (no decay terms) the two are identical.
    """
    if growth_rate not in GROWTH_RATES:
        raise ValueError(f"growth_rate must be one of {GROWTH_RATES}, not {growth_rate!r}")
    if psi is not None:
        if decay_nu != 0.0:
            raise ValueError("give decay_nu or psi, not both")
        xs, ds, fs = growth_path_psi(e_of_z, om0, (lambda a: 1.0) if matter is None else matter, psi, dpsi, jumps,
                                     g_eff, n)
        lz = np.log(1 / (1 + np.asarray(z, float)))
        out = np.interp(lz, xs, fs)
        if growth_rate == "velocity":
            out = out + np.asarray(psi(np.exp(lz)), float) * np.interp(lz, xs, ds)
        return sigma8 * out / ds[-1]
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
    out = np.interp(lz, xs, fs)                              # f sigma8 = sigma8 dD/dlna / D(1)
    if growth_rate == "velocity" and decay_nu != 0.0:          # f_theta = f_delta + 3 nu
        out = out + 3 * decay_nu * np.interp(lz, xs, ds)
    return sigma8 * out / ds[-1]


def chi2_fs8(e_of_z, om0, sigma8, matter=None, g_eff=None, decay_nu: float = 0.0, psi=None, dpsi=None,
             jumps=(), growth_rate: str = "velocity") -> float:
    z, fs8, icov, omf = gold2017()
    model = growth_fs8(e_of_z, om0, sigma8, z, matter, g_eff, decay_nu=decay_nu, psi=psi, dpsi=dpsi, jumps=jumps,
                       growth_rate=growth_rate)
    fid = [lambda zz, o=o: np.sqrt(o * (1 + zz) ** 3 + 1 - o) for o in omf]
    ratio = _hda(e_of_z, z) / np.array([_hda(f, np.array([zi]))[0] for f, zi in zip(fid, z)])
    v = fs8 - ratio * model
    return float(v @ icov @ v)
