<!-- Redacted copy: machine names, IP addresses and home paths replaced (14 lines). sha256 of the original: 3454272a776eb696fa1c113a3df9aa5446d2918a9e378d71c036c42fa25e9b57 -->
# Follow-up 25 (pods pod27, pod14): finish FU24 item 3, and the boundary score

Rules: PREDICTIONS_25.md (39b7f4d, 16:45 UTC). Code: score25.py and test_score25.py (ff6cdc1; the test passes on the
pod), driver fu25_item2.sh; item 1 driver fu24_c512s_g100.sh (65a3cb9). Pushed in stages.

## Step 0: confirmed
The pods' run11.py is committed unchanged in bda8819 (pod_copies/).
- md5 9eeded4a... is the ~/runs_p2/pm256z copy: sha256 33bc19eb...
- The ~/runs_p2/pm256i copy is md5 e2570122..., sha256 c5e6dcbd...
- Both were re-hashed on pod27 at 16:44: unchanged.

## Item 1 (progress, 17:20 UTC)
- **Chance steps:** all 13 done on pod27 at 16:47-16:49, rc 0: 109, 110-113, 120-122, 124, 125, 127, 133 and 134.
- **Seed 109:** its flood had already completed in FU24 at 15:58:34 UTC (rc 0, 9182 s), just before the old pod stopped.
  The driver therefore skipped the flood (its output existed) and ran only chance. The registered resume was not needed.
- **Seeds 114-119:** running on pod14 since 16:47. Guard 100 GB; disk 160 GB free at launch.
- **Complete:** 34/40.

## Item 2 (17:20 UTC): boundary score, the 7 sets of n 20
- **Run:** fu25_item2.sh 24 2026-12-21T03:10:00Z 256, 16:50:51-17:12:48 UTC. 140/140 rc 0; mean 209 s per landscape
  (max 247 s); peak memory 2.2 GB.
- Mode is available for all 7 sets: the FU24 item 1b maps. The 512³ set waits for item 1.
- **Score:** mean ± SE (n = landscapes with a defined score); "discriminates" means > 0 and >= 2 SE. Pair counts are
  means per landscape.

