# Paper 3, Stage 2: the first production round, scored against the frozen predictions

(The runbook calls this file PRODUCTION.md; Eli asked for STAGE2.md.) Predictions: PREDICTIONS.md as frozen in
8fc83d4. Nothing above its "Changes after the freeze" section was edited. Every pass and every fail below is a
result; no mark was moved.

## Setup

- **Branch and code:**
  - branch paper3-stage0;
  - package 2.1.4 built from a0ccefe (the core is unchanged after it);
  - driver paper3/production.py (21024bf), scorer paper3/score_production.py (dfa7520).
- **Pods:** node04 and node07.
  - 80 CPUs and 160 GB each; 12 h window from 15:14 UTC Dec 15; no job started after 02:44 UTC.
  - Eli's ruling: 2 pods for paper 3.
- **Matrix:** as the runbook (PREDICTIONS "Production setup assumed").
  - 256^3 particles, 512 Mpc/h, 200 steps from z = 49.
  - Fixed amplitude, paired phases.
  - Seeds 1-4, each with its phase-flipped partner: 8 realisations per configuration. This is Eli's ruling;
    PROPOSAL.md is not available.
- **Couplings:** flipped P1 fit; onset nu = ±0.02, ±0.05 with z_on = 3.
- **Runs per coupling:**
  - A and uniform-G C (with ic_f, S7) on all 5;
  - B1 and B2 (split = 4) on flipped, +0.02 and +0.05;
  - the P2 runs: A, B1 and B2 at sigma8 today matched to the twin by extra_scale, on those 3 couplings (Eli: include
    them);
  - LCDM twins: one for flipped, one shared by the 4 onset couplings (all have Omega_m,early = 0.31).
- **H1 (P6):** nu = -0.004, Bibiano & Croton's cosmology, 256^3, 1024 Mpc/h, normalised at z ~ 1000, ic_f on. LCDM,
  uniform-G C and C_BC.
- **Total:** 240 jobs.
- **Outputs per job** (paper3/out/production/<job>/result.{json,npz}):
  - P(k) at z = 2, 1, 0.5 and 0, plus d ln a = 0.02 neighbours (0.5 ± 0.02 and 0 - 0.02, 0 - 0.04) for f_delta;
  - theta_pi spectra (stats.py) at z = 0.5 and 0;
  - RSD multipoles at z = 0.5;
  - FoF b = 0.2 haloes (>= 100 members) at z = 0;
  - exchange_stats (B);
  - wall time and peak RSS.
  - Snapshots (seed 1, phase +, z = 0) stay on the pods' persistent home, $P3_WORK/out/snapshots, not in git.

## Benchmark and sizing (before launch)

One run each, 4 at a time with 8 threads:

| reading | wall (s) | peak RSS (GB) |
|---|---|---|
| A (onset +0.05) | 336 | 5.79 |
| twin (onset / flipped) | 336 / 338 | 5.75 / 5.76 |
| uniform-G C (onset +0.05) | 438 | 5.79 |
| C_BC (H1) | 438 | 5.76 |
| B1 (onset +0.05, fa) | 969 | 9.76 |
| B1 (flipped, s8) | 756 | 9.46 |
| B2 (flipped, fa) | 611 | 9.44 |

Jobs at once = min(floor(0.8 × 160 / 9.8), floor(80 / 8)) = min(13, 10) = 10 per pod.

Projection: about 36 job-hours, so about 1.8 h on 2 pods at the benchmark walls (about 3.6 h if contention doubles
them). This fits one 12 h window. The deadline check used 2× the benchmark walls.

## Deviations and code notes

1. **The pods are aarch64.** The shared rustup toolchain is x86_64 and fails with "exec format error". A fresh
   stable aarch64 toolchain went into $P3_WORK/rustup and the package into its own venv, $VENV_p3. $VENV_kz (paper 2)
   was not touched.
2. **sim.run gained paired=** (the twin's Gravity(..., paired=True)). The model copies the twin's delta0, so it
   inherits the flip. Test: paper3/test_production.py checks the model's delta0 is exactly minus the unflipped one,
   and is the twin's times one constant.
3. **Halo masses:** production.halo_masses runs FoF with the initial mean spacing, and masses = Omega_m,today ρ_c V ×
   (group weight / total weight). With equal weights this is cs.find_halos.
   - **Possible code problem:** cs.find_halos uses the current particle count for the linking length and ignores
     weights, which is wrong for B.
4. **RSD multipoles ignore particle weights** (cs.rsd_multipoles deposits every particle with weight 1).
   - For B the created particles (lighter, split = 4) are over-weighted in the redshift-space field.
   - **Possible code problem:** it affects the P3 RSD numbers for B1.
   - Not changed: no physics-code change without a test.
5. **Checkpoints were not used** (every job is under about 20 min).

## Choices the frozen text leaves open (stricter reading applied; questions for Eli)

- **P3 "at all z":** f_delta is measured only at z = 0.5 and 0 (the closely spaced outputs), so P3 is scored there.
- **P3 tolerance for A, C and C_BC:** "0 within 2 % of psi". The scale is the coupling's exchange psi (3 nu after
  z_on; flipped: its psi at a). For H1 it is 3 × (-0.004), giving a tolerance of 0.00024. That is below the
  finite-difference noise of f_delta.
- **P4 mass convention:** the guesses ignored Omega_m differences. Both are scored, and an item passes only if it
  passes in both:
  - 'phys': masses with the run's Omega_m today;
  - 'count': with the twin's.
- **P4 bins and counts:**
  - n(M) uses a 0.2-dex bin around M, counts pooled over realisations.
  - M = 1e13 is below 100 particles and is not scored.
- **P4 sign:** "every nu > 0 reading" includes uniform-G C on flipped, +0.02 and +0.05.
- **P2 "about half again":** no tolerance is frozen, so only the sign (B2 below B1) is marked.
- **P6 haloes:** "at high mass" is read as every halo with >= 100 particles (all above about 5.6e14 Msun/h in the
  1024 Mpc/h box), as pooled counts.

## Run record

All 240 jobs are done: 0 failed, 0 skipped.
- 15:29 to 17:45 UTC; pod node07 finished its half at 17:36.
- Manifest: paper3/out/production/manifest.jsonl, one line per job (config, git hash, start, end, wall, peak RSS, status).

| reading | jobs | wall median (range), s | peak RSS max, GB |
|---|---|---|---|
| A (fa) | 40 | 353 (336-358) | 5.80 |
| A (s8) | 24 | 355 (353-359) | 5.79 |
| B1 (fa) | 24 | 871 (845-1171) | 9.77 |
| B1 (s8) | 24 | 875 (756-1199) | 9.79 |
| B2 (fa) | 24 | 694 (611-869) | 9.76 |
| B2 (s8) | 24 | 711 (662-878) | 9.79 |
| uniform-G C | 40 | 451 (438-503) | 5.79 |
| C (H1) | 8 | 446 (443-449) | 5.80 |
| C_BC (H1) | 8 | 456 (438-458) | 5.77 |
| twins | 16 + 8 (H1) | 343 (336-350), 345 (341-347) | 5.80 |

