# Paper 3, Stage 11: round 9 (2026-12-22), scored against PREDICTIONS.md "Round 9" (and its 03:01 UTC correction)

In progress; filled in stages. Earlier stages are not changed. Pods 6c794b5784-2slwk and -9f8bq from ~02:53 UTC (the
other three are paper 2's); nothing may end after 14:33 UTC. Registration 9561c7f3 (02:57 UTC; timestamp bce4d0a2),
item B correction 09bcbc86/0db906f7 (approved by the coordinator), all before any run they cover. Shared home free at
start: 96 GB.

## Item A: gate and B1 = B2 check (seed 101, 256^3/256 Mpc/h; done 03:25 UTC; round9_gate.py, out/round9b/gate.txt)

BITWISE B1 == B2, nu -0.07, s101p: True
BITWISE B1 == B2, nu -0.07, s101m: True
| nu | reading | z | ODE | dev s101p, s101m | mean | \|mean\| < 0.003 |
|---|---|---|---|---|---|---|
| +0.07 | A | 2.0 | 0.95294 | -0.00037, +0.00058 | +0.00011 | True |
| +0.07 | A | 1.0 | 0.92049 | -0.00063, +0.00150 | +0.00043 | True |
| +0.07 | A | 0.5 | 0.91317 | -0.00052, +0.00214 | +0.00081 | True |
| +0.07 | A | 0.0 | 0.93907 | +0.00040, +0.00199 | +0.00119 | True |
| +0.07 | B1 | 2.0 | 0.85566 | -0.00153, -0.00030 | -0.00091 | True |
| +0.07 | B1 | 1.0 | 0.72866 | -0.00400, +0.00015 | -0.00193 | True |
| +0.07 | B1 | 0.5 | 0.66547 | -0.00608, +0.00102 | -0.00253 | True |
| +0.07 | B1 | 0.0 | 0.60857 | -0.00878, +0.00210 | -0.00334 | False |
| +0.07 | B2 | 2.0 | 0.84448 | -0.00058, +0.00044 | -0.00007 | True |
| +0.07 | B2 | 1.0 | 0.68800 | -0.00185, +0.00118 | -0.00034 | True |
| +0.07 | B2 | 0.5 | 0.60484 | -0.00294, +0.00217 | -0.00039 | True |
| +0.07 | B2 | 0.0 | 0.52461 | -0.00416, +0.00353 | -0.00031 | True |
| -0.07 | A | 2.0 | 1.04751 | +0.00036, -0.00058 | -0.00011 | True |
| -0.07 | A | 1.0 | 1.08305 | +0.00058, -0.00151 | -0.00047 | True |
| -0.07 | A | 0.5 | 1.08862 | +0.00038, -0.00211 | -0.00086 | True |
| -0.07 | A | 0.0 | 1.05885 | -0.00056, -0.00188 | -0.00122 | True |
| -0.07 | B1 | 2.0 | 1.16581 | +0.00156, +0.00031 | +0.00094 | True |
| -0.07 | B1 | 1.0 | 1.36652 | +0.00413, -0.00033 | +0.00190 | True |
| -0.07 | B1 | 0.5 | 1.49482 | +0.00524, -0.00269 | +0.00128 | True |
| -0.07 | B1 | 0.0 | 1.64700 | -0.00929, -0.02337 | -0.01633 | False |
GATE +0.07: FAIL
GATE -0.07: FAIL

- **B1 = B2 bitwise at nu = -0.07** (s101p, s101m): 2/2.
- **Gate +0.07: FAIL.** B1 at z = 0: mean dev -0.334 % (s101p -0.878 %, s101m +0.210 %), outside 0.3 %; A and B2
  pass at every z.
- **Gate -0.07: FAIL.** B1 at z = 0: mean dev -1.633 % (s101p -0.929 %, s101m -2.337 %), far outside 0.3 %; A passes.
- As registered, a gate fail stops that nu's production: **item A's production (nu = +0.07 and -0.07) was not run**, so
  the reading "one curve, b < 0" and both one-sided readings are **not made (gate FAIL)**. No production jobs started.

## Disk

- Shared home free: 96 GB at the start (02:57 UTC); 406 GB at 03:33 UTC. The rise is paper 2's Eli-approved deletion
  at 03:08 UTC (cosmology-research 384fce3 / aed6206), not paper 3 and not other users. Round 9 itself has written
  < 0.1 GB (~/p3/r9b).

## Deviations

1. **Item B start:** item B was approved to start "only after A's last job has started". Item A's gate jobs were its
   last jobs to start (its production was stopped by the gate), so item B was started at 03:30 UTC, ~4 h earlier than
   planned, in pools without the dependency on A's production claims.
2. **Over-subscription at item B's start (03:31 UTC), fixed at 03:33 UTC.** The pod-wide accounting identified running
   jobs by job name, and item B's 512^3 and 256^3 jobs share names (e.g. B1_nu+0.05_s8_s41p), so the 512^3 jobs were
   counted as their 256^3 namesakes (12.7 GB instead of 101 GB). Each pod started two 512^3 B1 and up to two 512^3 A
   runs, against the one-512^3-B-per-pod rule. I stopped both pool controllers, then killed the excess 512^3 jobs within
   2 minutes of their start (2slwk: B1 s42p, A s41m; 9f8bq: B1 s42m), keeping one 512^3 B1 and one 512^3 A per pod, and
   re-queued the killed jobs and the not-yet-started A s42p in non-pod-wide pools that count the running jobs as
   --external (claims ~/p3/r9b/claims_b3). Killed jobs had written nothing; they rerun from scratch. Until the 256^3 jobs
   end (~04:00) each pod's budgeted total stays above 163 GB (actual use far lower); no seed is cut.
