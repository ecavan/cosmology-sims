<!-- Redacted copy: machine names, IP addresses and home paths replaced (5 lines). sha256 of the original: 2e078a3bce79796ce815146454fb0f6d60bcce51a3d7c9015c7862bc1437a9fc -->
# REPORT_SUN2 (paper 2): disk review and deletion, FU29 confirmatory (seeds 307-312), item C

## Summary
- **FU29 readings** (PREDICTIONS_29, 510be7b; results 284cb59). 24/24 landscapes counted: 32/32 runs, all 4 maps and
  gate PASS in each, so no seed was cut.
  - **C1 fails**: flood ARI skill >= 0.30 in only **13/18** S/C/A landscapes. The five below 0.30 are S308 0.2767,
    C308 0.2747, C309 0.2951, A309 0.2744 and A312 0.2990.
  - **C2 holds**: flood > B1 and > B2 in 24/24.
  - **C3 holds**: flood > mode in 17/18 (needs >= 14; C309 is the exception, 0.2951 vs 0.3208). Mean paired difference
    0.1408 ± 0.0189 (n 18).
  - **C4 holds**: mode > flood in 6/6 at L. Mean paired difference 0.1529 ± 0.0203 (n 6). A sign test at n 6 cannot go
    below p = 1/64 (one-sided).
  - **C5 holds**: flood >= 0.10 in 6/6 at L (minimum 0.1260, L307).
- **Compared with FU28C (301-304)**: C1, C2, C3 and C5 held there, and C4 failed (3/4). In FU29, C4 holds and C1 fails.
  The pooled 301-312 values below are descriptive only.
- **Item C: not run.** block_check.py (eb99fc6) supports only C and A seed 31; it needs a version from the local
  session that takes setting and seed as inputs.
- **Free space**: 97G at the start of the window (02:56 UTC); 406G after the approved deletion (03:08); 398G at the end
  (10:49).

## Disk review and deletion
- Review: DISK_2026-12-22.md (ab64fa9). Nothing was deleted until the coordinator ruled.
- Approved set: pm256l, pm256m, pm256t, pm256j, pm256q, pm256n and the FU28 305-306 partials.
- Re-grep right before deleting: none of these is read by FU27-FU29 code (repo and pod copy) or by cosmology-sims.
  - The only hits are run11/run12 SET strings that modemap26 overrides, and run12.part_dg/part_u, which nothing in
    FU27-29 calls.
- Manifest pushed first (384fce3), in results/pm_recipe/deletions/2026-12-22/:
  - manifest_sha256.txt: 14,317 files, 421.0 GB apparent (sha256 of the list 210682052d2b...; hashing took 4.5 min);
  - symlinks.txt: 56 links in pm256m, all pointing into pm256l, and so unlinked too;
  - sizes.txt;
  - README.md: what, why, approval and its conditions, regenerate commands.
- Run (aed6206), 03:08:06-03:08:34:
  - unlinked 14,317 files and 56 links; refused 0; **remaining 0**;
  - empty dirs removed in a second pass (the first pass batched rmdir, so parents still tested non-empty);
  - no approved root is left.
- df: 96G before, 406G after.
- Not deleted: pm512c, the other tier-2 folders, br20-br23, cr2 and pathcrf.

## FU29 runs
- Pods and seeds:
  - pod19 = POD 3: seeds 307, 310;
  - pod26 = POD 4: seeds 308, 311;
  - pod36 = POD 5: seeds 309, 312.
- Driver fu29_driver.sh (sha256 f55808b4...), a copy of fu28c_driver.sh. The changes, stated in 510be7b: header, seed
  list, 3-pod dealing, and its own name in the sha256 log.
- Launched 03:10:38-03:10:41 UTC (df 409G); LASTSTART 13:15Z.
- Mode gate PASS on all three pods (03:11:53-03:11:56).
- ALL DONE: POD 5 at 10:16:49, POD 4 at 10:21:24, POD 3 at 10:38:28 (df 394-397G). No SKIP, STOP, FAIL or REFUSED lines.
- Gates (noise-0 CSV == map-run CSV): **24/24 PASS**. Status: 32/32 runs and 5 map files (flood, mode, B1, B2,
  symm_map.csv) in all 24.