Snapshots: 8.0 GB on the pods' persistent home.

**Normalisation check for the P2 runs** (P_run / P_twin over k <= 0.05 at z = 0; should be about 1):

| coupling | A | B1 | B2 |
|---|---|---|---|
| flipped | 1.0002 | 0.9782 | 0.9796 |
| nu+0.02 | 1.0002 | 0.9963 | 0.9966 |
| nu+0.05 | 1.0006 | 0.9901 | 0.9909 |

The B runs sit 0.4-2.2 % low, as they do in P1. This does not explain P2: it would push B1/A down, not up.

## Verdicts

| prediction | verdict | numbers |
|---|---|---|
| P1 linear scales (1 %) | **FAIL** | 60/64 pass. All 4 fails are flipped B, about -1.2 %: B1 at z = 1, 0.5, 0 (-1.27 %, -1.22 %, -1.25 %) and B2 at z = 1 (-1.21 %). Onset B is within 0.2 %, A and C within 0.4 %. |
| P2 B vs A at fixed sigma8 | **FAIL** (all 3) | B1/A at 0.5 < k <= 1: flipped 1.023 ± 0.002, nu+0.02 1.015 ± 0.001, nu+0.05 1.028 ± 0.002 (n 8). The prediction was below 1. B2 is above B1, not below. |
| P3 f_theta_pi - f_delta = psi (2 %) | **FAIL** | 25/36 pass. The fails are every nu = ±0.02 case at z = 0.5, C nu-0.02 at z = 0, and H1 C and C_BC. The residual is about 0.001-0.002 in every reading, A and C included (target 0). This looks like the f_delta finite-difference noise floor, not a B effect. |
| P3 RSD P2/P0, B1 vs A, nu+0.05 (+4 to +6 %) | **FAIL** | +22.8 ± 0.2 % (n 8). See code note 4 (weights in cs.rsd_multipoles). |
| P4 sign (deficit for nu > 0) | **FAIL** | 'phys' 10/21, 'count' 18/24. |
| P4 size (within ×1.5) | **FAIL** | 0/25 'phys', 0/28 'count'. Every measured deficit is much smaller than the halo-model guess. |
| P4 B deeper than A | **FAIL** (strict) | 'count' 6/6, 'phys' 5/6 (nu+0.05 at 1e14: B1 1.147 vs A 1.127). |
| P4 fixed sigma8, within 10 % | **FAIL** | 7/12 in both conventions. nu+0.05 is 12-20 % high. |
| P5 misplaced mass < 1 % | PASS | Exactly 0 in all 16 flipped-B runs. Question: is the counter live? |
| P6 H1, k <= 0.03 within 0.5 % | PASS | C 1.0663 vs linear 1.0669; C_BC 1.1796 vs 1.1814 (n 8). |
| P6 H1, k <= 0.2 ranges | PASS | C 1.0687 ± 0.0001 in [1.06, 1.08]; C_BC 1.1874 ± 0.0003 in [1.17, 1.20]. |
| P6 vs Bibiano & Croton 1.142 (recorded, no mark) | as predicted | C -6.4 %, C_BC +4.0 %. Predicted -6 to -8 % and +3 to +5 %. |
| P6 haloes | PASS | Pooled counts >= 100 particles: LCDM 12982, C 15062, C_BC 18688. |

## Things that look like code problems rather than physics

1. **cs.rsd_multipoles deposits every particle with weight 1.** B's created particles are lighter (split = 4), so
   the B1 redshift-space field is mis-weighted. The +22.8 % RSD result should not be read as physics until this is
   fixed and tested.
2. **cs.find_halos sets the linking length from the current particle count and ignores weights.** Not used here:
   production.halo_masses was used instead. Any earlier B halo numbers made with find_halos would be affected.
3. **The flipped-B P1 deficit is about -1.2 % at z <= 1, against the S2 caveat of -0.3 %.** Onset B is within
   0.2 %. It looks tied to the flipped history (removal after z1, creation before z2), not to split.
4. **P5 misplaced mass is exactly 0.0** in every run. Is the removal cap ever reached at sigma8 = 0.811, or is the
   stat not filled?

## Questions for Eli (no rulings made)

- **P4:** which halo-mass convention did the frozen guesses intend? Both are reported above, and fails are counted
  under the stricter reading.
- **P3:** the 2 % of |psi| tolerance for A, C and H1 (|psi| = 0.012) is below the measured f_delta noise floor of
  about 0.0015. Is a test that is noise-limited by construction intended?
- **P2:** B1 has *more* small-scale power than A at fixed sigma8 today, on all three couplings. Should the halo-model
  reasoning (later formation, lower concentration) be revisited, or is something in B's created-particle velocities
  suspect?
- **Rerun:** should the RSD numbers be rerun after a weighted rsd_multipoles (needs a code change and its test)?

## Scorer output (paper3/score_production.py, unedited)

## P1. Linear scales: P_model/P_twin over k <= 0.05 against [D_model/D_twin]^2, within 1 %

