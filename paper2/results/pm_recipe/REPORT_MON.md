<!-- Redacted copy: machine names, IP addresses and home paths replaced (4 lines). sha256 of the original: 4978b96417907dda2a07a78d514619b77c18bdbce6a0f3e74e427d2801610a62 -->
# Paper two, follow-ups 23 and 23b: report for Monday (pod 5, 14:15 UTC 2026-12-19 to the 01:45 UTC push limit)

**Budget.** One pod, pod38. Limits: no new start after 00:45 UTC, everything pushed by 01:45 UTC (2026-12-20).

| worker | owns | thread cap |
|---|---|---|
| this worker | items 1-2, gates B1/B2, PREDICTIONS_23, this report | 64 |
| the other paper 2 worker | item 3 and the branch merge | 16 |

**Rules.** Everything was pushed before its runs:
- PREDICTIONS_23.md: fb56c41, items 1-2; 26f07a4, item 3.
- PREDICTIONS_23b.md: 90759e2, header and item 3; 0c22619, gates B1, B2 and item 2.

No rule was changed after seeing data.

**Summaries.** SUMMARY_256z.md (items 1-2, B1, B2) and SUMMARY_256z_item3.md (item 3). Small files are in r256z,
large outputs on Lustre (~/runs_p2/pm256z).

**Status.** Everything registered has a result. Nothing of either worker is still running.

## Readings

| item | rule (as registered) | number | n | verdict |
|---|---|---|---|---|
| FU23 item 1, test 1: deterministic part B (fixed ARPACK v0 in run11.local_counts) | two part B runs on X3 A seed 31 agree in every column except t_s; the 19 deterministic columns equal the committed r256s/x3/b_A_l31.csv | 0 columns differ between the runs; 19/19 equal the committed values | 2 runs | **PASS** |
| FU23 item 1, test 2: lattice factor away from 1/8 (uniform 16³ torus) | mark 1: N_D = analytic count; mark 2: lowest eigenvalue to 1e-8; mark 3: threshold -0.5 | dx/L_C = 1/3: N_D 3 vs 7; 2/3: 45 vs 57. Lowest eigenvalue exact in both; threshold -0.5 in both | 2 cases | **FAIL** (mark 1), so FU23 item 1 **FAILED** and nothing ran under it |
| FU23b gate B1 (replaces test 2): the same tori with eps = -0.9 + 0.05 xi, seeds 0, 1, 2 | N_D = dense count exactly; lowest eigenvalue = dense to 1e-8 | N_D 7 = 7 (1/3) and 57 = 57 (2/3) for all 3 seeds; lowest eigenvalues agree to about 1e-13 | 6 | **PASS** |
| FU23b gate B2 (a): real landscapes, every component with m <= 5000 | production N_D = numpy eigvalsh N_D in every component | A seed 31: 1446 components, N_D 4 = 4; L seed 31: 1671 components, N_D 1 = 1; 0 mismatches | 3117 components | **PASS** |
| FU23b gate B2 (b): components with m > 5000 | production N_D = the same call with k and ncv doubled, start seeds 0, 1, 2 | A: 86 components (m 5011-150494), N_D 101; L: 93 components (m 5062-157160), N_D 122; 0 mismatches. Consistency: local_counts N_D 105 (A, equal to the committed part B "modes") and 123 (L) reproduced | 179 components × 3 seeds | **PASS** |
| FU23b item 2: A3s (L_C 3, R_s 3, box 384, n 256; dx = L_C/2), seeds 71-90, scored z -0.17 from pilot seed 91 | precondition: full-coverage flood skill > 0 at 2 SE | 0.291 ± 0.033 (8.8 SE) | 20 | **met** |
| item 2: prediction | full-coverage mode - flood > 0 and >= 2 SE (X3 rule) | +0.119 ± 0.031 (3.8 SE); mode 0.411 ± 0.025, flood 0.291 ± 0.033 | 20 | **"matches"** |
| item 2: same-site (no claim) | none | -0.033 ± 0.148 | 20 | reported only |
| FU23b item 3: skill-and-force grid (L_C 8 and 4 × z* 1, 0.5, 0.2 × 1.05 and 1.15 a*; seeds 11-17) | a cell is usable if skill >= 0.3 with mean - 2 SE > 0 and >= 5 finite, AND the predicted linear boost (X2) has mean - 2 SE >= 1 % | largest skill 0.143 ± 0.143 (n 7; one single-cell landscape); largest boost 0.371 ± 0.015 % (n 7) | 12 cells × 7 seeds | **"no setting with skill and force on this grid"** (12/12 cells fail both conditions); step 2 not run |

**The FU22 verdict "rule fails" stands**, whatever item 2 gives (PREDICTIONS_23).

### Item 3 per cell (from SUMMARY_256z_item3.md)