| set | predictor | pairs opp / same | excluded | s_opp | s_same | raw | chance | **score** | reading |
|---|---|---|---|---|---|---|---|---|---|
| S 31-50 | flood | 1.6 / 226.9 | 0.0 | 0.917 ± 0.061 (18) | 0.537 ± 0.019 (20) | +0.224 ± 0.031 | +0.155 ± 0.010 | **+0.0692 ± 0.0319 (18)** | **discriminates** |
| S 31-50 | mode | 1.6 / 224.8 | 2.1 | 0.815 ± 0.081 (18) | 0.576 ± 0.033 (20) | +0.192 ± 0.037 | +0.139 ± 0.008 | **+0.0539 ± 0.0381 (18)** | **does not** |
| S 31-50 | B1 | 1.6 / 226.9 | 0.0 | 0.000 ± 0.000 (18) | 0.998 ± 0.001 (20) | -0.001 ± 0.000 | -0.011 ± 0.001 | **+0.0097 ± 0.0009 (18)** | **discriminates** |
| S 31-50 | B2 | 1.6 / 226.9 | 0.0 | 1.000 ± 0.000 (18) | 0.104 ± 0.005 (20) | +0.052 ± 0.003 | +0.040 ± 0.002 | **+0.0127 ± 0.0021 (18)** | **discriminates** |
| C 31-50 | flood | 2.4 / 180.7 | 0.0 | 0.917 ± 0.040 (19) | 0.437 ± 0.019 (20) | +0.180 ± 0.017 | +0.110 ± 0.011 | **+0.0702 ± 0.0171 (19)** | **discriminates** |
| C 31-50 | mode | 2.4 / 180.5 | 0.1 | 0.917 ± 0.035 (19) | 0.392 ± 0.024 (20) | +0.154 ± 0.016 | +0.112 ± 0.007 | **+0.0423 ± 0.0122 (19)** | **discriminates** |
| C 31-50 | B1 | 2.4 / 180.7 | 0.0 | 0.000 ± 0.000 (19) | 0.999 ± 0.000 (20) | -0.000 ± 0.000 | -0.006 ± 0.000 | **+0.0053 ± 0.0005 (19)** | **discriminates** |
| C 31-50 | B2 | 2.4 / 180.7 | 0.0 | 1.000 ± 0.000 (19) | 0.103 ± 0.008 (20) | +0.051 ± 0.004 | +0.034 ± 0.002 | **+0.0179 ± 0.0032 (19)** | **discriminates** |
| A 31-50 | flood | 4.0 / 161.4 | 0.0 | 0.878 ± 0.045 (20) | 0.368 ± 0.011 (20) | +0.123 ± 0.022 | +0.069 ± 0.011 | **+0.0546 ± 0.0173 (20)** | **discriminates** |
| A 31-50 | mode | 4.0 / 161.2 | 0.2 | 0.963 ± 0.020 (20) | 0.276 ± 0.009 (20) | +0.119 ± 0.011 | +0.083 ± 0.004 | **+0.0362 ± 0.0087 (20)** | **discriminates** |
| A 31-50 | B1 | 4.0 / 161.4 | 0.0 | 0.000 ± 0.000 (20) | 0.999 ± 0.000 (20) | -0.000 ± 0.000 | -0.003 ± 0.000 | **+0.0026 ± 0.0003 (20)** | **discriminates** |
| A 31-50 | B2 | 4.0 / 161.4 | 0.0 | 1.000 ± 0.000 (20) | 0.085 ± 0.005 (20) | +0.042 ± 0.003 | +0.029 ± 0.001 | **+0.0137 ± 0.0019 (20)** | **discriminates** |
| L 31-50 | flood | 5.9 / 183.4 | 0.0 | 0.719 ± 0.062 (20) | 0.389 ± 0.011 (20) | +0.054 ± 0.028 | +0.058 ± 0.010 | **-0.0042 ± 0.0243 (20)** | **does not** |
| L 31-50 | mode | 5.9 / 183.0 | 0.4 | 0.866 ± 0.044 (20) | 0.297 ± 0.010 (20) | +0.082 ± 0.020 | +0.068 ± 0.007 | **+0.0137 ± 0.0167 (20)** | **does not** |
| L 31-50 | B1 | 5.9 / 183.4 | 0.0 | 0.000 ± 0.000 (20) | 0.998 ± 0.001 (20) | -0.001 ± 0.000 | -0.002 ± 0.000 | **+0.0007 ± 0.0004 (20)** | **does not** |
| L 31-50 | B2 | 5.9 / 183.4 | 0.0 | 1.000 ± 0.000 (20) | 0.094 ± 0.007 (20) | +0.047 ± 0.004 | +0.030 ± 0.002 | **+0.0174 ± 0.0027 (20)** | **discriminates** |
| A 51-70 | flood | 3.2 / 166.3 | 0.0 | 0.861 ± 0.041 (20) | 0.369 ± 0.015 (20) | +0.115 ± 0.020 | +0.065 ± 0.013 | **+0.0497 ± 0.0184 (20)** | **discriminates** |
| A 51-70 | mode | 3.2 / 166.1 | 0.2 | 0.975 ± 0.025 (20) | 0.260 ± 0.010 (20) | +0.118 ± 0.014 | +0.088 ± 0.004 | **+0.0299 ± 0.0141 (20)** | **discriminates** |
| A 51-70 | B1 | 3.2 / 166.3 | 0.0 | 0.000 ± 0.000 (20) | 0.999 ± 0.001 (20) | -0.001 ± 0.000 | -0.003 ± 0.000 | **+0.0020 ± 0.0005 (20)** | **discriminates** |
| A 51-70 | B2 | 3.2 / 166.3 | 0.0 | 1.000 ± 0.000 (20) | 0.098 ± 0.005 (20) | +0.049 ± 0.002 | +0.030 ± 0.001 | **+0.0189 ± 0.0019 (20)** | **discriminates** |
| L 51-70 | flood | 5.8 / 175.3 | 0.0 | 0.694 ± 0.054 (20) | 0.422 ± 0.019 (20) | +0.058 ± 0.024 | +0.023 ± 0.012 | **+0.0344 ± 0.0202 (20)** | **does not** |
| L 51-70 | mode | 5.8 / 174.8 | 0.5 | 0.934 ± 0.030 (20) | 0.281 ± 0.013 (20) | +0.107 ± 0.016 | +0.071 ± 0.008 | **+0.0357 ± 0.0177 (20)** | **discriminates** |
| L 51-70 | B1 | 5.8 / 175.3 | 0.0 | 0.000 ± 0.000 (20) | 0.998 ± 0.001 (20) | -0.001 ± 0.000 | -0.002 ± 0.000 | **+0.0008 ± 0.0004 (20)** | **does not** |
| L 51-70 | B2 | 5.8 / 175.3 | 0.0 | 1.000 ± 0.000 (20) | 0.089 ± 0.005 (20) | +0.044 ± 0.003 | +0.028 ± 0.002 | **+0.0161 ± 0.0022 (20)** | **discriminates** |
| A3s 71-90 | flood | 4.1 / 166.1 | 0.0 | 0.838 ± 0.037 (20) | 0.372 ± 0.013 (20) | +0.105 ± 0.018 | +0.060 ± 0.013 | **+0.0443 ± 0.0165 (20)** | **discriminates** |
| A3s 71-90 | mode | 4.1 / 165.9 | 0.1 | 0.952 ± 0.031 (20) | 0.261 ± 0.008 (20) | +0.107 ± 0.015 | +0.079 ± 0.005 | **+0.0274 ± 0.0129 (20)** | **discriminates** |
| A3s 71-90 | B1 | 4.1 / 166.1 | 0.0 | 0.000 ± 0.000 (20) | 0.999 ± 0.000 (20) | -0.000 ± 0.000 | -0.002 ± 0.000 | **+0.0019 ± 0.0003 (20)** | **discriminates** |
| A3s 71-90 | B2 | 4.1 / 166.1 | 0.0 | 1.000 ± 0.000 (20) | 0.088 ± 0.005 (20) | +0.044 ± 0.003 | +0.028 ± 0.001 | **+0.0158 ± 0.0022 (20)** | **discriminates** |

