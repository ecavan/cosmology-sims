"""One cosmology object shared by the background, the likelihoods and the simulations."""
from __future__ import annotations

import math
from dataclasses import dataclass, fields, replace

import numpy as np

from . import _core


@dataclass
class Cosmology:
    """Flat cosmology; omega_m and omega_b are today's density fractions.

    model: "lcdm", "cpl" (w0, wa), "rvm" (nu) or "flipped" (nu, z1, z2).
    E, matter: your own E(a) = H / H0 and, if matter is not conserved, m(a) = a^3 rho_m / rho_m0.
    V, dV, phi_i: quintessence from a potential (cosmology_sims.quintessence).
    Linear spectrum: Eisenstein & Hu no-wiggle normalised to sigma8, or a table (`with_pk_table`, `with_pk_file`,
    `with_camb`, `with_class`).
    The simulations use matter + dark energy (no radiation); Symmetron needs "lcdm".
    """
    h: float = 0.674
    omega_m: float = 0.315
    omega_b: float = 0.049
    sigma8: float = 0.811
    ns: float = 0.965
    model: str = "lcdm"
    w0: float = -1.0
    wa: float = 0.0
    nu: float = 0.0
    z1: float = 1.0
    z2: float = 2.0
    m_nu: float = 0.0
    n_eff: float = 3.044
    t_cmb: float = 2.7255
    pk_table: tuple | None = None   # (k [h/Mpc], P [(Mpc/h)^3]) at z = 0, or None for EH no-wiggle
    pk_source: str = "eh-nowiggle"
    e_func: object = None           # user E(a) = H / H0 (set with Cosmology(E=...))
    matter_func: object = None      # user a^3 rho_m(a) / rho_m0 (Cosmology(matter=...))
    quintessence: object = None     # a solved scalar-field background (Cosmology(V=, dV=, phi_i=); cosmology_sims.quintessence)

    def __post_init__(self):
        if self.quintessence is not None and self.e_func is None:
            q = self.quintessence
            self.e_func = lambda a: float(q.E(a))
        if self.e_func is not None:
            self.model = "custom"
            if abs(self.e_func(1.0) - 1) > 1e-10:
                raise ValueError("E(a = 1) must be 1")

    def pm_background(self):
        """(E(a), m(a)) for the simulations (no radiation), or None for flat LCDM.

        cpl: E^2 = Om a^-3 + (1 - Om) a^(-3 (1 + w0 + wa)) e^(-3 wa (1 - a)).
        rvm: E^2 = (Om a^(-3 (1 - nu)) + 1 - Om - nu) / (1 - nu), m(a) = a^(3 nu).
        """
        om = self.omega_m
        if self.e_func is not None:
            return self.e_func, self.matter_func
        if self.model == "lcdm":
            return None
        if self.model == "cpl":
            w0, wa = self.w0, self.wa
            return (lambda a: math.sqrt(om / a**3 + (1 - om) * a ** (-3 * (1 + w0 + wa)) * math.exp(-3 * wa * (1 - a)))), None
        if self.model == "rvm":
            nu = self.nu
            return (lambda a: math.sqrt((om * a ** (-3 * (1 - nu)) + 1 - om - nu) / (1 - nu))), (lambda a: a ** (3 * nu))
        raise ValueError(f"the simulations take lcdm, cpl, rvm or a custom E; this Cosmology has model={self.model!r}")

    @property
    def background(self) -> "_core.Background":
        h2 = self.h * self.h
        return _core.Background(h=self.h, ombh2=self.omega_b * h2, omch2=(self.omega_m - self.omega_b) * h2,
                                neff=self.n_eff, tcmb=self.t_cmb, model=self.model, w0=self.w0, wa=self.wa,
                                nu=self.nu, m_nu=self.m_nu, z1=self.z1, z2=self.z2)

    def E(self, z):
        """H(z) / H0"""
        if self.e_func is not None:
            return np.array([self.e_func(1 / (1 + x)) for x in np.atleast_1d(z).astype(float)])
        return np.array(self.background.e_of_z(list(np.atleast_1d(z).astype(float))))

    def comoving_distance(self, z):
        """Mpc (not Mpc/h)"""
        if self.e_func is not None:
            from scipy.integrate import quad
            dh = 299792.458 / (100 * self.h)
            return np.array([dh * quad(lambda x: 1 / self.E(x)[0], 0, zz, epsabs=0, epsrel=1e-10)[0] for zz in np.atleast_1d(z)])
        return np.array(self.background.d_m(list(np.atleast_1d(z).astype(float))))

    def luminosity_distance(self, z):
        """Mpc"""
        if self.e_func is not None:
            return self.comoving_distance(z) * (1 + np.atleast_1d(z))
        return np.array(self.background.d_l(list(np.atleast_1d(z).astype(float))))

    def angular_diameter_distance(self, z):
        z = np.atleast_1d(z).astype(float)
        return self.comoving_distance(z) / (1 + z)

    def w_eff(self, z):
        """Equation of state an observer infers for the dark energy (matter anchored at high z)."""
        return np.array(self.background.w_eff(list(np.atleast_1d(z).astype(float))))

    def fit_cpl(self, z_max: float = 2.5):
        """(w0, wa, rms) of the CPL form closest to w_eff over 0 < z <= z_max."""
        return self.background.fit_cpl(z_max)

    def growth(self, a):
        """Linear growth factor D(a) of flat LCDM with omega_m, D(1) = 1."""
        return np.array([_core.growth(self.omega_m, float(x)) for x in np.atleast_1d(a)])

    def linear_pk(self, k, z: float = 0.0):
        """Linear P(k) [(Mpc/h)^3] at redshift z for k in h/Mpc, grown with this model's own D(z) / D(0)
        (the cs.growth ODE with its defaults, so homogeneous vacuum decay for "rvm"; flat LCDM growth(a) for "lcdm")."""
        k = np.atleast_1d(k).astype(float)
        if self.pk_table is not None:
            lk, lp = np.log(self.pk_table[0]), np.log(self.pk_table[1])
            x = np.log(k)
            i = np.clip(np.searchsorted(lk, x), 1, len(lk) - 1)
            p = np.exp(lp[i - 1] + (lp[i] - lp[i - 1]) * (x - lk[i - 1]) / (lk[i] - lk[i - 1]))
        else:
            p = np.array(_core.linear_pk(list(k), self.omega_m, self.omega_b, self.h, self.ns, self.sigma8))
        return p * self._growth_ratio(z) ** 2

    def _growth_ratio(self, z: float) -> float:
        """D(z) / D(0): flat LCDM via growth(a); other backgrounds via the cs.growth ODE (GR, scale-independent)."""
        if z == 0:
            return 1.0
        try:
            bg = self.pm_background()
        except ValueError:
            raise ValueError(f"linear_pk at z != 0 needs a background the growth ODE takes (lcdm, cpl, rvm or a "
                             f"custom E); model={self.model!r}") from None
        if bg is None:
            return float(self.growth(1 / (1 + z))[0])
        from .growth import _decay_nu, _path
        D, _ = _path(self, None, [0.1], [1 / (1 + z), 1.0], _decay_nu(self))
        return float(D[0, 0] / D[0, 1])

    def with_pk_table(self, k, p, source: str = "table") -> "Cosmology":
        """A copy using the tabulated linear P(k) at z = 0 (k in h/Mpc increasing, P in (Mpc/h)^3)."""
        k, p = np.asarray(k, float), np.asarray(p, float)
        if k.ndim != 1 or k.shape != p.shape or len(k) < 2 or np.any(np.diff(k) <= 0) or np.any(k <= 0) or np.any(p <= 0):
            raise ValueError("need increasing positive k and positive P of equal length")
        return replace(self, pk_table=(k, p), pk_source=source)

    def with_pk_file(self, path) -> "Cosmology":
        """A copy using a CAMB/CLASS text file: first two columns k [h/Mpc], P [(Mpc/h)^3]; '#' lines skipped."""
        d = np.loadtxt(path, comments="#")
        return self.with_pk_table(d[:, 0], d[:, 1], source=f"file:{path}")

    def with_camb(self, kmax: float = 50.0, npoints: int = 1000) -> "Cosmology":
        """A copy with the linear matter P(k) at z = 0 from CAMB (needs `camb`), rescaled to this sigma8."""
        import camb
        h = self.h
        pars = camb.set_params(H0=100 * h, ombh2=self.omega_b * h * h, omch2=(self.omega_m - self.omega_b) * h * h,
                               ns=self.ns, As=2e-9, mnu=self.m_nu, num_massive_neutrinos=1 if self.m_nu > 0 else 0,
                               TCMB=self.t_cmb, WantTransfer=True)
        pars.set_matter_power(redshifts=[0.0], kmax=1.2 * kmax * h, nonlinear=False)
        res = camb.get_results(pars)
        kh, _, pk = res.get_matter_power_spectrum(minkh=1e-4, maxkh=kmax, npoints=npoints)
        return self.with_pk_table(kh, pk[0] * (self.sigma8 / res.get_sigma8_0()) ** 2, source=f"camb {camb.__version__}")

    def with_class(self, kmax: float = 50.0, npoints: int = 1000) -> "Cosmology":
        """A copy with the linear matter P(k) at z = 0 from CLASS (needs `classy`), rescaled to this sigma8."""
        from classy import Class
        h = self.h
        c = Class()
        c.set({"h": h, "Omega_b": self.omega_b, "Omega_cdm": self.omega_m - self.omega_b, "n_s": self.ns, "A_s": 2e-9,
               "T_cmb": self.t_cmb, "N_ur": self.n_eff, "output": "mPk", "P_k_max_h/Mpc": 1.2 * kmax, "z_max_pk": 0.0})
        c.compute()
        k = np.geomspace(1e-4, kmax, npoints)
        p = np.asarray(c.get_pk_all(k * h, 0.0, pk_output="linear")) * h**3 * (self.sigma8 / c.sigma8()) ** 2
        import classy
        out = self.with_pk_table(k, p, source=f"class {classy.__version__}")
        c.struct_cleanup(); c.empty()
        return out

    def require_custom_ok(self):
        self.pm_background()

    def require_lcdm(self):
        if self.model != "lcdm":
            raise ValueError("the simulations use flat LCDM; this Cosmology has model=%r" % self.model)

    def to_dict(self) -> dict:
        d = {f.name: getattr(self, f.name) for f in fields(self)}
        d["e_func"] = d["matter_func"] = d["quintessence"] = None  # callables are not saved: pass the Cosmology again
        if self.pk_table is not None:
            d["pk_table"] = [list(map(float, self.pk_table[0])), list(map(float, self.pk_table[1]))]
        return d


_dataclass_init = Cosmology.__init__


def _init(self, *args, E=None, matter=None, V=None, dV=None, phi_i=None, dphi_i=0.0, **kw):
    if V is not None:
        if dV is None or phi_i is None:
            raise ValueError("quintessence needs V, dV and phi_i")
        from .quintessence import Quintessence
        kw["quintessence"] = Quintessence(V, dV, phi_i, kw.get("omega_m", 0.315), dphi_i)
    if E is not None:
        kw["e_func"] = E
    if matter is not None:
        kw["matter_func"] = matter
    _dataclass_init(self, *args, **kw)


Cosmology.__init__ = _init