Expected from linear.solve from each run's own start (A/B: the core's IC growth rate; C: ic_f, its growing mode).
| variant | coupling | z | sim (mean ± SE, n) | ODE | dev | pass |
|---|---|---|---|---|---|---|
| A | flipped | 2.0 | 0.9819 ± 0.0000 (n 8) | 0.9818 | +0.0001 | PASS |
| A | flipped | 1.0 | 0.9836 ± 0.0000 (n 8) | 0.9836 | +0.0001 | PASS |
| A | flipped | 0.5 | 0.9698 ± 0.0000 (n 8) | 0.9695 | +0.0003 | PASS |
| A | flipped | 0.0 | 0.9624 ± 0.0001 (n 8) | 0.9615 | +0.0009 | PASS |
| B1 | flipped | 2.0 | 1.0072 ± 0.0000 (n 8) | 1.0085 | -0.0013 | PASS |
| B1 | flipped | 1.0 | 1.0734 ± 0.0000 (n 8) | 1.0872 | -0.0127 | FAIL |
| B1 | flipped | 0.5 | 0.9140 ± 0.0000 (n 8) | 0.9253 | -0.0122 | FAIL |
| B1 | flipped | 0.0 | 0.7599 ± 0.0001 (n 8) | 0.7695 | -0.0125 | FAIL |
| B2 | flipped | 2.0 | 1.0072 ± 0.0000 (n 8) | 1.0085 | -0.0013 | PASS |
| B2 | flipped | 1.0 | 1.0717 ± 0.0000 (n 8) | 1.0848 | -0.0121 | FAIL |
| B2 | flipped | 0.5 | 0.8939 ± 0.0000 (n 8) | 0.9029 | -0.0099 | PASS |
| B2 | flipped | 0.0 | 0.7092 ± 0.0000 (n 8) | 0.7153 | -0.0086 | PASS |
| C | flipped | 2.0 | 1.0112 ± 0.0000 (n 8) | 1.0113 | -0.0000 | PASS |
| C | flipped | 1.0 | 1.0143 ± 0.0000 (n 8) | 1.0145 | -0.0002 | PASS |
| C | flipped | 0.5 | 1.0019 ± 0.0000 (n 8) | 1.0021 | -0.0001 | PASS |
| C | flipped | 0.0 | 0.9870 ± 0.0000 (n 8) | 0.9868 | +0.0003 | PASS |
| A | nu+0.02 | 2.0 | 0.9866 ± 0.0000 (n 8) | 0.9865 | +0.0001 | PASS |
| A | nu+0.02 | 1.0 | 0.9771 ± 0.0000 (n 8) | 0.9769 | +0.0002 | PASS |
| A | nu+0.02 | 0.5 | 0.9754 ± 0.0000 (n 8) | 0.9750 | +0.0004 | PASS |
| A | nu+0.02 | 0.0 | 0.9834 ± 0.0000 (n 8) | 0.9828 | +0.0006 | PASS |
| B1 | nu+0.02 | 2.0 | 0.9564 ± 0.0000 (n 8) | 0.9567 | -0.0003 | PASS |
| B1 | nu+0.02 | 1.0 | 0.9135 ± 0.0000 (n 8) | 0.9139 | -0.0005 | PASS |
| B1 | nu+0.02 | 0.5 | 0.8901 ± 0.0001 (n 8) | 0.8907 | -0.0006 | PASS |
| B1 | nu+0.02 | 0.0 | 0.8668 ± 0.0001 (n 8) | 0.8675 | -0.0008 | PASS |
| B2 | nu+0.02 | 2.0 | 0.9530 ± 0.0000 (n 8) | 0.9530 | +0.0000 | PASS |
| B2 | nu+0.02 | 1.0 | 0.8990 ± 0.0000 (n 8) | 0.8989 | +0.0000 | PASS |
| B2 | nu+0.02 | 0.5 | 0.8668 ± 0.0000 (n 8) | 0.8667 | +0.0001 | PASS |
| B2 | nu+0.02 | 0.0 | 0.8325 ± 0.0001 (n 8) | 0.8322 | +0.0004 | PASS |
| C | nu+0.02 | 2.0 | 0.9863 ± 0.0000 (n 8) | 0.9862 | +0.0001 | PASS |
| C | nu+0.02 | 1.0 | 0.9744 ± 0.0000 (n 8) | 0.9742 | +0.0002 | PASS |
| C | nu+0.02 | 0.5 | 0.9674 ± 0.0000 (n 8) | 0.9669 | +0.0005 | PASS |
| C | nu+0.02 | 0.0 | 0.9617 ± 0.0001 (n 8) | 0.9608 | +0.0010 | PASS |
| A | nu+0.05 | 2.0 | 0.9665 ± 0.0000 (n 8) | 0.9663 | +0.0001 | PASS |
| A | nu+0.05 | 1.0 | 0.9434 ± 0.0001 (n 8) | 0.9428 | +0.0006 | PASS |
| A | nu+0.05 | 0.5 | 0.9387 ± 0.0001 (n 8) | 0.9377 | +0.0010 | PASS |
| A | nu+0.05 | 0.0 | 0.9581 ± 0.0001 (n 8) | 0.9567 | +0.0015 | PASS |
| B1 | nu+0.05 | 2.0 | 0.8943 ± 0.0000 (n 8) | 0.8949 | -0.0006 | PASS |
| B1 | nu+0.05 | 1.0 | 0.7970 ± 0.0001 (n 8) | 0.7980 | -0.0012 | PASS |
| B1 | nu+0.05 | 0.5 | 0.7469 ± 0.0001 (n 8) | 0.7480 | -0.0015 | PASS |
| B1 | nu+0.05 | 0.0 | 0.6998 ± 0.0002 (n 8) | 0.7012 | -0.0020 | PASS |
| B2 | nu+0.05 | 2.0 | 0.8864 ± 0.0000 (n 8) | 0.8864 | +0.0000 | PASS |
| B2 | nu+0.05 | 1.0 | 0.7658 ± 0.0001 (n 8) | 0.7658 | +0.0000 | PASS |
| B2 | nu+0.05 | 0.5 | 0.6989 ± 0.0001 (n 8) | 0.6987 | +0.0003 | PASS |
| B2 | nu+0.05 | 0.0 | 0.6317 ± 0.0001 (n 8) | 0.6312 | +0.0009 | PASS |
| C | nu+0.05 | 2.0 | 0.9684 ± 0.0000 (n 8) | 0.9683 | +0.0001 | PASS |
| C | nu+0.05 | 1.0 | 0.9414 ± 0.0001 (n 8) | 0.9408 | +0.0006 | PASS |
| C | nu+0.05 | 0.5 | 0.9255 ± 0.0001 (n 8) | 0.9244 | +0.0012 | PASS |
| C | nu+0.05 | 0.0 | 0.9124 ± 0.0001 (n 8) | 0.9104 | +0.0022 | PASS |
| A | nu-0.02 | 2.0 | 1.0135 ± 0.0000 (n 8) | 1.0135 | -0.0001 | PASS |
| A | nu-0.02 | 1.0 | 1.0231 ± 0.0000 (n 8) | 1.0234 | -0.0002 | PASS |
| A | nu-0.02 | 0.5 | 1.0247 ± 0.0000 (n 8) | 1.0252 | -0.0004 | PASS |
| A | nu-0.02 | 0.0 | 1.0164 ± 0.0000 (n 8) | 1.0170 | -0.0006 | PASS |
| C | nu-0.02 | 2.0 | 1.0155 ± 0.0000 (n 8) | 1.0156 | -0.0001 | PASS |
| C | nu-0.02 | 1.0 | 1.0293 ± 0.0000 (n 8) | 1.0296 | -0.0003 | PASS |
| C | nu-0.02 | 0.5 | 1.0373 ± 0.0001 (n 8) | 1.0379 | -0.0006 | PASS |
| C | nu-0.02 | 0.0 | 1.0438 ± 0.0001 (n 8) | 1.0450 | -0.0011 | PASS |
| A | nu-0.05 | 2.0 | 1.0337 ± 0.0000 (n 8) | 1.0339 | -0.0001 | PASS |
| A | nu-0.05 | 1.0 | 1.0583 ± 0.0001 (n 8) | 1.0590 | -0.0006 | PASS |
| A | nu-0.05 | 0.5 | 1.0620 ± 0.0001 (n 8) | 1.0632 | -0.0011 | PASS |
| A | nu-0.05 | 0.0 | 1.0407 ± 0.0001 (n 8) | 1.0423 | -0.0015 | PASS |
| C | nu-0.05 | 2.0 | 1.0434 ± 0.0000 (n 8) | 1.0436 | -0.0002 | PASS |
| C | nu-0.05 | 1.0 | 1.0824 ± 0.0001 (n 8) | 1.0833 | -0.0008 | PASS |
| C | nu-0.05 | 0.5 | 1.1051 ± 0.0001 (n 8) | 1.1070 | -0.0017 | PASS |
| C | nu-0.05 | 0.0 | 1.1234 ± 0.0002 (n 8) | 1.1269 | -0.0032 | PASS |

