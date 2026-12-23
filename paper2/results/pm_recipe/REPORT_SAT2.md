<!-- Redacted copy: machine names, IP addresses and home paths replaced (19 lines). sha256 of the original: d51356a9ec8b9e2c1be414a6b53a837af88d873ad1cab2e4169bb814459801f9 -->
# REPORT_SAT2 (paper 2, FU28): Part E, the Part C inventory, the confirmatory result, and the independent check

## Summary
- **Confirmatory, seeds 301-304** (PREDICTIONS_28C, be9493e; results in 563914c). 16/16 landscapes passed the gate.
  - **C1 holds**: flood ARI skill >= 0.30 in 12/12 S/C/A landscapes.
  - **C2 holds**: flood > B1 and > B2 in 16/16.
  - **C3 holds**: flood > mode in 12/12; mean paired difference 0.1780 ± 0.0259 (n 12).
  - **C4 fails**: mode > flood in only 3/4 L landscapes (L302: flood 0.3438 vs mode 0.2807); mean paired difference
    0.0575 ± 0.0490 (n 4), which is under 2 SE. A sign test at n 4 cannot go below p = 0.0625.
  - **C5 holds**: flood >= 0.10 in 4/4 L landscapes (minimum 0.1542, L304).
- **Flag for Eli: inputs.** analysis28e.py is unchanged (sha256 82015999…). The new analysis28c.py only routes the inputs.
  Two of those routes go beyond plain path changes, and Eli rules whether that is allowed:
  - B1 and B2 are loaded from the maps the driver saved (the same score24.b1/b2 functions); they are not recomputed,
    because the scored eps was scratch and has been removed.
  - The chance key is built as crc32("<setting>,<seed>,<z>"), not read from a chance CSV, because none exists for these
    seeds.
  If Eli rules that this breaks the code condition, the readings are void.
- **Independent check**: eb99fc6's block_check.py was run unmodified on FU27 C/l31, and its output is pushed (details
  below). It has not been compared with this session's numbers.
- **Seeds 305 and 306 are NOT RUN**. The disk guard stopped new starts at 00:16 UTC because other users of the shared
  disk took the space. Their partial files are kept and have not been opened.

## Part E (exploratory, FU27 data; 5d87d1e; no readings)
Data: FU27 kept data (32 noise runs) per landscape; eligible sites are settled in >= 28/32 runs. Run on pod40 16:00:24-16:07:28 UTC, all 12 rc 0; df 184G before, 183G after.

## (a) blocks and (c) single-linkage merge at <= 1 differing run

| set | seed | eligible sites | blocks | top1 | top3 | top10 | merged blocks | merged top1 | merged top3 | merged top10 |
|---|---|---|---|---|---|---|---|---|---|---|
| S | 31 | 4258660 | 66 | 0.2474 | 0.5927 | 0.9669 | 15 | 0.2474 | 0.6040 | 0.9806 |
| S | 32 | 4750890 | 10 | 0.2504 | 0.6910 | 1.0000 | 6 | 0.2863 | 0.8002 | 1.0000 |
| S | 33 | 4593556 | 9 | 0.3718 | 0.6975 | 1.0000 | 9 | 0.3718 | 0.6975 | 1.0000 |
| C | 31 | 4394553 | 86 | 0.2393 | 0.4707 | 0.8851 | 19 | 0.2468 | 0.5024 | 0.9436 |
| C | 32 | 4613143 | 77 | 0.2122 | 0.5086 | 0.9345 | 8 | 0.2122 | 0.5434 | 1.0000 |
| C | 33 | 4480222 | 54 | 0.2957 | 0.5163 | 0.9088 | 16 | 0.2957 | 0.5163 | 0.9419 |
| A | 31 | 4265627 | 227 | 0.1355 | 0.3177 | 0.6250 | 40 | 0.1481 | 0.3538 | 0.7447 |
| A | 32 | 4254708 | 264 | 0.1786 | 0.3724 | 0.7157 | 35 | 0.1807 | 0.4025 | 0.7947 |
| A | 33 | 4278075 | 434 | 0.1070 | 0.2857 | 0.6340 | 36 | 0.1399 | 0.3473 | 0.8169 |
| L | 31 | 3339899 | 1555 | 0.0547 | 0.1534 | 0.3715 | 91 | 0.0847 | 0.2097 | 0.5385 |
| L | 32 | 3366612 | 1237 | 0.0726 | 0.1763 | 0.3860 | 70 | 0.1349 | 0.2997 | 0.5799 |
| L | 33 | 3350117 | 1333 | 0.0744 | 0.2064 | 0.3950 | 96 | 0.1531 | 0.3189 | 0.5952 |

