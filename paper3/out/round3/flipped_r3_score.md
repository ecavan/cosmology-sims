## P1. Linear scales: P_model/P_twin over k <= 0.05 against [D_model/D_twin]^2, within 1 %

Expected from linear.solve from each run's own start (A/B: the core's IC growth rate; C: ic_f, its growing mode).
| variant | coupling | z | sim (mean ± SE, n) | ODE | dev | pass |
|---|---|---|---|---|---|---|
| A | flipped | 2.0 | 0.9819 ± 0.0000 (n 16) | 0.9818 | +0.0001 | PASS |
| A | flipped | 1.0 | 0.9836 ± 0.0000 (n 16) | 0.9836 | +0.0001 | PASS |
| A | flipped | 0.5 | 0.9698 ± 0.0000 (n 16) | 0.9695 | +0.0003 | PASS |
| A | flipped | 0.0 | 0.9623 ± 0.0000 (n 16) | 0.9615 | +0.0009 | PASS |
| B1 | flipped | 2.0 | 1.0088 ± 0.0000 (n 16) | 1.0085 | +0.0003 | PASS |
| B1 | flipped | 1.0 | 1.0884 ± 0.0000 (n 16) | 1.0872 | +0.0011 | PASS |
| B1 | flipped | 0.5 | 0.9253 ± 0.0000 (n 16) | 0.9253 | -0.0000 | PASS |
| B1 | flipped | 0.0 | 0.7684 ± 0.0000 (n 16) | 0.7695 | -0.0015 | PASS |
| B2 | flipped | 2.0 | 1.0088 ± 0.0000 (n 16) | 1.0085 | +0.0003 | PASS |
| B2 | flipped | 1.0 | 1.0868 ± 0.0000 (n 16) | 1.0848 | +0.0018 | PASS |
| B2 | flipped | 0.5 | 0.9050 ± 0.0000 (n 16) | 0.9029 | +0.0023 | PASS |
| B2 | flipped | 0.0 | 0.7173 ± 0.0000 (n 16) | 0.7153 | +0.0027 | PASS |
| C | flipped | 2.0 | 1.0112 ± 0.0000 (n 16) | 1.0113 | -0.0000 | PASS |
| C | flipped | 1.0 | 1.0143 ± 0.0000 (n 16) | 1.0145 | -0.0002 | PASS |
| C | flipped | 0.5 | 1.0019 ± 0.0000 (n 16) | 1.0021 | -0.0001 | PASS |
| C | flipped | 0.0 | 0.9870 ± 0.0000 (n 16) | 0.9868 | +0.0003 | PASS |
| A | nu+0.02 | 2.0 | not run | 0.9865 | | |
| A | nu+0.02 | 1.0 | not run | 0.9769 | | |
| A | nu+0.02 | 0.5 | not run | 0.9750 | | |
| A | nu+0.02 | 0.0 | not run | 0.9828 | | |
| B1 | nu+0.02 | 2.0 | not run | 0.9567 | | |
| B1 | nu+0.02 | 1.0 | not run | 0.9139 | | |
| B1 | nu+0.02 | 0.5 | not run | 0.8907 | | |
| B1 | nu+0.02 | 0.0 | not run | 0.8675 | | |
| B2 | nu+0.02 | 2.0 | not run | 0.9530 | | |
| B2 | nu+0.02 | 1.0 | not run | 0.8989 | | |
| B2 | nu+0.02 | 0.5 | not run | 0.8667 | | |
| B2 | nu+0.02 | 0.0 | not run | 0.8322 | | |
| C | nu+0.02 | 2.0 | not run | 0.9862 | | |
| C | nu+0.02 | 1.0 | not run | 0.9742 | | |
| C | nu+0.02 | 0.5 | not run | 0.9669 | | |
| C | nu+0.02 | 0.0 | not run | 0.9608 | | |
| A | nu+0.05 | 2.0 | not run | 0.9663 | | |
| A | nu+0.05 | 1.0 | not run | 0.9428 | | |
| A | nu+0.05 | 0.5 | not run | 0.9377 | | |
| A | nu+0.05 | 0.0 | not run | 0.9567 | | |
| B1 | nu+0.05 | 2.0 | not run | 0.8949 | | |
| B1 | nu+0.05 | 1.0 | not run | 0.7980 | | |
| B1 | nu+0.05 | 0.5 | not run | 0.7480 | | |
| B1 | nu+0.05 | 0.0 | not run | 0.7012 | | |
| B2 | nu+0.05 | 2.0 | not run | 0.8864 | | |
| B2 | nu+0.05 | 1.0 | not run | 0.7658 | | |
| B2 | nu+0.05 | 0.5 | not run | 0.6987 | | |
| B2 | nu+0.05 | 0.0 | not run | 0.6312 | | |
| C | nu+0.05 | 2.0 | not run | 0.9683 | | |
| C | nu+0.05 | 1.0 | not run | 0.9408 | | |
| C | nu+0.05 | 0.5 | not run | 0.9244 | | |
| C | nu+0.05 | 0.0 | not run | 0.9104 | | |
| A | nu-0.02 | 2.0 | not run | 1.0135 | | |
| A | nu-0.02 | 1.0 | not run | 1.0234 | | |
| A | nu-0.02 | 0.5 | not run | 1.0252 | | |
| A | nu-0.02 | 0.0 | not run | 1.0170 | | |
| C | nu-0.02 | 2.0 | not run | 1.0156 | | |
| C | nu-0.02 | 1.0 | not run | 1.0296 | | |
| C | nu-0.02 | 0.5 | not run | 1.0379 | | |
| C | nu-0.02 | 0.0 | not run | 1.0450 | | |
| A | nu-0.05 | 2.0 | not run | 1.0339 | | |
| A | nu-0.05 | 1.0 | not run | 1.0590 | | |
| A | nu-0.05 | 0.5 | not run | 1.0632 | | |
| A | nu-0.05 | 0.0 | not run | 1.0423 | | |
| C | nu-0.05 | 2.0 | not run | 1.0436 | | |
| C | nu-0.05 | 1.0 | not run | 1.0833 | | |
| C | nu-0.05 | 0.5 | not run | 1.1070 | | |
| C | nu-0.05 | 0.0 | not run | 1.1269 | | |