P1: 60 pass, 4 fail, 0 not run.

## P2. B against A at fixed sigma8 today (norm s8): P_B/P_A at z = 0, mode-weighted over 0.5 < k <= 1 h/Mpc

Paired per realisation (same phases). Marks: B1/A in the frozen ranges; B2 below B1. 'About half again of the B1-A gap' has no frozen tolerance: the measured (B2-A)/(B1-A) is reported, no mark.
| coupling | B1/A | mark | pass | B2/A | B2 < B1 | (B2-A)/(B1-A) |
|---|---|---|---|---|---|---|
| flipped | 1.0225 ± 0.0019 (n 8) | [0.93, 0.99] | FAIL | 1.0981 ± 0.0027 (n 8) | FAIL | 4.37 |
| nu+0.02 | 1.0145 ± 0.0007 (n 8) | [0.98, 1.0] | FAIL | 1.0487 ± 0.0009 (n 8) | FAIL | 3.35 |
| nu+0.05 | 1.0280 ± 0.0020 (n 8) | [0.95, 0.99] | FAIL | 1.1141 ± 0.0027 (n 8) | FAIL | 4.07 |

## P3. f_theta_pi - f_delta against psi (k <= k_Nyq/3), and the RSD quadrupole

f_delta(k) = (1/2) dlnP/dlna from the closely spaced outputs (central at z = 0.5, one-sided 3-point at z = 0); f_theta_pi = -P_dt/P_dd (stats.py), per realisation, then the mean per k bin. 'At all z' is scored at z = 0.5 and 0, where f_delta is measured. Mark: every k bin within 2 % of |psi| of psi (B1, B2) or of 0 (A, C). The scale for A and C is the coupling's exchange psi (for H1: 3 nu); for the onset couplings psi = 3 nu after z_on.
| reading | coupling | z | psi | max_k |diff - target| | 2 % of |psi| | pass |
|---|---|---|---|---|---|---|
| B1 | flipped | 0.5 | +0.2641 | 0.0022 (n 8) | 0.0053 | PASS |
| B1 | flipped | 0.0 | +0.2641 | 0.0019 (n 8) | 0.0053 | PASS |
| B1 | nu+0.02 | 0.5 | +0.0600 | 0.0019 (n 8) | 0.0012 | FAIL |
| B1 | nu+0.02 | 0.0 | +0.0600 | 0.0009 (n 8) | 0.0012 | PASS |
| B1 | nu+0.05 | 0.5 | +0.1500 | 0.0022 (n 8) | 0.0030 | PASS |
| B1 | nu+0.05 | 0.0 | +0.1500 | 0.0023 (n 8) | 0.0030 | PASS |
| B2 | flipped | 0.5 | +0.2641 | 0.0016 (n 8) | 0.0053 | PASS |
| B2 | flipped | 0.0 | +0.2641 | 0.0015 (n 8) | 0.0053 | PASS |
| B2 | nu+0.02 | 0.5 | +0.0600 | 0.0018 (n 8) | 0.0012 | FAIL |
| B2 | nu+0.02 | 0.0 | +0.0600 | 0.0009 (n 8) | 0.0012 | PASS |
| B2 | nu+0.05 | 0.5 | +0.1500 | 0.0017 (n 8) | 0.0030 | PASS |
| B2 | nu+0.05 | 0.0 | +0.1500 | 0.0016 (n 8) | 0.0030 | PASS |
| A | flipped | 0.5 | +0.2641 | 0.0020 (n 8) | 0.0053 | PASS |
| A | flipped | 0.0 | +0.2641 | 0.0015 (n 8) | 0.0053 | PASS |
| A | nu+0.02 | 0.5 | +0.0600 | 0.0019 (n 8) | 0.0012 | FAIL |
| A | nu+0.02 | 0.0 | +0.0600 | 0.0009 (n 8) | 0.0012 | PASS |
| A | nu+0.05 | 0.5 | +0.1500 | 0.0020 (n 8) | 0.0030 | PASS |
| A | nu+0.05 | 0.0 | +0.1500 | 0.0012 (n 8) | 0.0030 | PASS |
| A | nu-0.02 | 0.5 | -0.0600 | 0.0017 (n 8) | 0.0012 | FAIL |
| A | nu-0.02 | 0.0 | -0.0600 | 0.0008 (n 8) | 0.0012 | PASS |
| A | nu-0.05 | 0.5 | -0.1500 | 0.0017 (n 8) | 0.0030 | PASS |
| A | nu-0.05 | 0.0 | -0.1500 | 0.0009 (n 8) | 0.0030 | PASS |
| C | flipped | 0.5 | +0.2641 | 0.0018 (n 8) | 0.0053 | PASS |
| C | flipped | 0.0 | +0.2641 | 0.0009 (n 8) | 0.0053 | PASS |
| C | nu+0.02 | 0.5 | +0.0600 | 0.0018 (n 8) | 0.0012 | FAIL |
| C | nu+0.02 | 0.0 | +0.0600 | 0.0009 (n 8) | 0.0012 | PASS |
| C | nu+0.05 | 0.5 | +0.1500 | 0.0018 (n 8) | 0.0030 | PASS |
| C | nu+0.05 | 0.0 | +0.1500 | 0.0013 (n 8) | 0.0030 | PASS |
| C | nu-0.02 | 0.5 | -0.0600 | 0.0017 (n 8) | 0.0012 | FAIL |
| C | nu-0.02 | 0.0 | -0.0600 | 0.0016 (n 8) | 0.0012 | FAIL |
| C | nu-0.05 | 0.5 | -0.1500 | 0.0020 (n 8) | 0.0030 | PASS |
| C | nu-0.05 | 0.0 | -0.1500 | 0.0018 (n 8) | 0.0030 | PASS |
| C | H1 | 0.5 | -0.0120 | 0.0008 (n 8) | 0.0002 | FAIL |
| C | H1 | 0.0 | -0.0120 | 0.0005 (n 8) | 0.0002 | FAIL |
| CBC | H1 | 0.5 | -0.0120 | 0.0008 (n 8) | 0.0002 | FAIL |
| CBC | H1 | 0.0 | -0.0120 | 0.0007 (n 8) | 0.0002 | FAIL |