Readings, all 28 cases:

| predictor | discriminates | does not |
|---|---|---|
| flood | 5/7 | L 31-50 (-0.004 ± 0.024), L 51-70 (+0.034 ± 0.020) |
| mode | 5/7 | S (+0.054 ± 0.038), L 31-50 (+0.014 ± 0.017) |
| B1 | 5/7 | L 31-50, L 51-70 |
| B2 | 7/7 | none |

**Against the registered expectation for B1 and B2 ("does not"): not met.** B1 discriminates in 5/7 sets and B2 in
7/7.

What the numbers mean (no rule changed):
- **Few opposite-sign pairs.** Neighbouring measured domains are overwhelmingly same-sign: 1.6-5.9 opposite-sign pairs
  against 160-230 same-sign pairs per landscape. Same-sign settled regions are cut into separate domains by unsettled
  sites, and those pieces count as neighbours. So s_opp rests on very few pairs, and 2 of 20 S and 1 of 20 C landscapes
  have none (score undefined).
- **Why B1 scores above zero.** B1 gives nearly every domain the same label: s_same ≈ 1, s_opp = 0, raw ≈ 0. Its rolled
  copies split a few same-sign pairs, so its chance is slightly below 0 (-0.002 to -0.011), and score = raw - chance
  is tiny but positive with a tiny SE. That is the B1 "discriminates": a bias in the chance reference for a
  near-constant predictor, of order 0.01.
- **Why B2 scores above zero.** B2 gives almost every domain its own basin label: s_opp = 1, s_same ≈ 0.09. Its raw
  (about +0.045) exceeds its rolled chance (about +0.03) by about 0.015, consistently.
- **Flood and mode** score +0.03 to +0.07, 3-7 times the baselines' scores, with their s_same in 0.26-0.58. Their
  discrimination is real but modest, and it fades at L.
- On this score mode does **not** beat flood: flood is higher than mode in S, C, A 31-50, A 51-70 and A3s.


## Item 1, final (20:50 UTC): not scored (34/40 complete)

**Runs** (fu24_c512s_g100.sh, guard 100 GB, last start 2026-12-21T03:10Z; wall time in s, rc in brackets):

| seed | pod | symm | flood | chance | status |
|---|---|---|---|---|---|
| 109 | (FU24 pod43) / pod27 | FU24 | 9182 (0), ended 15:58:34 in FU24 | done 16:47-16:49 (0) | complete (no resume was needed) |
| 110-113, 120-122, 124, 125, 127, 133, 134 | pod27 | FU24 | FU24 | done 16:47-16:49 (0) | complete |
| 114 | pod14 | 9671 (0) | 4907 (0) | **skipped: 68 GB free** at 20:49 | flood done, chance skipped |
| 115 | pod14 | 9663 (0) | 2543 (0) | **skipped: 86 GB free** at 20:09 | flood done, chance skipped |
| 116 | pod14 | 9669 (0) | **skipped: 99 GB free** at 19:27 | - | symm done, flood skipped |
| 117 | pod14 | 9671 (0) | **skipped: 99 GB** | - | symm done, flood skipped |
| 118 | pod14 | 9694 (0) | **skipped: 98 GB** | - | symm done, flood skipped |
| 119 | pod14 | 9684 (0) | **skipped: 98 GB** | - | symm done, flood skipped |

