"""Linear growth for any background and G_eff(k, a): D, f and f sigma8.

    g = cs.growth(cosmo, k=[0.01, 0.1], z=[0, 0.5, 1], mg=("yukawa", 0.3, 0.05))
    g.D, g.f       # shape (len(k), len(z))
    g.fsigma8      # shape (len(z),), with f at k = 0.1 h/Mpc

Solves D'' + (2 + dlnE/dlna) D' - 3/2 Om m(a) / (a^3 E^2) G_eff/G D = 0 (' = d/dln a), no radiation.

Running vacuum (model "rvm"), `rvm_growth`:
  "homogeneous" (default): the vacuum decays homogeneously into matter and stays unperturbed (Gomez-Valent & Sola;
      matter source Psi = 3 nu H):
      D'' + (2 + dlnE/dlna + 3 nu) D' - (3/2 Om_m(a) G_eff/G - 6 nu - 3 nu dlnE/dlna) D = 0,
      Om_m(a) = Om a^(-3(1 - nu)) / E^2, starting on the matter-era growing mode f = 1 - 3 nu.
  "local": the equation above without the nu terms, i.e. the matter created where matter already is, in proportion to
      its mass (each N-body particle's mass scales with m(a) = a^(3 nu)). This is what the simulations do (they are not
      changed by this option); it was the only rvm growth up to 2.1.3.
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
    f_kf: np.ndarray     # (nz,): f(k_f, z) = dlnD/dlna at k_f
    k_f: float
    psi: float = 0.0     # dln m/dln a of homogeneous exchange (3 nu for "rvm", rvm_growth "homogeneous"; else 0)
    growth_rate: str = "velocity"   # the rate in fsigma8: "velocity" (f_theta) or "density" (f)

    @property
    def f_theta(self) -> np.ndarray:
        """(nk, nz): the velocity growth rate -theta/delta = f + psi (equal to f without homogeneous exchange)."""
        return self.f + self.psi

    @property
    def fsigma8(self) -> np.ndarray:
        """f sigma8 at k_f with the chosen growth_rate: (f + psi) sigma8 for "velocity", f sigma8 for "density"."""
        return (self.f_kf + (self.psi if self.growth_rate == "velocity" else 0.0)) * self.sigma8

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


RVM_GROWTH = ("homogeneous", "local")


def _decay_nu(cosmo, rvm_growth=None) -> float:
    """nu of the homogeneous-decay terms: cosmo.nu for an rvm cosmology with rvm_growth "homogeneous" (the default)."""
    if rvm_growth is not None and rvm_growth not in RVM_GROWTH:
        raise ValueError(f"rvm_growth must be one of {RVM_GROWTH}, not {rvm_growth!r}")
    if cosmo.model != "rvm":
        if rvm_growth is not None:
            raise ValueError(f"rvm_growth applies to model 'rvm' only; this Cosmology has model={cosmo.model!r}")
        return 0.0
    return float(cosmo.nu) if (rvm_growth or "homogeneous") == "homogeneous" else 0.0


def _path(cosmo, mg, ks, a_out, decay_nu: float = 0.0):
    """(D, f) arrays of shape (len(ks), len(a_out)), D relative to a_init."""
    bg = cosmo.pm_background()
    kw = _mg_args(cosmo, mg)
    if bg is not None:
        kw["e_fn"], kw["m_fn"] = bg
    if decay_nu != 0.0:
        kw["decay_nu"] = decay_nu
    r = np.array(_core.growth_path(cosmo.omega_m, kw.pop("kind"), [float(k) for k in ks], A_INIT,
                                   [float(a) for a in a_out], **kw))
    return r[..., 0], r[..., 1]


def growth(cosmo, k=0.1, z=0.0, mg=None, k_f: float = 0.1, sigma8_k=None, rvm_growth=None,
           growth_rate: str = "velocity") -> Growth:
    """D(k, z) / D(k, 0), f(k, z) and f sigma8(z); `mg` as in Gravity. k in h/Mpc.

    rvm_growth (model "rvm" only): "homogeneous" (default) or "local"; see the module docstring.
    growth_rate: the rate used in `fsigma8`. "velocity" (default): f_theta = -theta/delta = f + psi, what
    redshift-space distortions measure (psi = 3 nu under homogeneous decay, 0 otherwise); "density": f = dlnD/dlna.
    `Growth.f` is always dlnD/dlna and `Growth.f_theta` the velocity rate.
    """
    if growth_rate not in ("velocity", "density"):
        raise ValueError(f"growth_rate must be 'velocity' or 'density', not {growth_rate!r}")
    nu = _decay_nu(cosmo, rvm_growth)
    k = np.atleast_1d(np.asarray(k, float))
    z = np.atleast_1d(np.asarray(z, float))
    if np.any(z < 0):
        raise ValueError("z >= 0")
    order = np.argsort(-z)                       # increasing a
    a_out = np.append(1 / (1 + z[order]), 1.0)   # and a = 1 for the normalisation
    if mg is None:   # scale-independent: one integration, sigma8(z) = sigma8 D(z) / D(0)
        D1, f1 = _path(cosmo, None, [k_f], a_out, nu)
        D1 = D1[:, :-1] / D1[:, -1:]
        inv = np.argsort(order)
        D1, f1 = D1[:, inv], f1[:, :-1][:, inv]
        return Growth(k, z, np.repeat(D1, len(k), 0), np.repeat(f1, len(k), 0), cosmo.sigma8 * D1[0], f1[0], k_f,
                      3 * nu, growth_rate)
    ks = sigma8_k if sigma8_k is not None else np.geomspace(1e-4, 10, 300)
    allk = np.concatenate([k, ks, [k_f]])
    D, f = _path(cosmo, mg, allk, a_out, nu)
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
    return Growth(k, z, D[:nk], f[:nk], sigma8, f[-1], k_f, 3 * nu, growth_rate)
