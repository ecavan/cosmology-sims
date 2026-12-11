"""E2c (instructor 2026-12-11, data pack): the optional BBN prior on omega_b reproduces DESI DR2's BAO+BBN Hubble constant.
DESI DR2 (arXiv:2503.14738): BBN prior omega_b = 0.02218 +- 0.00055 (Sec. subsec:bbn, eq. BBN_LCDM, from Schoeneberg 2024);
DESI+BBN in flat LCDM: H0 = 68.51 +- 0.58 km/s/Mpc (eq. H0_BAO+BBN; Cobaya MCMC posterior mean).
Here: the same BAO data and prior, flat LCDM with one 0.06 eV neutrino, r_d from the CAMB early table; a deterministic
grid posterior over (h, omega_b, Omega_m) with flat priors wide enough not to matter.
Mark (fixed 2026-12-11 before the run): posterior mean H0 within 0.005 of 68.51 (its rounding) and sigma within 0.005 of 0.58.
(The SH0ES H0 prior, Riess et al. 2022, 73.04 +- 1.04, is a stored number only; it needs no reproduction.)"""
import sys, time
import numpy as np
from cosmology_sims.likelihoods.data import fetch_all, load_desi_dr2
from cosmology_sims.likelihoods.core import bao_theory
from cosmology_sims.likelihoods.early import early
from cosmology_sims.likelihoods.models import cosmology as bg
from cosmology_sims.likelihoods.fit import PRIORS_GAUSS

fetch_all()
bao = load_desi_dr2()
_, mu_b, sd_b = PRIORS_GAUSS["bbn"]
WNU = 0.06 / 93.14
hs = np.linspace(0.655, 0.715, 61)
wbs = np.linspace(mu_b - 3 * sd_b, mu_b + 3 * sd_b, 25)
oms = np.linspace(0.265, 0.33, 66)
t = time.time()
lp = np.empty((len(hs), len(wbs), len(oms)))
for i, h in enumerate(hs):
    for j, wb in enumerate(wbs):
        for k, om in enumerate(oms):
            wbc = om * h * h - WNU
            if not 0.1201 < wbc < 0.1649:   # outside the early table: far in the tails here
                lp[i, j, k] = -np.inf
                continue
            c = bg(h, wb, wbc - wb)
            r = bao.value - bao_theory(c, bao, early(wb, wbc)["rs_d"])
            lp[i, j, k] = -0.5 * (r @ bao.inv_cov @ r + ((wb - mu_b) / sd_b) ** 2)
p = np.exp(lp - lp.max())
ph = p.sum((1, 2)); ph /= ph.sum()
H0 = 100 * hs
m = (H0 * ph).sum(); s = np.sqrt(((H0 - m) ** 2 * ph).sum())
po = p.sum((0, 1)); po /= po.sum()
mo = (oms * po).sum(); so = np.sqrt(((oms - mo) ** 2 * po).sum())
print(f"DESI+BBN: H0 = {m:.3f} +- {s:.3f} (published 68.51 +- 0.58); Omega_m = {mo:.5f} +- {so:.5f} (published, table "
      f"tab:cosmo_constraints, DESI+BBN row: 0.2977 +- 0.0086; not the mark); grid {time.time() - t:.0f} s")
print(f"posterior mass at the H0 grid edges {ph[0]:.1e}, {ph[-1]:.1e}; Omega_m edges {po[0]:.1e}, {po[-1]:.1e}; "
      f"points outside the early table: {np.isinf(lp).sum()} of {lp.size}")
ok = abs(m - 68.51) < 0.005 and abs(s - 0.58) < 0.005
print("E2c", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