**Disk.** Free space was 160 GB at launch (16:46) and 149.4 GB at 17:42. About 7 GB of that drop was not mine and
could not be found with a depth-5 find; the rest was my glin. It then fell 149.4 → 124.6 GB (19:13) → 99.0 GB (19:29)
as 114-119 wrote their dumps, matching my growth exactly. After that it fell 99 → 86 (20:09) → 68 GB (20:49) from
**other** writers.

**Reading (PREDICTIONS_24 item 3, as registered): not scored.**
- 34/40 are complete.
- 114 and 115 lack chance.
- 116-119 lack flood and chance.
- Their symm outputs (fields and dumps) are complete and kept, so a later window with >= 100 GB free needs only the
  steps that are missing.

**Beside it, no mark: ARI skill of flood against the measured domains** (score25.py ari; PREDICTIONS_25 item 1). It is
on seeds that have both a flood map and a chance CSV. 114 and 115 have no chance CSV, so their ARI skill is undefined
and they are not listed.

| set | n | ARI skill |
|---|---|---|
| C at 256³, seeds 31-50 | 20 | **0.1075 ± 0.0127** (matches FU24 item 2's 0.108 ± 0.013) |
| C at 512³, the 34 complete seeds of 101-140 | 34 | **0.1008 ± 0.0101** |
| difference, 512³ - 256³ | | **-0.0067 ± 0.0162** (SEs in quadrature) |

No reading.

## Item 2: the 512³ set
**Not available (item 1 incomplete):** 116-119 have no flood map. The 7 sets of n 20 are scored above. Mode is in any
case not available at 512³.


## Item 2: s_opp with its pair counts, and a sensitivity check (FU25 follow-up C; not a new mark)

Every s25 row has n_opp and n_same (the included pairs) beside s_opp and s_same. Per set (mean ± SE over the seeds with
a defined value; pair totals summed over the 20 seeds):

| set | predictor | s_opp | opp pairs (total) | s_same | same pairs (total) | seeds with >= 10 opp pairs |
|---|---|---|---|---|---|---|
| S 31-50 | flood / mode / B1 / B2 | 0.917 ± 0.061 / 0.815 ± 0.081 / 0.000 ± 0.000 / 1.000 ± 0.000 (18) | 31 | 0.537 ± 0.019 / 0.576 ± 0.033 / 0.998 ± 0.001 / 0.104 ± 0.005 (20) | 4539 (mode 4496) | 0/20 |
| C 31-50 | same order | 0.917 ± 0.040 / 0.917 ± 0.035 / 0.000 / 1.000 (19) | 48 | 0.437 ± 0.019 / 0.392 ± 0.024 / 0.999 / 0.103 ± 0.008 (20) | 3613 (mode 3610) | 0/20 |
| A 31-50 | | 0.878 ± 0.045 / 0.963 ± 0.020 / 0.000 / 1.000 (20) | 79 | 0.368 ± 0.011 / 0.276 ± 0.009 / 0.999 / 0.085 ± 0.005 (20) | 3229 (mode 3225) | 0/20 |
| L 31-50 | | 0.719 ± 0.062 / 0.866 ± 0.044 / 0.000 / 1.000 (20) | 118 | 0.389 ± 0.011 / 0.297 ± 0.010 / 0.998 / 0.094 ± 0.007 (20) | 3668 (mode 3660) | 1/20 |
| A 51-70 | | 0.861 ± 0.041 / 0.975 ± 0.025 / 0.000 / 1.000 (20) | 64 | 0.369 ± 0.015 / 0.260 ± 0.010 / 0.999 / 0.098 ± 0.005 (20) | 3327 (mode 3322) | 0/20 |
| L 51-70 | | 0.694 ± 0.054 / 0.934 ± 0.030 / 0.000 / 1.000 (20) | 115 | 0.422 ± 0.019 / 0.281 ± 0.013 / 0.998 / 0.089 ± 0.005 (20) | 3506 (mode 3497) | 1/20 |
| A3s 71-90 | | 0.838 ± 0.037 / 0.952 ± 0.031 / 0.000 / 1.000 (20) | 82 | 0.372 ± 0.013 / 0.261 ± 0.008 / 0.999 / 0.088 ± 0.006 (20) | 3321 (mode 3318) | 1/20 |

**Sensitivity check (leave out sets with fewer than 10 opposite-sign pairs):**
- Every set has at least 10 in total: 31 (S) to 118 (L 31-50). So **no set is left out, and no item 2 conclusion
  changes**.
- At the landscape level the counts are small: only 0-1 of 20 landscapes per set have 10 or more opposite-sign pairs.
  s_opp is therefore an average over 1-6 pairs per landscape. The SEs above include that noise.
