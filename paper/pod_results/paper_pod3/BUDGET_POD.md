# Budget: software-paper runs on pod 3 (written 2026-12-12 ~15:00 UTC, before any long run)

**Window:** 6 h, hard limit, from launch (~15:00 UTC) to ~21:00 UTC.

**Machine:** 96-core Neoverse-V3 pod (zdvw8), 185 GB. The paper-two lanes on this pod had finished (14:17 UTC). The
fig 6 timing run is on a different pod (25pvn).

## Measured small runs (this pod, run_sim.py, PM-200, z = 0, one at a time)

| run | threads | wall (run_to) |
|---|---|---|
| GR 64³, box 256 | 8 | 4.7 s |
| Yukawa 64³ | 8 | 4.7 s |
| linear f(R) 64³ | 8 | 4.7 s |
| screened f(R) 64³ | 8 | 16.7 s |
| nDGP 64³ | 8 | 64.1 s |
| nDGP 64³ | 16 | 62.7 s (threads do not help) |
| screened f(R) 64³, box 1024 | 8 | 9.4 s |
| nDGP 64³, box 1024 | 8 | 42.2 s |
| GR 128³ | 8 | 35.0 s |
| GR 128³ | 16 | 30.5 s |

From the fig 6 timing run (pod 25pvn, 8 threads): GR PM-200 256³ 293 s, f(R) 128³ 155 s, nDGP 128³ 999 s.

## Projected cost at 256³

Growth from 64³ to 128³: GR x7.4, f(R) x9.3, nDGP x15.6.

| runs | projection per run | basis |
|---|---|---|
| GR, Yukawa, linear f(R), 18 runs | 1 core: ~1000-2000 s | 293 s at 8 threads; little gain from threads |
| screened f(R), 6 runs | 4 cores: ~1500-2500 s | 155 s x 9-16 |
| nDGP, box 256, 3 runs | 6 cores: ~8000-16000 s (2.2-4.4 h) | 999 s x 8-16; the critical path |
| nDGP, box 1024, 3 runs | ~0.66 x box 256: ~1.5-3 h | |
| PM-200 512³, 3 repeats | 8 threads: ~2500 s each (~42 min) | 293 s x 8.4 |

## Plan and cuts (fixed now)

- **Items 1 and 2:** all 30 runs at once, each pinned to its own cores with taskset (78 of 96 cores):
  - nDGP 6 runs x 6 cores;
  - screened f(R) 6 runs x 4 cores;
  - GR, Yukawa and linear f(R) 18 runs x 1 core.
  - The other runs share memory bandwidth, so these timings are not used for fig 6.
- **Item 3:** starts after all 30 runs and the fig 6 timing run have finished, with nothing else on the pod. Each
  repeat starts only if 1.3 x its projection ends by hour 5.75; the projection is the previous repeat's wall.
- **Expected outcome:** with nDGP at ~3 h, item 3 gets 3 repeats. At 4.4 h it gets 1, and at more than ~4.9 h none.
  Item 3's repeats are the scope that gets cut. Items 1 and 2 are kept whole.
- **Not run:** 128³ is not redone. Fig 3 and fig 3b use the 256³ runs only, as asked.

## Figures

- `fig3_gravity_pod.py` is `fig3_gravity.py` with four changes:
  - 256³ only;
  - tag prefix and box as arguments;
  - k cut at 1.5 h/Mpc, never past the grid's Nyquist (0.79 h/Mpc for box 1024);
  - no ratio quoted past Nyquist.
- Item 1: `fig3_gravity` (box 256). Item 2: `fig3b_gravity_large` (box 1024).
