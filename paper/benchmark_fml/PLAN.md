# Benchmark plan: cosmology-sims vs FML COLA/PM N-body (frozen before any comparison run)

Purpose: answer the Astronomy and Computing desk rejection, point (1): no head-to-head comparison with an existing
approximate modified-gravity code. This file was committed and pushed before any of the comparison runs below.
Results go in `RESULTS.md` and `results.csv` in this folder. Every failure is recorded there, not rerun away.

## Codes and machine

| item | value |
|---|---|
| cosmology-sims | 2.1.4 (PyPI wheel, Rust core) |
| comparison code | FML `SimulationCode/nbody`, github.com/HAWinther/FML commit bb2bb02 |
| why FML, not MG-PICOLA | FML builds serially here with standard packages (FFTW3, GSL, Lua 5.4), is maintained, and has exact (non-COLA-approximate) multigrid solvers for both f(R) and DGP. MG-PICOLA (MG-PICOLA-PUBLIC bd3bb73, last change 2022) needs an MPI compiler and MPI FFTW; it was not built. |
| FML build | `make USE_MPI=false USE_HDF5=false` with g++, OpenMP on |
| machine | cloud VM, 4-core Intel Xeon @ 2.10 GHz (1 thread per core), 15 GB RAM, no swap, Ubuntu 24.04.5 LTS, Python 3.13 |
| threads | 4 OpenMP threads per run, one run at a time |

This is the cloud machine of the Claude session, not Eli's Mac. Eli asked for it to be run here.

## Frozen settings (identical in both codes)

| setting | value |
|---|---|
| particles | 128³ |
| box | 256 Mpc/h (k_f = 0.0245, particle Nyquist 1.57 h/Mpc) |
| force mesh | 128³ |
| method | particle-mesh with no COLA in both codes (cosmology-sims runs the screened models as PM only) |
| time steps | 200 kick-drift-kick steps, log-spaced in a, from a = 0.02 to 1 |
| start | z = 49, Zel'dovich (1LPT) |
| initial conditions | one particle set per seed, made by cosmology-sims (seeds 1, 2, 3) and written as a Gadget-2 snapshot; FML reads it with `ic_random_field_type = "read_particles"` and `ic_reconstruct_exact = true`. The same set is used for GR, F5 and nDGP. Pipeline check: FML's reconstructed start positions match cosmology-sims' to 8e-6 Mpc/h. |
| cosmology | cosmology-sims default: h 0.674, Ω_m 0.315, Ω_b 0.049, Ω_Λ 0.685, n_s 0.965, σ8 0.811, Eisenstein–Hu no-wiggle P(k); flat, no radiation, no neutrinos. FML gets the same P(k) as a table (`pk_lin_z0_cs.txt`) and has radiation switched off (T_CMB 1e-6 K, N_eff 0) to match. |
| f(R) | Hu–Sawicki, n = 1, \|f_R0\| = 1e-5 (F5), exact screened solver in both (cosmology-sims Newton + CG; FML multigrid) |
| nDGP | normal branch, r_c H0 = 1, ΛCDM background, exact screened solver in both (cosmology-sims Newton + BiCGSTAB; FML multigrid) |
| force assignment | FML: TSC with window deconvolution, chosen to match cosmology-sims' `deconv=2` default. With FML's default (CIC, no deconvolution) GR differed by 10% at k = 0.1 and 31% at k = 0.3 in a 64³ smoke test, which is a setting mismatch, not a code difference. |
| output | z = 0 particle positions only |

## Measurements

- P(k) from the z = 0 positions with one estimator for both codes (`pk.py`): CIC on a 128³ grid, CIC window divided
  out, no shot-noise subtraction, bins of width k_f, values at k = 0.1, 0.3, 1 h/Mpc by log interpolation.
- Boost B = P_model / P_GR, taken within one code and one seed, so seed variance cancels.
- Mean ± standard error over the 3 seeds (SE = sample standard deviation / √3). Model differences between codes are
  paired by seed.
- Wall time: the whole process (setup + run + snapshot write), from the outside. Peak memory: maximum resident set
  size from `/usr/bin/time -v`. cosmology-sims runs as a Python process, so its figures include the interpreter
  and NumPy (about 40 MB).

## Pass marks (fixed now)

| test | k = 0.1 | k = 0.3 | k = 1 | applies to |
|---|---|---|---|---|
| GR agreement: \|P_cs / P_FML − 1\| | ≤ 0.5% | ≤ 0.5% | ≤ 1% | mean over seeds |
| F5 boost: \|B_cs − B_FML\| | ≤ 0.01 | ≤ 0.01 | ≤ 0.02 | mean of paired differences |
| nDGP boost: \|B_cs − B_FML\| | ≤ 0.01 | ≤ 0.01 | ≤ 0.02 | mean of paired differences |
| wall time: cosmology-sims / FML | ≤ 2 | | | each model, mean over seeds |
| peak memory: cosmology-sims / FML | ≤ 1.5 | | | each model, mean over seeds |

Why these: with identical initial conditions and force settings, the two GR codes should agree almost to the
particle; 0.5% leaves room for different time-stepping and kick details. The boost marks are the size of the
spread usually quoted between approximate MG methods and full N-body (1–2% at k ≲ 1 h/Mpc). The cost marks say
cosmology-sims should not be grossly slower or heavier than a compiled C++ code of the same kind. A failure on a
cost mark is a finding to report, not a reason to change the runs. The MG ratios are only read as a code
comparison if the GR mark passes.

## What came before the freeze (pipeline checks, not results)

32³ and 64³ runs (box 256, 50 steps) were used only to get the pipeline working: Gadget export, FML reading it,
units, and matching force settings. After the TSC + deconvolution setting, GR at 64³ matched to an rms position
difference of 3e-4 Mpc/h. The f(R) and nDGP smoke runs used FML's earlier CIC setting and are not used anywhere.

## Run

```
python run_all.py runs/ /path/to/FML/FML/SimulationCode/nbody /path/to/FML/FML/SimulationCode/parameterfile.lua
python measure.py runs/
```

Order per seed: cosmology-sims GR (writes the shared ICs), FML GR, then F5 and nDGP in each code. Raw particle
files are not committed (about 50 MB each); the per-run JSON, `/usr/bin/time` output, RESULTS.md and results.csv are.

## After the freeze (added once the runs were done)

The run command above originally pointed at a wrong template path (`.../nbody/parameterfile.lua`); the template is
`SimulationCode/parameterfile.lua` and the binary `SimulationCode/nbody`. Nothing else here was changed. The
fallback (FML on CIC) and the diagnostic (FML's relative multigrid stopping rule) were decided after the frozen runs
and are reported separately in RESULTS.md, with `run_fallback.sh` and `run_rel.sh`.
