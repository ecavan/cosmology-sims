"""Density and momentum-divergence fields of a PM run (reading A, B or C) and their auto/cross spectra.

theta_pi = div[(1 + delta) v] / (a H), with v = p / a the peculiar velocity (p = a^2 dx/dt, comoving x), so
theta_pi = div(sum w p W) / (mean weight per cell * a^2 H). Linear theory: theta_pi = theta = -f_theta delta. Cloud-in-
cell deposit, the CIC window divided out of both fields. Well defined in empty cells, unlike a volume-weighted v.
"""
import numpy as np

H0 = 1 / 2997.92458        # h/Mpc, the core's units


def _cic(x, vals, n, box):
    """CIC deposit of each column of vals (N, m) at positions x (N, 3) on an n^3 grid -> (m, n, n, n)."""
    u = x / box * n
    i0 = np.floor(u).astype(np.int64)
    d = u - i0
    out = np.zeros((vals.shape[1], n**3))
    for dz in (0, 1):
        wz = d[:, 2] if dz else 1 - d[:, 2]
        iz = (i0[:, 2] + dz) % n
        for dy in (0, 1):
            wy = d[:, 1] if dy else 1 - d[:, 1]
            iy = (i0[:, 1] + dy) % n
            for dx in (0, 1):
                wx = d[:, 0] if dx else 1 - d[:, 0]
                ix = (i0[:, 0] + dx) % n
                w = wz * wy * wx
                cell = (iz * n + iy) * n + ix          # flat index (z, y, x) as the core
                for j in range(vals.shape[1]):
                    out[j] += np.bincount(cell, w * vals[:, j], n**3)
    return out.reshape(vals.shape[1], n, n, n)


def _kgrid(n, box):
    k1 = 2 * np.pi / box * np.fft.fftfreq(n, 1 / n)
    kz, ky, kx = np.meshgrid(k1, k1, k1[: n // 2 + 1], indexing="ij")
    return kz, ky, kx


def fields_k(pm, n, box, a, e_of_a):
    """(delta_k, theta_k) on an n^3 grid (rfft layout), CIC window divided out."""
    x = np.asarray(pm.positions(), float)
    p = np.asarray(pm.momenta(), float)
    w = np.asarray(pm.weights(), float)
    g = _cic(x, np.column_stack([w, w[:, None] * p]), n, box)
    mean = g[0].mean()
    delta = g[0] / mean - 1
    kz, ky, kx = _kgrid(n, box)
    win = 1.0
    for kk in (kz, ky, kx):
        win = win * np.sinc(kk * box / n / (2 * np.pi)) ** 2
    dk = np.fft.rfftn(delta) / win
    pk = [np.fft.rfftn(g[1 + j]) / win for j in range(3)]       # x, y, z momentum components
    div = 1j * (kx * pk[0] + ky * pk[1] + kz * pk[2])
    tk = div / (mean * a * a * H0 * e_of_a(a))
    return dk, tk


def spectra(dk, tk, n, box, kmax=None):
    """Shell-binned (k, P_dd, P_dt, P_tt, modes) with fundamental-mode bins."""
    kz, ky, kx = _kgrid(n, box)
    k = np.sqrt(kx**2 + ky**2 + kz**2)
    kf = 2 * np.pi / box
    # rfft half-space: weight 2 except the kx = 0 and Nyquist planes
    wt = np.full(k.shape, 2.0)
    wt[..., 0] = 1.0
    if n % 2 == 0:
        wt[..., -1] = 1.0
    b = np.rint(k / kf).astype(int)
    nb = n // 2 + 1
    s = (b > 0) & (b < nb)
    norm = box**3 / n**6
    def binned(v):
        return np.bincount(b[s], (wt * v)[s], nb)
    modes = binned(np.ones_like(k))
    out = [binned(k) / np.maximum(modes, 1)]
    for v in (np.abs(dk) ** 2, (dk * np.conj(tk)).real, np.abs(tk) ** 2):
        out.append(binned(v) * norm / np.maximum(modes, 1))
    out.append(modes)
    sel = modes > 0
    return tuple(o[sel] for o in out)


def f_theta(sp, kmax):
    """-P_dt / P_dd mode-weighted over k <= kmax."""
    k, pdd, pdt, ptt, m = sp
    s = k <= kmax
    return float(np.sum(m[s] * (-pdt[s] / pdd[s])) / np.sum(m[s]))
