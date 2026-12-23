<!-- Redacted copy: machine names, IP addresses and home paths replaced (1 lines). sha256 of the original: 40530bd5d65895252e168a7719d28ee8baa9b98c05d3eef221acaaf1829d82e5 -->
# Paper two, follow-up 24: report for Tuesday (pod pod43, from 03:57 UTC 2026-12-20)

| item | reading | number | n | verdict |
|---|---|---|---|---|
| 1 | two-sided score (flood vs saved mode maps) | no saved mode maps for any of 140 landscapes | 0/140 | **empty** (Eli's ruling); replaced by 1b |
| 2 | flood - B1, purity skill and ARI skill | purity +0.125 to +0.800; ARI skill +0.029 to +0.166 | 7 sets × 20 | **flood better** in 14/14 cases |
| 2 | flood - B2, ARI skill | +0.029 to +0.188 | 7 × 20 | **flood better** in 7/7 |
| 2 | flood - B2, purity skill | -0.176 to -0.771 | 7 × 20 | **not better** in 7/7 (B2 over-segments: 10-12k basins) |
| 1b | step 1 gate: part B with and without the mode-map option | 0/23 columns differ; saved map re-scores exactly | 1 | **PASS** |
| 1b | step 2: new vs committed purity-skill difference | new - committed -0.003 to +0.005 per set; flood identical 140/140; A3s mode identical 20/20 | 7 × 20 | solver-start noise only |
| 1b | step 3: mode - flood, ARI skill (S, C) | -0.047 ± 0.037, -0.064 ± 0.010 | 20, 20 | **no advantage** (as expected) |
| 1b | step 3: mode - flood, ARI skill (A 31-50, L 31-50, A 51-70, L 51-70, A3s) | -0.044 ± 0.006, -0.005 ± 0.005, -0.048 ± 0.006, -0.016 ± 0.007, -0.028 ± 0.005; purity +0.119 to +0.197 | 20 each | **advantage is splitting** in all 5 (expectation "holds" not met) |
| 3 | seed 101 timing at 512³ | symm 1.65 h (13.5 GB), flood 0.64 h (about 28 GB summed), chance 73 s; 10.2 GB on disk | 1 | measured; plan: 2 pods, 6 landscapes at a time, about 100 GB more disk needed |
| 3 | resolution reading (seeds 101-140 vs 256³ pooled 0.559 ± 0.031, n 47) | 21/40 complete; 12 flood done with chance skipped (past 14:27); 1 flood unfinished at the pod stop; 6 not started (disk) | 21/40 | **not scored** (n 40 incomplete) |

