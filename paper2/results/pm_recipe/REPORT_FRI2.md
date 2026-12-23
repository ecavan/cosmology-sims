<!-- Redacted copy: machine names, IP addresses and home paths replaced (6 lines). sha256 of the original: 56143aa45fc9364b0b78b3e325acf4a7528ff57c89421860f9354c8fe5a86f55 -->
# Paper two, follow-up 27 (EXPLORATORY; no readings): does the sign pattern repeat when only the field's noise changes?

Rules: PREDICTIONS_27.md (06766dc), pushed before any run. Code 3e5071b: fu27_driver.sh (sha256 ab3a542a...),
fu27_post.py, analysis27.py (sha256 8bd5a38c..., as committed). Data: d922890 (results/pm_recipe/r256ad). Every
setting and landscape is reported on its own (n 1 each). The SEs are over runs (n 32) or over pairs (n given).

## Headline: sign fixed by the density, and majority flips (per setting and landscape)

| setting | seed | reliably settled sites (settled in >= 28/32 runs) | **share with sign fixed by the density (p < 0.1 or p > 0.9)** | p: Q1 / median / Q3 bin | majority sign + / - / tied (32 runs) | **majority flips (runs differing from the modal majority)** | dominant-sign share per run, mean ± SE (n 32) |
|---|---|---|---|---|---|---|---|
| S | 31 | 4258660 | **0.0000** | 0.40-0.45 / 0.45-0.50 / 0.55-0.60 | 13 / 19 / 0 | **13 / 32** | 0.649 ± 0.018 |
| S | 32 | 4750890 | **0.0000** | 0.40-0.45 / 0.50-0.55 / 0.75-0.80 | 18 / 14 / 0 | **14 / 32** | 0.701 ± 0.025 |
| S | 33 | 4593556 | **0.0000** | 0.45-0.50 / 0.45-0.50 / 0.50-0.55 | 17 / 15 / 0 | **15 / 32** | 0.677 ± 0.022 |
| C | 31 | 4394553 | **0.0000** | 0.45-0.50 / 0.50-0.55 / 0.50-0.55 | 17 / 15 / 0 | **15 / 32** | 0.671 ± 0.015 |
| C | 32 | 4613143 | **0.0000** | 0.50-0.55 / 0.50-0.55 / 0.55-0.60 | 17 / 15 / 0 | **15 / 32** | 0.661 ± 0.023 |
| C | 33 | 4480222 | **0.0000** | 0.40-0.45 / 0.45-0.50 / 0.55-0.60 | 15 / 17 / 0 | **15 / 32** | 0.670 ± 0.022 |
| A | 31 | 4265627 | **0.0000** | 0.45-0.50 / 0.50-0.55 / 0.55-0.60 | 21 / 11 / 0 | **11 / 32** | 0.628 ± 0.016 |
| A | 32 | 4254708 | **0.0000** | 0.40-0.45 / 0.45-0.50 / 0.50-0.55 | 17 / 15 / 0 | **15 / 32** | 0.647 ± 0.020 |
| A | 33 | 4278075 | **0.0000** | 0.40-0.45 / 0.40-0.45 / 0.45-0.50 | 10 / 22 / 0 | **10 / 32** | 0.629 ± 0.016 |
| L | 31 | 3339899 | **0.0000** | 0.45-0.50 / 0.50-0.55 / 0.55-0.60 | 19 / 13 / 0 | **13 / 32** | 0.591 ± 0.010 |
| L | 32 | 3366612 | **0.0000** | 0.40-0.45 / 0.45-0.50 / 0.50-0.55 | 14 / 18 / 0 | **14 / 32** | 0.582 ± 0.010 |
| L | 33 | 3350117 | **0.0000** | 0.45-0.50 / 0.50-0.55 / 0.55-0.60 | 17 / 15 / 0 | **15 / 32** | 0.594 ± 0.012 |

Plain statements (exploratory, no readings):
- In none of the 12 landscapes does any reliably settled site have its sign fixed by the density. Every p lies in
  0.15-0.90, and almost all lie in 0.25-0.80.
- The overall majority sign flips in 10-15 of 32 noise seeds. That is close to a coin toss in every landscape.

