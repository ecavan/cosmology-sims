<!-- Redacted copy: machine names, IP addresses and home paths replaced (11 lines). sha256 of the original: 10252c3e76dc12c5b0c800bc9d7b617600c782e5f9783c8f00028739b24cd987 -->
# REPORT_MON2 (paper 2, window 3): item 1 block_check_param test-c31, FU30 block-definition sensitivity (exploratory), item 3 disk table

## Summary
- **Free space**: 390G at the start (15:15 UTC); 376G at the end (16:27 UTC). Others use the shared disk too; FU30 wrote
  < 5 MB.
- **Item 1**: block_check_param.py test-c31 (14238fc, unmodified, sha256 9f408a7f...) ran on pod06,
  15:17:04-15:19:50, rc 0.
  - Its own final line: "test-c31: 4/4 result lines byte-identical to .../block_check_C31.txt".
  - Output pushed as is (d6f9126, r256ae/check/block_check_param_testc31.txt). I have not compared it.
- **FU30** (PREDICTIONS_30, 635805c; outputs ade4239): exploratory, **no readings**.
  - 52/52 landscapes rc 0, 15:19:51-16:23:51 UTC; 728-1167 s each at 16 lanes.
  - t28 consistency check: **104/104** flood and mode results, and all block counts, equal the committed Part E,
    FU28C and FU29 values.
