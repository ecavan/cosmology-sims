# Budget for the overnight paper runs (written 2026-12-12 00:45, before any long run)

**Window:** 8 h hard limit, from 00:13 to 08:13 on 2026-12-12.

**Machine:** MacBook Pro Mac16,7, Apple M4 Pro, 14 cores (10 performance + 4 efficiency), 48 GB RAM.

**Machine load:**
- The paper-two run (pm_recipe256c.sh) logged ALL DONE at 00:18:40, so items C, D and E are allowed from then on.
- Other jobs of Eli's are running on this Mac and are not mine to stop:
  - bet-models `f81_close_distill.py`, `pytest` and `build_board`;
  - analysis `a128_chain_fills.py` shards, which run `--until 07:40`.
- Load average: 8-30. Item G ("nothing else running") therefore cannot be met before 07:40.

## Measured timings (small versions, `run_sim.py`, this machine under that load)

| run | threads | wall (run_to) | peak RSS |
|---|---|---|---|
| GR PM-200, 64³, box 256 | 4 | 11.7 s | 0.07 GB |
| GR COLA-20, 64³ | 4 | 1.2 s | 0.08 GB |
| GR PM-200, 128³ | 4 | 78.3 s | 0.29 GB |
| screened f(R) F5 PM-200, 64³ | 4 | 43.0 s | 0.12 GB |
| nDGP rc H0 = 1 PM-200, 64³ | 4 | 123.6 s | 0.14 GB |
| symmetron (L_C 2, R_s 2, z → −0.2), 64³, box 64 | 4 | 31.8 s | 0.08 GB |
| screened f(R) F5 PM-200, 128³ | 6 | 476 s | 0.39 GB |
| nDGP PM-200, 128³ | 6 | (running; ≈ 10× GR from 64³ → ≈ 800-900 s) | |
| item F fits (emcee, one core each) | 1 | 820-1125 s (w0wa, 32 × 6000) | < 0.1 GB |

## Projected costs at 8 threads, and cuts

| item | runs | projected | decision |
|---|---|---|---|
| A FACTS, B Fig 1 | none | minutes | done |
| F fits (8 chains) | 4 parallel × 1 core | ≈ 35 min | running since 00:18 |
| E Fig 5 (128³, box 256, 3 seeds: PM-400 reference; PM and COLA at 10, 20, 40, 80) | 27 | ≈ 15 min | as specified |
| C Fig 3 at **128³** (5 models × 3 seeds) | 15 | GR, Yukawa, linear f(R) 9 × ≈ 70 s; f(R) 3 × ≈ 480 s; nDGP 3 × ≈ 850 s ≈ 80 min | **cut from 256³ to 128³** |
| C at 256³ (as asked) | 15 | f(R) ≈ 1-1.3 h per run and nDGP ≈ 2 h per run (8-10× the 128³ cost); ≈ 10 h for the screened six | **cut**: cannot fit in 8 h |
| C at 256³ for GR, Yukawa and linear f(R) only (resolution check) | 9 | ≈ 9 × 10 min = 90 min | **optional**, only if D finishes by 04:30 |
| D Fig 2: P(k) ratio w0wa / ΛCDM, 256³, box 512, 3 seeds | 6 | ≈ 6 × 10 min = 60 min | as specified |
| D Fig 2: H(z), f σ8, posterior | none | minutes (posterior from F's bao+sn chain) | as specified |
| D Fig 4: symmetron 256³, box 256, L_C 2, R_s 2, z → −0.2 | 1 | ≈ 15-20 min (r256c's symm runs at the same settings: 732-806 s on 8 threads) | as specified |
| G Fig 6: PM-200 and COLA-20 at 64³, 128³, 256³, × 3 repeats | 18 | ≈ 35 min | as specified, run last |
| G: screened f(R) and nDGP PM-200 at 128³ × 3 | 6 | ≈ 24 + 43 min | as specified |
| G at 512³ | PM-200 ≈ 8 × 256³ ≈ 80 min per run; × 3 = 4 h | **cut** (budget); memory_estimate 11.2 GB would fit in 48 GB RAM |

**Order:** E → C (128³) → D → optional C 256³ non-screened → G → figures and REPORT → commit, push, CI.

**Projected end of runs:** ≈ 07:00. This leaves ≈ 1 h for figures, the report and CI. If any stage runs more than
30 % over its projection, the optional C 256³ is dropped first, then G's 3rd repeat.

**G caveat:** G will overlap the other jobs listed above. Its load average is recorded with each run, and the
timings are flagged as taken on a shared machine.

## Revision at 01:01 (after the last budget timing)

- **nDGP PM-200 at 128³:** 1565 s on 6 threads, about twice my estimate. Screened f(R) at 128³: 476 s.
- **C stays at 128³.** At 256³ the six screened runs alone would take about 10-20 h.
- **G's f(R) and nDGP timings are taken from C's 128³ runs.** Those are 3 seeds on 8 threads, with none of my other
  runs going. This avoids rerunning them (≈ 95 min), and REPORT.md states it.
- **New order:** C128 (≈ 100 min) → D (≈ 80 min) → G PM-200 / COLA-20 × 3 (≈ 35 min) → optional C 256³ GR / Yukawa /
  linear f(R) (≈ 90 min) → COLA-20 at 512³ × 3 (≈ 25 min).
- **Cut-off:** `chain_rest.sh` starts no new stage after 06:45.