P3 (f_theta - f_delta): 25 pass, 11 fail.

RSD: (P2/P0)_B1 / (P2/P0)_A - 1 at z = 0.5, mode-weighted P2 and P0 over k <= 0.1, fixed sigma8 (s8 runs). Mark (nu = +0.05): +4 % to +6 %; the other couplings reported without a mark.

| coupling | k <= 0.1 | mark | pass | k in (0.3, 0.5] (no mark) |
|---|---|---|---|---|
| flipped | 0.2389 ± 0.0016 (n 8) | none | - | 0.1206 ± 0.0072 (n 8) |
| nu+0.02 | 0.1035 ± 0.0007 (n 8) | none | - | 0.1649 ± 0.0043 (n 8) |
| nu+0.05 | 0.2276 ± 0.0015 (n 8) | [0.04, 0.06] | FAIL | 0.2567 ± 0.0091 (n 8) |

## P4. Haloes at z = 0: n(M)/n_twin(M), fixed primordial amplitude

FoF b = 0.2, >= 100 particles; masses from the run's Omega_m today (production.halo_masses). n(M) in a 0.2-dex bin centred on M, counts pooled over the realisations, SE from the realisation scatter of the per-realisation ratio. Only masses above 100 particles are scored (1e13 is below: one particle is ~7e11 Msun/h).
### Mass convention 'phys'

| coupling | reading | M | ratio (pooled counts) | SE (n) | predicted | sign | size (deficit within x1.5) |
|---|---|---|---|---|---|---|---|
| flipped | A | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.93 | | |
| flipped | A | 1e+14 | 1.210 (23951/19790) | 0.003 (8) | 0.72 | FAIL | FAIL |
| flipped | A | 3e+14 | 1.218 (5839/4792) | 0.012 (8) | 0.55 | FAIL | FAIL |
| flipped | B1 | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.86 | | |
| flipped | B1 | 1e+14 | 0.996 (19701/19790) | 0.004 (8) | 0.53 | PASS | FAIL |
| flipped | B1 | 3e+14 | 0.990 (4746/4792) | 0.006 (8) | 0.31 | PASS | FAIL |
| flipped | B2 | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.83 | | |
| flipped | B2 | 1e+14 | 0.952 (18847/19790) | 0.003 (8) | 0.47 | PASS | FAIL |
| flipped | B2 | 3e+14 | 0.949 (4546/4792) | 0.006 (8) | 0.25 | PASS | FAIL |
| flipped | C | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 1.0 | | |
| flipped | C | 1e+14 | 1.038 (20549/19790) | 0.002 (8) | 0.99 | FAIL | FAIL |
| flipped | C | 3e+14 | 1.023 (4903/4792) | 0.007 (8) | 0.98 | FAIL | FAIL |
| nu+0.05 | A | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.99 | | |
| nu+0.05 | A | 1e+14 | 1.127 | below 100 particles: not scored | 0.96 | | |
| nu+0.05 | A | 3e+14 | 1.344 (6516/4850) | 0.019 (8) | 0.93 | FAIL | FAIL |
| nu+0.05 | B1 | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.93 | | |
| nu+0.05 | B1 | 1e+14 | 1.147 | below 100 particles: not scored | 0.7 | | |
| nu+0.05 | B1 | 3e+14 | 1.067 (5176/4850) | 0.011 (8) | 0.51 | FAIL | FAIL |
| nu+0.05 | B2 | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.89 | | |
| nu+0.05 | B2 | 1e+14 | 1.045 | below 100 particles: not scored | 0.61 | | |
| nu+0.05 | B2 | 3e+14 | 0.965 (4680/4850) | 0.008 (8) | 0.39 | PASS | FAIL |
| nu+0.05 | C | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.99 | | |
| nu+0.05 | C | 1e+14 | 0.996 (19783/19860) | 0.004 (8) | 0.92 | PASS | FAIL |
| nu+0.05 | C | 3e+14 | 0.912 (4421/4850) | 0.010 (8) | 0.86 | PASS | FAIL |
| nu+0.02 | A | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 1.0 | | |
| nu+0.02 | A | 1e+14 | 1.124 (22322/19860) | 0.005 (8) | 0.99 | FAIL | FAIL |
| nu+0.02 | A | 3e+14 | 1.140 (5529/4850) | 0.009 (8) | 0.97 | FAIL | FAIL |
| nu+0.02 | B1 | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.98 | | |
| nu+0.02 | B1 | 1e+14 | 1.064 (21132/19860) | 0.004 (8) | 0.88 | FAIL | FAIL |
| nu+0.02 | B1 | 3e+14 | 1.024 (4964/4850) | 0.007 (8) | 0.79 | FAIL | FAIL |
| nu+0.02 | B2 | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.97 | | |
| nu+0.02 | B2 | 1e+14 | 1.022 (20297/19860) | 0.004 (8) | 0.85 | FAIL | FAIL |
| nu+0.02 | B2 | 3e+14 | 0.993 (4815/4850) | 0.006 (8) | 0.73 | PASS | FAIL |
| nu+0.02 | C | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.99 | | |
| nu+0.02 | C | 1e+14 | 0.996 (19778/19860) | 0.005 (8) | 0.97 | PASS | FAIL |
| nu+0.02 | C | 3e+14 | 0.962 (4664/4850) | 0.007 (8) | 0.94 | PASS | FAIL |
| nu-0.05 | A | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 1.0 | | |
| nu-0.05 | A | 1e+14 | 0.747 (14839/19860) | 0.006 (8) | 1.03 | - | FAIL |
| nu-0.05 | A | 3e+14 | 0.736 (3569/4850) | 0.008 (8) | 1.06 | - | FAIL |
| nu-0.05 | C | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 1.01 | | |
| nu-0.05 | C | 1e+14 | 0.995 (19751/19860) | 0.006 (8) | 1.09 | - | FAIL |
| nu-0.05 | C | 3e+14 | 1.108 (5376/4850) | 0.011 (8) | 1.18 | - | FAIL |

B deeper than A (pooled ratios B1 and B2 below A at each scored M, nu > 0):
- flipped, M 1e+14: A 1.210, B1 0.996, B2 0.952: PASS
- flipped, M 3e+14: A 1.218, B1 0.990, B2 0.949: PASS
- nu+0.02, M 1e+14: A 1.124, B1 1.064, B2 1.022: PASS
- nu+0.02, M 3e+14: A 1.140, B1 1.024, B2 0.993: PASS
- nu+0.05, M 1e+14: A 1.127, B1 1.147, B2 1.045: FAIL
- nu+0.05, M 3e+14: A 1.344, B1 1.067, B2 0.965: PASS