## (b) predictors vs blocks (sites: eligible with P > 0; chance = mean over the 200 X3 offsets, number defined in brackets)

| set | seed | predictor | sites | labels | ARI | ARI chance | ARI skill | purity | purity chance | purity skill |
|---|---|---|---|---|---|---|---|---|---|---|
| S | 31 | flood | 4258660 | 30 | 0.5384 | 0.02681 (200) | 0.5256 | 0.8997 | 0.4236 | 0.826 |
| S | 31 | mode | 4226028 | 19 | 0.4255 | 0.01981 (200) | 0.4139 | 0.7414 | 0.3674 | 0.5912 |
| S | 31 | B1 | 4258660 | 2 | 0.005572 | 0.003333 (200) | 0.002246 | 0.2550 | 0.2592 | -0.005699 |
| S | 31 | B2 | 4258660 | 9895 | 0.004246 | 0.003183 (200) | 0.001066 | 0.9994 | 0.5728 | 0.9986 |
| S | 32 | flood | 4750890 | 28 | 0.4352 | 0.0274 (200) | 0.4193 | 0.9502 | 0.4480 | 0.9099 |
| S | 32 | mode | 4673702 | 22 | 0.3607 | 0.02024 (200) | 0.3475 | 0.8346 | 0.4021 | 0.7234 |
| S | 32 | B1 | 4750890 | 3 | -0.001563 | 0.003431 (200) | -0.005011 | 0.2666 | 0.2663 | 0.0003771 |
| S | 32 | B2 | 4750890 | 10698 | 0.002847 | 0.002318 (200) | 0.0005302 | 0.9988 | 0.5814 | 0.9971 |
| S | 33 | flood | 4593556 | 36 | 0.46 | 0.0285 (200) | 0.4442 | 0.9807 | 0.5245 | 0.9594 |
| S | 33 | mode | 4575973 | 27 | 0.3062 | 0.02252 (200) | 0.2903 | 0.8169 | 0.4884 | 0.6422 |
| S | 33 | B1 | 4593556 | 6 | 0.0003629 | 0.004899 (200) | -0.004559 | 0.3756 | 0.3767 | -0.001714 |
| S | 33 | B2 | 4593556 | 9885 | 0.002747 | 0.005655 (200) | -0.002925 | 1.0000 | 0.6468 | 1 |
| C | 31 | flood | 4394553 | 33 | 0.4656 | 0.02108 (200) | 0.4541 | 0.8186 | 0.3909 | 0.7023 |
| C | 31 | mode | 4394545 | 29 | 0.4508 | 0.01518 (200) | 0.4423 | 0.7633 | 0.3608 | 0.6296 |
| C | 31 | B1 | 4394553 | 2 | 9.146e-08 | 0.001596 (200) | -0.001598 | 0.2393 | 0.2410 | -0.002258 |
| C | 31 | B2 | 4394553 | 10480 | 0.005708 | 0.001725 (200) | 0.00399 | 0.9994 | 0.5705 | 0.9987 |
| C | 32 | flood | 4613143 | 32 | 0.4362 | 0.02438 (200) | 0.4221 | 0.8325 | 0.3799 | 0.7299 |
| C | 32 | mode | 4613143 | 28 | 0.3747 | 0.01676 (200) | 0.3641 | 0.7787 | 0.3571 | 0.6558 |
| C | 32 | B1 | 4613143 | 1 | 0 | 0.002172 (200) | -0.002177 | 0.2122 | 0.2148 | -0.003297 |
| C | 32 | B2 | 4613143 | 10768 | 0.004527 | 0.002175 (200) | 0.002357 | 0.9981 | 0.5581 | 0.9958 |
| C | 33 | flood | 4480222 | 42 | 0.4741 | 0.02287 (200) | 0.4618 | 0.9282 | 0.4520 | 0.8689 |
| C | 33 | mode | 4480221 | 36 | 0.3797 | 0.01734 (200) | 0.3688 | 0.8405 | 0.4185 | 0.7256 |
| C | 33 | B1 | 4480222 | 2 | 5.599e-08 | 0.003051 (200) | -0.00306 | 0.2957 | 0.2980 | -0.00337 |
| C | 33 | B2 | 4480222 | 10253 | 0.004519 | 0.004352 (200) | 0.0001673 | 0.9992 | 0.6033 | 0.998 |
| A | 31 | flood | 4265627 | 30 | 0.5582 | 0.01527 (200) | 0.5514 | 0.6996 | 0.2749 | 0.5857 |
| A | 31 | mode | 4265620 | 105 | 0.2933 | 0.006974 (200) | 0.2883 | 0.8064 | 0.3270 | 0.7123 |
| A | 31 | B1 | 4265627 | 5 | 1.492e-07 | 0.0008832 (200) | -0.0008838 | 0.1355 | 0.1371 | -0.001896 |
| A | 31 | B2 | 4265627 | 10913 | 0.01188 | 0.001041 (200) | 0.01085 | 0.9955 | 0.5127 | 0.9907 |
| A | 32 | flood | 4254708 | 28 | 0.5142 | 0.01713 (200) | 0.5058 | 0.7144 | 0.2959 | 0.5943 |
| A | 32 | mode | 4254705 | 102 | 0.2414 | 0.007018 (200) | 0.2361 | 0.8349 | 0.3667 | 0.7393 |
| A | 32 | B1 | 4254708 | 4 | 1.232e-07 | 0.001157 (200) | -0.001158 | 0.1786 | 0.1797 | -0.001366 |
| A | 32 | B2 | 4254708 | 11110 | 0.008631 | 0.001296 (200) | 0.007345 | 0.9963 | 0.5377 | 0.9919 |
| A | 33 | flood | 4278075 | 38 | 0.6465 | 0.01661 (200) | 0.6405 | 0.7765 | 0.2804 | 0.6895 |
| A | 33 | mode | 4278072 | 102 | 0.3485 | 0.007817 (200) | 0.3433 | 0.8274 | 0.3112 | 0.7495 |
| A | 33 | B1 | 4278075 | 4 | -1.204e-08 | 0.001087 (200) | -0.001089 | 0.1070 | 0.1091 | -0.002346 |
| A | 33 | B2 | 4278075 | 11012 | 0.01211 | 0.001557 (200) | 0.01057 | 0.9948 | 0.4977 | 0.9896 |
| L | 31 | flood | 3339899 | 18 | 0.2278 | 0.00939 (200) | 0.2205 | 0.3673 | 0.1371 | 0.2668 |
| L | 31 | mode | 3339878 | 123 | 0.4123 | 0.003955 (200) | 0.4099 | 0.6742 | 0.2287 | 0.5775 |
| L | 31 | B1 | 3339899 | 3 | -2.701e-07 | 0.0005797 (200) | -0.0005804 | 0.0547 | 0.0570 | -0.002387 |
| L | 31 | B2 | 3339899 | 10673 | 0.03438 | 0.001053 (200) | 0.03337 | 0.9772 | 0.4599 | 0.9579 |
| L | 32 | flood | 3366612 | 17 | 0.1697 | 0.01034 (200) | 0.161 | 0.3011 | 0.1441 | 0.1835 |
| L | 32 | mode | 3366610 | 28 | 0.32 | 0.00647 (200) | 0.3156 | 0.4433 | 0.1676 | 0.3312 |
| L | 32 | B1 | 3366612 | 3 | 1.861e-08 | 0.0006065 (200) | -0.0006069 | 0.0726 | 0.0735 | -0.001038 |
| L | 32 | B2 | 3366612 | 11040 | 0.03001 | 0.0009898 (200) | 0.02905 | 0.9819 | 0.4694 | 0.9659 |
| L | 33 | flood | 3350117 | 21 | 0.2288 | 0.009904 (200) | 0.221 | 0.4105 | 0.1583 | 0.2996 |
| L | 33 | mode | 3350115 | 125 | 0.3495 | 0.004187 (200) | 0.3468 | 0.6753 | 0.2469 | 0.5688 |
| L | 33 | B1 | 3350117 | 2 | -7.589e-09 | 0.0005767 (200) | -0.000577 | 0.0744 | 0.0759 | -0.001632 |
| L | 33 | B2 | 3350117 | 10891 | 0.02764 | 0.001116 (200) | 0.02655 | 0.9797 | 0.4720 | 0.9616 |