- Kept:
  - FU29 manifests list 1,656 files, 20.94 GB;
  - ~/runs_p2/pm28/kept is now 34.9 GB (seeds 301-304 and 307-312);
  - glin and scratch are empty (cleaned by the drivers).
- Scoring: fu29_score.sh (ed23eab) ran analysis28c.py unchanged (sha256 050c5960...) on each pod for its own seeds,
  10:41-10:48 UTC: 24/24 rc 0.
  - Readings: readings29.py (default counts 18/24/6, C3 needs 14) on the 24 JSONs. This is a deterministic read of the
    pushed JSONs, run on the Mac after the pull.

## Per landscape: ARI skill (chance, defined offsets), blocks

| set | seed | eligible | blocks | merged | top1/3/10 | flood | mode | B1 | B2 | flood labels | mode labels |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S | 307 | 4827577 | 136 | 8 | 0.253/0.636/0.945 | 0.3672 (0.0262, 200) | 0.2780 (0.0210, 200) | -0.0069 (0.0043, 200) | -0.0004 (0.0043, 200) | 24 | 24 |
| S | 308 | 4302920 | 12 | 12 | 0.345/0.719/0.998 | 0.2767 (0.0252, 200) | 0.1269 (0.0147, 200) | -0.0036 (0.0036, 200) | -0.0010 (0.0039, 200) | 27 | 69 |
| S | 309 | 4342757 | 41 | 9 | 0.240/0.615/0.991 | 0.4466 (0.0250, 200) | 0.3334 (0.0209, 200) | -0.0000 (0.0046, 200) | -0.0012 (0.0051, 200) | 35 | 23 |
| S | 310 | 4403660 | 35 | 11 | 0.331/0.542/0.930 | 0.5000 (0.0253, 200) | 0.3022 (0.0189, 200) | -0.0045 (0.0040, 200) | 0.0006 (0.0038, 200) | 34 | 26 |
| S | 311 | 4177939 | 31 | 9 | 0.227/0.537/0.992 | 0.4617 (0.0225, 200) | 0.3244 (0.0175, 200) | -0.0089 (0.0040, 200) | 0.0020 (0.0032, 200) | 33 | 26 |
| S | 312 | 4357763 | 26 | 18 | 0.274/0.604/0.995 | 0.3288 (0.0243, 200) | 0.1360 (0.0134, 200) | -0.0031 (0.0033, 200) | 0.0002 (0.0038, 200) | 30 | 86 |
| C | 307 | 4671907 | 227 | 25 | 0.218/0.409/0.774 | 0.3844 (0.0223, 200) | 0.2945 (0.0183, 200) | -0.0028 (0.0028, 200) | 0.0027 (0.0046, 200) | 26 | 29 |
| C | 308 | 4326823 | 153 | 17 | 0.253/0.486/0.870 | 0.2747 (0.0194, 200) | 0.1437 (0.0087, 200) | -0.0020 (0.0020, 200) | 0.0036 (0.0020, 200) | 32 | 104 |
| C | 309 | 4506801 | 84 | 16 | 0.197/0.518/0.933 | 0.2951 (0.0196, 200) | 0.3208 (0.0151, 200) | -0.0018 (0.0018, 200) | 0.0024 (0.0021, 200) | 36 | 29 |
| C | 310 | 4292644 | 120 | 27 | 0.278/0.497/0.814 | 0.5224 (0.0211, 200) | 0.3035 (0.0161, 200) | -0.0031 (0.0031, 200) | 0.0012 (0.0045, 200) | 39 | 43 |
| C | 311 | 4233200 | 94 | 28 | 0.129/0.335/0.811 | 0.5772 (0.0183, 200) | 0.3616 (0.0132, 200) | -0.0017 (0.0017, 200) | 0.0076 (0.0020, 200) | 41 | 32 |
| C | 312 | 4445523 | 108 | 20 | 0.231/0.457/0.912 | 0.3507 (0.0218, 200) | 0.1576 (0.0102, 200) | -0.0021 (0.0021, 200) | 0.0025 (0.0031, 200) | 29 | 116 |
| A | 307 | 4406500 | 453 | 40 | 0.135/0.310/0.623 | 0.4068 (0.0165, 200) | 0.3014 (0.0076, 200) | -0.0014 (0.0014, 200) | 0.0096 (0.0019, 200) | 29 | 110 |
| A | 308 | 4179762 | 343 | 41 | 0.146/0.284/0.599 | 0.3102 (0.0137, 200) | 0.2814 (0.0062, 200) | -0.0008 (0.0008, 200) | 0.0120 (0.0004, 200) | 30 | 97 |
| A | 309 | 4353607 | 281 | 36 | 0.138/0.350/0.676 | 0.2744 (0.0140, 200) | 0.2140 (0.0071, 200) | -0.0009 (0.0009, 200) | 0.0085 (0.0013, 200) | 36 | 108 |
| A | 310 | 4127278 | 339 | 54 | 0.207/0.310/0.551 | 0.5342 (0.0146, 200) | 0.2078 (0.0067, 200) | -0.0012 (0.0012, 200) | 0.0092 (0.0020, 200) | 39 | 127 |
| A | 311 | 4174906 | 239 | 41 | 0.115/0.270/0.636 | 0.4803 (0.0150, 200) | 0.3187 (0.0070, 200) | -0.0010 (0.0010, 200) | 0.0119 (0.0014, 200) | 34 | 110 |
| A | 312 | 4279676 | 103 | 36 | 0.256/0.429/0.786 | 0.2990 (0.0147, 200) | 0.1495 (0.0063, 200) | -0.0009 (0.0009, 200) | 0.0052 (0.0007, 200) | 29 | 115 |
| L | 307 | 3518786 | 1521 | 73 | 0.065/0.168/0.408 | 0.1260 (0.0095, 200) | 0.2682 (0.0062, 200) | -0.0006 (0.0006, 200) | 0.0278 (0.0009, 200) | 18 | 34 |
| L | 308 | 3305606 | 1353 | 99 | 0.070/0.168/0.376 | 0.1334 (0.0087, 200) | 0.3296 (0.0039, 200) | -0.0005 (0.0005, 200) | 0.0333 (0.0008, 200) | 17 | 121 |
| L | 309 | 3524677 | 1245 | 70 | 0.140/0.235/0.449 | 0.1363 (0.0086, 200) | 0.2160 (0.0041, 200) | -0.0005 (0.0005, 200) | 0.0175 (0.0008, 200) | 25 | 132 |
| L | 310 | 3403047 | 1318 | 90 | 0.045/0.126/0.322 | 0.2107 (0.0087, 200) | 0.3227 (0.0051, 200) | -0.0005 (0.0005, 200) | 0.0407 (0.0009, 200) | 26 | 45 |
| L | 311 | 3397232 | 1256 | 86 | 0.083/0.172/0.379 | 0.1308 (0.0084, 200) | 0.3296 (0.0053, 200) | -0.0004 (0.0004, 200) | 0.0304 (0.0007, 200) | 19 | 42 |
| L | 312 | 3465340 | 1036 | 78 | 0.101/0.230/0.503 | 0.1503 (0.0097, 200) | 0.3383 (0.0068, 200) | -0.0005 (0.0005, 200) | 0.0187 (0.0009, 200) | 18 | 33 |

