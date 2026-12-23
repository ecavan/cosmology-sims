<!-- Redacted copy: machine names, IP addresses and home paths replaced (4 lines). sha256 of the original: 1731aa5b27a11629e682e5ef4d0973786f928965b86bc71ea34e3304bbbb4222 -->
# Follow-up 20, pod 2 (pod33): loose ends from REPORT_THU.md

Rules: PREDICTIONS_20.md (pushed in 2e50e4a before any run). This file is pushed in stages.

- **Launch:** 2026-12-18 03:48 UTC on pod33; nothing new after 14:00 UTC.
- **Code:** the pods' copy at ~/runs_p2/pm256i/repo, the same copy item 3 and X3 ran with.
  - It is identical to pm-gravity except run11.py's LOBPCG cap of 512.
  - New scripts are committed here: pm_recipe256t_x3.sh, outlist_diag_pod.sh, item1_chance_label.sh.

## Item 1. Setting C chance skills: cause found (stage 1, 03:55 UTC)

**Reading: "explained by (a)", the shift seeds.**

- chance_baseline.py draws its 200 periodic shifts from the seed crc32("setting,lseed,z").
- Follow-up 7 ran setting C under the label "control" (r256g/chance_control.csv). The regeneration (follow-up 17,
  r256q/chance_C.csv) used the label "C". So the two files use different shifts.

**Test** (r256t/item1, scripts/item1_chance_label.sh): chance_baseline on the regenerated C runs (~/runs_p2/pm256q/C), once
with each label.

| run | compared with | purity, purity_chance, sd_chance, skill, z_score equal |
|---|---|---|
| label "control" | committed r256g/chance_control.csv | **7/7 exactly** |
| label "C" | committed r256q/chance_C.csv | 7/7 exactly |

**What this rules out.**
- The regenerated eps fields and the flood maps reproduce follow-up 7's numbers bit for bit once the label matches.
- So neither the flood_symm version nor the eps-field regeneration contributes, for this quantity.

**Size of the difference.** It is the Monte Carlo noise of two different sets of 200 shifts.

| seed | skill (C) - skill (control) | Δ chance purity | Monte Carlo SE of Δ chance (sd_chance/√200 in quadrature) | Δ / SE |
|---|---|---|---|---|
| 4 | +0.0157 | -0.0030 | 0.0020 | -1.51 |
| 5 | -0.0036 | +0.0030 | 0.0042 | +0.70 |
| 6 | -0.0066 | +0.0037 | 0.0026 | +1.40 |
| 7 | -0.0006 | +0.0005 | 0.0021 | +0.23 |
| 8 | -0.0104 | +0.0029 | 0.0026 | +1.13 |
| 9 | -0.0024 | +0.0012 | 0.0028 | +0.44 |
| 10 | -0.0035 | +0.0017 | 0.0034 | +0.50 |

- Mean skill difference: -0.0016 ± 0.0031 (n 7).
- Mean skill: 0.6022 ("control") against 0.6006 ("C").
- The SE above treats the 200 shifts as independent draws (approximate).

**Which numbers are right.** Both are: they are equally valid 200-shift estimates with different random shifts.
- Every C number in the paper tables should use one label consistently.
- The follow-up 7 tables (skill 0.602) used "control". Follow-ups 12, 16, 17 and X3 (0.601 and the per-seed item 3
  tables) used "C".
- Question for Eli: which convention the paper should use. The difference is well inside every reported SE.

## Item 3. The output list changes the field trajectory: cause named (stage 2, 05:50 UTC)

**Reading: "cause named". All three pre-registered predictions hold** (r256t/outlist/checkpoints.txt).

**Setup.**
- Setting C, seed 11, recipe as pm_recipe256p_v2.sh; scripts/outlist_diag_pod.sh.
- L1 = 30 epochs (every 0.005 a_star from 0.56 to 0.70 a_star, plus the scored and last epochs).
- L2 = L1 plus the 29 midpoints (59 epochs).
- Both end at z = -0.013, so the PM schedule is identical (200 steps).
- L2's first extra epoch lies between PM steps 189 and 190.

