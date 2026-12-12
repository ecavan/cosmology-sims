"""Likelihoods: DESI DR2 BAO, SN Ia (Pantheon+, DES-Y5, Union3, DES-Dovekie), compressed CMB, f sigma8.

    from cosmology_sims import likelihoods as L
    L.fetch_all()                                    # once: download the pinned data
    res = L.fit("cpl", data=["bao", "sn", "cmb"])    # or your own E(z) factory
"""
from .core import SnLikelihood, bao_theory
from .data import BaoData, SnData, fetch_all, load_desi_dr2, load_sn
from .inference import Data, best_fit, chi2_parts, load_data, log_like, profile_nu, sample
from .models import PARAMS, PRIORS, Theory, in_prior, theory
from .fit import FitResult, fit, lcdm_E, omega_de

__all__ = ["SnLikelihood", "bao_theory", "BaoData", "SnData", "fetch_all", "load_desi_dr2", "load_sn", "Data",
           "best_fit", "chi2_parts", "load_data", "log_like", "profile_nu", "sample", "PARAMS", "PRIORS", "Theory",
           "in_prior", "theory", "FitResult", "fit", "lcdm_E", "omega_de"]