Fixed sigma8 today (s8 runs): B1/A and B2/A mass functions within 10 % at each scored M:
- flipped B1/A at 1e+14: 0.932 (counts 22794/24461): PASS
- flipped B2/A at 1e+14: 0.925 (counts 22634/24461): PASS
- flipped B1/A at 3e+14: 1.048 (counts 6438/6143): PASS
- flipped B2/A at 3e+14: 1.101 (counts 6766/6143): FAIL
- nu+0.02 B1/A at 1e+14: 1.024 (counts 23115/22568): PASS
- nu+0.02 B2/A at 1e+14: 1.011 (counts 22825/22568): PASS
- nu+0.02 B1/A at 3e+14: 1.077 (counts 6051/5618): PASS
- nu+0.02 B2/A at 3e+14: 1.082 (counts 6076/5618): PASS
- nu+0.05 B1/A at 1e+14: 1.197 (counts 27401/22887): FAIL
- nu+0.05 B2/A at 1e+14: 1.149 (counts 26288/22887): FAIL
- nu+0.05 B1/A at 3e+14: 1.129 (counts 7892/6990): FAIL
- nu+0.05 B2/A at 3e+14: 1.141 (counts 7979/6990): FAIL

'phys': sign 10/21 pass; size 0/25; B deeper 5/6; fixed-sigma8 within 10 % 7/12.

### Mass convention 'count'

| coupling | reading | M | ratio (pooled counts) | SE (n) | predicted | sign | size (deficit within x1.5) |
|---|---|---|---|---|---|---|---|
| flipped | A | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.93 | | |
| flipped | A | 1e+14 | 1.063 (21030/19790) | 0.005 (8) | 0.72 | FAIL | FAIL |
| flipped | A | 3e+14 | 1.024 (4907/4792) | 0.007 (8) | 0.55 | FAIL | FAIL |
| flipped | B1 | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.86 | | |
| flipped | B1 | 1e+14 | 0.870 (17215/19790) | 0.002 (8) | 0.53 | PASS | FAIL |
| flipped | B1 | 3e+14 | 0.832 (3989/4792) | 0.009 (8) | 0.31 | PASS | FAIL |
| flipped | B2 | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.83 | | |
| flipped | B2 | 1e+14 | 0.835 (16526/19790) | 0.003 (8) | 0.47 | PASS | FAIL |
| flipped | B2 | 3e+14 | 0.789 (3779/4792) | 0.008 (8) | 0.25 | PASS | FAIL |
| flipped | C | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 1.0 | | |
| flipped | C | 1e+14 | 1.038 (20549/19790) | 0.002 (8) | 0.99 | FAIL | FAIL |
| flipped | C | 3e+14 | 1.023 (4903/4792) | 0.007 (8) | 0.98 | FAIL | FAIL |
| nu+0.05 | A | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.99 | | |
| nu+0.05 | A | 1e+14 | 1.050 (20844/19860) | 0.003 (8) | 0.96 | FAIL | FAIL |
| nu+0.05 | A | 3e+14 | 0.990 (4802/4850) | 0.008 (8) | 0.93 | PASS | FAIL |
| nu+0.05 | B1 | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.93 | | |
| nu+0.05 | B1 | 1e+14 | 0.894 (17750/19860) | 0.006 (8) | 0.7 | PASS | FAIL |
| nu+0.05 | B1 | 3e+14 | 0.778 (3774/4850) | 0.010 (8) | 0.51 | PASS | FAIL |
| nu+0.05 | B2 | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.89 | | |
| nu+0.05 | B2 | 1e+14 | 0.815 (16179/19860) | 0.007 (8) | 0.61 | PASS | FAIL |
| nu+0.05 | B2 | 3e+14 | 0.693 (3363/4850) | 0.010 (8) | 0.39 | PASS | FAIL |
| nu+0.05 | C | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.99 | | |
| nu+0.05 | C | 1e+14 | 0.996 (19783/19860) | 0.004 (8) | 0.92 | PASS | FAIL |
| nu+0.05 | C | 3e+14 | 0.912 (4421/4850) | 0.010 (8) | 0.86 | PASS | FAIL |
| nu+0.02 | A | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 1.0 | | |
| nu+0.02 | A | 1e+14 | 1.019 (20243/19860) | 0.002 (8) | 0.99 | FAIL | FAIL |
| nu+0.02 | A | 3e+14 | 0.998 (4839/4850) | 0.005 (8) | 0.97 | PASS | FAIL |
| nu+0.02 | B1 | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.98 | | |
| nu+0.02 | B1 | 1e+14 | 0.965 (19171/19860) | 0.004 (8) | 0.88 | PASS | FAIL |
| nu+0.02 | B1 | 3e+14 | 0.908 (4406/4850) | 0.005 (8) | 0.79 | PASS | FAIL |
| nu+0.02 | B2 | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.97 | | |
| nu+0.02 | B2 | 1e+14 | 0.932 (18513/19860) | 0.003 (8) | 0.85 | PASS | FAIL |
| nu+0.02 | B2 | 3e+14 | 0.876 (4247/4850) | 0.007 (8) | 0.73 | PASS | FAIL |
| nu+0.02 | C | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 0.99 | | |
| nu+0.02 | C | 1e+14 | 0.996 (19778/19860) | 0.005 (8) | 0.97 | PASS | FAIL |
| nu+0.02 | C | 3e+14 | 0.962 (4664/4850) | 0.007 (8) | 0.94 | PASS | FAIL |
| nu-0.05 | A | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 1.0 | | |
| nu-0.05 | A | 1e+14 | 0.942 (18699/19860) | 0.002 (8) | 1.03 | - | FAIL |
| nu-0.05 | A | 3e+14 | 0.998 (4839/4850) | 0.006 (8) | 1.06 | - | FAIL |
| nu-0.05 | C | 1e+13 | no twin halo >= 100 particles in the bin: not scored | | 1.01 | | |
| nu-0.05 | C | 1e+14 | 0.995 (19751/19860) | 0.006 (8) | 1.09 | - | FAIL |
| nu-0.05 | C | 3e+14 | 1.108 (5376/4850) | 0.011 (8) | 1.18 | - | FAIL |

B deeper than A (pooled ratios B1 and B2 below A at each scored M, nu > 0):
- flipped, M 1e+14: A 1.063, B1 0.870, B2 0.835: PASS
- flipped, M 3e+14: A 1.024, B1 0.832, B2 0.789: PASS
- nu+0.02, M 1e+14: A 1.019, B1 0.965, B2 0.932: PASS
- nu+0.02, M 3e+14: A 0.998, B1 0.908, B2 0.876: PASS
- nu+0.05, M 1e+14: A 1.050, B1 0.894, B2 0.815: PASS
- nu+0.05, M 3e+14: A 0.990, B1 0.778, B2 0.693: PASS