P1: 16 pass, 0 fail, 48 not run.

## P2. B against A at fixed sigma8 today (norm s8): P_B/P_A at z = 0, mode-weighted over 0.5 < k <= 1 h/Mpc

Paired per realisation (same phases). Marks: B1/A in the frozen ranges; B2 below B1. 'About half again of the B1-A gap' has no frozen tolerance: the measured (B2-A)/(B1-A) is reported, no mark.
| coupling | B1/A | mark | pass | B2/A | B2 < B1 | (B2-A)/(B1-A) |
|---|---|---|---|---|---|---|
| flipped | 1.0428 ± 0.0016 (n 16) | [0.93, 0.99] | FAIL | 1.1226 ± 0.0022 (n 16) | FAIL | 2.86 |
| nu+0.02 | not run | | | | | |
| nu+0.05 | not run | | | | | |

## P3. f_theta_pi - f_delta against psi (k <= k_Nyq/3), and the RSD quadrupole

f_delta(k) = (1/2) dlnP/dlna from the closely spaced outputs (central at z = 0.5, one-sided 3-point at z = 0); f_theta_pi = -P_dt/P_dd (stats.py), per realisation, then the mean per k bin. 'At all z' is scored at z = 0.5 and 0, where f_delta is measured. Mark: every k bin within 2 % of |psi| of psi (B1, B2) or of 0 (A, C). The scale for A and C is the coupling's exchange psi (for H1: 3 nu); for the onset couplings psi = 3 nu after z_on.
| reading | coupling | z | psi | max_k |diff - target| | 2 % of |psi| | pass |
|---|---|---|---|---|---|---|
| B1 | flipped | 0.5 | +0.2641 | 0.0023 (n 16) | 0.0053 | PASS |
| B1 | flipped | 0.0 | +0.2641 | 0.0015 (n 16) | 0.0053 | PASS |
| B1 | nu+0.02 | 0.5 | | not run | | |
| B1 | nu+0.02 | 0.0 | | not run | | |
| B1 | nu+0.05 | 0.5 | | not run | | |
| B1 | nu+0.05 | 0.0 | | not run | | |
| B2 | flipped | 0.5 | +0.2641 | 0.0015 (n 16) | 0.0053 | PASS |
| B2 | flipped | 0.0 | +0.2641 | 0.0011 (n 16) | 0.0053 | PASS |
| B2 | nu+0.02 | 0.5 | | not run | | |
| B2 | nu+0.02 | 0.0 | | not run | | |
| B2 | nu+0.05 | 0.5 | | not run | | |
| B2 | nu+0.05 | 0.0 | | not run | | |
| A | flipped | 0.5 | +0.2641 | 0.0018 (n 16) | 0.0053 | PASS |
| A | flipped | 0.0 | +0.2641 | 0.0011 (n 16) | 0.0053 | PASS |
| A | nu+0.02 | 0.5 | | not run | | |
| A | nu+0.02 | 0.0 | | not run | | |
| A | nu+0.05 | 0.5 | | not run | | |
| A | nu+0.05 | 0.0 | | not run | | |
| A | nu-0.02 | 0.5 | | not run | | |
| A | nu-0.02 | 0.0 | | not run | | |
| A | nu-0.05 | 0.5 | | not run | | |
| A | nu-0.05 | 0.0 | | not run | | |
| C | flipped | 0.5 | +0.2641 | 0.0017 (n 16) | 0.0053 | PASS |
| C | flipped | 0.0 | +0.2641 | 0.0008 (n 16) | 0.0053 | PASS |
| C | nu+0.02 | 0.5 | | not run | | |
| C | nu+0.02 | 0.0 | | not run | | |
| C | nu+0.05 | 0.5 | | not run | | |
| C | nu+0.05 | 0.0 | | not run | | |
| C | nu-0.02 | 0.5 | | not run | | |
| C | nu-0.02 | 0.0 | | not run | | |
| C | nu-0.05 | 0.5 | | not run | | |
| C | nu-0.05 | 0.0 | | not run | | |
| C | H1 | 0.5 | | not run | | |
| C | H1 | 0.0 | | not run | | |
| CBC | H1 | 0.5 | | not run | | |
| CBC | H1 | 0.0 | | not run | | |

