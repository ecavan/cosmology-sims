# Software-paper runs on pod 3 (zdvw8), 2026-12-12

cosmology-sims 2.1.3 (pip), scripts from the repo's paper/ folder (fetched read-only; nothing pushed to cosmology-sims).
Pod: 96-core Neoverse-V3, 185 GB. Driver `run_pod.sh` (T0 14:58:12 UTC); plan and sizing in `BUDGET_POD.md`.

## Outcome

- **Item 1, fig3_gravity (box 256), done:** 256^3, 5 models (GR, Yukawa, linear f(R), screened f(R), nDGP), seeds 1-3,
  all 15 runs rc = 0. k cut at 1.5 h/Mpc (Nyquist at box 256 is 3.14 h/Mpc).
- **Item 2, fig3b_gravity_large (box 1024), done:** same models and seeds, all 15 runs rc = 0. Nyquist at box 1024 is
  0.785 h/Mpc, so the curves stop there and no ratio is quoted at k = 1.
- **Item 3, PM-200 512^3 x 3 repeats: not run (null).**
  - The rule was to start a repeat only if 1.3 x its projected 2500 s would end by hour 5.75 (raised to hour 7.75 after
    you extended the budget).
  - Phase 1 ended at hour 8.16, so all three were skipped and logged as SKIP. The timing table therefore has no PM-200
    512^3 row.
- **Item 4:** this report. Not pushed to ecavan/cosmology-sims (that repo is off-limits for this session).

## Budget

- The budget was 6 h hard, extended by you to 8 h, then to "let the box-1024 nDGP runs finish".
- Phase 1 ended at **hour 8.16** (23:07:46 UTC), past both the 6 h and the 8 h limit. That was with your approval
  (21:59 UTC, logged in out/pod_log.txt).
- **The cause was nDGP.** BUDGET_POD.md projected 2.2-4.4 h for box 256 and 1.5-3 h for box 1024. Measured:
  4.9 ± 0.2 h and 7.9 ± 0.2 h. The box-1024 projection was too low by a factor of 2.6-5.

## Run walls (phase 1, all 30 runs at once, pinned cores; these are NOT clean timings)

Each run is 256^3, PM, 200 steps, z = 0. nDGP used 6 cores each, screened f(R) 4 each, the rest 1 each. Mean ± SE over
seeds, n = 3.

| model | box 256: wall (s) | box 1024: wall (s) | threads |
|---|---|---|---|
| GR | 1203 ± 5 | 1120 ± 0 | 1 |
| Yukawa | 1211 ± 2 | 1128 ± 2 | 1 |
| linear f(R) | 1217 ± 2 | 1132 ± 0 | 1 |
| screened f(R) | 4348 ± 41 | 1535 ± 3 | 4 |
| nDGP | 17732 ± 710 | 28264 ± 554 | 6 |

Peak RSS was not recorded for these runs: maxrss_bytes is 0 in every run JSON. Each run's memory_estimate is 1.53 GB.

## fig3_gravity: P/P_GR at 256^3, box 256 Mpc/h (fig3_gravity.csv)

