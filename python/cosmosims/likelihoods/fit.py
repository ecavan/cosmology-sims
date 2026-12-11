"""Fit your own expansion history E(z) to DESI DR2 BAO, SN Ia and the compressed CMB prior.

    from cosmosims import likelihoods as L

    def w0wa(h, omega_b, omega_bc, w0, wa):
        e_lcdm, ode = L.lcdm_E(h, omega_b, omega_bc), L.omega_de(h, omega_b, omega_bc)
        return lambda z: np.sqrt(e_lcdm(z) ** 2 + ode * ((1 + z) ** (3 * (1 + w0 + wa)) * np.exp(-3 * wa * z / (1 + z)) - 1))

    res = L.fit(w0wa, {"h": (0.5, 0.9, 0.675), "omega_b": (0.0206, 0.0239, 0.02223), "omega_bc": (0.121, 0.164, 0.1414),
                       "w0": (-3, 1, -0.85), "wa": (-3, 2, -0.6)})
    res.best, res.chi2, res.dchi2, res.daic; res.corner("corner.png")

The factory gets the parameters by name and returns E(z) = H(z) / H0 (numpy in, numpy out). Required parameters: h,
omega_b and omega_bc (physical baryon and baryon + CDM densities, as the CMB sees them). Everything else is yours.
Distances: D_M = (c / H0) int_0^z dz' / E, D_H = c / (H0 E), D_V = (z D_M^2 D_H)^(1/3), D_L = (1 + z) D_M.
Early universe: r_*, z_*, r_d, z_d from the CAMB table on (omega_b, omega_bc), as for the built-in models; this
assumes your E(z) is LCDM's (with radiation and neutrinos: use `lcdm_E`) before recombination.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .early import early
from .inference import Data, best_fit, load_data
from .models import cosmology as _bg

C_KMS = 299792.458
REQUIRED = ("h", "omega_b", "omega_bc")


def lcdm_E(h: float, omega_b: float, omega_bc: float):
    """E(z) of flat LCDM with photons, N_eff = 3.044 and one 0.06 eV neutrino (the built-in models' background)."""
    b = _bg(h, omega_b, omega_bc - omega_b)
    return lambda z: np.array(b.e_of_z(list(np.atleast_1d(np.asarray(z, float)))))


def omega_de(h: float, omega_b: float, omega_bc: float) -> float:
    """Today's dark-energy density fraction of that LCDM (1 minus matter, radiation and neutrinos)."""
    return _bg(h, omega_b, omega_bc - omega_b).omegas()["de"]


class _UserBackground:
    """Distances from a user E(z) by cumulative Simpson integration in ln(1 + z) up to z = 1200."""

    def __init__(self, e, h, n=8001):
        x = np.linspace(0, np.log(1201.0), n)
        z = np.expm1(x)
        ez = np.asarray(e(z), float)
        if ez.shape != z.shape or not np.all(np.isfinite(ez)) or np.any(ez <= 0):
            raise ValueError("E(z) must map an array of z to positive finite values")
        f = (1 + z) / ez
        dx = x[1] - x[0]
        # cumulative Simpson on pairs of intervals, trapezoid-free: integral at even nodes, odd nodes by quadratic
        ce = np.concatenate([[0.0], np.cumsum(dx / 3 * (f[0:-2:2] + 4 * f[1:-1:2] + f[2::2]))])
        co = ce[:-1] + dx / 12 * (5 * f[0:-2:2] + 8 * f[1:-1:2] - f[2::2])
        cum = np.empty(n)
        cum[0::2], cum[1::2] = ce, co
        self.x, self.cum, self.e, self.dh0 = x, cum, e, C_KMS / (100 * h)

    def d_m(self, zs):
        from scipy.interpolate import CubicSpline
        if not hasattr(self, "_spl"):
            self._spl = CubicSpline(self.x, self.cum)
        return self.dh0 * self._spl(np.log1p(np.asarray(zs, float)))

    def d_h(self, zs):
        return self.dh0 / np.asarray(self.e(np.asarray(zs, float)), float)

    def d_v(self, zs):
        z = np.asarray(zs, float)
        return (z * self.d_m(z) ** 2 * self.d_h(z)) ** (1 / 3)

    def d_l(self, zs):
        z = np.asarray(zs, float)
        return (1 + z) * self.d_m(z)


def _chi2_parts(d: Data, use, bg, wb, wbc):
    from .core import bao_theory
    e = early(wb, wbc)
    out = {}
    if "desi" in use:
        r = d.bao.value - bao_theory(bg, d.bao, e["rs_d"])
        out["bao"] = float(r @ d.bao.inv_cov @ r)
    if "sn" in use:
        out["sn"] = d.sn.chi2(bg)
    if "cmb" in use:
        rc = d.cmb_mean - np.array([e["rs_star"] / bg.d_m([e["z_star"]])[0], wb, wbc])
        out["cmb"] = float(rc @ d.cmb_icov @ rc)
    return out


@dataclass
class FitResult:
    names: list
    best: dict
    chi2: float
    parts: dict
    chi2_lcdm: float
    x_lcdm: list
    chain: np.ndarray | None = None
    tau: np.ndarray | None = None
    data: tuple = ()
    extra: dict = field(default_factory=dict)

    @property
    def dchi2(self) -> float:
        """chi2_LCDM - chi2 (positive: your model fits better)."""
        return self.chi2_lcdm - self.chi2

    @property
    def aic(self) -> float:
        return self.chi2 + 2 * len(self.names)

    @property
    def daic(self) -> float:
        """AIC - AIC_LCDM (negative: your model is preferred after the penalty for its extra parameters)."""
        return self.aic - (self.chi2_lcdm + 2 * 3)

    def corner(self, path=None, truths=True):
        """Corner plot of the chain (histograms and 2D scatter), the best fit marked. Returns the figure."""
        import matplotlib.pyplot as plt
        if self.chain is None:
            raise ValueError("no chain: fit(..., chain=True)")
        k = len(self.names)
        fig, axs = plt.subplots(k, k, figsize=(2.1 * k, 2.1 * k), squeeze=False)
        for i in range(k):
            for j in range(k):
                ax = axs[i, j]
                if j > i:
                    ax.axis("off")
                    continue
                if i == j:
                    ax.hist(self.chain[:, i], bins=40, color="#0072B2", histtype="step")
                    if truths:
                        ax.axvline(self.best[self.names[i]], color="#D55E00", lw=1)
                else:
                    ax.plot(self.chain[:, j], self.chain[:, i], ".", ms=1, alpha=0.15, color="#0072B2")
                    if truths:
                        ax.plot(self.best[self.names[j]], self.best[self.names[i]], "*", color="#D55E00", ms=8)
                if i == k - 1:
                    ax.set_xlabel(self.names[j])
                else:
                    ax.set_xticklabels([])
                if j == 0 and i > 0:
                    ax.set_ylabel(self.names[i])
                elif j > 0:
                    ax.set_yticklabels([])
        fig.suptitle(f"chi2 = {self.chi2:.2f}, delta chi2 vs LCDM = {self.dchi2:.2f}, delta AIC = {self.daic:.2f}")
        fig.tight_layout()
        if path:
            fig.savefig(path, dpi=120)
        return fig


def fit(cosmology_factory, params: dict, data=("desi", "pantheon+", "cmb"), chain: bool = False, nwalkers: int = 24,
        nsteps: int = 2000, burn: int = 500, seed: int = 1, restarts: int = 4, d: Data | None = None) -> FitResult:
    """Best fit (Nelder-Mead from `restarts` jittered starts) of a user E(z); optional emcee chain; LCDM for comparison.

    params: {name: (lo, hi, start)} (flat priors; start optional, default the middle). Must include h, omega_b, omega_bc.
    data: any of "desi" (DR2 BAO), an SN sample name ("pantheon+", "des-y5", "union3", "des-dovekie"; M profiled)
    and "cmb" (compressed prior). LCDM is fitted to the same data with the built-in model."""
    from scipy.optimize import minimize
    names = list(params)
    for r in REQUIRED:
        if r not in names:
            raise ValueError(f"params must include {REQUIRED}")
    lo = np.array([params[n][0] for n in names], float)
    hi = np.array([params[n][1] for n in names], float)
    x0 = np.array([params[n][2] if len(params[n]) > 2 else 0.5 * (params[n][0] + params[n][1]) for n in names], float)
    sn = [s for s in data if s not in ("desi", "cmb")]
    use = {k for k in ("desi", "cmb") if k in data} | ({"sn"} if sn else set())
    if d is None:
        d = load_data(sn[0] if sn else "pantheon+")

    def chi2(x):
        if np.any(x < lo) or np.any(x > hi):
            return np.inf
        p = dict(zip(names, x))
        try:
            bg = _UserBackground(cosmology_factory(**p), p["h"])
            s = sum(_chi2_parts(d, use, bg, p["omega_b"], p["omega_bc"]).values())
        except (ValueError, FloatingPointError, ZeroDivisionError):
            return np.inf
        return s if np.isfinite(s) else np.inf

    rng = np.random.default_rng(seed)
    best = None
    for k in range(restarts):
        x = x0 if k == 0 else np.clip(x0 + 0.02 * (hi - lo) * rng.normal(size=len(x0)), lo, hi)
        r = minimize(lambda q: min(chi2(q), 1e30), x, method="Nelder-Mead",
                     options={"xatol": 1e-7, "fatol": 1e-6, "maxiter": 20000, "maxfev": 20000, "adaptive": True})
        if best is None or r.fun < best.fun:
            best = r
    xb = best.x
    pb = dict(zip(names, xb))
    parts = _chi2_parts(d, use, _UserBackground(cosmology_factory(**pb), pb["h"]), pb["omega_b"], pb["omega_bc"])
    if use == {"desi", "sn", "cmb"}:
        xl, cl = best_fit("lcdm", d)
    else:  # LCDM through the same user path, so the comparison uses the same data
        xl_full = fit(lambda h, omega_b, omega_bc: lcdm_E(h, omega_b, omega_bc),
                      {n: params[n] for n in REQUIRED}, data=data, d=d, restarts=restarts)
        xl, cl = [xl_full.best[n] for n in REQUIRED], xl_full.chi2
    res = FitResult(names, pb, float(best.fun), parts, float(cl), list(map(float, xl)), data=tuple(data))
    if chain:
        import emcee
        p0 = np.clip(xb + 1e-3 * (hi - lo) * rng.normal(size=(nwalkers, len(xb))), lo, hi)
        s = emcee.EnsembleSampler(nwalkers, len(xb), lambda q: -0.5 * chi2(q))
        s.run_mcmc(p0, nsteps, progress=False)
        res.chain = s.get_chain(discard=burn, flat=True)
        try:
            res.tau = s.get_autocorr_time(discard=burn, quiet=True)
        except Exception:
            res.tau = np.full(len(xb), np.nan)
    return res
