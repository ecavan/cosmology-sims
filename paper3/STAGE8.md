# Paper 3, Stage 8: round 7 (2026-12-20/21), scored against PREDICTIONS.md "Round 7"

In progress; filled in stages. Earlier rounds are not changed. Pods 7f9f577fd4-q7w5t, -qgh8c, -zhq6d from ~16:42 UTC
(8vlnw and kv2vt are paper 2's); last new start 03:12 UTC, pushed by 04:12. Registration bd11532 (16:44 UTC, timestamp
fix 5c30b51) before any round-7 run; pools launched 16:45 UTC (4-thread jobs, <= 80 threads per pod, shared claims;
the 96 twins in their own claim block and pool, so no item reading depends on them).

## Item 2 gate: P1 at nu = -0.05 (fa, seed 101, 256^3/256 Mpc/h; done 17:00 UTC)

round7_gate.py; out/round7/gate.txt.

| reading | z | ODE | dev s101p, s101m | mean | \|mean\| < 0.003 |
|---|---|---|---|---|---|
| A | 2.0 | 1.03389 | +0.00026, -0.00041 | -0.00008 | True |
| A | 1.0 | 1.05898 | +0.00042, -0.00107 | -0.00033 | True |
| A | 0.5 | 1.06318 | +0.00029, -0.00151 | -0.00061 | True |
| A | 0.0 | 1.04227 | -0.00038, -0.00136 | -0.00087 | True |
| B1 | 2.0 | 1.11608 | +0.00111, +0.00022 | +0.00066 | True |
| B1 | 1.0 | 1.25042 | +0.00294, -0.00021 | +0.00136 | True |
| B1 | 0.5 | 1.33329 | +0.00439, -0.00107 | +0.00166 | True |
| B1 | 0.0 | 1.42778 | +0.00226, -0.00660 | -0.00217 | True |
| B2 | 2.0 | 1.11608 | +0.00111, +0.00022 | +0.00066 | True |
| B2 | 1.0 | 1.25042 | +0.00294, -0.00021 | +0.00136 | True |
| B2 | 0.5 | 1.33329 | +0.00439, -0.00107 | +0.00166 | True |
| B2 | 0.0 | 1.42778 | +0.00226, -0.00660 | -0.00217 | True |
GATE PASS

- **Gate PASS** (every |mean dev| < 0.3 %; largest B1/B2 -0.22 % at z = 0, A -0.09 %). Item 2's production was released
  at 17:07 UTC (pool condition on a claim file written only on PASS).
- At nu < 0 the onset model only removes matter, and B1 and B2 differ only in how created matter moves, so B1 and B2
  are the same run: their P(k) are bitwise equal (checked on s101p). Item 2's B1 and B2 readings will coincide; both
  are run and reported as registered.

## Progress

- 18:20 UTC: gate 8/8, reference B2 96/96, twins 96/96, item 1 78/288, item 2 0/288 (queued behind item 1), item 3
  0/288; 0 runs with rc != 0; job threads per pod 52-56 (memory-limited lanes, <= 80); ETA ~23:30 UTC for everything.
  Round 7 has written 47 MB to the shared home (~/p3/r7: results, logs, claims; no snapshots, no new build or venv).
- 21:19 UTC: item 1 288/288, item 2 288/288, item 3 118/288; 0 runs with rc != 0; 148 MB in ~/p3/r7; ETA ~22:10 UTC.

## Deviations

1. The 96 twin runs (twin_onset_fa, 256^3/256 Mpc/h, seeds 101-148 x 2) were added at registration so that the
   large-scale offset from the ODE could be reported; they are in their own claim block and no item reading depends on
   them. Eli's ruling (relayed 2026-12-20): "no change; finish Round 7 as registered. The 96 twin runs are accepted as a
   recorded deviation."
