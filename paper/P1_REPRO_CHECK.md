# Paper one: reproducibility check from the PyPI release

**Date:** 2026-12-12 (overnight). **Result: identical.** All three chains the paper leans on reproduce **bit for bit**
from a clean PyPI install of cosmology-sims 2.1.4. Every parameter mean and sd, every derived quantity, every χ² by
data set, the totals, ΔAIC and ΔBIC, and the best fits are equal to the repo's `paper/p1_results/*.json` at full
double precision. Of 86 compared numbers, 0 differ even in the last bit, so none differ in a printed digit.

## How

**Environment:** a fresh directory outside the repo (the session scratchpad); the repo's working tree was not used.
- `python3 -m venv` → Python 3.14.7.
- `pip install cosmology-sims==2.1.4 emcee` from PyPI: the cp39-abi3 macOS arm64 wheel, numpy 2.5.5, scipy
  1.18.1, emcee 3.1.6.
- Machine: Apple M4 Pro (arm64), macOS 26.6.2.

**The reference numbers** (`paper/p1_results/`) came from the development build (maturin develop) with
Python 3.13.18 and numpy 2.5.4, the same scipy and emcee. So the interpreter, the numpy patch release and the build
of the Rust core all differ between the two runs. The results still agree exactly.

**Scripts:** `paper/p1_growth_fit.py` and `paper/run_p1d.sh` copied from tag v2.1.4 (commit 5bb538c) with
`git show v2.1.4:…`.
- The three specs were run with `run_p1d.sh`'s environment and command lines (a three-line wrapper; seed 1,
  32 × 8000, burn 1500, one core each, nice 15).
- Data: the same DESI DR2 BAO, Pantheon+ and compressed-CMB files (`COSMOLOGY_SIMS_DATA` as in `run_p1d.sh`).

**Chains:**
1. flipped RVM, switches fixed at (1.22, 2.16), BAO + SN + CMB (755 s);
2. the same + f σ8, velocity growth rate (2999 s);
3. ΛCDM + f σ8 (2657 s).

**Comparison:** each JSON number at full precision and at the digits the report prints, plus the flat chains
(208 000 samples each) bit for bit against the repo's `out/chain_p1_*.npy` from the seeded run.

## Result

| chain | flat chain bitwise identical | (N − burn)/τ | numbers compared | full-precision differences | printed-digit differences |
|---|---|---|---|---|---|
| flipped fixed, B+S+C | yes (208 000 × 4) | 139.002 = 139.002 | 25 | 0 | 0 |
| flipped fixed, + f σ8 (velocity) | yes (208 000 × 5) | 113.963 = 113.963 | 32 | 0 | 0 |
| ΛCDM, + f σ8 | yes (208 000 × 4) | 133.674 = 133.674 | 29 | 0 | 0 |

The derived quantities (Ω_m, S8) are computed on a random subsample of the chain with a fixed generator seed, so
they are identical too.

## Full comparison

### flipped_fixed_bao+sn+cmb_homogeneous

- flat chain (208000 × 4): bitwise identical: **True**
- (N − burn)/τ: 139.002 vs 139.002

