"""Fit a built-in or your own model to BAO, SN Ia, the compressed CMB and f sigma8, in any combination.

    res = L.fit("rvm", data=["bao", "sn", "cmb", "fsigma8"], chain=True)
    res.best, res.chi2, res.dchi2, res.daic, res.dbic; res.corner("corner.png")

A model is a built-in name ("lcdm", "cpl", "rvm", "flipped") or a factory that takes the parameters by name and
returns E(z) = H(z) / H0, or a dict {"E": E(z), "matter": m(a), "g_eff": G(a)}. Required parameters: h, omega_b,
omega_bc; with f sigma8 data also sigma8. The early universe is taken as LCDM's (build E with `lcdm_E`).
Data names: "bao", "sn" (or "pantheon+", "union3", "des5y", "dovekie"), "cmb", "fsigma8".
Worked example: docs/custom_models.md.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .early import early
from .inference import Data, load_data
from .models import PARAMS, PRIORS, in_prior, theory
from .models import cosmology as _bg

C_KMS = 299792.458
# Optional Gaussian priors (off by default; fit(..., priors=["h0_shoes", "bbn"])):
PRIORS_GAUSS = {
    # SH0ES baseline, Riess et al. 2022, ApJL 934, L7 (arXiv:2112.04510), abstract: H0 = 73.04 +- 1.04 km/s/Mpc
    "h0_shoes": ("h", 0.7304, 0.0104),
    # BBN, Schoeneberg 2024 (PRyMordial), as used by DESI DR2 (arXiv:2503.14738, eq. BBN_LCDM): omega_b = 0.02218 +- 0.00055
    "bbn": ("omega_b", 0.02218, 0.00055),
}
CITATIONS = {
    "bao": "DESI DR2 BAO (DESI Collaboration 2025, arXiv:2503.14738), Cobaya bao_data commit bb0c1c9",
    "pantheon+": "Pantheon+ (Scolnic et al. 2022; Brout et al. 2022, ApJ 938, 110)",
    "union3": "Union3/UNITY1.5 (Rubin et al. 2023, arXiv:2311.12098)",
    "desy5": "DES-SN5YR (DES Collaboration 2024, ApJL 973, L14, arXiv:2401.02929)",
    "dovekie": "DES-SN5YR with the Dovekie recalibration (as packaged for Cobaya)",
    "cmb": "compressed CMB (theta_*, omega_b, omega_bc), DESI DR2 App. A (arXiv:2503.14738)",
    "fsigma8": "f sigma8 Gold-2017 (Nesseris, Pantazis & Perivolaropoulos 2017, PRD 96, 023542, arXiv:1703.10538)",
    "h0_shoes": "H0 prior 73.04 +- 1.04 (Riess et al. 2022, ApJL 934, L7)",
    "bbn": "BBN omega_b prior 0.02218 +- 0.00055 (Schoeneberg 2024, as in DESI DR2)",
}
REQUIRED = ("h", "omega_b", "omega_bc")
SN_NAMES = ("pantheon+", "union3", "des5y", "desy5", "des-y5", "dovekie", "des-dovekie")
START = {"lcdm": [0.677, 0.02223, 0.1414], "cpl": [0.675, 0.02223, 0.1414, -0.85, -0.6],
         "rvm": [0.677, 0.02223, 0.1414, 0.0], "flipped": [0.68, 0.02223, 0.1414, 0.03, 1.2, 2.2]}
SIGMA8 = (0.4, 1.3, 0.8)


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


def citations(data, priors=()) -> list:
    """The sources of the data sets and priors used (for reports)."""
    use, sn = _parse_data(data)
    keys = [k for k in ("bao",) if k in use] + ([{"des5y": "desy5", "des-y5": "desy5", "des-dovekie": "dovekie"}.get(sn, sn)]
                                               if "sn" in use else []) + [k for k in ("cmb", "fsigma8") if k in use]
    return [CITATIONS[k] for k in keys] + [CITATIONS[p] for p in priors]


def _parse_data(data):
    use, sn = set(), None
    for x in data:
        x = x.lower()
        if x in ("bao", "desi"):
            use.add("bao")
        elif x == "sn" or x in SN_NAMES:
            use.add("sn")
            sn = x if x in SN_NAMES else (sn or "pantheon+")
        elif x in ("cmb", "fsigma8"):
            use.add(x)
        else:
            raise ValueError(f"unknown data {x!r}: use bao, sn (or {', '.join(SN_NAMES)}), cmb, fsigma8")
    return use, sn or "pantheon+"


def _n_points(d: Data, use) -> int:
    from .fsigma8 import gold2017
    return (len(d.bao.value) if "bao" in use else 0) + (len(d.sn.d.mu_obs) if "sn" in use else 0) + \
           (3 if "cmb" in use else 0) + (len(gold2017()[0]) if "fsigma8" in use else 0)


def _background_parts(d: Data, use, bg, wb, wbc, theta=None, r_d=None):
    """chi2 of BAO / SN / CMB for distances `bg`; theta, r_d default to the LCDM early table with D_M from bg."""
    from .core import bao_theory
    out = {}
    if use & {"bao", "cmb"} and (theta is None or r_d is None):
        e = early(wb, wbc)
        r_d = e["rs_d"] if r_d is None else r_d
        theta = e["rs_star"] / bg.d_m([e["z_star"]])[0] if theta is None else theta
    if "bao" in use:
        r = d.bao.value - bao_theory(bg, d.bao, r_d)
        out["bao"] = float(r @ d.bao.inv_cov @ r)
    if "sn" in use:
        out["sn"] = d.sn.chi2(bg)
    if "cmb" in use:
        rc = d.cmb_mean - np.array([theta, wb, wbc])
        out["cmb"] = float(rc @ d.cmb_icov @ rc)
    return out


def _builtin_model(model, p, use, d, rvm_growth="homogeneous", growth_rate="velocity"):
    """chi2 parts of a built-in model (the built-in theory) plus f sigma8 from its background."""
    names = PARAMS[model]
    x = [p[n] for n in names]
    if not in_prior(model, x):
        raise ValueError("outside the prior")
    t = theory(model, x)
    parts = {}
    if use & {"bao", "sn", "cmb"}:
        from .inference import chi2_parts
        allp = chi2_parts(d, t)
        parts = {k: v for k, v in allp.items() if k in use}
    if "fsigma8" in use:
        from .fsigma8 import chi2_fs8
        c = t.cosmo
        o = c.omegas()
        e = lambda z: np.array(c.e_of_z(list(np.atleast_1d(np.asarray(z, float)))))
        om0 = o["b"] + o["c"]
        matter, decay, flip = None, 0.0, {}
        if model == "rvm":
            nu = p["nu"]
            k = 4 * nu / (1 + 3 * nu)
            big_a = o["c"] + o["b"] + k * o["r"]
            matter = lambda a: (big_a * a ** (3 * nu) - k * o["r"] / a) / om0
            decay = nu if rvm_growth == "homogeneous" else 0.0
        elif model == "flipped":
            from .models import flipped_matter, flipped_psi
            matter = flipped_matter(p["nu_f"], p["z1"], p["z2"])
            if rvm_growth == "homogeneous":   # psi piecewise constant: psi' only at the two switches (the jumps)
                psi, jumps = flipped_psi(p["nu_f"], p["z1"], p["z2"])
                flip = {"psi": psi, "jumps": jumps}
        parts["fsigma8"] = chi2_fs8(e, om0, p["sigma8"], matter=matter, decay_nu=decay, growth_rate=growth_rate, **flip)
    return parts


def _user_model(factory, p, use, d):
    out = factory(**p)
    spec = out if isinstance(out, dict) else {"E": out}
    parts = _background_parts(d, use, _UserBackground(spec["E"], p["h"]), p["omega_b"], p["omega_bc"]) \
        if use & {"bao", "sn", "cmb"} else {}
    if "fsigma8" in use:
        from .fsigma8 import chi2_fs8
        om0 = p.get("omega_m", p["omega_bc"] / p["h"] ** 2)
        parts["fsigma8"] = chi2_fs8(spec["E"], om0, p["sigma8"], matter=spec.get("matter"), g_eff=spec.get("g_eff"))
    return parts


@dataclass
class FitResult:
    model: str
    names: list
    best: dict
    chi2: float
    parts: dict
    n_data: int
    chi2_lcdm: float
    best_lcdm: dict
    chain: np.ndarray | None = None
    tau: np.ndarray | None = None
    data: tuple = ()
    extra: dict = field(default_factory=dict)

    @property
    def dchi2(self) -> float:
        """chi2_LCDM - chi2 (positive: the model fits better)."""
        return self.chi2_lcdm - self.chi2

    @property
    def aic(self) -> float:
        return self.chi2 + 2 * len(self.names)

    @property
    def bic(self) -> float:
        return self.chi2 + len(self.names) * np.log(self.n_data)

    @property
    def daic(self) -> float:
        """AIC - AIC_LCDM (negative: the model is preferred after the penalty for its extra parameters)."""
        return self.aic - (self.chi2_lcdm + 2 * len(self.best_lcdm))

    @property
    def dbic(self) -> float:
        """BIC - BIC_LCDM (BIC = chi2 + k ln N)."""
        return self.bic - (self.chi2_lcdm + len(self.best_lcdm) * np.log(self.n_data))

    def summary(self) -> str:
        lines = [f"{self.model}: data {', '.join(self.data)} ({self.n_data} points)"]
        for n in self.names:
            s = f"  {n:14s} {self.best[n]: .5f}"
            if self.chain is not None:
                i = self.names.index(n)
                s += f"   {np.mean(self.chain[:, i]): .5f} +- {np.std(self.chain[:, i]):.5f}"
            lines.append(s)
        lines.append(f"  chi2 {self.chi2:.3f} ({', '.join(f'{k} {v:.2f}' for k, v in self.parts.items())})")
        lines.append(f"  vs LCDM: delta chi2 {self.dchi2:.3f}, delta AIC {self.daic:.3f}, delta BIC {self.dbic:.3f}")
        return "\n".join(lines)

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
        fig.suptitle(f"chi2 = {self.chi2:.2f}; vs LCDM: delta chi2 = {self.dchi2:.2f}, delta AIC = {self.daic:.2f}, "
                     f"delta BIC = {self.dbic:.2f}")
        fig.tight_layout()
        if path:
            fig.savefig(path, dpi=120)
        return fig


def _builtin_params(model, use):
    ps = {n: (*PRIORS[n], s) for n, s in zip(PARAMS[model], START[model])}
    if "fsigma8" in use:
        ps["sigma8"] = SIGMA8
    return ps


def fit(model, params: dict | None = None, data=("bao", "sn", "cmb"), chain: bool = False, nwalkers: int = 24,
        nsteps: int = 2000, burn: int = 500, seed: int = 1, restarts: int = 4, d: Data | None = None,
        compare_lcdm: bool = True, priors=(), rvm_growth: str = "homogeneous", fixed: dict | None = None,
        growth_rate: str = "velocity") -> FitResult:
    """Best fit, optional emcee chain, and LCDM on the same data for comparison.

    params: {name: (lo, hi, start)} flat priors; built-in models have defaults.
    priors: any of "h0_shoes", "bbn" (Gaussian; off by default).
    rvm_growth: linear growth for "rvm" with f sigma8 data: "homogeneous" (default; vacuum decays homogeneously,
        Psi = 3 nu H) or "local" (the matter equation without the nu terms, as in the simulations; the only option up
        to 2.1.3). For "flipped", "homogeneous" uses the general exchange equation with the jumps at the switches.
    fixed: {name: value} held fixed (removed from the free parameters; e.g. the flipped switches z1, z2).
    growth_rate: the growth rate compared with f sigma8 under homogeneous exchange: "velocity" (default; f_theta =
        f_delta + psi, what redshift-space distortions measure) or "density" (f_delta = dlnD/dlna; the only one up
        to Part 2 of the paper-one growth test). No effect for "local" growth or models without exchange.
    """
    from scipy.optimize import minimize
    for pr in priors:
        if pr not in PRIORS_GAUSS:
            raise ValueError(f"unknown prior {pr!r}: {', '.join(PRIORS_GAUSS)}")
    use, sn = _parse_data(data)
    builtin = isinstance(model, str)
    if builtin and model not in PARAMS:
        raise ValueError(f"built-in models: {', '.join(PARAMS)}")
    params = params or (_builtin_params(model, use) if builtin else None)
    if params is None:
        raise ValueError("a factory needs params")
    fixed = dict(fixed or {})
    params = {k: v for k, v in params.items() if k not in fixed}
    names = list(params)
    if not builtin:
        need = REQUIRED + (("sigma8",) if "fsigma8" in use else ())
        for r in need:
            if r not in names:
                raise ValueError(f"params must include {need}")
    elif "fsigma8" in use and "sigma8" not in names:
        raise ValueError("f sigma8 data need a sigma8 parameter")
    lo = np.array([params[n][0] for n in names], float)
    hi = np.array([params[n][1] for n in names], float)
    x0 = np.array([params[n][2] if len(params[n]) > 2 else 0.5 * (params[n][0] + params[n][1]) for n in names], float)
    if d is None:
        d = load_data(sn)
    if rvm_growth not in ("homogeneous", "local"):
        raise ValueError(f"rvm_growth must be 'homogeneous' or 'local', not {rvm_growth!r}")
    if growth_rate not in ("velocity", "density"):
        raise ValueError(f"growth_rate must be 'velocity' or 'density', not {growth_rate!r}")
    parts_of = (lambda p: _builtin_model(model, {**fixed, **p}, use, d, rvm_growth, growth_rate)) if builtin else \
        (lambda p: _user_model(model, {**fixed, **p}, use, d))

    def chi2(x):
        if np.any(x < lo) or np.any(x > hi):
            return np.inf
        try:
            q = dict(zip(names, x))
            s = sum(parts_of(q).values())
            for pr in priors:
                name, mu, sd = PRIORS_GAUSS[pr]
                s += ((q[name] - mu) / sd) ** 2
        except (ValueError, FloatingPointError, ZeroDivisionError, OverflowError):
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
    pb = dict(zip(names, best.x))
    parts = parts_of(pb)
    if compare_lcdm and not (builtin and model == "lcdm"):
        ref = fit("lcdm", None, data=data, d=d, restarts=restarts, seed=seed, compare_lcdm=False, priors=priors)
        cl, bl = ref.chi2, ref.best
    else:
        cl, bl = float(best.fun), pb
    for pr in priors:
        name, mu, sd = PRIORS_GAUSS[pr]
        parts[pr] = ((pb[name] - mu) / sd) ** 2
    res = FitResult(model if builtin else getattr(model, "__name__", "user"), names, pb, float(best.fun), parts,
                    _n_points(d, use) + len(priors), float(cl), bl, data=tuple(data) + tuple(priors))
    res.extra["citations"] = citations(data, priors)
    if chain:
        from ..constants import require_emcee
        emcee = require_emcee()
        p0 = np.clip(best.x + 1e-3 * (hi - lo) * rng.normal(size=(nwalkers, len(best.x))), lo, hi)
        s = emcee.EnsembleSampler(nwalkers, len(best.x), lambda q: -0.5 * chi2(q))
        # seed emcee's own generator too (it otherwise draws from an unseeded RandomState), so a given seed gives
        # the same chain
        s.run_mcmc(emcee.State(p0, random_state=np.random.RandomState(seed).get_state()), nsteps, progress=False)
        res.chain = s.get_chain(discard=burn, flat=True)
        try:
            res.tau = s.get_autocorr_time(discard=burn, quiet=True)
        except Exception:
            res.tau = np.full(len(best.x), np.nan)
    return res