Fixed sigma8 today (s8 runs): B1/A and B2/A mass functions within 10 % at each scored M:
- flipped B1/A at 1e+14: 0.932 (counts 22794/24461): PASS
- flipped B2/A at 1e+14: 0.925 (counts 22634/24461): PASS
- flipped B1/A at 3e+14: 1.048 (counts 6438/6143): PASS
- flipped B2/A at 3e+14: 1.101 (counts 6766/6143): FAIL
- nu+0.02 B1/A at 1e+14: 1.024 (counts 23115/22568): PASS
- nu+0.02 B2/A at 1e+14: 1.011 (counts 22825/22568): PASS
- nu+0.02 B1/A at 3e+14: 1.077 (counts 6051/5618): PASS
- nu+0.02 B2/A at 3e+14: 1.082 (counts 6076/5618): PASS
- nu+0.05 B1/A at 1e+14: 1.197 (counts 27401/22887): FAIL
- nu+0.05 B2/A at 1e+14: 1.149 (counts 26288/22887): FAIL
- nu+0.05 B1/A at 3e+14: 1.129 (counts 7892/6990): FAIL
- nu+0.05 B2/A at 3e+14: 1.141 (counts 7979/6990): FAIL

'count': sign 18/24 pass; size 0/28; B deeper 6/6; fixed-sigma8 within 10 % 7/12.

Stricter reading (the frozen text does not fix the mass convention): an item passes only if it passes in both.

## P5. Misplaced mass, flipped model, B: under 1 % of the removed mass (z = 0)

| reading | misplaced / removed (mean ± SE, n) | pass |
|---|---|---|
| B1 | 0.000e+00 ± 0.0e+00 (n 8); max 0.000e+00 | PASS |
| B2 | 0.000e+00 ± 0.0e+00 (n 8); max 0.000e+00 | PASS |

Removed mass = m(a_z2) - m(a_z1) = 0.07918 (rho_m0 V units, as S3a).

## P6. H1 head-to-head (nu = -0.004, 1024 Mpc/h): P_model/P_LCDM at z = 0

| variant | k <= 0.03 | linear | within 0.5 % | k <= 0.2 | range | pass | Bibiano & Croton 1.142 (recorded) |
|---|---|---|---|---|---|---|---|
| C | 1.0663 ± 0.0001 (n 8) | 1.0669 | PASS | 1.0687 ± 0.0001 (n 8) | (1.06, 1.08) | PASS | -0.064 |
| CBC | 1.1796 ± 0.0002 (n 8) | 1.1814 | PASS | 1.1874 ± 0.0003 (n 8) | (1.17, 1.2) | PASS | +0.040 |

Haloes (>= 100 particles, all above ~5e14 Msun/h in this box; 'high mass' read as every scored halo), pooled counts: LCDM 12982, uniform-G C 15062, C_BC 18688: PASS (C > LCDM and C_BC > C).


## Re-scored after measurement fixes (2026-12-15, Eli's rulings)

The original scores above are kept unchanged. Ruling scope: no new production sims and no emulator runs; re-measure
from the saved snapshots ($P3_WORK/out/snapshots, pod home).

**What the snapshots contain:** one realisation (seed 1, + phase) per configuration, at z = 0 only, with positions
(and weights for B) but no momenta. That is 30 snapshots.
- Re-measurable from them: P(k) and haloes at z = 0.
- Not re-measurable: anything at z = 2, 1 or 0.5, f_delta, theta_pi, and the RSD multipoles (these need momenta).
- No new runs were made to fill these gaps.

### 1. Weight audit (commits f4d9cdd, acdfcf6)

Each function has a test: half the particles split into coincident weight-0.5 copies must give the same result as the
unweighted box.

| function | weighted before? | used in production | fix | test |
|---|---|---|---|---|
| core `pm.deposit` (P(k), every z) | yes (weights, normalised by the mean weight per lattice site) | yes | none | `crates/gravity/tests/weights_exchange.rs` (orders 1-3, max diff < 1e-9) |
| `stats.fields_k` / `spectra` (theta_pi, P3) | yes | yes | none | `paper3/test_weights.py::test_fields_k_spectra` |
| `production.halo_masses` (P4, P6 haloes) | yes (summed weight, initial-lattice linking length, floor in particles) | yes | now routed through `cs.find_halos(weights=, n_lattice=)`; same numbers | `test_production_halo_masses` |
| **`cs.find_halos`** | **no**: linking length from the current particle count, mass = members x a fixed particle mass | not by production | weights and n_lattice added; unchanged without them | `test_find_halos_weighted_masses` (also shows the old call is wrong on a split box) |
| **`cs.rsd_multipoles`** | **no**: every particle deposited with weight 1 | **yes (P3 RSD)** | deposits with `pm.weights()` | `test_rsd_multipoles_weighted` (also shows the old result differs) |
| sigma8 matching (`production.s8_scale`) | n/a: linear theory (two `linear.solve` growth factors), no particles | yes | none | not applicable |

Functions that were wrong: **cs.rsd_multipoles** (affects the production RSD number) and **cs.find_halos** (not used
by production).

**Snapshot check:**
- On all 30 snapshots, the weighted CIC P(k) with the fixed code equals the stored production P(k) at z = 0: max
  |relative deviation| 4e-16 over k <= 0.05 and over 0.5 < k <= 1.
- cs.find_halos with weights gives exactly the stored halo catalogue (same count, masses equal to 2e-16).
- So every stored P(k), theta_pi and halo number was already weighted. P1, P2, P4, P6 and the P3 f-statistic do not
  change.
- The one affected number, the P3 RSD ratio (+22.8 %), cannot be re-measured from these snapshots (no momenta).

### 2. P5 counter (commit acdfcf6)

`removal_cap_is_counted` forces the cap (60 particles packed in one cell, 4 isolated, half the mass removed): it
fires, `misplaced` > 0, and the total weight still reaches the target. A uniform lattice with 10 % removal never
caps, and `misplaced` stays exactly 0.

**The production zero is real and structural:**
- A particle's TSC-smoothed density at its own position includes its self-term of about 0.21 w_i.
- The per-step removal per cell is about 1e-3 of the mean (0.079 rho_m0 V removed over the z 2.16 -> 1.22 window).
- So r / rho_i > 1 would need w_i below about 0.005, which never happens.

### 3. Flipped-B linear deficit: traced, not fixed (the 1 % mark unchanged)

The deficit is unchanged after the fixes (the deposit was already weighted).

**Timing:** it builds up only in the removal window. The flipped history removes mass from z2 = 2.16 to z1 = 1.22:
- dev -0.13 % at z = 2;
- -1.27 % (B1) and -1.21 % (B2) at z = 1;
- flat after that (-1.22 %, -1.25 %).