P3 (f_theta - f_delta): 8 pass, 0 fail.

RSD: (P2/P0)_B1 / (P2/P0)_A - 1 at z = 0.5, mode-weighted P2 and P0 over k <= 0.1, fixed sigma8 (s8 runs). Mark (nu = +0.05): +4 % to +6 %; the other couplings reported without a mark.

| coupling | k <= 0.1 | mark | pass | k in (0.3, 0.5] (no mark) |
|---|---|---|---|---|
| flipped | 0.0080 ± 0.0013 (n 16) | none | - | -1.3262 ± 0.0295 (n 16) |
| nu+0.02 | not run | | | |
| nu+0.05 | not run | | | |

## P4. Haloes at z = 0: n(M)/n_twin(M), fixed primordial amplitude

FoF b = 0.2, >= 100 particles; masses from the run's Omega_m today (production.halo_masses). n(M) in a 0.2-dex bin centred on M, counts pooled over the realisations, SE from the realisation scatter of the per-realisation ratio. Only masses above 100 particles are scored (1e13 is below: one particle is ~7e11 Msun/h).
### Mass convention 'phys'

| coupling | reading | M | ratio (pooled counts) | SE (n) | predicted | sign | size (deficit within x1.5) |
|---|---|---|---|---|---|---|---|
| flipped | A | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.93 | | |
| flipped | A | 1e+14 | 1.207 (48203/39923) | 0.004 (16) | 0.72 | FAIL | FAIL |
| flipped | A | 3e+14 | 1.226 (11713/9553) | 0.012 (16) | 0.55 | FAIL | FAIL |
| flipped | B1 | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.86 | | |
| flipped | B1 | 1e+14 | 1.003 (40036/39923) | 0.002 (16) | 0.53 | FAIL | FAIL |
| flipped | B1 | 3e+14 | 1.009 (9637/9553) | 0.004 (16) | 0.31 | FAIL | FAIL |
| flipped | B2 | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.83 | | |
| flipped | B2 | 1e+14 | 0.964 (38484/39923) | 0.002 (16) | 0.47 | PASS | FAIL |
| flipped | B2 | 3e+14 | 0.961 (9185/9553) | 0.005 (16) | 0.25 | PASS | FAIL |
| flipped | C | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 1.0 | | |
| flipped | C | 1e+14 | 1.038 (41458/39923) | 0.003 (16) | 0.99 | FAIL | FAIL |
| flipped | C | 3e+14 | 1.027 (9811/9553) | 0.004 (16) | 0.98 | FAIL | FAIL |
| nu+0.05 | A | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.99 | | |
| nu+0.05 | A | 1e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.96 | | |
| nu+0.05 | A | 3e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.93 | | |
| nu+0.05 | B1 | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.93 | | |
| nu+0.05 | B1 | 1e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.7 | | |
| nu+0.05 | B1 | 3e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.51 | | |
| nu+0.05 | B2 | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.89 | | |
| nu+0.05 | B2 | 1e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.61 | | |
| nu+0.05 | B2 | 3e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.39 | | |
| nu+0.05 | C | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.99 | | |
| nu+0.05 | C | 1e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.92 | | |
| nu+0.05 | C | 3e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.86 | | |
| nu+0.02 | A | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 1.0 | | |
| nu+0.02 | A | 1e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.99 | | |
| nu+0.02 | A | 3e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.97 | | |
| nu+0.02 | B1 | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.98 | | |
| nu+0.02 | B1 | 1e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.88 | | |
| nu+0.02 | B1 | 3e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.79 | | |
| nu+0.02 | B2 | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.97 | | |
| nu+0.02 | B2 | 1e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.85 | | |
| nu+0.02 | B2 | 3e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.73 | | |
| nu+0.02 | C | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.99 | | |
| nu+0.02 | C | 1e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.97 | | |
| nu+0.02 | C | 3e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.94 | | |
| nu-0.05 | A | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 1.0 | | |
| nu-0.05 | A | 1e+14 | no twin halo >= 100 particles in the bin: not scored | | 1.03 | | |
| nu-0.05 | A | 3e+14 | no twin halo >= 100 particles in the bin: not scored | | 1.06 | | |
| nu-0.05 | C | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 1.01 | | |
| nu-0.05 | C | 1e+14 | no twin halo >= 100 particles in the bin: not scored | | 1.09 | | |
| nu-0.05 | C | 3e+14 | no twin halo >= 100 particles in the bin: not scored | | 1.18 | | |