| cell (L_C, z*, epoch) | skill mean ± SE | n finite / 7 | boost (X2) mean ± SE (n 7) | usable |
|---|---|---|---|---|
| 8, 1, 1.05 a* | 0.000 ± 0.000 | 7 | 0.000 % ± 0.000 | no |
| 8, 1, 1.15 a* | 0.000 ± 0.000 | 7 | 0.000 % ± 0.000 | no |
| 8, 0.5, 1.05 a* | 0.000 ± 0.000 | 7 | 0.000 % ± 0.000 | no |
| 8, 0.5, 1.15 a* | 0.021 ± 0.022 | 4 | 0.000 % ± 0.000 | no |
| 8, 0.2, 1.05 a* | 0.143 ± 0.143 | 7 | 0.000 % ± 0.000 | no |
| 8, 0.2, 1.15 a* | 0.000 ± 0.001 | 7 | 0.065 % ± 0.005 | no |
| 4, 1, 1.05 a* | 0.000 ± 0.000 | 7 | 0.000 % ± 0.000 | no |
| 4, 1, 1.15 a* | 0.003 ± 0.002 | 7 | 0.071 % ± 0.008 | no |
| 4, 0.5, 1.05 a* | -0.004 ± 0.004 | 7 | 0.051 % ± 0.005 | no |
| 4, 0.5, 1.15 a* | 0.007 ± 0.005 | 4 | 0.371 % ± 0.015 | no |
| 4, 0.2, 1.05 a* | -0.001 ± 0.000 | 2 | 0.058 % ± 0.000 | no |
| 4, 0.2, 1.15 a* | undefined | 0 | 0.365 % ± 0.001 | no |

### Item 2 pilot (seed 91, not scored)

Condensed fraction at the outputs before the threshold (all 56 outputs in r256z/A3s/pilot/condensed_frac.csv):

| z | -0.12 | -0.13 | -0.14 | -0.15 | -0.16 | **-0.17** |
|---|---|---|---|---|---|---|
| condensed_frac | 0.2912 | 0.3109 | 0.3309 | 0.3514 | 0.3719 | **0.3927** |

The scored z is -0.17, the first output with condensed_frac >= 0.39. It was pushed in bb8d567 before any scored seed.

## Finding (recorded at Eli's ruling)

**Single-vector eigsh undercounts exactly repeated eigenvalues on the uniform torus**: 3 vs 7 and 45 vs 57, where
dense diagonalisation gives 7 and 57. The undercount also happens with ARPACK's own random start: 7, 7, 7 and 48, 45,
45 over 3 runs (r256z/item1/test2_diag.log). The repeats are exact lattice multiplicities: 1 and 6 in the first case;
1, 6, 12, 8, 6 and 24 in the second.

Gates B1 and B2 show the production call counting correctly once the exact repeats are broken: in 6/6 noisy tori, and
in all 3296 components of two real landscapes. So the undercount needs exact (or very near) repeats, which these
landscapes do not have. The solver was not changed.

## What the numbers mean

- **Part B is now deterministic** (fixed v0), and it counts negative modes correctly on real landscapes (B2). Earlier
  numbers were not regenerated. Under ARPACK's random start, their mode-chance columns carried run-to-run noise of
  about 0.005 in skill (PREDICTIONS_22 addendum).
- **Scale with everything scaled:** at L_C = 3 with the box scaled (dx = L_C/2) and the scored epoch fixed by
  condensed fraction, the flood recipe works (skill 0.29), and mode beats flood at full coverage, as in A and L. FU22's
  A3 kept A's box (dx = L_C/3) and A's epoch, and both recipes were near chance there (flood 0.020 ± 0.023, n 19). This
  test changes both at once, so it does not separate which change mattered.
- **Fifth force:** on the item 3 grid, skill and a real force never occur together. Where the force could act (shortly
  after a*), the field has barely condensed, and the recipe has no skill to test. This agrees with FU21 X6 and FU22
  item 2.

## Deviations

1. **FU23 test 2 was a poor design for mark 1.** The uniform torus has exactly repeated eigenvalues, which single-vector
   eigsh misses. The mark was fixed before the run, so the fail stands (37c65ef). Eli's FU23b ruling replaced test 2
   with gate B1 (noisy tori) and added B2.
2. **Code that ran** for items 1-2 and B1/B2: ~/runs_p2/pm256z/repo. That is the pods' X3 python copy plus the FU22 lattice
   factor (e3e8be3) plus the fixed v0 (fb56c41). It differs from pm-gravity's python/walls only in run11.py's LOBPCG kk
   cap of 512, which every X3 and FU22 run also used. The md5s are in r256z/item1/code_md5.txt and
   r256z/gates/code_md5.txt.
3. **B1:** eps = -0.9 + 0.05 xi is used without clipping to [-1, cap]; eps ranged from -1.095 to -0.712. Every case
   was one component of 4096 sites at threshold -0.5, as the dense rule requires.
