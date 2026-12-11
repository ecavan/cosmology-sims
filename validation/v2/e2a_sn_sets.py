"""E2a (instructor 2026-12-11, data pack): Union3 and DES-SN5YR. Our compressed CMB is not the DESI DR2 paper's full CMB
(its BAO+CMB+SN w0wa rows, arXiv:2503.14738 table tab:cosmo_constraints, use the full CMB likelihoods), so, as the
instructor allowed, each SN paper's own flat-LCDM Omega_m from SNe alone is reproduced:
  Union3 (Rubin et al. 2023, arXiv:2311.12098, table tab:cosmoconstraints, "Flat LCDM, SNe"): chi2 = 24.0 (20 dof),
      Omega_m = 0.356 +0.028 -0.026 (50th percentile and 15.9 / 84.1 per cent, their Sec. on credible intervals);
  DES-SN5YR (DES Collaboration 2024, arXiv:2401.02929, Sec. 1): Omega_M = 0.352 +- 0.017 (SNe alone, systematics included).
Method: flat-LCDM grid posterior in Omega_m (flat prior 0.05-0.8, 1501 points), the absolute magnitude profiled
analytically (SnLikelihood), h = 0.6736 (irrelevant: degenerate with M).
Marks (fixed 2026-12-11 before the run): Union3 median 0.356 +- 0.0005 and chi2_min 24.0 +- 0.05; DES-SN5YR mean
0.352 +- 0.0005. (The instructor's criterion: one published number within its rounding per data set.)"""
import sys
import numpy as np
from cosmology_sims._core import Background
from cosmology_sims.likelihoods.data import fetch_all, load_sn
from cosmology_sims.likelihoods.core import SnLikelihood

fetch_all()
H, OB = 0.6736, 0.02237
oms = np.linspace(0.05, 0.8, 1501)
res = {}
for name in ("union3", "des5y", "pantheon+"):
    L = SnLikelihood(load_sn(name))
    chi = np.array([L.chi2(Background(h=H, ombh2=OB, omch2=om * H * H - OB)) for om in oms])
    p = np.exp(-0.5 * (chi - chi.min())); p /= p.sum(); c = np.cumsum(p)
    mean = (oms * p).sum(); sd = np.sqrt(((oms - mean) ** 2 * p).sum())
    med, lo, hi = (np.interp(q, c, oms) for q in (0.5, 0.159, 0.841))
    res[name] = (chi.min(), mean, med)
    print(f"{name:9s} N = {len(L.d.mu_obs)}: chi2_min {chi.min():.2f} at Omega_m {oms[chi.argmin()]:.4f}; mean {mean:.4f} +- {sd:.4f}; "
          f"median {med:.4f} +{hi - med:.4f} -{med - lo:.4f}")
u_chi = abs(res["union3"][0] - 24.0) < 0.05
u_med = abs(res["union3"][2] - 0.356) < 0.0005
d_mean = abs(res["des5y"][1] - 0.352) < 0.0005
print(f"Union3 chi2 24.0: {'PASS' if u_chi else 'FAIL'}; Union3 median 0.356: {'PASS' if u_med else 'FAIL'}; "
      f"DES-SN5YR mean 0.352: {'PASS' if d_mean else 'FAIL'}")
print("E2a (instructor's criterion, one number per set):", "PASS" if (u_chi or u_med) and d_mean else "FAIL")
print("E2a (my combined mark):", "PASS" if u_chi and u_med and d_mean else "FAIL")