B deeper than A (pooled ratios B1 and B2 below A at each scored M, nu > 0):
- flipped, M 1e+14: A 1.207, B1 1.003, B2 0.964: PASS
- flipped, M 3e+14: A 1.226, B1 1.009, B2 0.961: PASS
- nu+0.02, M 1e+14: A nan, B1 nan, B2 nan: FAIL
- nu+0.02, M 3e+14: A nan, B1 nan, B2 nan: FAIL
- nu+0.05, M 1e+14: A nan, B1 nan, B2 nan: FAIL
- nu+0.05, M 3e+14: A nan, B1 nan, B2 nan: FAIL

Fixed sigma8 today (s8 runs): B1/A and B2/A mass functions within 10 % at each scored M:
- flipped B1/A at 1e+14: 0.930 (counts 45900/49338): PASS
- flipped B2/A at 1e+14: 0.918 (counts 45302/49338): PASS
- flipped B1/A at 3e+14: 1.070 (counts 13234/12366): PASS
- flipped B2/A at 3e+14: 1.116 (counts 13803/12366): FAIL

'phys': sign 2/8 pass; size 0/8; B deeper 2/6; fixed-sigma8 within 10 % 3/4.

### Mass convention 'count'

| coupling | reading | M | ratio (pooled counts) | SE (n) | predicted | sign | size (deficit within x1.5) |
|---|---|---|---|---|---|---|---|
| flipped | A | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.93 | | |
| flipped | A | 1e+14 | 1.060 (42327/39923) | 0.004 (16) | 0.72 | FAIL | FAIL |
| flipped | A | 3e+14 | 1.027 (9808/9553) | 0.005 (16) | 0.55 | FAIL | FAIL |
| flipped | B1 | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.86 | | |
| flipped | B1 | 1e+14 | 0.874 (34883/39923) | 0.002 (16) | 0.53 | PASS | FAIL |
| flipped | B1 | 3e+14 | 0.839 (8013/9553) | 0.008 (16) | 0.31 | PASS | FAIL |
| flipped | B2 | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.83 | | |
| flipped | B2 | 1e+14 | 0.840 (33516/39923) | 0.002 (16) | 0.47 | PASS | FAIL |
| flipped | B2 | 3e+14 | 0.797 (7615/9553) | 0.007 (16) | 0.25 | PASS | FAIL |
| flipped | C | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 1.0 | | |
| flipped | C | 1e+14 | 1.038 (41458/39923) | 0.003 (16) | 0.99 | FAIL | FAIL |
| flipped | C | 3e+14 | 1.027 (9811/9553) | 0.004 (16) | 0.98 | FAIL | FAIL |
| nu+0.05 | A | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.99 | | |
| nu+0.05 | A | 1e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.96 | | |
| nu+0.05 | A | 3e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.93 | | |
| nu+0.05 | B1 | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.93 | | |
| nu+0.05 | B1 | 1e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.7 | | |
| nu+0.05 | B1 | 3e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.51 | | |
| nu+0.05 | B2 | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.89 | | |
| nu+0.05 | B2 | 1e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.61 | | |
| nu+0.05 | B2 | 3e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.39 | | |
| nu+0.05 | C | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.99 | | |
| nu+0.05 | C | 1e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.92 | | |
| nu+0.05 | C | 3e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.86 | | |
| nu+0.02 | A | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 1.0 | | |
| nu+0.02 | A | 1e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.99 | | |
| nu+0.02 | A | 3e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.97 | | |
| nu+0.02 | B1 | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.98 | | |
| nu+0.02 | B1 | 1e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.88 | | |
| nu+0.02 | B1 | 3e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.79 | | |
| nu+0.02 | B2 | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.97 | | |
| nu+0.02 | B2 | 1e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.85 | | |
| nu+0.02 | B2 | 3e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.73 | | |
| nu+0.02 | C | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.99 | | |
| nu+0.02 | C | 1e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.97 | | |
| nu+0.02 | C | 3e+14 | no twin halo >= 100 particles in the bin: not scored | | 0.94 | | |
| nu-0.05 | A | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 1.0 | | |
| nu-0.05 | A | 1e+14 | no twin halo >= 100 particles in the bin: not scored | | 1.03 | | |
| nu-0.05 | A | 3e+14 | no twin halo >= 100 particles in the bin: not scored | | 1.06 | | |
| nu-0.05 | C | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 1.01 | | |
| nu-0.05 | C | 1e+14 | no twin halo >= 100 particles in the bin: not scored | | 1.09 | | |
| nu-0.05 | C | 3e+14 | no twin halo >= 100 particles in the bin: not scored | | 1.18 | | |