## Gate, disk and the run record
- **Gate:** the --noise 0 run reproduced the committed X3 per-epoch CSV byte for byte in **12/12** landscapes (S, C,
  A, L × 31, 32, 33): r256ad/gate_1.txt and gate_2.txt.
- **Runs:** 384/384 rc 0, on pod24 (HALF 1, 03:27:08-08:59:36 UTC) and pod37 (HALF 2, 03:27:11-08:01:53 UTC), 26 lanes
  each. Each was "kept; scratch removed". Nothing was refused, stopped or skipped. ~/runs_p2/pm27/scratch holds 0 files (only the
  empty per-setting directories).
- **Deletion record 9306e1b** (Eli-approved, before FU27): the density dumps in ~/runs_p2/pm256n/fu10/*/runs/dumps and
  ~/runs_p2/pm256p/P2b_full/runs/dumps, 2199 files with sha256 in results/pm_recipe/deletions/. Free space went from 57 to
  201 GB (03:25 UTC).
- **Free space (df -h $HOME):**

| moment | free |
|---|---|
| FU27 start (03:27) | 201G |
| FU27 end | 187G (HALF 1, 08:59) / 186G (HALF 2, 08:01) |
| this analysis's start (15:30, pod40) | 185G |
| this analysis's end (15:30) | 185G |

## Kept-file inventory
- In ~/runs_p2/pm27/kept/<setting>/l<seed>/, per run (k = 0..31): sign_n<k>.i8, settled_n<k>.bits and symm_n<k>.csv.
- **Count:** 384 runs × 2 manifested files = **768** files: 384 sign files of 16,777,216 B and 384 settled-bit files of
  2,097,152 B, **7,247,757,312 bytes** in total. Plus 384 per-epoch CSVs (about 0.7 MB in all).
- The whole kept tree has an apparent size of 7,248,495,157 B (du --apparent-size), under the 10 GB cap.
- Path, size and sha256 for every manifested file: r256ad/manifest_1.txt and manifest_2.txt (768 lines, no duplicate
  paths).

## (a) Histogram of p (counts of reliably settled sites in 20 bins of 0.05)

| setting | seed | 0.00 | 0.05 | 0.10 | 0.15 | 0.20 | 0.25 | 0.30 | 0.35 | 0.40 | 0.45 | 0.50 | 0.55 | 0.60 | 0.65 | 0.70 | 0.75 | 0.80 | 0.85 | 0.90 | 0.95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S | 31 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1271 | 1502372 | 844477 | 836692 | 22474 | 1050420 | 946 | 8 | 0 | 0 | 0 | 0 | 0 |
| S | 32 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 810 | 1245690 | 7883 | 2303400 | 3508 | 107 | 0 | 0 | 1187367 | 2092 | 29 | 0 | 0 |
| S | 33 | 0 | 0 | 0 | 0 | 0 | 6 | 12811 | 2631 | 722868 | 1709021 | 1229307 | 796 | 5259 | 910668 | 180 | 9 | 0 | 0 | 0 | 0 |
| C | 31 | 0 | 0 | 0 | 0 | 0 | 10 | 50761 | 1087 | 41955 | 1528315 | 1971933 | 566952 | 168295 | 65199 | 46 | 0 | 0 | 0 | 0 | 0 |
| C | 32 | 0 | 0 | 0 | 0 | 0 | 0 | 9 | 685 | 326023 | 167469 | 2265548 | 996014 | 117319 | 739614 | 446 | 16 | 0 | 0 | 0 | 0 |
| C | 33 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1955 | 1817805 | 941512 | 466210 | 848160 | 78859 | 325603 | 116 | 2 | 0 | 0 | 0 | 0 |
| A | 31 | 0 | 0 | 0 | 1 | 203 | 162887 | 22000 | 29473 | 558437 | 344601 | 1236307 | 1246270 | 286414 | 378570 | 443 | 21 | 0 | 0 | 0 | 0 |
| A | 32 | 0 | 0 | 0 | 0 | 0 | 830 | 275144 | 549604 | 508226 | 1421246 | 1218257 | 209079 | 72218 | 103 | 1 | 0 | 0 | 0 | 0 | 0 |
| A | 33 | 0 | 0 | 0 | 0 | 7 | 5326 | 147311 | 164969 | 1964508 | 971344 | 949450 | 74345 | 804 | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| L | 31 | 0 | 0 | 0 | 0 | 0 | 1345 | 225147 | 70002 | 382163 | 297971 | 878084 | 974155 | 372259 | 134427 | 4232 | 114 | 0 | 0 | 0 | 0 |
| L | 32 | 0 | 0 | 0 | 0 | 1105 | 44397 | 57677 | 138255 | 1109183 | 511358 | 826004 | 276178 | 120667 | 146596 | 125872 | 9125 | 194 | 1 | 0 | 0 |
| L | 33 | 0 | 0 | 0 | 4 | 2159 | 57626 | 29520 | 197077 | 488545 | 543336 | 931590 | 726759 | 339498 | 32866 | 1092 | 45 | 0 | 0 | 0 | 0 |

The histograms come in a few sharp peaks rather than one smooth hump (e.g. S 32 at 0.40, 0.50 and 0.75). Large regions
take one p together.

## (b) Pairwise agreement and fluctuation correlation at separation d L_C
Mean ± SE over pairs; the pair count is the n. All fluctuation correlations are defined, because no site has a fixed
sign.

| setting | seed | d = 1 | 2 | 4 | 8 | 16 |
|---|---|---|---|---|---|---|
| S | 31 | 1.0000 / 1.0000 (175849) | 1.0000 / 1.0000 (159167) | 1.0000 / 0.9999 (132494) | 0.9975 / 0.9949 (95015) | 0.9544 / 0.9090 (64078) |
| S | 32 | 1.0000 / 1.0000 (177116) | 1.0000 / 1.0000 (160663) | 1.0000 / 1.0000 (135913) | 0.9985 / 0.9970 (102357) | 0.9699 / 0.9405 (70809) |
| S | 33 | 1.0000 / 1.0000 (177096) | 1.0000 / 1.0000 (161233) | 1.0000 / 1.0000 (135931) | 0.9979 / 0.9957 (102499) | 0.9579 / 0.9158 (73504) |
| C | 31 | 1.0000 / 1.0000 (173859) | 1.0000 / 1.0000 (155392) | 0.9999 / 0.9999 (125823) | 0.9948 / 0.9896 (86887) | 0.9214 / 0.8432 (59590) |
| C | 32 | 1.0000 / 1.0000 (175216) | 1.0000 / 1.0000 (157169) | 1.0000 / 0.9999 (128953) | 0.9962 / 0.9925 (93524) | 0.9401 / 0.8794 (64827) |
| C | 33 | 1.0000 / 1.0000 (174809) | 1.0000 / 1.0000 (157160) | 1.0000 / 0.9999 (128378) | 0.9954 / 0.9908 (91798) | 0.9347 / 0.8700 (65348) |
| A | 31 | 1.0000 / 1.0000 (171389) | 1.0000 / 1.0000 (151002) | 0.9999 / 0.9998 (117761) | 0.9905 / 0.9810 (77328) | 0.8821 / 0.7640 (53784) |
| A | 32 | 1.0000 / 1.0000 (171512) | 1.0000 / 1.0000 (151448) | 0.9998 / 0.9997 (119251) | 0.9899 / 0.9796 (80143) | 0.8917 / 0.7817 (56757) |
| A | 33 | 1.0000 / 1.0000 (171462) | 1.0000 / 1.0000 (151248) | 0.9999 / 0.9997 (118802) | 0.9898 / 0.9794 (79808) | 0.8872 / 0.7728 (56630) |
| L | 31 | 1.0000 / 1.0000 (165888) | 1.0000 / 1.0000 (142440) | 0.9996 / 0.9993 (104452) | 0.9808 / 0.9616 (60468) | 0.8144 / 0.6298 (39859) |
| L | 32 | 1.0000 / 1.0000 (165874) | 1.0000 / 1.0000 (142443) | 0.9997 / 0.9995 (105012) | 0.9821 / 0.9642 (62264) | 0.8350 / 0.6689 (43453) |
| L | 33 | 1.0000 / 1.0000 (166045) | 1.0000 / 1.0000 (141987) | 0.9997 / 0.9994 (104264) | 0.9797 / 0.9596 (60579) | 0.8195 / 0.6392 (41617) |

Each cell is agreement / fluctuation correlation (pairs). The SEs are at most 0.0011 for agreement and 0.0022 for
correlation (all in r256ad/analysis/a27_*.json).

## (c) Dominant sign per run
In the headline table. The per-run fraction positive (32 values per landscape) is in the JSON.

## (d) Fluctuation correlation: same flood label vs different flood labels
Mean ± SE (pairs); no pair had an unlabelled site.

| setting | seed | d = 8: same | d = 8: different | d = 16: same | d = 16: different |
|---|---|---|---|---|---|
| S | 31 | 0.9986 ± 0.0001 (93070) | 0.8198 ± 0.0082 (1945) | 0.9855 ± 0.0004 (52367) | 0.5668 ± 0.0043 (11711) |
| S | 32 | 0.9997 ± 0.0000 (97998) | 0.9360 ± 0.0037 (4359) | 0.9960 ± 0.0002 (55127) | 0.7454 ± 0.0035 (15682) |
| S | 33 | 0.9998 ± 0.0000 (98689) | 0.8898 ± 0.0052 (3810) | 0.9972 ± 0.0002 (57278) | 0.6285 ± 0.0040 (16226) |
| C | 31 | 0.9963 ± 0.0002 (83763) | 0.8085 ± 0.0069 (3124) | 0.9583 ± 0.0009 (44204) | 0.5127 ± 0.0041 (15386) |
| C | 32 | 0.9979 ± 0.0001 (88463) | 0.8971 ± 0.0043 (5061) | 0.9692 ± 0.0007 (48151) | 0.6202 ± 0.0039 (16676) |
| C | 33 | 0.9981 ± 0.0001 (87651) | 0.8367 ± 0.0056 (4147) | 0.9802 ± 0.0006 (47522) | 0.5763 ± 0.0036 (17826) |
| A | 31 | 0.9913 ± 0.0003 (73733) | 0.7693 ± 0.0066 (3595) | 0.9210 ± 0.0012 (37597) | 0.3993 ± 0.0036 (16187) |
| A | 32 | 0.9912 ± 0.0003 (75521) | 0.7897 ± 0.0053 (4622) | 0.9140 ± 0.0013 (39800) | 0.4712 ± 0.0034 (16957) |
| A | 33 | 0.9921 ± 0.0003 (75518) | 0.7562 ± 0.0060 (4290) | 0.9282 ± 0.0012 (38675) | 0.4383 ± 0.0034 (17955) |
| L | 31 | 0.9730 ± 0.0005 (57334) | 0.7535 ± 0.0070 (3134) | 0.7381 ± 0.0023 (27833) | 0.3793 ± 0.0041 (12026) |
| L | 32 | 0.9738 ± 0.0005 (59278) | 0.7736 ± 0.0069 (2986) | 0.7744 ± 0.0021 (31289) | 0.3976 ± 0.0040 (12164) |
| L | 33 | 0.9725 ± 0.0005 (57517) | 0.7169 ± 0.0074 (3062) | 0.7663 ± 0.0021 (29349) | 0.3352 ± 0.0039 (12268) |

At d = 1-4, same and different labels both give 0.99-1.00. The full d = 1-16 table is in the JSON.

Plain statements (exploratory, no readings):
- Neighbouring settled sites flip together: the fluctuation correlation is about 1 out to 4 L_C and 0.96-1.00 at 8 L_C.
  It falls by 16 L_C, most at large L_C (0.63-0.67 in L, 0.91-0.94 in S).
- Pairs inside one flood domain stay correlated at 0.74-1.00 even at 16 L_C. Pairs across different flood domains are
  much less correlated at 8-16 L_C (0.34-0.75).
- The flood partition therefore marks regions whose signs move together across noise seeds. Which sign each region
  takes is set by the noise, not the density (headline).

## Part X
**Closed:** the no-cut definition is not adopted, because it gives one giant cluster per sign; there is no follow-up.

## Not touched
The figures marked "not final" get no decision until FU27 is reviewed.