## Part C inventory

**Pods and timing.**
- POD 1 = pod15 (seeds 301, 303, 305) and POD 2 = pod39 (302, 304, 306). Driver fu28c_driver.sh, sha256 a8b6335e….
- Starts: POD 1 16:06:01 (df 184G) and POD 2 16:06:31 (df 183G). The mode-map gate passed on both pods, at 16:07:22 and
  16:07:51.
- New starts stopped at 00:16:07 (POD 1) and 00:16:19 (POD 2), at 99G free, below the 100 GB guard.
- POD 1 logged ALL DONE at 00:56:11 (df 101G).
- POD 2 is still finishing work that had already started: the seed-306 A map run, which then goes on to its flood and
  mode steps. That work belongs to a NOT RUN seed. Its end df and log will follow in a later push.

**Gates.** Two identical reruns (noise-0 CSV == map-run CSV, cmp), because no committed CSV exists for these seeds:
- seeds 301-304: **16/16 PASS**;
- seed 305: S, C and L PASS; A has no map run (its map was skipped at 00:39).

| seed | S | C | A | L | status |
|---|---|---|---|---|---|
| 301 | 32/32, gate PASS, maps flood/mode/B1/B2 | same | same | same | complete |
| 302 | 32/32, PASS, all 4 maps | same | same | same | complete |
| 303 | 32/32, PASS, all 4 maps | same | same | same | complete |
| 304 | 32/32, PASS, all 4 maps | same | same | same | complete |
| 305 | 16/32, PASS, all 4 maps | 15/32, PASS, all 4 maps | 15/32, no maps | 15/32, PASS, all 4 maps | **NOT RUN** (partial) |
| 306 | 16/32, all 4 maps | 16/32, all 4 maps | 15/32, map run still in flight | 15/32, no maps (skipped at 00:49:58) | **NOT RUN** (partial) |

