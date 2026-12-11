"""Background-cosmology likelihoods: DESI DR2 BAO, SN Ia (Pantheon+, DES-Y5, Union3, DES-Dovekie; M profiled) and the
compressed CMB prior (theta*, omega_b, omega_bc) from DESI DR2 App. A. Models: lcdm, cpl (w0wa), rvm, flipped.

    from cosmology_sims import likelihoods as L
    L.fetch_all()                      # once: downloads the pinned data to $COSMOLOGY_SIMS_DATA (~/.cache/cosmology-sims/data)
    d = L.load_data("pantheon+")
    x, chi2 = L.best_fit("cpl", d)
    chain, x0, tau = L.sample("cpl", d, nsteps=2000)   # emcee
    res = L.fit(my_E_factory, params)  # your own E(z): see likelihoods.fit

The code is paper one's (cosmology-sims v1.0.1, python/p1) with the background from cosmology_sims._core.
"""
from .core import SnLikelihood, bao_theory
from .data import BaoData, SnData, fetch_all, load_desi_dr2, load_sn
from .inference import Data, best_fit, chi2_parts, load_data, log_like, profile_nu, sample
from .models import PARAMS, PRIORS, Theory, in_prior, theory
from .fit import FitResult, fit, lcdm_E, omega_de

__all__ = ["SnLikelihood", "bao_theory", "BaoData", "SnData", "fetch_all", "load_desi_dr2", "load_sn", "Data",
           "best_fit", "chi2_parts", "load_data", "log_like", "profile_nu", "sample", "PARAMS", "PRIORS", "Theory",
           "in_prior", "theory", "FitResult", "fit", "lcdm_E", "omega_de"]