| quantity | repo (dev build) | PyPI 2.1.4 | abs diff | printed digits equal |
|---|---|---|---|---|
| h mean | 0.6796506442 | 0.6796506442 | 0.00e+00 | yes |
| h sd | 0.003173768247 | 0.003173768247 | 0.00e+00 | yes |
| omega_b mean | 0.02221559172 | 0.02221559172 | 0.00e+00 | yes |
| omega_b sd | 0.0001307093748 | 0.0001307093748 | 0.00e+00 | yes |
| omega_bc_star mean | 0.141551286 | 0.141551286 | 0.00e+00 | yes |
| omega_bc_star sd | 0.0008775522709 | 0.0008775522709 | 0.00e+00 | yes |
| nu_f mean | 0.08802149708 | 0.08802149708 | 0.00e+00 | yes |
| nu_f sd | 0.03130492019 | 0.03130492019 | 0.00e+00 | yes |
| Omega_m mean | 0.3465897696 | 0.3465897696 | 0.00e+00 | yes |
| Omega_m sd | 0.01766192576 | 0.01766192576 | 0.00e+00 | yes |
| H0 mean | 67.96506442 | 67.96506442 | 0.00e+00 | yes |
| H0 sd | 0.3173768247 | 0.3173768247 | 0.00e+00 | yes |
| χ²_bao | 9.158136193 | 9.158136193 | 0.00e+00 | yes |
| χ²_sn | 1386.043258 | 1386.043258 | 0.00e+00 | yes |
| χ²_cmb | 0.01689675715 | 0.01689675715 | 0.00e+00 | yes |
| chi2 | 1395.218291 | 1395.218291 | 0.00e+00 | yes |
| chi2_lcdm | 1403.265558 | 1403.265558 | 0.00e+00 | yes |
| daic | -6.047266809 | -6.047266809 | 0.00e+00 | yes |
| dbic | -0.6720110311 | -0.6720110311 | 0.00e+00 | yes |
| best h | 0.6796925934 | 0.6796925934 | 0.00e+00 | yes |
| best omega_b | 0.02221348927 | 0.02221348927 | 0.00e+00 | yes |
| best omega_bc_star | 0.1415518549 | 0.1415518549 | 0.00e+00 | yes |
| best nu_f | 0.08826514926 | 0.08826514926 | 0.00e+00 | yes |
| best Omega_m | 0.3460624625 | 0.3460624625 | 0.00e+00 | yes |
| best H0 | 67.96925934 | 67.96925934 | 0.00e+00 | yes |

### flipped_fixed_bao+sn+cmb+fsigma8_homogeneous_velocity

- flat chain (208000 × 5): bitwise identical: **True**
- (N − burn)/τ: 113.963 vs 113.963

| quantity | repo (dev build) | PyPI 2.1.4 | abs diff | printed digits equal |
|---|---|---|---|---|
| h mean | 0.6798264891 | 0.6798264891 | 0.00e+00 | yes |
| h sd | 0.003190724374 | 0.003190724374 | 0.00e+00 | yes |
| omega_b mean | 0.02221745459 | 0.02221745459 | 0.00e+00 | yes |
| omega_b sd | 0.0001306440749 | 0.0001306440749 | 0.00e+00 | yes |
| omega_bc_star mean | 0.1414944774 | 0.1414944774 | 0.00e+00 | yes |
| omega_bc_star sd | 0.0008671673648 | 0.0008671673648 | 0.00e+00 | yes |
| nu_f mean | 0.0871433514 | 0.0871433514 | 0.00e+00 | yes |
| nu_f sd | 0.03077779152 | 0.03077779152 | 0.00e+00 | yes |
| sigma8 mean | 0.6766731844 | 0.6766731844 | 0.00e+00 | yes |
| sigma8 sd | 0.03781884474 | 0.03781884474 | 0.00e+00 | yes |
| Omega_m mean | 0.3463299337 | 0.3463299337 | 0.00e+00 | yes |
| Omega_m sd | 0.01732387425 | 0.01732387425 | 0.00e+00 | yes |
| H0 mean | 67.98264891 | 67.98264891 | 0.00e+00 | yes |
| H0 sd | 0.3190724374 | 0.3190724374 | 0.00e+00 | yes |
| S8 mean | 0.724325292 | 0.724325292 | 0.00e+00 | yes |
| S8 sd | 0.02955268576 | 0.02955268576 | 0.00e+00 | yes |
| χ²_bao | 9.154342787 | 9.154342787 | 0.00e+00 | yes |
| χ²_sn | 1386.052807 | 1386.052807 | 0.00e+00 | yes |
| χ²_cmb | 0.01251143235 | 0.01251143235 | 0.00e+00 | yes |
| χ²_fsigma8 | 12.74214018 | 12.74214018 | 0.00e+00 | yes |
| chi2 | 1407.961801 | 1407.961801 | 0.00e+00 | yes |
| chi2_lcdm | 1415.982303 | 1415.982303 | 0.00e+00 | yes |
| daic | -6.020501652 | -6.020501652 | 0.00e+00 | yes |
| dbic | -0.6340308033 | -0.6340308033 | 0.00e+00 | yes |
| best h | 0.6798066036 | 0.6798066036 | 0.00e+00 | yes |
| best omega_b | 0.02221583274 | 0.02221583274 | 0.00e+00 | yes |
| best omega_bc_star | 0.1415266414 | 0.1415266414 | 0.00e+00 | yes |
| best nu_f | 0.0880440639 | 0.0880440639 | 0.00e+00 | yes |
| best sigma8 | 0.6754844307 | 0.6754844307 | 0.00e+00 | yes |
| best Omega_m | 0.3457834899 | 0.3457834899 | 0.00e+00 | yes |
| best H0 | 67.98066036 | 67.98066036 | 0.00e+00 | yes |
| best S8 | 0.725198409 | 0.725198409 | 0.00e+00 | yes |

