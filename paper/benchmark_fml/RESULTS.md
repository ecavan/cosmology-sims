# Benchmark results: cosmology-sims vs FML (see PLAN.md for the frozen settings and marks)

Machine: cloud VM, 4-core Intel Xeon @ 2.10 GHz, 15 GB RAM, Ubuntu 24.04.5 LTS; 4 threads, one run at a time.
Codes: cosmology-sims 2.1.4 (PyPI); FML nbody at HAWinther/FML bb2bb02, serial OpenMP build.
128^3 particles, box 256 Mpc/h, mesh 128, PM with 200 log-spaced KDK steps from z = 49, shared ICs, seeds 1-3.

## Summary

- GR: the two codes agree to 5e-6 in P(k) at all three k (rms particle offset 5e-4 Mpc/h). Pass.
- Frozen MG comparison: FAIL (no data). FML's exact f(R) and DGP solvers abort at step 1 with TSC assignment.
- Fallback, FML on CIC: F5 boosts agree within 0.005 (pass marks met). nDGP is 0.015 lower in FML at k = 0.1
  and 0.3, outside the 0.01 mark.
- Diagnostic: FML's default absolute stopping rule skipped the nDGP solve for the first ~100 steps. With FML's
  relative rule the nDGP boosts agree within 0.004 at all k, and FML matches linear theory at k = 0.1 as
  cosmology-sims does (linear D^2 boost from a = 0.02: 1.1433 here, 1.1437 from FML's own growth table).
- Cost: cosmology-sims is 1.3x FML's GR wall time with the frozen settings (pass), 3.2x for F5 and 8.8x for nDGP
  (vs FML CIC, relative rule), and uses 0.6-0.8x FML's peak memory.

Incidents (not code results): the first pass of FML runs failed in 0.1 s because the driver was given a wrong
template path (run_all.py arguments); they were rerun with the right path after all cosmology-sims runs, still
one at a time. One diagnostic nDGP seed-1 run overlapped a duplicate copy for 10 minutes; it was discarded
(kept as fml_ndgp_s1_cic_rel_contended) and rerun alone.

Failures: fr k=0.1 no data, fr k=0.3 no data, fr k=1.0 no data, ndgp k=0.1 no data, ndgp k=0.3 no data, ndgp k=1.0 no data, fr time no data, ndgp time no data.
Missing particle files: fml_fr_s1.npy, fml_fr_s2.npy, fml_fr_s3.npy, fml_ndgp_s1.npy, fml_ndgp_s2.npy, fml_ndgp_s3.npy.

## GR: P_cs / P_FML (same initial conditions)

| k (h/Mpc) | P_cs/P_FML | mark | pass |
|---|---|---|---|
| 0.1 | 1.00000 ± 0.00000 (n=3) | ≤ 0.5% | pass |
| 0.3 | 1.00000 ± 0.00000 (n=3) | ≤ 0.5% | pass |
| 1.0 | 1.00000 ± 0.00000 (n=3) | ≤ 1.0% | pass |

## f(R) F5, |f_R0| = 1e-5, n = 1: B = P/P_GR

| k (h/Mpc) | B cosmology-sims | B FML | B_cs - B_FML (paired) | mark | pass |
|---|---|---|---|---|---|
| 0.1 | missing | missing | | ≤ 0.01 | FAIL (no data) |
| 0.3 | missing | missing | | ≤ 0.01 | FAIL (no data) |
| 1.0 | missing | missing | | ≤ 0.02 | FAIL (no data) |

## nDGP, r_c H0 = 1: B = P/P_GR

| k (h/Mpc) | B cosmology-sims | B FML | B_cs - B_FML (paired) | mark | pass |
|---|---|---|---|---|---|
| 0.1 | missing | missing | | ≤ 0.01 | FAIL (no data) |
| 0.3 | missing | missing | | ≤ 0.01 | FAIL (no data) |
| 1.0 | missing | missing | | ≤ 0.02 | FAIL (no data) |

## Wall time and peak memory (whole process, 4 threads, one run at a time)

| model | cosmology-sims wall (s) | FML wall (s) | ratio cs/FML | cs peak RSS (MB) | FML peak RSS (MB) | ratio | time mark ≤ 2 | memory mark ≤ 1.5 |
|---|---|---|---|---|---|---|---|---|
| gr | 111.7 ± 4.0 (n=3) | 86.2 ± 2.2 (n=3) | 1.30 | 251 ± 0 (n=3) | 396 ± 0 (n=3) | 0.63 | pass | pass |
| fr | missing | | | | | | FAIL (no data) | FAIL (no data) |
| ndgp | missing | | | | | | FAIL (no data) | FAIL (no data) |

# Fallback (decided after the failure, not frozen): FML with CIC assignment

FML's exact f(R) and DGP solvers aborted at the first step with TSC assignment in this serial build
(assertion in Interpolation/ParticleGridInterpolation.h:1035, 'Too few extra slices'), so the frozen boost
marks have no FML data. Here FML runs GR, F5 and nDGP with CIC (window divided out) and its boost uses its
own CIC GR run, so the assignment choice mostly cancels. The same numeric marks are applied for information.

## FML CIC GR vs cosmology-sims GR (information only)

| k (h/Mpc) | P_cs/P_FML,CIC |
|---|---|
| 0.1 | 1.04401 ± 0.00576 (n=3) |
| 0.3 | 1.07360 ± 0.00963 (n=3) |
| 1.0 | 1.09281 ± 0.01148 (n=3) |

## F5 boost, FML CIC fallback

| k (h/Mpc) | B cosmology-sims | B FML (CIC) | B_cs - B_FML (paired) | mark | within mark |
|---|---|---|---|---|---|
| 0.1 | 1.0421 ± 0.0003 (n=3) | 1.0401 ± 0.0002 (n=3) | 0.0020 ± 0.0001 (n=3) | ≤ 0.01 | yes |
| 0.3 | 1.1126 ± 0.0013 (n=3) | 1.1077 ± 0.0011 (n=3) | 0.0049 ± 0.0003 (n=3) | ≤ 0.01 | yes |
| 1.0 | 1.1880 ± 0.0071 (n=3) | 1.1835 ± 0.0055 (n=3) | 0.0045 ± 0.0027 (n=3) | ≤ 0.02 | yes |

## nDGP boost, FML CIC fallback

| k (h/Mpc) | B cosmology-sims | B FML (CIC) | B_cs - B_FML (paired) | mark | within mark |
|---|---|---|---|---|---|
| 0.1 | 1.1417 ± 0.0020 (n=3) | 1.1268 ± 0.0018 (n=3) | 0.0149 ± 0.0003 (n=3) | ≤ 0.01 | NO |
| 0.3 | 1.1687 ± 0.0074 (n=3) | 1.1543 ± 0.0063 (n=3) | 0.0144 ± 0.0011 (n=3) | ≤ 0.01 | NO |
| 1.0 | 1.1880 ± 0.0062 (n=3) | 1.1718 ± 0.0108 (n=3) | 0.0162 ± 0.0049 (n=3) | ≤ 0.02 | yes |

## Cost with FML CIC fallback (information only)

| model | cosmology-sims wall (s) | FML CIC wall (s) | ratio | cs peak RSS (MB) | FML CIC peak RSS (MB) | ratio |
|---|---|---|---|---|---|---|
| gr | 111.7 ± 4.0 (n=3) | 54.1 ± 1.2 (n=3) | 2.06 | 251 ± 0 (n=3) | 395 ± 0 (n=3) | 0.64 |
| fr | 612.4 ± 19.1 (n=3) | 190.9 ± 2.1 (n=3) | 3.21 | 339 ± 0 (n=3) | 579 ± 5 (n=3) | 0.59 |
| ndgp | 2757.5 ± 172.3 (n=3) | 157.3 ± 2.4 (n=3) | 17.53 | 435 ± 0 (n=3) | 568 ± 0 (n=3) | 0.77 |

# Diagnostic (decided after the fallback, not frozen): FML CIC with its relative multigrid stopping rule

With FML's default absolute stopping rule (rms residual < 1e-4 for DGP, 1e-7 for f(R)) the solver ran 0 V-cycles
for about the first half of the steps (98 of 201 solves for nDGP, 110 for f(R)), so FML's fifth force lagged.
FML's parameter file offers a relative rule (residual < eps x rms of the linear source); here eps = 1e-5. With it
the nDGP solver runs 5-7 V-cycles every step. For f(R) it changed nothing (seed 1 identical to 4 decimals),
so only nDGP was rerun for all seeds. Boosts use FML's CIC GR runs.

## nDGP boost, FML CIC + relative stopping rule

| k (h/Mpc) | B cosmology-sims | B FML (CIC, rel) | B_cs - B_FML (paired) | mark | within mark |
|---|---|---|---|---|---|
| 0.1 | 1.1417 ± 0.0020 (n=3) | 1.1405 ± 0.0018 (n=3) | 0.0012 ± 0.0003 (n=3) | ≤ 0.01 | yes |
| 0.3 | 1.1687 ± 0.0074 (n=3) | 1.1671 ± 0.0072 (n=3) | 0.0016 ± 0.0004 (n=3) | ≤ 0.01 | yes |
| 1.0 | 1.1880 ± 0.0062 (n=3) | 1.1842 ± 0.0115 (n=3) | 0.0038 ± 0.0056 (n=3) | ≤ 0.02 | yes |

## F5 (seed 1 only) boost, FML CIC + relative stopping rule

| k (h/Mpc) | B cosmology-sims | B FML (CIC, rel) | B_cs - B_FML (paired) | mark | within mark |
|---|---|---|---|---|---|
| 0.1 | 1.0416 ± nan (n=1) | 1.0399 ± nan (n=1) | 0.0017 ± nan (n=1) | ≤ 0.01 | yes (n<3) |
| 0.3 | 1.1110 ± nan (n=1) | 1.1068 ± nan (n=1) | 0.0042 ± nan (n=1) | ≤ 0.01 | yes (n<3) |
| 1.0 | 1.1761 ± nan (n=1) | 1.1770 ± nan (n=1) | -0.0009 ± nan (n=1) | ≤ 0.02 | yes (n<3) |

## nDGP cost with the relative rule (information only)

| cosmology-sims wall (s) | FML CIC rel wall (s) | ratio | cs peak RSS (MB) | FML peak RSS (MB) | ratio |
|---|---|---|---|---|---|
| 2757.5 ± 172.3 (n=3) | 314.2 ± 15.5 (n=3) | 8.78 | 435 ± 0 (n=3) | 551 ± 0 (n=3) | 0.79 |