Onset B, which only creates mass, is within 0.2 %.

**Cause: `Pm::remove`'s TSC kernel mismatch.**
- Each particle loses r / rho_i of its weight. The removal is uniform per volume only if S = sum_i w_i / rho_i equals
  the mesh volume nm^3.
- The rest of each step's removal, dW (1 - S / nm^3), is then taken from all particles in proportion to weight, which
  leaves delta unchanged.
- In the linear ODE all of the removed mass is uniform per volume, and that removal boosts delta.
- Measured on the z = 0 snapshots at the production mesh (nm = 256, 2 Mpc/h; diagnostic only):

| snapshot | R = S / nm^3 |
|---|---|
| twin | 0.686 |
| A flipped | 0.692 |
| B1 flipped | 0.823 |

  So 18-31 % of a late-time removal step is proportional, not uniform. On a 64^3 mesh R is 0.87-0.90.
- The P ratio to the twin rises by about 7.8 % across the window in the ODE (1.0085 -> 1.0872). A 15-30 % shortfall
  of that boost predicts roughly -1.2 % to -2.3 %, as measured (-1.2 %).
- Stage 1's S2 passed at -0.3 % because it ran at sigma8 = 0.0811 on a 7.8 Mpc/h mesh, where the density is smooth on
  the mesh scale and R is about 1.

**This is a property of the removal scheme at production resolution and amplitude, not of the physics.**
- No code was changed.
- Question for Eli: should removal be made exactly uniform per volume (for example, distribute each cell's shortfall
  to neighbouring cells rather than to all particles, or remove on a coarser mesh), with an S2-type test at
  production amplitude?

### 4. P2 created-particle velocities (ruling 6; commit 490887f)

After the fixes, B1 is still above A at fixed sigma8 (the P(k) is unchanged).

`created_particle_momenta`: in a box moving with one uniform momentum, every particle created by B1 carries exactly
that momentum, and every particle created by B2 is at rest. The total weight reaches the target.
- No velocity bug was found.
- B1 creates matter at uniformly spaced positions (the R3 sequence, by design: "uniform creation"), with the local
  mass-weighted momentum smoothed on the force mesh.
- Question for Eli: whether B1's excess small-scale power comes from this design (new mass appears at uniform
  positions and then falls in) or from the halo-model expectation, is for you. Per the ruling, the halo-model
  reasoning is not changed.

### 5. Post-freeze P3 statistic (PREDICTIONS.md, Changes after the freeze (b); no pass mark)

D = [f_theta_pi - f_delta]_B - [f_theta_pi - f_delta]_A, paired per realisation (paper3/post_freeze_p3.py, all
8 realisations, k <= k_Nyq/3):

| reading | coupling | z | psi | D ± SE (n) | D / psi | max_k \|mean D - psi\| |
|---|---|---|---|---|---|---|
| B1 | flipped | 0.5 | +0.2641 | +0.2654 ± 0.0000 (8) | 1.005 | 0.0020 |
| B1 | flipped | 0.0 | +0.2641 | +0.2649 ± 0.0000 (8) | 1.003 | 0.0015 |
| B1 | nu+0.02 | 0.5 | +0.0600 | +0.0603 ± 0.0000 (8) | 1.005 | 0.0005 |
| B1 | nu+0.02 | 0.0 | +0.0600 | +0.0602 ± 0.0001 (8) | 1.003 | 0.0012 |
| B1 | nu+0.05 | 0.5 | +0.1500 | +0.1508 ± 0.0001 (8) | 1.005 | 0.0012 |
| B1 | nu+0.05 | 0.0 | +0.1500 | +0.1505 ± 0.0002 (8) | 1.003 | 0.0014 |
| B2 | flipped | 0.5 | +0.2641 | +0.2641 ± 0.0000 (8) | 1.000 | 0.0003 |
| B2 | flipped | 0.0 | +0.2641 | +0.2639 ± 0.0000 (8) | 0.999 | 0.0012 |
| B2 | nu+0.02 | 0.5 | +0.0600 | +0.0599 ± 0.0000 (8) | 0.999 | 0.0003 |
| B2 | nu+0.02 | 0.0 | +0.0600 | +0.0600 ± 0.0001 (8) | 1.000 | 0.0012 |
| B2 | nu+0.05 | 0.5 | +0.1500 | +0.1499 ± 0.0001 (8) | 0.999 | 0.0008 |
| B2 | nu+0.05 | 0.0 | +0.1500 | +0.1499 ± 0.0002 (8) | 0.999 | 0.0007 |

With the common floor removed, B's difference equals psi to 0.5 % or better.

### 6. Re-scored verdicts next to the originals

| prediction | original | re-scored | why |
|---|---|---|---|
| P1 linear (1 %) | FAIL (60/64; flipped B about -1.2 %) | **FAIL**, unchanged (60/64) | P(k) was already weighted (snapshot check 30/30). Cause of the 4 fails traced (section 3). |
| P2 B vs A at fixed sigma8 | FAIL (all 3; B1/A 1.015-1.028) | **FAIL**, unchanged | same P(k); velocities checked (section 4) |
| P3 f_theta_pi - f_delta (2 %) | FAIL (25/36) | **FAIL** as frozen (ruling 5b) | theta_pi was weighted. Post-freeze D/psi = 0.999-1.005 (section 5). |
| P3 RSD P2/P0 (+4 to +6 %) | FAIL (+22.8 ± 0.2 %) | **not re-measurable**: the original value is invalid (unweighted rsd_multipoles), and the snapshots have no momenta | needs new runs (not authorised): question |
| P4 sign | FAIL ('phys' 10/21, 'count' 18/24) | **FAIL** ('phys' 10/21) | ruling 5a: weighted physical mass only; stored masses verified |
| P4 size (x1.5) | FAIL (0/25 'phys') | **FAIL** (0/25) | as above |
| P4 B deeper than A | FAIL (strict; 'phys' 5/6) | **FAIL** (5/6) | as above |
| P4 fixed sigma8 within 10 % | FAIL (7/12) | **FAIL** (7/12) | as above |
| P5 misplaced < 1 % | PASS (exact 0) | **PASS**: counter verified live; the zero is real (section 2) | |
| P6 H1 | PASS | **PASS**, unchanged | P(k) and haloes verified |

### Open questions for Eli

1. The P3 RSD number can only be re-measured with momenta. Rerun the 16 B1/A s8 jobs at z = 0.5 with the weighted
   rsd_multipoles? These would be new production runs, about 16 x 15 min.
2. The flipped-B removal non-uniformity (section 3): fix `Pm::remove` (with an S2-type test at production amplitude)
   before any re-run?
3. P2: B1 above A at fixed sigma8 is not a velocity bug. Should the uniform-position creation be kept as the B1
   definition?