### lcdm_bao+sn+cmb+fsigma8

- flat chain (208000 × 4): bitwise identical: **True**
- (N − burn)/τ: 133.674 vs 133.674

| quantity | repo (dev build) | PyPI 2.1.4 | abs diff | printed digits equal |
|---|---|---|---|---|
| h mean | 0.6828647634 | 0.6828647634 | 0.00e+00 | yes |
| h sd | 0.002938552507 | 0.002938552507 | 0.00e+00 | yes |
| omega_b mean | 0.02236218844 | 0.02236218844 | 0.00e+00 | yes |
| omega_b sd | 0.0001212049001 | 0.0001212049001 | 0.00e+00 | yes |
| omega_bc mean | 0.1397280771 | 0.1397280771 | 0.00e+00 | yes |
| omega_bc sd | 0.0006242321011 | 0.0006242321011 | 0.00e+00 | yes |
| sigma8 mean | 0.759207111 | 0.759207111 | 0.00e+00 | yes |
| sigma8 sd | 0.02901411053 | 0.02901411053 | 0.00e+00 | yes |
| Omega_m mean | 0.3011580829 | 0.3011580829 | 0.00e+00 | yes |
| Omega_m sd | 0.003717516979 | 0.003717516979 | 0.00e+00 | yes |
| H0 mean | 68.28647634 | 68.28647634 | 0.00e+00 | yes |
| H0 sd | 0.2938552507 | 0.2938552507 | 0.00e+00 | yes |
| S8 mean | 0.7606481489 | 0.7606481489 | 0.00e+00 | yes |
| S8 sd | 0.0288678651 | 0.0288678651 | 0.00e+00 | yes |
| χ²_bao | 11.7385315 | 11.7385315 | 0.00e+00 | yes |
| χ²_sn | 1389.499985 | 1389.499985 | 0.00e+00 | yes |
| χ²_cmb | 2.028185277 | 2.028185277 | 0.00e+00 | yes |
| χ²_fsigma8 | 12.71560083 | 12.71560083 | 0.00e+00 | yes |
| chi2 | 1415.982303 | 1415.982303 | 0.00e+00 | yes |
| chi2_lcdm | 1415.982303 | 1415.982303 | 0.00e+00 | yes |
| daic | 0 | 0 | 0.00e+00 | yes |
| dbic | 0 | 0 | 0.00e+00 | yes |
| best h | 0.6828101656 | 0.6828101656 | 0.00e+00 | yes |
| best omega_b | 0.02235929825 | 0.02235929825 | 0.00e+00 | yes |
| best omega_bc | 0.1397332166 | 0.1397332166 | 0.00e+00 | yes |
| best sigma8 | 0.7592007019 | 0.7592007019 | 0.00e+00 | yes |
| best Omega_m | 0.3010906657 | 0.3010906657 | 0.00e+00 | yes |
| best H0 | 68.28101656 | 68.28101656 | 0.00e+00 | yes |
| best S8 | 0.7605795068 | 0.7605795068 | 0.00e+00 | yes |


Printed-digit differences: none.