## Per setting mean ± SE, seeds 307-312 (n 6)

| set | flood ARI skill | mode | B1 | B2 | flood - mode | blocks | merged blocks |
|---|---|---|---|---|---|---|---|
| S | 0.3968 ± 0.0352 (n 6) | 0.2501 ± 0.0384 (n 6) | -0.0045 ± 0.0013 (n 6) | 0.0000 ± 0.0005 (n 6) | 0.1467 ± 0.0176 (n 6) | 46.8333 ± 18.2783 (n 6) | 11.1667 ± 1.4926 (n 6) |
| C | 0.4008 ± 0.0503 (n 6) | 0.2636 ± 0.0370 (n 6) | -0.0023 ± 0.0002 (n 6) | 0.0033 ± 0.0009 (n 6) | 0.1371 ± 0.0386 (n 6) | 131.0000 ± 21.5468 (n 6) | 22.1667 ± 2.1200 (n 6) |
| A | 0.3842 ± 0.0436 (n 6) | 0.2455 ± 0.0267 (n 6) | -0.0010 ± 0.0001 (n 6) | 0.0094 ± 0.0010 (n 6) | 0.1387 ± 0.0429 (n 6) | 293.0000 ± 48.0888 (n 6) | 41.3333 ± 2.7039 (n 6) |
| L | 0.1479 ± 0.0130 (n 6) | 0.3008 ± 0.0198 (n 6) | -0.0005 ± 0.0000 (n 6) | 0.0281 ± 0.0036 (n 6) | -0.1529 ± 0.0203 (n 6) | 1288.1667 ± 64.7536 (n 6) | 82.6667 ± 4.4994 (n 6) |