B deeper than A (pooled ratios B1 and B2 below A at each scored M, nu > 0):
- flipped, M 1e+14: A 1.060, B1 0.874, B2 0.840: PASS
- flipped, M 3e+14: A 1.027, B1 0.839, B2 0.797: PASS
- nu+0.02, M 1e+14: A nan, B1 nan, B2 nan: FAIL
- nu+0.02, M 3e+14: A nan, B1 nan, B2 nan: FAIL
- nu+0.05, M 1e+14: A nan, B1 nan, B2 nan: FAIL
- nu+0.05, M 3e+14: A nan, B1 nan, B2 nan: FAIL

Fixed sigma8 today (s8 runs): B1/A and B2/A mass functions within 10 % at each scored M:
- flipped B1/A at 1e+14: 0.930 (counts 45900/49338): PASS
- flipped B2/A at 1e+14: 0.918 (counts 45302/49338): PASS
- flipped B1/A at 3e+14: 1.070 (counts 13234/12366): PASS
- flipped B2/A at 3e+14: 1.116 (counts 13803/12366): FAIL

'count': sign 4/8 pass; size 0/8; B deeper 2/6; fixed-sigma8 within 10 % 3/4.

Stricter reading (the frozen text does not fix the mass convention): an item passes only if it passes in both.

## P5. Misplaced mass, flipped model, B: under 1 % of the removed mass (z = 0)

| reading | misplaced / removed (mean ± SE, n) | pass |
|---|---|---|
| B1 | 1.522e-09 ± 8.6e-10 (n 16); max 1.002e-08 | PASS |
| B2 | 1.522e-09 ± 8.6e-10 (n 16); max 1.002e-08 | PASS |

Removed mass = m(a_z2) - m(a_z1) = 0.07918 (rho_m0 V units, as S3a).

## P6. H1 head-to-head (nu = -0.004, 1024 Mpc/h): P_model/P_LCDM at z = 0

| variant | k <= 0.03 | linear | within 0.5 % | k <= 0.2 | range | pass | Bibiano & Croton 1.142 (recorded) |
|---|---|---|---|---|---|---|---|
| C | not run | 1.0669 | | | | | |
| CBC | not run | 1.1814 | | | | | |

Haloes (>= 100 particles, all above ~5e14 Msun/h in this box; 'high mass' read as every scored halo), pooled counts: LCDM 0, uniform-G C 0, C_BC 0: FAIL (C > LCDM and C_BC > C).