| model | k (h/Mpc) | P/P_GR mean ± SE | n | seed 1 | seed 2 | seed 3 |
|---|---|---|---|---|---|---|
| yukawa | 0.1 | 1.0200 ± 0.0005 | 3 | 1.0195 | 1.0210 | 1.0196 |
| yukawa | 0.3 | 1.0121 ± 0.0012 | 3 | 1.0128 | 1.0137 | 1.0098 |
| yukawa | 1.0 | 1.0112 ± 0.0015 | 3 | 1.0141 | 1.0104 | 1.0092 |
| linfr | 0.1 | 1.0553 ± 0.0006 | 3 | 1.0548 | 1.0565 | 1.0546 |
| linfr | 0.3 | 1.1689 ± 0.0017 | 3 | 1.1720 | 1.1661 | 1.1685 |
| linfr | 1.0 | 1.2595 ± 0.0103 | 3 | 1.2699 | 1.2388 | 1.2697 |
| fr | 0.1 | 1.0415 ± 0.0007 | 3 | 1.0422 | 1.0402 | 1.0422 |
| fr | 0.3 | 1.1079 ± 0.0012 | 3 | 1.1100 | 1.1057 | 1.1080 |
| fr | 1.0 | 1.1798 ± 0.0039 | 3 | 1.1836 | 1.1720 | 1.1837 |
| ndgp | 0.1 | 1.1333 ± 0.0024 | 3 | 1.1306 | 1.1380 | 1.1313 |
| ndgp | 0.3 | 1.1571 ± 0.0041 | 3 | 1.1651 | 1.1545 | 1.1516 |
| ndgp | 1.0 | 1.1806 ± 0.0063 | 3 | 1.1901 | 1.1686 | 1.1832 |

## fig3b_gravity_large: P/P_GR at 256^3, box 1024 Mpc/h (fig3b_gravity_large.csv)

| model | k (h/Mpc) | P/P_GR mean ± SE | n | seed 1 | seed 2 | seed 3 |
|---|---|---|---|---|---|---|
| yukawa | 0.1 | 1.0234 ± 0.0006 | 3 | 1.0243 | 1.0222 | 1.0238 |
| yukawa | 0.3 | 1.0155 ± 0.0005 | 3 | 1.0158 | 1.0146 | 1.0162 |
| linfr | 0.1 | 1.0499 ± 0.0001 | 3 | 1.0499 | 1.0497 | 1.0500 |
| linfr | 0.3 | 1.1525 ± 0.0003 | 3 | 1.1529 | 1.1520 | 1.1526 |
| fr | 0.1 | 1.0417 ± 0.0001 | 3 | 1.0419 | 1.0416 | 1.0417 |
| fr | 0.3 | 1.1170 ± 0.0004 | 3 | 1.1178 | 1.1165 | 1.1167 |
| ndgp | 0.1 | 1.1378 ± 0.0006 | 3 | 1.1387 | 1.1366 | 1.1381 |
| ndgp | 0.3 | 1.1647 ± 0.0008 | 3 | 1.1655 | 1.1630 | 1.1656 |

## Timing table (fig 6)

- `fig6_timing_pod.py` and `report_timing.py` were rerun at the end. Their results are unchanged from the pod-1 timing
  run (REPORT_TIMING.md, fig6_timing.csv), because no PM-200 512^3 repeat ran.
- PM-200 at 64/128/256^3: 4.61 / 34.96 / 294.65 s.
- COLA-20 at 64-512^3: 0.68 / 5.34 / 45.19 / 381.74 s.
- f(R) 128^3: 154.60 s. nDGP 128^3: 1000.26 s.
- All 8 threads, n = 3 each.

## Problems, reported plainly

1. **Malformed stage file at launch (14:57 UTC).** All 30 runs exited rc = 1 at once, and none started. The driver was
   stopped, the file was regenerated, and the driver was relaunched at 14:58. Those 30 rc = 1 lines, and a NOTE line,
   are why the driver log says "failures: 31". No real run failed.
2. **Extension-script bug (19:12 UTC).** A 512^3 repeat started early for about 2 min, on cores 0-7, while nDGP held
   cores 0-11. It was stopped, wrote no result, and is not used. That briefly slowed two box-256 nDGP runs; it cannot
   change their outputs.
3. **The nDGP walls were badly underestimated** (above). This is why item 3 did not run.

## Files (~/Desktop/paper_pod3)

- fig3_gravity.csv / .png / .pdf
- fig3b_gravity_large.csv / .png / .pdf
- BUDGET_POD.md
- out/pod_log.txt
- out/runs (30 run JSONs and npz power spectra)
- REPORT_TIMING.md, fig6_timing.csv, out/fig6_rerun.txt