## POOLED 301-312, DESCRIPTIVE ONLY (no reading; n 10 per setting)

| set | flood ARI skill | mode | B1 | B2 | flood - mode | blocks | merged blocks |
|---|---|---|---|---|---|---|---|
| S | 0.4463 ± 0.0364 (n 10) | 0.2970 ± 0.0373 (n 10) | -0.0034 ± 0.0013 (n 10) | 0.0005 ± 0.0006 (n 10) | 0.1493 ± 0.0107 (n 10) | 46.4000 ± 14.3389 (n 10) | 11.9000 ± 0.9597 (n 10) |
| C | 0.4354 ± 0.0329 (n 10) | 0.3007 ± 0.0266 (n 10) | -0.0023 ± 0.0001 (n 10) | 0.0035 ± 0.0007 (n 10) | 0.1347 ± 0.0248 (n 10) | 99.8000 ± 18.0023 (n 10) | 20.9000 ± 1.5308 (n 10) |
| A | 0.4276 ± 0.0365 (n 10) | 0.2444 ± 0.0169 (n 10) | -0.0011 ± 0.0001 (n 10) | 0.0088 ± 0.0008 (n 10) | 0.1832 ± 0.0380 (n 10) | 251.6000 ± 34.2874 (n 10) | 39.9000 ± 1.8646 (n 10) |
| L | 0.1968 ± 0.0269 (n 10) | 0.3115 ± 0.0164 (n 10) | -0.0005 ± 0.0000 (n 10) | 0.0238 ± 0.0028 (n 10) | -0.1147 ± 0.0265 (n 10) | 1168.2000 ± 61.8922 (n 10) | 76.0000 ± 3.8701 (n 10) |

Pooled descriptive counts (no reading): flood >= 0.30 at S/C/A in 25/30; flood > B1 and > B2 in 40/40; flood > mode at S/C/A in 29/30; mode > flood at L in 9/10; flood >= 0.10 at L in 10/10.

## Purity (printed, no reading: biased by label count)