**Seed 305-306 partial files** (kept, not opened; listed by ls and du -sb only; Eli decides on deletion):

| dir | sign | bits | csv | maps | bytes |
|---|---|---|---|---|---|
| ~/runs_p2/pm28/kept/S/l305 | 16 | 16 | 16 | B1, B2, dom, mode, symm_map.csv | 570,494,416 |
| ~/runs_p2/pm28/kept/C/l305 | 15 | 15 | 15 | same | 551,618,789 |
| ~/runs_p2/pm28/kept/A/l305 | 15 | 15 | 15 | none | 283,157,537 |
| ~/runs_p2/pm28/kept/L/l305 | 15 | 15 | 15 | B1, B2, dom, mode, symm_map.csv | 551,619,509 |
| ~/runs_p2/pm28/kept/S/l306 | 16 | 16 | 16 | same | 570,494,524 |
| ~/runs_p2/pm28/kept/C/l306 | 16 | 16 | 16 | same | 570,493,691 |
| ~/runs_p2/pm28/kept/A/l306 | 15 | 15 | 15 | none yet (in flight) | 283,183,216 |
| ~/runs_p2/pm28/kept/L/l306 | 15 | 15 | 15 | none | 283,157,417 |

- The partial files total about 3.66 GB.
- Scratch is the in-flight ~/runs_p2/pm28/scratch/maps/A/l306 (336 MB at 01:05); the driver removes it.
- ~/runs_p2/pm28/glin is 805 MB at 01:05. The POD 1 glin files are removed; POD 2 removes its own at its end.
- All of ~/runs_p2/pm28/kept is 17,624,231,205 B.
- Kept manifests (path, size, sha256): r256ae/C/manifest_{1,2}.txt (634 and 636 lines) and manifest_maps_{1,2}.txt. Also
  pushed: gate_1.txt, modegate_{1,2}.txt, the run logs and status_1.txt. POD 2's gate_2 and status_2 files come at its
  end; the POD 2 gates for 302 and 304 were checked by cmp (PASS).

## Confirmatory (PREDICTIONS_28C, be9493e)
- Run on pod40, 00:56:31-01:04:05 UTC: 16/16 rc 0; df 102G at start, 100G at end. analysis28c.py sha256 050c5960….
## Per landscape: ARI skill (chance, defined offsets) and blocks

