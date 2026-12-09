"""One cosmology object shared by the background, the likelihoods and the simulations."""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace

import numpy as np

from . import _core


@dataclass
class Cosmology:
    """Flat cosmology. omega_m, omega_b are today's density fractions (Omega, not omega = Omega h^2).

    model: "lcdm", "cpl" (w0, wa), "rvm" (nu) or "flipped" (nu, z1, z2) for the background. The simulations
    (Gravity, Symmetron) use flat LCDM with this omega_m; they refuse other models.
    The background includes photons and neutrinos (n_eff, m_nu); the simulations' background is matter + Lambda.

    Linear spectrum: Eisenstein & Hu no-wiggle normalised to sigma8 (default), or a table set with `with_pk_table`,
    `with_pk_file` (CAMB / CLASS text output: first two columns k [h/Mpc], P [(Mpc/h)^3] at z = 0) or computed with
    `with_camb()` / `with_class()` (normalised to sigma8). A table is used as given (its own normalisation).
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

    @property
    def background(self) -> "_core.Background":
        h2 = self.h * self.h
        return _core.Background(h=self.h, ombh2=self.omega_b * h2, omch2=(self.omega_m - self.omega_b) * h2,
                                neff=self.n_eff, tcmb=self.t_cmb, model=self.model, w0=self.w0, wa=self.wa,
                                nu=self.nu, m_nu=self.m_nu, z1=self.z1, z2=self.z2)

    def E(self, z):
        """H(z) / H0"""
        return np.array(self.background.e_of_z(list(np.atleast_1d(z).astype(float))))

    def comoving_distance(self, z):
        """Mpc (not Mpc/h)"""
        return np.array(self.background.d_m(list(np.atleast_1d(z).astype(float))))

    def luminosity_distance(self, z):
        """Mpc"""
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
        """Linear P(k) in (Mpc/h)^3 at redshift z, k in h/Mpc: the table if set (interpolated in ln k - ln P, end
        slopes continued, as the simulations use it), else Eisenstein & Hu no-wiggle normalised to sigma8."""
        k = np.atleast_1d(k).astype(float)
        if self.pk_table is not None:
            lk, lp = np.log(self.pk_table[0]), np.log(self.pk_table[1])
            x = np.log(k)
            i = np.clip(np.searchsorted(lk, x), 1, len(lk) - 1)
            p = np.exp(lp[i - 1] + (lp[i] - lp[i - 1]) * (x - lk[i - 1]) / (lk[i] - lk[i - 1]))
        else:
            p = np.array(_core.linear_pk(list(k), self.omega_m, self.omega_b, self.h, self.ns, self.sigma8))
        return p * self.growth(1 / (1 + z))[0] ** 2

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

    def require_lcdm(self):
        if self.model != "lcdm":
            raise ValueError("the simulations use flat LCDM; this Cosmology has model=%r" % self.model)

    def to_dict(self) -> dict:
        d = asdict(self)
        if self.pk_table is not None:
            d["pk_table"] = [list(map(float, self.pk_table[0])), list(map(float, self.pk_table[1]))]
        return d