| checkpoint (after PM step) | refresh | chi | pi | particles x, p | density bracket d0, d1 |
|---|---|---|---|---|---|
| 189 (before L2's first extra output) | 4 | bitwise equal | bitwise equal | bitwise equal | bitwise equal |
| 190 (after it) | 4 | **all 16,777,216 cells differ**, max \|Δ\| 6.4e-5 | all differ, max \|Δ\| 3.6e-5 | bitwise equal | bitwise equal |
| 190, control | 1 | bitwise equal | bitwise equal | bitwise equal | bitwise equal |

- All 17 density dumps (a = 0.63-1.01) are byte-identical between L1 and L2. The particle-mesh run does not see the
  output list; only the field does.

**First differing step.**
- The first difference falls in the PM-step interval (189, 190]. That is exactly the interval holding L2's first
  extra output, and the first field step after that output is the first that differs.
- Both checkpoints at step 190 have taken k = 43 field steps since the common epoch z = 0.2281 (L1 output 2 = L2
  output 4). So the step count since the last output is not what differs. The eps interpolation point a_ref, frozen at
  a different step, is.

**Cause in the code** (rust/kz3d/src/pm.rs, run_with_pm_hook, and src/bin/symm.rs).
- symm calls run_with_pm_hook once per output (symm.rs line 193). Each call starts with fresh local state:
  - `let mut k = k0;`, where symm sets k0 = 0 after the first output (symm.rs line 197);
  - `let mut stale = true;`.
- The field's eps is evaluated from the density bracket at an interpolation point a_ref. a_ref is refreshed only when
  `stale || k % refresh == 0` (pm.rs, refresh = 4 by default).
- So every output forces a refresh on the next field step and restarts the every-4-steps phase. An extra output
  therefore changes the a_ref used for up to 3 field steps at a time from then on.
- The field steps (fixed conformal dt) and the PM steps are otherwise identical. With refresh 1 every step refreshes,
  the phase cannot shift, and the runs are bitwise equal: the control confirms this.
- The int8 differences seen before (about 0.03 % of cells by one step) are this float-level drift (max 6e-5 in chi
  here) crossing the 1/100 quantisation of the saved chi.

**Effect on a_1, condensed fraction and flood skill** (stage 2b, 08:35 UTC; r256t/outlist/compare.md; n = 1
landscape, so these are differences, not means).

| quantity | L1 | L2 | difference |
|---|---|---|---|
| chi cells differing at the 30 L1 epochs | | | 0 at z = 0.25; then rising from 670 (4.0e-5 of cells) at z = 0.2389 to 147,722 (8.8e-3) at z = -0.013. Max \|Δ\| 1-2 int8 steps. |
| eps at every L1 epoch | | | bitwise equal (30/30) |
| condensed fraction, every L1 epoch | | | equal to 6 decimals (30/30); at z = -0.013: 0.393373 in both |
| condensed pieces, every L1 epoch | | | equal (30/30) |
| a_1 | 0.80 (z = 0.25) | 0.80 | 0. **Uninformative:** the first L1 epoch already has a condensed site (fraction 0.0034), so a_1 is left-censored by the epoch grid in both runs. |
| flood skill at z = -0.013 (same map, same 200 shifts) | 0.567226 | 0.567202 | -2.4e-5 (purity 0.922949 against 0.922946) |

Plain statement: at this landscape the output list moves up to 0.9 % of cells by one or two int8 steps by the scored
epoch. It changes no condensed-fraction value or piece count at printed precision, and moves the flood skill by
2.4e-5, about 1/1000 of the skill's chance sd (0.031). a_1 could not be tested here (left-censored).

**Proposed fix (not applied).**
- Make the refresh state persist across outputs. Hold k (steps since the last refresh-phase origin), a_ref and stale in
  one struct owned by symm's main loop and pass it by `&mut` to run_with_pm_hook, instead of re-initialising them
  per call.
- Store a_ref in the checkpoint (a new format version), so that resume stays exact.
- With this fix the refresh times depend only on the field step count, not on --outs.
- It changes every future trajectory at the float level relative to the committed runs (like the outputs do now). So
  applying it is Eli's decision, and it would need a re-baseline of any byte-identity checks.

**Proposed test** (`rust/kz3d/tests/outlist.rs`):
- A small PM run (n = np = 32, 40 PM steps, as tests/checkpoint.rs), run with --outs L1 and with L2 = L1 plus the
  midpoints.
- Assert that the saved chi and eps files at every common epoch, and the CSV rows of the common epochs, are
  byte-identical.
- The existing checkpoint and resume test must still pass, with a stop and resume placed between two outputs.
- Today, the new test fails whenever L2 adds an output where the refresh phase is not already 0.

## Item 2. X3 for L and P2b, seeds 31-50 (stage 3)

The rule is PREDICTIONS_19 X3: item 3's per-setting rule on the new seeds alone, never pooled, and no overall
verdict. The table is from `scripts/summaries/sum256p.py results/pm_recipe 31 50 r256s/x3`. Its "Reading" line
counts settings and is not an X3 verdict.

### L (all 20 seeds; ALL DONE 08:08 UTC)

| comparison | flood | mode | mode - flood (paired) | n | mode beats flood |
|---|---|---|---|---|---|
| same-site | 0.292 ± 0.039 | 0.225 ± 0.180 | -0.066 ± 0.182 | 20 | **no** |
| full coverage | 0.122 ± 0.024 | 0.288 ± 0.032 | **+0.166 ± 0.034** | 20 | **yes** (4.9 SE) |

**L on seeds 31-50:** mode beats flood at full coverage, not same-site. This repeats item 3's L pattern on seeds 11-30:
full coverage +0.195 ± 0.037 counted, and same-site +0.113 ± 0.102 did not.

### P2b (all 20 seeds; ALL DONE 09:25 UTC; run folder P2b_full, follow-up 10's full output list)

| comparison | flood | mode | mode - flood (paired) | n | mode beats flood |
|---|---|---|---|---|---|
| same-site | 0.522 ± 0.146 | 0.945 ± 0.050 | **+0.393 ± 0.142** | 13 pairs (both skills finite) | **yes** (2.8 SE) |
| full coverage | 0.114 ± 0.034 | 0.097 ± 0.037 | -0.016 ± 0.033 | 20 | no |

**P2b on seeds 31-50:** mode beats flood same-site, not at full coverage. On seeds 11-30 (item 3), same-site was
+0.078 ± 0.062 (n 15) and did not count, so the two fresh sets disagree on the same-site comparison. Only 13 of 20
landscapes have a finite same-site flood skill here.

### X3 overall (no verdict formed, as PREDICTIONS_19)

| setting | same-site | full coverage |
|---|---|---|
| S | no | no |
| C | **yes** | no |
| L | no | **yes** |
| P2b | **yes** | no |