| set | seed | eligible | blocks | merged | top1/3/10 | flood | mode | B1 | B2 | flood labels | mode labels |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S | 301 | 4188189 | 125 | 15 | 0.161/0.432/0.914 | 0.5785 (0.0240, 200) | 0.4358 (0.0167, 200) | -0.0039 (0.0036, 200) | 0.0045 (0.0027, 200) | 33 | 31 |
| S | 302 | 4536828 | 24 | 13 | 0.283/0.677/0.991 | 0.6284 (0.0300, 200) | 0.4583 (0.0223, 200) | -0.0043 (0.0043, 200) | -0.0007 (0.0041, 200) | 28 | 26 |
| S | 303 | 4318900 | 11 | 11 | 0.394/0.743/1.000 | 0.3471 (0.0245, 200) | 0.1825 (0.0179, 200) | 0.0063 (0.0041, 200) | -0.0012 (0.0039, 200) | 32 | 38 |
| S | 304 | 4200653 | 23 | 13 | 0.262/0.614/0.982 | 0.5278 (0.0255, 200) | 0.3929 (0.0171, 200) | -0.0047 (0.0038, 200) | 0.0023 (0.0022, 200) | 31 | 22 |
| C | 301 | 4290180 | 57 | 20 | 0.139/0.378/0.830 | 0.5198 (0.0200, 200) | 0.3451 (0.0138, 200) | -0.0023 (0.0023, 200) | 0.0056 (0.0028, 200) | 37 | 39 |
| C | 302 | 4514623 | 35 | 18 | 0.244/0.598/0.970 | 0.4576 (0.0231, 200) | 0.3574 (0.0177, 200) | -0.0025 (0.0025, 200) | 0.0014 (0.0027, 200) | 40 | 34 |
| C | 303 | 4410247 | 70 | 14 | 0.196/0.464/0.920 | 0.5173 (0.0226, 200) | 0.3310 (0.0153, 200) | -0.0023 (0.0023, 200) | 0.0028 (0.0029, 200) | 41 | 47 |
| C | 304 | 4261089 | 50 | 24 | 0.197/0.399/0.817 | 0.4549 (0.0214, 200) | 0.3918 (0.0139, 200) | -0.0021 (0.0021, 200) | 0.0056 (0.0020, 200) | 31 | 29 |
| A | 301 | 4181193 | 144 | 35 | 0.142/0.353/0.678 | 0.5103 (0.0162, 200) | 0.2525 (0.0079, 200) | -0.0012 (0.0012, 200) | 0.0084 (0.0019, 200) | 33 | 103 |
| A | 302 | 4283090 | 161 | 40 | 0.225/0.448/0.744 | 0.5266 (0.0163, 200) | 0.1879 (0.0083, 200) | -0.0013 (0.0013, 200) | 0.0046 (0.0020, 200) | 42 | 103 |
| A | 303 | 4202327 | 277 | 43 | 0.116/0.319/0.695 | 0.5936 (0.0165, 200) | 0.2650 (0.0074, 200) | -0.0012 (0.0012, 200) | 0.0088 (0.0018, 200) | 36 | 130 |
| A | 304 | 4189194 | 176 | 33 | 0.129/0.318/0.697 | 0.3403 (0.0166, 200) | 0.2658 (0.0072, 200) | -0.0010 (0.0010, 200) | 0.0094 (0.0015, 200) | 28 | 105 |
| L | 301 | 3468945 | 965 | 59 | 0.104/0.249/0.508 | 0.2425 (0.0115, 200) | 0.2888 (0.0079, 200) | -0.0006 (0.0006, 200) | 0.0172 (0.0011, 200) | 22 | 32 |
| L | 302 | 3469564 | 957 | 70 | 0.151/0.316/0.535 | 0.3438 (0.0118, 200) | 0.2807 (0.0049, 200) | -0.0006 (0.0006, 200) | 0.0123 (0.0011, 200) | 25 | 119 |
| L | 303 | 3472917 | 1022 | 66 | 0.088/0.197/0.481 | 0.3396 (0.0121, 200) | 0.4106 (0.0064, 200) | -0.0006 (0.0006, 200) | 0.0207 (0.0012, 200) | 20 | 57 |
| L | 304 | 3464327 | 1009 | 69 | 0.098/0.216/0.508 | 0.1542 (0.0101, 200) | 0.3301 (0.0065, 200) | -0.0005 (0.0006, 200) | 0.0191 (0.0010, 200) | 22 | 39 |