| set | seed | flood | mode | B1 | B2 |
|---|---|---|---|---|---|
| S | 307 | 0.7036 / 0.3941 / 0.5109 | 0.7198 / 0.3851 / 0.5443 | 0.2535 / 0.2654 / -0.0162 | 0.9981 / 0.5897 / 0.9954 |
| S | 308 | 0.8274 / 0.4852 / 0.6647 | 0.8622 / 0.5052 / 0.7215 | 0.3452 / 0.3488 / -0.0055 | 1.0000 / 0.6277 / 1.0000 |
| S | 309 | 0.8506 / 0.3971 / 0.7522 | 0.7735 / 0.3812 / 0.6341 | 0.2600 / 0.2573 / 0.0037 | 0.9993 / 0.5728 / 0.9984 |
| S | 310 | 0.7736 / 0.4426 / 0.5939 | 0.7622 / 0.4389 / 0.5762 | 0.3354 / 0.3381 / -0.0042 | 0.9974 / 0.6165 / 0.9931 |
| S | 311 | 0.9095 / 0.4080 / 0.8471 | 0.7398 / 0.3435 / 0.6037 | 0.2270 / 0.2405 / -0.0177 | 0.9989 / 0.5522 / 0.9976 |
| S | 312 | 0.8846 / 0.4412 / 0.7935 | 0.8645 / 0.4546 / 0.7515 | 0.2757 / 0.2774 / -0.0024 | 0.9999 / 0.5872 / 0.9997 |
| C | 307 | 0.7079 / 0.3373 / 0.5593 | 0.6933 / 0.3394 / 0.5358 | 0.2180 / 0.2204 / -0.0030 | 0.9970 / 0.5701 / 0.9931 |
| C | 308 | 0.6748 / 0.3857 / 0.4706 | 0.8482 / 0.4372 / 0.7303 | 0.2529 / 0.2547 / -0.0024 | 0.9979 / 0.5766 / 0.9951 |
| C | 309 | 0.7323 / 0.3652 / 0.5783 | 0.7219 / 0.3395 / 0.5790 | 0.1971 / 0.2004 / -0.0042 | 0.9993 / 0.5523 / 0.9985 |
| C | 310 | 0.7837 / 0.4038 / 0.6372 | 0.8154 / 0.4102 / 0.6870 | 0.2776 / 0.2806 / -0.0042 | 0.9986 / 0.5913 / 0.9965 |
| C | 311 | 0.8509 / 0.3218 / 0.7801 | 0.6779 / 0.2731 / 0.5569 | 0.1286 / 0.1319 / -0.0038 | 0.9992 / 0.5047 / 0.9984 |
| C | 312 | 0.7658 / 0.3821 / 0.6210 | 0.8707 / 0.4294 / 0.7733 | 0.2306 / 0.2331 / -0.0033 | 0.9984 / 0.5670 / 0.9963 |
| A | 307 | 0.6407 / 0.2679 / 0.5092 | 0.8442 / 0.3338 / 0.7661 | 0.1354 / 0.1366 / -0.0014 | 0.9952 / 0.5206 / 0.9900 |
| A | 308 | 0.5352 / 0.2612 / 0.3708 | 0.7634 / 0.3250 / 0.6495 | 0.1460 / 0.1468 / -0.0009 | 0.9955 / 0.5182 / 0.9907 |
| A | 309 | 0.5702 / 0.2749 / 0.4072 | 0.7252 / 0.3236 / 0.5938 | 0.1384 / 0.1414 / -0.0035 | 0.9940 / 0.5167 / 0.9876 |
| A | 310 | 0.6554 / 0.3204 / 0.4930 | 0.8085 / 0.3766 / 0.6928 | 0.2070 / 0.2080 / -0.0013 | 0.9954 / 0.5535 / 0.9896 |
| A | 311 | 0.6773 / 0.2623 / 0.5625 | 0.8238 / 0.3162 / 0.7423 | 0.1152 / 0.1163 / -0.0013 | 0.9970 / 0.5017 / 0.9940 |
| A | 312 | 0.6354 / 0.3496 / 0.4395 | 0.8188 / 0.4249 / 0.6848 | 0.2560 / 0.2569 / -0.0012 | 0.9989 / 0.5837 / 0.9973 |
| L | 307 | 0.3425 / 0.1373 / 0.2379 | 0.4780 / 0.1713 / 0.3701 | 0.0647 / 0.0672 / -0.0026 | 0.9774 / 0.4714 / 0.9573 |
| L | 308 | 0.3083 / 0.1363 / 0.1992 | 0.6452 / 0.2399 / 0.5333 | 0.0696 / 0.0705 / -0.0009 | 0.9792 / 0.4705 / 0.9607 |
| L | 309 | 0.3897 / 0.2057 / 0.2316 | 0.6409 / 0.2929 / 0.4921 | 0.1397 / 0.1404 / -0.0009 | 0.9841 / 0.5118 / 0.9674 |
| L | 310 | 0.3676 / 0.1450 / 0.2603 | 0.4839 / 0.1646 / 0.3822 | 0.0452 / 0.0470 / -0.0020 | 0.9779 / 0.4576 / 0.9593 |
| L | 311 | 0.3125 / 0.1460 / 0.1949 | 0.4829 / 0.1833 / 0.3669 | 0.0828 / 0.0836 / -0.0008 | 0.9800 / 0.4772 / 0.9618 |
| L | 312 | 0.3575 / 0.1637 / 0.2317 | 0.5133 / 0.2066 / 0.3866 | 0.1007 / 0.1012 / -0.0006 | 0.9846 / 0.4894 / 0.9698 |

