"""One cosmology object shared by the background, the likelihoods and the simulations."""
from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np

from . import _core


@dataclass
class Cosmology:
    """Flat cosmology. omega_m, omega_b are today's density fractions (Omega, not omega = Omega h^2).

    model: "lcdm", "cpl" (w0, wa), "rvm" (nu) or "flipped" (nu, z1, z2) for the background. The simulations
    (Gravity, Symmetron) use flat LCDM with this omega_m; they refuse other models.
    The background includes photons and neutrinos (n_eff, m_nu); the simulations' background is matter + Lambda.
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
        """Linear P(k) in (Mpc/h)^3 at redshift z (Eisenstein & Hu no-wiggle, normalised to sigma8), k in h/Mpc."""
        p = np.array(_core.linear_pk(list(np.atleast_1d(k).astype(float)), self.omega_m, self.omega_b, self.h, self.ns,
                                     self.sigma8))
        return p * self.growth(1 / (1 + z))[0] ** 2

    def require_lcdm(self):
        if self.model != "lcdm":
            raise ValueError("the simulations use flat LCDM; this Cosmology has model=%r" % self.model)

    def to_dict(self) -> dict:
        return asdict(self)