## Per setting mean ± SE (n 4)

| set | flood ARI skill | mode | B1 | B2 | blocks | merged blocks |
|---|---|---|---|---|---|---|
| S | 0.5205 ± 0.0613 (n 4) | 0.3674 ± 0.0631 (n 4) | -0.0017 ± 0.0027 (n 4) | 0.0013 ± 0.0013 (n 4) | 45.7500 ± 26.5812 (n 4) | 13.0000 ± 0.8165 (n 4) |
| C | 0.4874 ± 0.0180 (n 4) | 0.3563 ± 0.0130 (n 4) | -0.0023 ± 0.0001 (n 4) | 0.0038 ± 0.0010 (n 4) | 53.0000 ± 7.2915 (n 4) | 19.0000 ± 2.0817 (n 4) |
| A | 0.4927 ± 0.0539 (n 4) | 0.2428 ± 0.0186 (n 4) | -0.0012 ± 0.0001 (n 4) | 0.0078 ± 0.0011 (n 4) | 189.5000 ± 29.8901 (n 4) | 37.7500 ± 2.2867 (n 4) |
| L | 0.2700 ± 0.0451 (n 4) | 0.3276 ± 0.0297 (n 4) | -0.0006 ± 0.0000 (n 4) | 0.0173 ± 0.0018 (n 4) | 988.2500 ± 16.0384 (n 4) | 66.0000 ± 2.4833 (n 4) |

## Purity (printed, no reading: biased by label count)

| set | seed | flood | mode | B1 | B2 |
|---|---|---|---|---|---|
| S | 301 | 0.8794 / chance 0.3618 / skill 0.8110 | 0.8090 / chance 0.3259 / skill 0.7167 | 0.1651 / chance 0.1705 / skill -0.0065 | 0.9992 / chance 0.5170 / skill 0.9983 |
| S | 302 | 0.9238 / chance 0.4434 / skill 0.8631 | 0.8763 / chance 0.4102 / skill 0.7902 | 0.2830 / chance 0.2920 / skill -0.0126 | 0.9999 / chance 0.5965 / skill 0.9997 |
| S | 303 | 0.9248 / chance 0.5234 / skill 0.8423 | 0.8300 / chance 0.5103 / skill 0.6528 | 0.4062 / chance 0.3995 / skill 0.0111 | 0.9999 / chance 0.6545 / skill 0.9998 |
| S | 304 | 0.9274 / chance 0.4270 / skill 0.8733 | 0.8130 / chance 0.3827 / skill 0.6971 | 0.2632 / chance 0.2721 / skill -0.0121 | 0.9996 / chance 0.5762 / skill 0.9990 |
| C | 301 | 0.8352 / chance 0.3358 / skill 0.7519 | 0.7560 / chance 0.3088 / skill 0.6470 | 0.1389 / chance 0.1479 / skill -0.0106 | 0.9978 / chance 0.5107 / skill 0.9955 |
| C | 302 | 0.8732 / chance 0.4191 / skill 0.7817 | 0.8139 / chance 0.3800 / skill 0.6997 | 0.2439 / chance 0.2466 / skill -0.0036 | 0.9994 / chance 0.5758 / skill 0.9986 |
| C | 303 | 0.8974 / chance 0.3826 / skill 0.8338 | 0.8145 / chance 0.3628 / skill 0.7088 | 0.1960 / chance 0.1980 / skill -0.0025 | 0.9991 / chance 0.5459 / skill 0.9981 |
| C | 304 | 0.7669 / chance 0.3468 / skill 0.6431 | 0.7248 / chance 0.3219 / skill 0.5941 | 0.1984 / chance 0.2002 / skill -0.0023 | 0.9998 / chance 0.5451 / skill 0.9995 |
| A | 301 | 0.7142 / chance 0.2833 / skill 0.6012 | 0.8127 / chance 0.3343 / skill 0.7187 | 0.1420 / chance 0.1447 / skill -0.0032 | 0.9984 / chance 0.5170 / skill 0.9967 |
| A | 302 | 0.7541 / chance 0.3574 / skill 0.6173 | 0.8120 / chance 0.3902 / skill 0.6916 | 0.2251 / chance 0.2261 / skill -0.0013 | 0.9987 / chance 0.5659 / skill 0.9969 |
| A | 303 | 0.7688 / chance 0.2879 / skill 0.6753 | 0.8731 / chance 0.3352 / skill 0.8091 | 0.1155 / chance 0.1213 / skill -0.0066 | 0.9969 / chance 0.5042 / skill 0.9937 |
| A | 304 | 0.5836 / chance 0.2588 / skill 0.4381 | 0.7672 / chance 0.3155 / skill 0.6600 | 0.1288 / chance 0.1300 / skill -0.0014 | 0.9972 / chance 0.5098 / skill 0.9942 |
| L | 301 | 0.4497 / chance 0.1950 / skill 0.3164 | 0.5133 / chance 0.2122 / skill 0.3823 | 0.1042 / chance 0.1057 / skill -0.0017 | 0.9849 / chance 0.4909 / skill 0.9703 |
| L | 302 | 0.5048 / chance 0.2341 / skill 0.3534 | 0.7450 / chance 0.3100 / skill 0.6304 | 0.1513 / chance 0.1520 / skill -0.0008 | 0.9867 / chance 0.5180 / skill 0.9724 |
| L | 303 | 0.4769 / chance 0.1847 / skill 0.3583 | 0.6294 / chance 0.2283 / skill 0.5197 | 0.0880 / chance 0.0888 / skill -0.0009 | 0.9833 / chance 0.4811 / skill 0.9679 |
| L | 304 | 0.3363 / chance 0.1813 / skill 0.1893 | 0.5276 / chance 0.2046 / skill 0.4061 | 0.0980 / chance 0.0984 / skill -0.0005 | 0.9844 / chance 0.4862 / skill 0.9696 |

