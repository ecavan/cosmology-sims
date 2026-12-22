# Paper 3, Stage 11: round 9 (2026-12-22), scored against PREDICTIONS.md "Round 9" (and its 03:01 UTC correction)

Final, 2026-12-22 ~09:50 UTC. Earlier stages are not changed. Pods node02 and node15 from ~02:53 UTC (the
other three are paper 2's); nothing may end after 14:33 UTC. Registration 9561c7f3 (02:57 UTC; timestamp bce4d0a2),
item B correction 09bcbc86/0db906f7 (approved by the coordinator), all before any run they cover. Shared home free at
start: 96 GB.

## Readings (PREDICTIONS.md "Round 9" and its 03:01 UTC correction)

| item | rule | value | n | verdict |
|---|---|---|---|---|
| A gate +0.07 | P1 (fa) within 0.3 % at every z | B1 z = 0: -0.334 % (s101p -0.878, s101m +0.210 %) | 2 | **FAIL** |
| A gate -0.07 | same | B1 z = 0: -1.633 % (s101p -0.929, s101m -2.337 %) | 2 | **FAIL** |
| A | "one curve, b < 0"; one-sided readings | not made: production not run (gate FAIL) | - | **not done** |
| B | 95 % interval of c = R(h 0.5)/R(h 1) - 1 within ±1 % (256 Mpc/h box, paired) | c = +2.10 ± 1.23 %, 95 % [-0.31, +4.51] % | 4 | **not spacing-converged in the 256 box** |
| B (no mark) | pooled R(h = 0.5), seeds 1-9 + 41-42 | 1.0375 ± 0.0043 | 22 | - |

**Cuts:** none of the registered items; item A's production was not run because its gates failed (as registered).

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

## Item B: spacing in the 256 Mpc/h box (seeds 41-42 x 2 phases; done ~08:20 UTC; round9_score_b.py,
out/round9b/item_b.txt)

16 runs: 512^3/256 Mpc/h B1 (walls 8139-8219 s) and A (2769-2797 s); 256^3/256 Mpc/h B1 (1283-1286 s) and A
(448-457 s); every result.json has status "done" and loads. Exit codes: the 4 re-queued 512^3 runs rc 0 in their pool
logs; the other 12 were started by the pool controllers stopped at 03:32 (deviation 2), so their rc is not logged;
their completion is taken from result.json (written last).

```
R(h = 0.5, 512^3/256 Mpc/h) = 1.0642 ± 0.0026 (n 4); R(h = 1, 256^3/256 Mpc/h) = 1.0427 ± 0.0102 (n 4)
per realisation (h 0.5, h 1, c): s41p 1.0703/1.0207/+4.85 %, s41m 1.0576/1.0695/-1.12 %, s42p 1.0637/1.0365/+2.62 %, s42m 1.0655/1.0442/+2.04 %
c = R(0.5)/R(1) - 1, paired: +2.099 ± 1.231 % (n 4); 95 % interval [-0.31, +4.51] % -> **not spacing-converged in the 256 box**

No mark: pooled R(h = 0.5, 256 box), seeds 1-9 and 41-42: 1.0375 ± 0.0043 (n 22)
  pooled / same-box h = 1 (256^3/256, seeds 101-148) 1.0401 ± 0.0020 (n 96) - 1 = -0.254 ± 0.459 % (unpaired)
  pooled / Round 6 reference, h = 1 in the 512 Mpc/h box (512^3/512, seeds 1-8) 1.0411 ± 0.0019 (n 16) - 1 = -0.351 ± 0.453 % (unpaired)
```
- **"not spacing-converged in the 256 box"**, as registered: the paired change from h = 1 to h = 0.5 is +2.10 ± 1.23 %
  (n 4), and its 95 % interval [-0.31, +4.51] % is not within ±1 %. The four realisations scatter from -1.1 % to
  +4.9 %, mostly from the 256^3 runs (h = 1: 1.0207-1.0695).
- The same-box pairing (h = 0.5 and h = 1 both in the 256 Mpc/h box, same seeds) is the coordinator's reading of "in
  the 256 box", approved before any item-B run; Eli can overrule it.
- No mark, for continuity: the pooled h = 0.5 value (n 22) is 1.0375 ± 0.0043; against the unpaired same-box h = 1
  value (n 96) it is -0.25 ± 0.46 %, and against Round 6's reference (512^3 in the 512 Mpc/h box, n 16) -0.35 ± 0.45 %
  (Round 6 item 3 with n 18 gave -0.92 ± 0.43 %).

## Disk

- Shared home free: 96 GB at the start (02:57 UTC); 406 GB at 03:33 UTC. The rise is paper 2's Eli-approved deletion
  at 03:08 UTC (cosmology-research 384fce3 / aed6206), not paper 3 and not other users. Round 9 itself has written
  < 0.1 GB ($P3_WORK/r9b). Free at the end: 394 GB (09:44 UTC).
- No round-9 process left on node02 or node15 (checked 09:44 UTC).

## Deviations

1. **Item B start:** item B was approved to start "only after A's last job has started". Item A's gate jobs were its
   last jobs to start (its production was stopped by the gate), so item B was started at 03:30 UTC, ~4 h earlier than
   planned, in pools without the dependency on A's production claims.
2. **Over-subscription at item B's start (03:31 UTC), fixed at 03:33 UTC.** The pod-wide accounting identified running
   jobs by job name, and item B's 512^3 and 256^3 jobs share names (e.g. B1_nu+0.05_s8_s41p), so the 512^3 jobs were
   counted as their 256^3 namesakes (12.7 GB instead of 101 GB). Each pod started two 512^3 B1 and up to two 512^3 A
   runs, against the one-512^3-B-per-pod rule. I stopped both pool controllers, then killed the excess 512^3 jobs within
   2 minutes of their start (node02: B1 s42p, A s41m; node15: B1 s42m), keeping one 512^3 B1 and one 512^3 A per pod, and
   re-queued the killed jobs and the not-yet-started A s42p in non-pod-wide pools that count the running jobs as
   --external (claims $P3_WORK/r9b/claims_b3). Killed jobs had written nothing; they rerun from scratch. Until the 256^3 jobs
   end (~04:00) each pod's budgeted total stays above 163 GB (actual use far lower); no seed is cut.
3. Item A's gate and B1 = B2 jobs (14) all ran on node02; their pool log shows rc 0 for each.
   Correction (2026-12-22 09:50 UTC): 13 of the 14 ran on node02 and 1 on node15; both pool logs show rc 0 for each
   (13 + 1).

## Ruling (Eli, 2026-12-22)
- Paper 3 stops at Round 9.
- The P1 gate failure at |nu| = 0.07 stands, and the gate is not changed.
- Item B stands as "fails (inconclusive, n 4)". No more 512^3 runs.