4. **B2's "production call"** is local_counts' per-component eigen lines with need = 4001, i.e. part B's cap 4000 + 1,
   so that every component gets an exact count. A consistency check, summing in local_counts' order with its cap,
   reproduced local_counts' own N_D in both landscapes.
5. **Item 2 pilot:**
   - symm ran with 8 threads (the scored seeds with 3, as A and L). The pilot is not scored.
   - The scan stopped at the first output reaching 0.39, so condensed_frac.csv lists outputs 0.25 to -0.17.
6. **Item 3, L_C 4 cells:** by Eli's ruling they moved to box 256 (n 128, dx = 2 = L_C/2). The FU23 registration
   (26f07a4) had them "not runnable" at box 512, under symm's dx guard. With the move, all 12 cells ran (PREDICTIONS_23b,
   90759e2). The beta = 0 floods were slower than sized: 214-2618 s against the 200-335 s planned. The grid still
   finished at 18:23 UTC.
7. **Merge d16fe4c** (fu20-rungB-fifth-force, 8247524, into pm-gravity) was done off the pod by the other worker, as
   approved. The merge note records:
   - the shortfall of measured against predicted linear growth: 1.35 ± 0.07 % (X1) and 1.75 ± 0.06 % (X2), n 3 (gate
     2a seeds 2, 3 and 4);
   - beta = 0 byte-identical to the pm-gravity symm;
   - the dropped phi-dot p term at <= 0.2 % of the kept force.
8. **Item 3** ran before item 1 passed, because Eli's FU23b ruling released it from the gate: its code path does not
   call run11.local_counts. Items 1-2 waited, as registered.

## Run record (UTC, 2026-12-19)

| time | event |
|---|---|
| 14:20 | PREDICTIONS_23 (fb56c41) pushed; FU23 item 1 tests launched |
| 14:22 | test 1 PASS, test 2 FAIL; FU23 item 1 FAILED (37c65ef) |
| 14:28:55 | item 3 grid launched (other worker, at most 16 threads) |
| 14:30 | PREDICTIONS_23b gates and item 2 section (0c22619) pushed |
| 14:30:45-14:30:55 | B1 PASS (f7e8cac) |
| 14:30:55-14:34:48 | B2 A seed 31 and L seed 31 PASS (bbdea94) |
| 14:38-14:47 | pilot seed 91 run and scanned; z_s = -0.17 pushed (bb8d567) |
| 14:49:43 | item 2 seeds 71-90 launched (12 lanes, at most 60 threads) |
| 16:57:37 | item 2 ALL DONE (floods 1551-3716 s) |
| 18:22:59 | item 3 grid done; scored 18:23:48 |
| 18:58 | item 2 "matches" pushed (51b97e0) |
| 19:00 | item 3 final pushed (e36fea7) |

No job started after 00:45 UTC.

## Open questions for Eli

1. **Solver robustness.** Should local_counts count negatives in a way that cannot miss repeated eigenvalues (dense eigh
   up to a few thousand sites, or a block or shift-invert method)? B2 found no mismatch in real landscapes, so this is
   not urgent. Per the ruling, it would be a new item with its own regression check.
2. **Earlier part B numbers.** These were computed with ARPACK's random start, a run-to-run spread of about 0.005 in mode
   skill. Should they be regenerated with the fixed v0, or kept with that noise stated?
3. **A3 vs A3s.** Separate the two changes: (i) box scaled but A's epoch, and (ii) A's box but an epoch fixed by
   condensed fraction. Is that worth one more pre-registered test, before the paper states the scale rule?
4. **The scale rule's status.** FU22 says "rule fails" (A3), and FU23 says A3s "matches". How should the paper phrase the
   rule: tied to dx = L_C/2 and a condensed-fraction epoch, or not claimed?
5. **Fifth force in the paper.** Skill and a real force never coexist on the tested grids (FU21 X6, FU22 item 2, FU23
   item 3). State the back-reaction question as closed for this recipe, as "untestable in this model", or keep it open?

## Where things are

| what | where |
|---|---|
| Rules | PREDICTIONS_23.md (fb56c41, 26f07a4), PREDICTIONS_23b.md (90759e2, 0c22619) |
| Items 1-2, B1, B2 | SUMMARY_256z.md; r256z/item1, r256z/gates, r256z/A3s, r256z/chance_A3s.csv, r256z/b_A3s_l*.csv; python/walls/test_fu23_lattice.py, diag_fu23_test2.py, gate_fu23b.py, run23.py; scripts/fu23_item1.sh, fu23b_gates.sh, fu23_a3s_pilot.sh, pm_recipe256z.sh |
| Item 3 | SUMMARY_256z_item3.md; r256z/item3; scripts/fu23_item3 |
| Merge | d16fe4c on pm-gravity |
| Large outputs | ~/runs_p2/pm256z on the Lustre home |

All on branch pm-gravity of ecavan/cosmology-research.