## Readings

C1: holds (flood >= 0.30 in 12/12)
C2: holds (flood > B1 and > B2 in 16/16)
C3: holds (flood > mode in 12/12; mean paired diff 0.1780 +- 0.0259 (n 12))
C4: fails (mode > flood in 3/4; mean paired diff 0.0575 +- 0.0490 (n 4); a sign test at n 4 cannot go below p = 0.0625)
C5: holds (flood >= 0.10 in 4/4)


## Independent check (item 2)
- Code: eb99fc6, files unmodified; block_check.py sha256 a260b9eed81b7c31f943f0e89aa1da0e3f6738ba59afd983f0276a275cfb5ab4.
  It was taken from a git archive of eb99fc6 into ~/runs_p2/pm28chk on pod40.
- Run: pod40, 00:58:00-01:01:41 UTC.
- Environment:
  - venv-kz has no matplotlib (style.py imports it), so /usr/local/bin/python3 was used: Python 3.11.18, numpy 1.26.4,
    scipy 1.17.1.
  - style.RUNS (~/runs_p2/p2figs/runs) was supplied as a new symlink to ~/runs_p2/pm256s/x3/C/runs.
- Results: selftest ok (rc 0); verify 64/64 files match manifest_2.txt (rc 0); C run rc 0.
- Output: r256ae/check/block_check_C31.txt (563914c), pushed as is. It has not been compared with this session's numbers.

## Commits
- 4cc87d1: PREDICTIONS_28
- 7ab472a: Part E code
- 6f6c538: Part C driver and launch fill-in
- 5d87d1e: Part E outputs
- be9493e: PREDICTIONS_28C and analysis28c.py
- 563914c: confirmatory results, Part C data, check output

## Correction (2026-12-22 01:25 UTC, after POD 2 ended; data in 74b71de)
- POD 2 (pod39) logged ALL DONE at 01:19:13 UTC (df 99G); its last job, the A l306 map already running when the
  guard tripped, ended rc 0 and its scratch was removed. Seed 306 stays NOT RUN.
- 305-306 table, A l306 row: maps are "all 4 maps, gate PASS" (not "in flight"); size 551,619,739 B (not
  283,183,216). The partial 305-306 total is about 3.93 GB.
- Gates line, seed 306: S, C, A PASS; L no map run (skipped at 00:49:58). Seeds 301-304: 16/16 PASS, unchanged.
- Cleanup: ~/runs_p2/pm28/glin and ~/runs_p2/pm28/scratch hold only empty directories. df at end: 101G (01:20 UTC).
