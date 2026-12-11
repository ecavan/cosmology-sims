"""Linear growth for any background and G_eff(k, a): D, f and f sigma8.

    g = cs.growth(cosmo, k=[0.01, 0.1], z=[0, 0.5, 1], mg=("yukawa", 0.3, 0.05))
    g.D, g.f              # shape (len(k), len(z)); D(k, z) / D(k, 0)
    g.fsigma8             # shape (len(z),): f(k_f, z) sigma8(z), k_f = 0.1 h/Mpc

The ODE D'' + (2 + dlnE/dlna) D' - 3/2 Om m(a) / (a^3 E^2) G_eff(k, a)/G D = 0 (' = d/dln a; m = a^3 rho_m / rho_m0)
is integrated in the Rust core from a_init = 1e-3 on the GR growing mode (gravity::mg::linear_growth_path, the same
scheme as mg_linear_growth). The background is the simulations' (Cosmology.pm_background: LCDM, cpl, rvm or a user
E(a); no radiation). sigma8(z): the linear P(k) today (cosmo.linear_pk, normalised to cosmo.sigma8 at z = 0) times
[D(k, z) / D(k, 0)]^2 under a top hat of 8 Mpc/h, so a scale-dependent G_eff is included; f is taken at k_f.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from . import _core

A_INIT = 1e-3


@dataclass
class Growth:
    k: np.ndarray
    z: np.ndarray
    D: np.ndarray        # (nk, nz): D(k, z) / D(k, 0)
    f: np.ndarray        # (nk, nz): dlnD / dln a
    sigma8: np.ndarray   # (nz,)
    f_kf: np.ndarray     # (nz,): f(k_f, z), the growth rate used for f sigma8
    k_f: float

    @property
    def fsigma8(self) -> np.ndarray:
        return self.f_kf * self.sigma8

    @property
    def f_fs8(self) -> np.ndarray:
        """Old name of f_kf (it is f at k_f, not f sigma8); kept as an alias."""
        return self.f_kf


def _mg_args(cosmo, mg):
    if mg is None:
        return {"kind": "gr"}
    from .gravity import _core_mg, _is_custom_mg, mg_table
    if _is_custom_mg(mg):
        # same sampling as the simulations; a box of 2 pi / 1e-4 Mpc/h and n = 2^17 cover k = 5e-5 ... 20 h/Mpc
        return {"kind": "gr", "table": mg_table(mg, 2**17, 2 * np.pi / 1e-4, A_INIT)}
    kind, *p = _core_mg(tuple(mg), cosmo)
    return {"kind": kind, **({"p1": p[0]} if len(p) > 0 else {}), **({"p2": p[1]} if len(p) > 1 else {})}


def _path(cosmo, mg, ks, a_out):
    """(D, f) arrays of shape (len(ks), len(a_out)), D relative to a_init."""
    bg = cosmo.pm_background()
    kw = _mg_args(cosmo, mg)
    if bg is not None:
        kw["e_fn"], kw["m_fn"] = bg
    r = np.array(_core.growth_path(cosmo.omega_m, kw.pop("kind"), [float(k) for k in ks], A_INIT,
                                   [float(a) for a in a_out], **kw))
    return r[..., 0], r[..., 1]


def growth(cosmo, k=0.1, z=0.0, mg=None, k_f: float = 0.1, sigma8_k=None) -> Growth:
    """D(k, z) / D(k, 0), f(k, z) and f sigma8(z) for the Cosmology's background and an optional G_eff (`mg` as in
    Gravity: a built-in tuple, a callable f(k, a) or ("table", k, a, G)). k in h/Mpc, z >= 0."""
    k = np.atleast_1d(np.asarray(k, float))
    z = np.atleast_1d(np.asarray(z, float))
    if np.any(z < 0):
        raise ValueError("z >= 0")
    order = np.argsort(-z)                       # increasing a
    a_out = np.append(1 / (1 + z[order]), 1.0)   # and a = 1 for the normalisation
    if mg is None:   # scale-independent: one integration, sigma8(z) = sigma8 D(z) / D(0)
        D1, f1 = _path(cosmo, None, [k_f], a_out)
        D1 = D1[:, :-1] / D1[:, -1:]
        inv = np.argsort(order)
        D1, f1 = D1[:, inv], f1[:, :-1][:, inv]
        return Growth(k, z, np.repeat(D1, len(k), 0), np.repeat(f1, len(k), 0), cosmo.sigma8 * D1[0], f1[0], k_f)
    ks = sigma8_k if sigma8_k is not None else np.geomspace(1e-4, 10, 300)
    allk = np.concatenate([k, ks, [k_f]])
    D, f = _path(cosmo, mg, allk, a_out)
    D = D[:, :-1] / D[:, -1:]
    f = f[:, :-1]
    inv = np.argsort(order)
    D, f = D[:, inv], f[:, inv]
    nk = len(k)
    # sigma8(z): integrate P(k, 0) [D(k, z)/D(k, 0)]^2 W^2(8k) k^2 dk over ln k
    x = 8 * ks
    w = 3 * (np.sin(x) - x * np.cos(x)) / x**3
    p0 = cosmo.linear_pk(ks, 0.0)
    integrand = (ks**3 * p0 * w**2)[:, None] * D[nk:nk + len(ks)] ** 2
    lk = np.log(ks)
    s2 = np.trapezoid(integrand, lk, axis=0) if hasattr(np, "trapezoid") else np.trapz(integrand, lk, axis=0)
    s2_0 = np.trapezoid(ks**3 * p0 * w**2, lk) if hasattr(np, "trapezoid") else np.trapz(ks**3 * p0 * w**2, lk)
    sigma8 = cosmo.sigma8 * np.sqrt(s2 / s2_0)
    return Growth(k, z, D[:nk], f[:nk], sigma8, f[-1], k_f)