## Readings (readings29.py default counts)

# counts: n_SCA 18, n_all 24, n_L 6, C3 needs 14 wins
C1: fails (flood >= 0.30 in 13/18)
C2: holds (flood > B1 and > B2 in 24/24)
C3: holds (flood > mode in 17/18; mean paired diff 0.1408 +- 0.0189 (n 18))
C4: holds (mode > flood in 6/6; mean paired diff 0.1529 +- 0.0203 (n 6); a sign test at n 6 cannot go below p = 0.01562 (one-sided))
C5: holds (flood >= 0.10 in 6/6)


## Commits this window
- ab64fa9: disk review
- 510be7b: PREDICTIONS_29, fu29_driver, readings29 and its test
- 384fce3: deletion manifest and README
- aed6206: deletion done
- ed23eab: FU29 scoring runner
- 284cb59: FU29 results

## Addendum (2026-12-22, Eli's rulings; no new runs)
- **FU29 stands as registered:** C1 fails; C2-C5 hold. There is no pooled registered test and no revised threshold.
- **Landscapes are not independent across settings.** S, C and A with the same seed share a density seed, so the
  18 S/C/A landscapes in C1 and C3 are 6 seeds × 3 settings, not 18 independent draws. (L is the same: one landscape
  per seed.) The rows below show this: low-skill landscapes cluster by seed (e.g. 308 is low in S and C; 312 is low in
  S, C and A).
- **Per-seed ARI skill against the exact blocks**, from r256ae/C28 (301-304) and r256ae/C29 (307-312). No reading.

| seed | S flood | S mode | C flood | C mode | A flood | A mode | L flood | L mode |
|---|---|---|---|---|---|---|---|---|
| 301 | 0.5785 | 0.4358 | 0.5198 | 0.3451 | 0.5103 | 0.2525 | 0.2425 | 0.2888 |
| 302 | 0.6284 | 0.4583 | 0.4576 | 0.3574 | 0.5266 | 0.1879 | 0.3438 | 0.2807 |
| 303 | 0.3471 | 0.1825 | 0.5173 | 0.3310 | 0.5936 | 0.2650 | 0.3396 | 0.4106 |
| 304 | 0.5278 | 0.3929 | 0.4549 | 0.3918 | 0.3403 | 0.2658 | 0.1542 | 0.3301 |
| 307 | 0.3672 | 0.2780 | 0.3844 | 0.2945 | 0.4068 | 0.3014 | 0.1260 | 0.2682 |
| 308 | 0.2767 | 0.1269 | 0.2747 | 0.1437 | 0.3102 | 0.2814 | 0.1334 | 0.3296 |
| 309 | 0.4466 | 0.3334 | 0.2951 | 0.3208 | 0.2744 | 0.2140 | 0.1363 | 0.2160 |
| 310 | 0.5000 | 0.3022 | 0.5224 | 0.3035 | 0.5342 | 0.2078 | 0.2107 | 0.3227 |
| 311 | 0.4617 | 0.3244 | 0.5772 | 0.3616 | 0.4803 | 0.3187 | 0.1308 | 0.3296 |
| 312 | 0.3288 | 0.1360 | 0.3507 | 0.1576 | 0.2990 | 0.1495 | 0.1503 | 0.3383 |

- **Item C:** done, using the local session's parameterised block_check2.py (d7e9af1, unmodified) on S/l301 and L/l302,
  run on pod19: selftest, verify 67/67, run, all rc 0. Outputs are r256ae/check/block_check_S301.txt and
  block_check_L302.txt (106077f; cb206a6 had pushed empty files by a copy error and is superseded). Not compared.