- **Item 3**: disk table for br20-br23, pm512c and pm256p (d6f9126, DISK_2026-12-22b.md). Nothing deleted.
  - Proposed delete (Eli's yes needed): br21, br22, br22x, br23 (~403 GB) and pm256p (227 GB).
  - Keep: br20 (the only built fifth-force binary; the rebuild is untested) and pm512c.

## Item 1
- Run the same way as fu28_blockcheck.sh:
  - git archive of 14238fc in ~/runs_p2/pm30chk;
  - /usr/local/bin/python3 (Python 3.11.18, numpy 1.26.4, scipy 1.17.1), OMP/OPENBLAS/MKL = 1, MPLBACKEND=Agg;
  - header line with sha256, commit, versions and host.
- Inputs, per the script's usage:
  - --kept ~/runs_p2/pm27/kept/C/l31;
  - --eps: the X3 C seed-31 eps at z -0.013;
  - --flood: its X3 cache;
  - --expect: the committed r256ae/check/block_check_C31.txt.
- Runner: scripts/fu30_blockcheck.sh (635805c).

## FU30 (exploratory; no readings)
- Variants:
  - t24/t28/t32: all 32 runs, eligible = settled in >= 24/28/32 of 32;
  - r0_15 / r16_31: 16-run sign vectors over runs 0-15 or 16-31, eligible = settled in >= 14 of those 16 (the same
    fraction as 28/32).
- Mode maps: all 12 for seeds 31-33 exist (~/runs_p2/pm24mode), so no setting was flood-only.
- Chance: the same 200 offsets, crc32("<setting>,<seed>,<z>").
- Code: analysis30.py (sha256 4767553f...) with test_analysis30.py; tables by tables30.py. The tables were built on the
  Mac from the pushed JSONs (a deterministic read).

## Per setting and seed group: ARI skill, mean ± SE (n)

| set | seeds | predictor | t24 | t28 | t32 | r0_15 | r16_31 |
|---|---|---|---|---|---|---|---|
| S | 31-33 | flood | 0.4611 ± 0.0306 (n 3) | 0.4630 ± 0.0321 (n 3) | 0.4644 ± 0.0326 (n 3) | 0.4625 ± 0.0317 (n 3) | 0.4454 ± 0.0458 (n 3) |
| S | 31-33 | mode | 0.3491 ± 0.0345 (n 3) | 0.3505 ± 0.0357 (n 3) | 0.3514 ± 0.0361 (n 3) | 0.3503 ± 0.0354 (n 3) | 0.3459 ± 0.0362 (n 3) |
| S | 301-312 | flood | 0.4444 ± 0.0364 (n 10) | 0.4463 ± 0.0364 (n 10) | 0.4485 ± 0.0364 (n 10) | 0.4434 ± 0.0420 (n 10) | 0.4389 ± 0.0364 (n 10) |
| S | 301-312 | mode | 0.2963 ± 0.0372 (n 10) | 0.2970 ± 0.0373 (n 10) | 0.2981 ± 0.0374 (n 10) | 0.2788 ± 0.0380 (n 10) | 0.2963 ± 0.0371 (n 10) |
| C | 31-33 | flood | 0.4439 ± 0.0120 (n 3) | 0.4460 ± 0.0121 (n 3) | 0.4505 ± 0.0112 (n 3) | 0.4315 ± 0.0189 (n 3) | 0.4387 ± 0.0112 (n 3) |
| C | 31-33 | mode | 0.3899 ± 0.0243 (n 3) | 0.3917 ± 0.0253 (n 3) | 0.3947 ± 0.0268 (n 3) | 0.3807 ± 0.0259 (n 3) | 0.3846 ± 0.0261 (n 3) |
| C | 301-312 | flood | 0.4321 ± 0.0326 (n 10) | 0.4354 ± 0.0329 (n 10) | 0.4402 ± 0.0332 (n 10) | 0.4366 ± 0.0335 (n 10) | 0.4259 ± 0.0328 (n 10) |
| C | 301-312 | mode | 0.2995 ± 0.0264 (n 10) | 0.3007 ± 0.0266 (n 10) | 0.3023 ± 0.0269 (n 10) | 0.3003 ± 0.0268 (n 10) | 0.2963 ± 0.0265 (n 10) |
| A | 31-33 | flood | 0.5558 ± 0.0404 (n 3) | 0.5659 ± 0.0396 (n 3) | 0.5855 ± 0.0409 (n 3) | 0.5670 ± 0.0382 (n 3) | 0.5661 ± 0.0430 (n 3) |
| A | 31-33 | mode | 0.2881 ± 0.0303 (n 3) | 0.2892 ± 0.0310 (n 3) | 0.2899 ± 0.0320 (n 3) | 0.2812 ± 0.0334 (n 3) | 0.2760 ± 0.0303 (n 3) |
| A | 301-312 | flood | 0.4209 ± 0.0363 (n 10) | 0.4276 ± 0.0365 (n 10) | 0.4388 ± 0.0368 (n 10) | 0.4257 ± 0.0367 (n 10) | 0.4303 ± 0.0368 (n 10) |
| A | 301-312 | mode | 0.2435 ± 0.0166 (n 10) | 0.2444 ± 0.0169 (n 10) | 0.2443 ± 0.0173 (n 10) | 0.2381 ± 0.0149 (n 10) | 0.2396 ± 0.0163 (n 10) |
| L | 31-33 | flood | 0.1854 ± 0.0168 (n 3) | 0.2009 ± 0.0199 (n 3) | 0.2502 ± 0.0307 (n 3) | 0.2155 ± 0.0165 (n 3) | 0.2223 ± 0.0231 (n 3) |
| L | 31-33 | mode | 0.3455 ± 0.0280 (n 3) | 0.3574 ± 0.0278 (n 3) | 0.3879 ± 0.0261 (n 3) | 0.3700 ± 0.0226 (n 3) | 0.3612 ± 0.0237 (n 3) |
| L | 301-312 | flood | 0.1834 ± 0.0260 (n 10) | 0.1968 ± 0.0269 (n 10) | 0.2345 ± 0.0291 (n 10) | 0.2108 ± 0.0278 (n 10) | 0.2095 ± 0.0277 (n 10) |
| L | 301-312 | mode | 0.2978 ± 0.0155 (n 10) | 0.3115 ± 0.0164 (n 10) | 0.3464 ± 0.0200 (n 10) | 0.3116 ± 0.0155 (n 10) | 0.3091 ± 0.0178 (n 10) |

## Per setting and seed group: eligible sites and blocks, mean ± SE (n)

| set | seeds | quantity | t24 | t28 | t32 | r0_15 | r16_31 |
|---|---|---|---|---|---|---|---|
| S | 31-33 | eligible sites | 4583256.3333 ± 126125.4673 (n 3) | 4534368.6667 ± 145143.5480 (n 3) | 4460219.6667 ± 148560.2969 (n 3) | 4544552.0000 ± 142166.3080 (n 3) | 4543204.3333 ± 141372.7047 (n 3) |
| S | 31-33 | blocks | 228.3333 ± 210.3722 (n 3) | 28.3333 ± 18.8355 (n 3) | 11.0000 ± 3.0551 (n 3) | 17.0000 ± 6.5064 (n 3) | 15.0000 ± 7.5498 (n 3) |
| S | 301-312 | eligible sites | 4419576.7000 ± 67002.9756 (n 10) | 4365718.6000 ± 61894.3472 (n 10) | 4277805.3000 ± 57816.1848 (n 10) | 4373825.7000 ± 62664.7348 (n 10) | 4374503.6000 ± 62456.6168 (n 10) |
| S | 301-312 | blocks | 237.5000 ± 62.8853 (n 10) | 46.4000 ± 14.3389 (n 10) | 15.2000 ± 0.9404 (n 10) | 19.2000 ± 1.7179 (n 10) | 22.2000 ± 1.8962 (n 10) |
| C | 31-33 | eligible sites | 4563493.3333 ± 55713.4057 (n 3) | 4495972.6667 ± 63591.0362 (n 3) | 4359896.0000 ± 55426.7965 (n 3) | 4508621.0000 ± 63944.5724 (n 3) | 4508321.6667 ± 58724.0686 (n 3) |
| C | 31-33 | blocks | 226.3333 ± 79.7691 (n 3) | 72.3333 ± 9.5277 (n 3) | 19.6667 ± 1.7638 (n 3) | 35.0000 ± 1.7321 (n 3) | 34.3333 ± 9.8714 (n 3) |
| C | 301-312 | eligible sites | 4477898.1000 ± 45247.8828 (n 10) | 4395303.7000 ± 44283.7087 (n 10) | 4251320.0000 ± 42002.6228 (n 10) | 4413427.4000 ± 44322.8455 (n 10) | 4410950.4000 ± 43191.9975 (n 10) |
| C | 301-312 | blocks | 444.1000 ± 89.2001 (n 10) | 99.8000 ± 18.0023 (n 10) | 27.3000 ± 2.1810 (n 10) | 46.1000 ± 5.9113 (n 10) | 50.8000 ± 5.4545 (n 10) |
| A | 31-33 | eligible sites | 4416666.0000 ± 4098.6360 (n 3) | 4266136.6667 ± 6750.2838 (n 3) | 3954491.0000 ± 984.9195 (n 3) | 4291092.3333 ± 7944.0663 (n 3) | 4288392.6667 ± 3270.8573 (n 3) |
| A | 31-33 | blocks | 1265.3333 ± 147.0265 (n 3) | 308.3333 ± 63.7347 (n 3) | 62.3333 ± 1.2019 (n 3) | 112.6667 ± 5.2387 (n 3) | 118.3333 ± 9.8714 (n 3) |
| A | 301-312 | eligible sites | 4392460.9000 ± 28812.3569 (n 10) | 4237753.3000 ± 28292.1504 (n 10) | 3959176.4000 ± 30305.0957 (n 10) | 4262922.3000 ± 28104.6395 (n 10) | 4271536.3000 ± 27636.5203 (n 10) |
| A | 301-312 | blocks | 1272.2000 ± 145.8961 (n 10) | 251.6000 ± 34.2874 (n 10) | 59.4000 ± 3.7304 (n 10) | 116.7000 ± 9.2292 (n 10) | 125.8000 ± 8.7366 (n 10) |
| L | 31-33 | eligible sites | 3694834.3333 ± 4152.2902 (n 3) | 3352209.3333 ± 7782.0196 (n 3) | 2620715.6667 ± 19840.6175 (n 3) | 3420929.3333 ± 1910.6718 (n 3) | 3402960.3333 ± 7398.7507 (n 3) |
| L | 31-33 | blocks | 4636.6667 ± 610.0148 (n 3) | 1375.0000 ± 94.1701 (n 3) | 203.0000 ± 6.5574 (n 3) | 565.3333 ± 66.0362 (n 3) | 568.6667 ± 40.1677 (n 3) |
| L | 301-312 | eligible sites | 3772245.3000 ± 18889.9830 (n 10) | 3449044.1000 ± 20506.1331 (n 10) | 2769789.5000 ± 31645.9565 (n 10) | 3511112.3000 ± 19857.5454 (n 10) | 3500701.8000 ± 19913.7968 (n 10) |
| L | 301-312 | blocks | 4178.8000 ± 274.6325 (n 10) | 1168.2000 ± 61.8922 (n 10) | 171.0000 ± 6.8524 (n 10) | 495.7000 ± 23.0613 (n 10) | 475.9000 ± 24.4983 (n 10) |

## Per landscape: flood / mode ARI skill

| set | seed | t24 | t28 | t32 | r0_15 | r16_31 |
|---|---|---|---|---|---|---|
| S | 31 | 0.5205 / 0.4097 | 0.5256 / 0.4139 | 0.5281 / 0.4154 | 0.5242 / 0.4131 | 0.5253 / 0.4137 |
| S | 32 | 0.4189 / 0.3474 | 0.4193 / 0.3475 | 0.4206 / 0.3485 | 0.4191 / 0.3474 | 0.3668 / 0.3339 |
| S | 33 | 0.4439 / 0.2902 | 0.4442 / 0.2903 | 0.4446 / 0.2904 | 0.4443 / 0.2905 | 0.4440 / 0.2900 |
| S | 301 | 0.5764 / 0.4349 | 0.5785 / 0.4358 | 0.5811 / 0.4378 | 0.5788 / 0.4366 | 0.5860 / 0.4457 |
| S | 302 | 0.6272 / 0.4576 | 0.6284 / 0.4583 | 0.6304 / 0.4602 | 0.6257 / 0.4557 | 0.6288 / 0.4586 |
| S | 303 | 0.3461 / 0.1821 | 0.3471 / 0.1825 | 0.3476 / 0.1823 | 0.3470 / 0.1824 | 0.3460 / 0.1820 |
| S | 304 | 0.5261 / 0.3924 | 0.5278 / 0.3929 | 0.5285 / 0.3930 | 0.5244 / 0.3917 | 0.5079 / 0.3766 |
| S | 307 | 0.3623 / 0.2742 | 0.3672 / 0.2780 | 0.3699 / 0.2806 | 0.3618 / 0.3020 | 0.3702 / 0.3064 |
| S | 308 | 0.2759 / 0.1269 | 0.2767 / 0.1269 | 0.2778 / 0.1268 | 0.2765 / 0.1269 | 0.2764 / 0.1268 |
| S | 309 | 0.4456 / 0.3325 | 0.4466 / 0.3334 | 0.4513 / 0.3367 | 0.4211 / 0.3107 | 0.4388 / 0.3271 |
| S | 310 | 0.4978 / 0.3029 | 0.5000 / 0.3022 | 0.5033 / 0.3024 | 0.6261 / 0.2171 | 0.4988 / 0.3017 |
| S | 311 | 0.4604 / 0.3241 | 0.4617 / 0.3244 | 0.4637 / 0.3248 | 0.3454 / 0.2300 | 0.4090 / 0.3025 |
| S | 312 | 0.3260 / 0.1350 | 0.3288 / 0.1360 | 0.3313 / 0.1365 | 0.3269 / 0.1351 | 0.3274 / 0.1352 |
| C | 31 | 0.4509 / 0.4383 | 0.4541 / 0.4423 | 0.4592 / 0.4482 | 0.4370 / 0.4304 | 0.4490 / 0.4367 |
| C | 32 | 0.4206 / 0.3632 | 0.4221 / 0.3641 | 0.4283 / 0.3667 | 0.3964 / 0.3434 | 0.4164 / 0.3560 |
| C | 33 | 0.4602 / 0.3680 | 0.4618 / 0.3688 | 0.4639 / 0.3692 | 0.4610 / 0.3683 | 0.4508 / 0.3612 |
| C | 301 | 0.5170 / 0.3433 | 0.5198 / 0.3451 | 0.5252 / 0.3484 | 0.5469 / 0.3508 | 0.4722 / 0.3161 |
| C | 302 | 0.4553 / 0.3560 | 0.4576 / 0.3574 | 0.4604 / 0.3594 | 0.4554 / 0.3556 | 0.4561 / 0.3570 |
| C | 303 | 0.5153 / 0.3302 | 0.5173 / 0.3310 | 0.5191 / 0.3326 | 0.5201 / 0.3309 | 0.5130 / 0.3283 |
| C | 304 | 0.4514 / 0.3897 | 0.4549 / 0.3918 | 0.4577 / 0.3936 | 0.4541 / 0.3916 | 0.4536 / 0.3904 |
| C | 307 | 0.3799 / 0.2924 | 0.3844 / 0.2945 | 0.3941 / 0.2993 | 0.3836 / 0.2964 | 0.3830 / 0.2935 |
| C | 308 | 0.2745 / 0.1443 | 0.2747 / 0.1437 | 0.2752 / 0.1418 | 0.2866 / 0.1413 | 0.2742 / 0.1466 |
| C | 309 | 0.2937 / 0.3196 | 0.2951 / 0.3208 | 0.2980 / 0.3232 | 0.2819 / 0.3153 | 0.2843 / 0.3095 |
| C | 310 | 0.5147 / 0.3025 | 0.5224 / 0.3035 | 0.5298 / 0.3028 | 0.5198 / 0.3087 | 0.5203 / 0.3090 |
| C | 311 | 0.5723 / 0.3602 | 0.5772 / 0.3616 | 0.5835 / 0.3631 | 0.5685 / 0.3568 | 0.5740 / 0.3637 |
| C | 312 | 0.3466 / 0.1566 | 0.3507 / 0.1576 | 0.3585 / 0.1583 | 0.3491 / 0.1561 | 0.3288 / 0.1484 |
| A | 31 | 0.5409 / 0.2871 | 0.5514 / 0.2883 | 0.5671 / 0.2883 | 0.5761 / 0.2720 | 0.5298 / 0.2646 |
| A | 32 | 0.4946 / 0.2361 | 0.5058 / 0.2361 | 0.5255 / 0.2353 | 0.4968 / 0.2287 | 0.5166 / 0.2300 |
| A | 33 | 0.6320 / 0.3412 | 0.6405 / 0.3433 | 0.6638 / 0.3460 | 0.6282 / 0.3431 | 0.6518 / 0.3332 |
| A | 301 | 0.5060 / 0.2522 | 0.5103 / 0.2525 | 0.5187 / 0.2523 | 0.5165 / 0.2512 | 0.5126 / 0.2507 |
| A | 302 | 0.5198 / 0.1882 | 0.5266 / 0.1879 | 0.5349 / 0.1863 | 0.5267 / 0.1882 | 0.5213 / 0.1861 |
| A | 303 | 0.5872 / 0.2648 | 0.5936 / 0.2650 | 0.6059 / 0.2645 | 0.5822 / 0.2636 | 0.6017 / 0.2683 |
| A | 304 | 0.3334 / 0.2641 | 0.3403 / 0.2658 | 0.3485 / 0.2666 | 0.3484 / 0.2707 | 0.3416 / 0.2600 |
| A | 307 | 0.4000 / 0.2999 | 0.4068 / 0.3014 | 0.4239 / 0.3044 | 0.3833 / 0.2677 | 0.4147 / 0.2951 |
| A | 308 | 0.3042 / 0.2807 | 0.3102 / 0.2814 | 0.3228 / 0.2828 | 0.3046 / 0.2762 | 0.2894 / 0.2433 |
| A | 309 | 0.2698 / 0.2131 | 0.2744 / 0.2140 | 0.2886 / 0.2144 | 0.2798 / 0.2190 | 0.2974 / 0.2120 |
| A | 310 | 0.5240 / 0.2088 | 0.5342 / 0.2078 | 0.5517 / 0.2024 | 0.5248 / 0.2058 | 0.5368 / 0.2098 |
| A | 311 | 0.4713 / 0.3147 | 0.4803 / 0.3187 | 0.4894 / 0.3206 | 0.5019 / 0.2941 | 0.4881 / 0.3214 |
| A | 312 | 0.2938 / 0.1490 | 0.2990 / 0.1495 | 0.3033 / 0.1490 | 0.2892 / 0.1440 | 0.2992 / 0.1488 |
| L | 31 | 0.2024 / 0.3969 | 0.2205 / 0.4099 | 0.2803 / 0.4400 | 0.2365 / 0.4152 | 0.2424 / 0.4080 |
| L | 32 | 0.1518 / 0.3004 | 0.1610 / 0.3156 | 0.1887 / 0.3618 | 0.1830 / 0.3488 | 0.1762 / 0.3314 |
| L | 33 | 0.2019 / 0.3391 | 0.2210 / 0.3468 | 0.2815 / 0.3617 | 0.2270 / 0.3459 | 0.2484 / 0.3443 |
| L | 301 | 0.2274 / 0.2743 | 0.2425 / 0.2888 | 0.2860 / 0.3286 | 0.2487 / 0.3035 | 0.2522 / 0.2689 |
| L | 302 | 0.3239 / 0.2781 | 0.3438 / 0.2807 | 0.3951 / 0.2831 | 0.3471 / 0.2864 | 0.3593 / 0.2554 |
| L | 303 | 0.3214 / 0.3935 | 0.3396 / 0.4106 | 0.3876 / 0.4488 | 0.3746 / 0.3983 | 0.3554 / 0.3985 |
| L | 304 | 0.1454 / 0.3151 | 0.1542 / 0.3301 | 0.1731 / 0.3638 | 0.1632 / 0.3353 | 0.1582 / 0.3249 |
| L | 307 | 0.1155 / 0.2456 | 0.1260 / 0.2682 | 0.1605 / 0.3336 | 0.1541 / 0.2708 | 0.1374 / 0.2791 |
| L | 308 | 0.1208 / 0.3192 | 0.1334 / 0.3296 | 0.1620 / 0.3528 | 0.1538 / 0.3234 | 0.1528 / 0.3216 |
| L | 309 | 0.1231 / 0.2130 | 0.1363 / 0.2160 | 0.1706 / 0.2157 | 0.1406 / 0.2111 | 0.1372 / 0.2061 |
| L | 310 | 0.2003 / 0.3066 | 0.2107 / 0.3227 | 0.2476 / 0.3674 | 0.2358 / 0.3259 | 0.2369 / 0.3501 |
| L | 311 | 0.1193 / 0.3097 | 0.1308 / 0.3296 | 0.1716 / 0.3871 | 0.1405 / 0.3378 | 0.1473 / 0.3475 |
| L | 312 | 0.1368 / 0.3232 | 0.1503 / 0.3383 | 0.1914 / 0.3832 | 0.1499 / 0.3231 | 0.1578 / 0.3391 |

## t28 consistency check (same definition as Part E / FU28C / FU29; equal floats expected)

equal: 104; different: 0

## Item 3: disk table (br20-br23, pm512c, pm256p)
**Inputs.**
- Sizes are last night's on-disk listing (GB).
- Contents come from `ls` on pod06 at about 15:30 UTC.
- "Reads it" covers:
  - every ~/<folder> path in this repo's code (*.py, *.sh);
  - the FU27-FU30 code paths (fu27/fu28c/fu29 drivers; fu28e_run, fu28c_score, fu29_score, fu30_run; analysis27, 28e,
    28c and 30; readings29, modemap26, run11/12, score24, chance_baseline, fu27_post, make_density, flood_symm);
  - cosmology-sims (paper 3), with `git grep`: none of these names appears there.

| folder | GB | what it is | committed results from it (report; files; commits) | reproducible from committed commands | still read by |
|---|---|---|---|---|---|
| br20 | 34 | FU20 fifth-force branch work: src, prefix (toolchain), venv, build logs, **rungB/symm_8247524** (the fifth-force symm binary, branch fu20-rungB-fifth-force 8247524), gate runs (runs/, conv/) | SUMMARY_256u (FU20 rung A/B); r256u, 15 files (71c3a4a..2a58c48); PREDICTIONS_21-23 name the binary | scripts/fu20_pod1/fetchsrc.sh, build.sh (binary); rungB/gate1.sh, gate2.sh, diag_chi.sh (gates). Rebuilding needs the toolchain fetch; **not tested** | no FU27-30 or paper 3 code. **FU21-23 runs (br21-br23) need its binary to be regenerated.** |
| br21 | 207 | FU21 fifth-force science: C and P2a at beta 0/1 (res/C_b0, C_b1, P2a_b0, P2a_b1), gate2a | SUMMARY_256w, REPORT_THU; r256w/sci (4 × 22 files + logs; 273a007) | scripts/fu21_pod1/sci21.sh, sci21_lane.sh, g2a21.sh (binary from br20) | nothing |
| br22 | 132 | FU21 x6 science: P1b, P3a at beta 0/1 (res/*_b0, *_b1) | SUMMARY_256w, REPORT_SUN/THU; r256w/x6 (4 × 22 files + logs; 281d8f4) | scripts/fu21_pod1/sci22.sh, sci22_lane.sh (binary from br20) | nothing |
| br22x | 14 | FU22 fifth-force gate (gate2a_s3, gate2a_s4) and it2, with its glin | SUMMARY_256x, REPORT_SUN; r256x (gate2a 14 files, it2/res 29 + logs; 70fb3dd..2588257) | scripts/fu22_pod1/g2a22.sh, it2.sh, it2_run.sh, it2_read.py (binary from br20) | nothing |
| br23 | 50 | FU23b item 3 (it3: settings with skill and a real force; boosts), its glin and merge_d16fe4c | SUMMARY_256z_item3; r256z/item3 (3 files; scored by it3_read.py) | scripts/fu23_item3/it3.sh, it3_run.sh, it3_boost.sh, it3_chain.sh, it3_read.py (binary from br20) | nothing |
| pm512c | 340 | FU24 item 3: C at 512³ (C/) and its glin (26 GB) | PREDICTIONS_25, SUMMARY_256aa; r256aa/item3/C512 (111 files + 110 logs), saveat_gate (095ff94..8784af5) | scripts/fu24_c512.sh, fu24_c512s.sh, fu24_c512s_g100.sh (~/runs_p2/cr24 binary); 512³, so about a day of pod time to rebuild | score25.py ('C512' sets) only; no FU27-30 or paper 3 code |
| pm256p | 227 | FU16 seeds 11-30, S C A L P2a P2b (and P2b_full), with its glin | SUMMARY_256p, PREDICTIONS_16, REPORT_FRI2; r256p (511 files; 15bcaa3..29b2b19) | scripts/pm_recipe256p.sh, pm_recipe256p_v2.sh, glin256p.sh (~/runs_p2/cr7 binary) | run16.py (FU16 part B) and scripts/fu20_pod1/rungB/gate1.sh only; no FU27-30 or paper 3 code |

## Proposed delete list (Eli's yes needed; nothing is deleted)

| proposal | folders | GB | why |
|---|---|---|---|
| delete | br21, br22, br22x, br23 | about 403 | results committed (r256w, r256x, r256z/item3 and their summaries); committed scripts; read by nothing |
| delete | pm256p | 227 | results committed (r256p); committed 256³ recipe; read only by FU16/FU20 code |
| keep | br20 | 34 | holds the only built fifth-force binary (rungB/symm_8247524), its source and its toolchain. br21-br23 would need it to be regenerated, and the rebuild is untested. Small. |
| keep | pm512c | 340 | 512³; the coordinator ruled it too expensive to rebuild |

**Caveat.**
- br23's committed results are the scored summary and 3 files. Its raw it3 floods and fields are not committed (they
  were never meant to be).
- The same holds for every folder: only the CSV and summary layer is in git, never the fields or dumps.

**If approved.** The same pattern as 2026-12-22 (deletions/2026-12-22):
- a sha256 manifest and README committed and pushed first;
- unlink exactly the listed files (and symlinks, listed separately);
- "remaining 0";
- rmdir;
- df before and after.

## Commits this window
- 635805c: PREDICTIONS_30, analysis30 and its test, fu30_run.sh, fu30_blockcheck.sh
- d6f9126: item 1 output and item 3 disk table
- ade4239: FU30 outputs and tables

## Addendum 2026-12-22 (~17:55 UTC): slice export and second deletion

**Slice export for the figures** (PREDICTIONS_31, 78cbd5d, pushed before the run; outputs 4ae0dd1). No scores, no readings.
- r256ae/slice/{S,C,A,L}_l301_iz128.npz, with sha256.txt and run_log.txt. Run on pod06, 17:36:45-17:37:15 UTC, rc 0 for
  all four.
- Inputs: ~/runs_p2/pm28/kept/<s>/l301 only. All 68 files per setting (32 sign, 32 settled, 4 maps) match the r256ae/C manifests.
- Slice: index 128 of the first axis of the C-order 256^3 arrays, a[128], as r256ad/slice/C_l31_iz128.npz.
- Arrays (256 x 256):
  - eligible (settled in >= 28 of 32 runs), n_settled, n_pos (settled and chi > 0), n_pos_all (chi > 0, settled or not);
  - p_pos = n_pos / n_settled on eligible sites, NaN elsewhere (FU27's definition; the all-runs version is n_pos_all / 32);
  - block: identical 32-run sign vectors, from analysis28e.blocks on the full box, then sliced. 0 = not eligible; ids
    1, 2, ... are in order of decreasing size in the full box;
  - flood, mode, B1, B2 as saved.
- Blocks in the full box: S 125, C 57, A 144, L 965. Eligible sites in the slice: S 17,375, C 17,773, A 16,895,
  L 13,703 of 65,536.

**Deletion of br21, br22, br22x, br23 and pm256p** (Eli's yes, 2026-12-22; record in deletions/2026-12-22b).
- Pushed before deleting (a4fa2ee): sha256 of all 24,910 files (707.3 GB apparent), the 2,576 symlinks (all inside
  br23/it3), README and script.
- Nothing kept links into the five, and no process on our pods had files open there. br20's fifth-force binary, source
  and toolchain are real files inside br20.
- Two older scripts still name pm256p, as DISK_2026-12-22b.md listed: run16.py (FU16) and br20/rungB/gate1.sh (the finished
  FU20 gate). Re-running either would first need pm256p's glin and fields regenerated.
- 417 small files (1.0 MB) were not in git: dump lists, prediction lists, logs and it3_chain.sh. They were committed first,
  in small_files_not_in_git/.
- Correction to the item 3 table above: br23's committed layer is not "3 files". All its item 3 csv files and logs are in
  r256z/item3/res.
- Run on pod06, 17:49:11-17:51:41 UTC: 24,910 files and 2,576 symlinks unlinked, **remaining 0**; 1,203 empty
  directories removed; none of the five folders is left. br20 and pm512c are untouched.
- Free space: 364G before, 993G right after, 993G 90 s later.

Paper 2 has no further science runs. pod06 is idle and may lapse.
