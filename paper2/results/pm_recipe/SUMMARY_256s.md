<!-- Redacted copy: machine names, IP addresses and home paths replaced (1 lines). sha256 of the original: deb5b9cffb9de4ea38aeff9dfb6619cb3b02dd971043731b9096b11618e5da50 -->
# Follow-up 19: approved extras (X1-X4), labelled

Pre-registered rules: PREDICTIONS_19.md (6d349be), pushed before any of these runs.

## X1. Item 2 test B at 192^3: stopped

symm refuses n = 192 (all 21 runs exit at once):

    FFT length must be a power of two, got 192    (kz3d/src/fft.rs:48)

- Running it would need a code change (a mixed-radix FFT). By PREDICTIONS_19 X1 the extra stops.
- Together with follow-up 15:
  - n = 128 is refused by the wall-resolution guard (dx <= 0.75 L_C);
  - n = 192 is refused by the FFT.
  - So in a 128 Mpc/h box at L_C = 1, no n below 256 runs without a code change.
- Any resolution test of the intercept hypothesis therefore needs another route. Two options, both for your ruling:
  - (a) n = 512 at the same box (the prediction is a shift of -0.5 ln 8 = -1.04, i.e. c higher at 512^3; 8x the cost
    per run);
  - (b) a code change to the FFT or the guard, with a test.

(Glin files for n = 192 are in ~/runs_p2/pm256s/glin192, unused.)

## X2. Item 4's other judgement calls (final, all six settings)


### X2a diameter L_C

| setting | n | flood skill | variant skill | flood - variant (paired) | class | qualifying frac | domains |
|---|---|---|---|---|---|---|---|
| S | 7 | 0.747 | -0.001 ± 0.003 | +0.748 ± 0.113 (6) | flood better | 0.363 | 645 |
| C | 7 | 0.601 | 0.002 ± 0.002 | +0.599 ± 0.079 (7) | flood better | 0.357 | 671 |
| A | 7 | 0.286 | -0.005 ± 0.002 | +0.291 ± 0.071 (7) | flood better | 0.348 | 749 |
| L | 7 | 0.195 | -0.005 ± 0.001 | +0.199 ± 0.035 (7) | flood better | 0.336 | 898 |
| P2a | 7 | 0.691 | 0.002 ± 0.005 | +0.689 ± 0.049 (7) | flood better | 0.395 | 43 |
| P2b | 7 | 0.085 | -0.021 ± 0.003 | +0.106 ± 0.049 (7) | flood better | 0.320 | 6793 |

Classes: flood better: 6.

### X2b ball mean

| setting | n | flood skill | variant skill | flood - variant (paired) | class | qualifying frac | domains |
|---|---|---|---|---|---|---|---|
| S | 7 | 0.747 | 0.002 ± 0.003 | +0.744 ± 0.113 (6) | flood better | 0.428 | 148 |
| C | 7 | 0.601 | 0.001 ± 0.002 | +0.600 ± 0.078 (7) | flood better | 0.427 | 152 |
| A | 7 | 0.286 | -0.002 ± 0.002 | +0.289 ± 0.070 (7) | flood better | 0.427 | 155 |
| L | 7 | 0.195 | -0.002 ± 0.001 | +0.197 ± 0.034 (7) | flood better | 0.426 | 145 |
| P2a | 7 | 0.691 | 0.001 ± 0.004 | +0.690 ± 0.049 (7) | flood better | 0.441 | 17 |
| P2b | 7 | 0.085 | -0.007 ± 0.002 | +0.093 ± 0.049 (7) | no difference | 0.429 | 708 |

Classes: flood better: 5, no difference: 1.

### X2c Gaussian L_C

| setting | n | flood skill | variant skill | flood - variant (paired) | class | qualifying frac | domains |
|---|---|---|---|---|---|---|---|
| S | 7 | 0.747 | 0.004 ± 0.006 | +0.743 ± 0.113 (6) | flood better | 0.373 | 97 |
| C | 7 | 0.601 | 0.003 ± 0.003 | +0.598 ± 0.078 (7) | flood better | 0.368 | 99 |
| A | 7 | 0.286 | -0.006 ± 0.003 | +0.293 ± 0.071 (7) | flood better | 0.365 | 107 |
| L | 7 | 0.195 | -0.006 ± 0.002 | +0.201 ± 0.035 (7) | flood better | 0.364 | 105 |
| P2a | 7 | 0.691 | 0.001 ± 0.005 | +0.690 ± 0.049 (7) | flood better | 0.420 | 16 |
| P2b | 7 | 0.085 | -0.020 ± 0.004 | +0.106 ± 0.050 (7) | flood better | 0.311 | 343 |

Classes: flood better: 6.


Every variant scores at or below chance, as the literal reading does. Flood is better in 6/6 settings for X2a and X2c,
and in 5/6 for X2b (P2b: no difference at 2 SE, +0.093 ± 0.049).

## X3. Item 3 on new seeds 31-50 (S and C; n 20 each, never pooled)

| setting | n | same: flood | same: mode | same: mode - flood (paired) | counts | full: flood | full: mode | full: mode - flood | counts | borderline (X3) |
|---|---|---|---|---|---|---|---|---|---|---|
| S | 20 | 0.883 ± 0.071 | 1.000 ± 0.000 | +0.123 ± 0.075 (18) | no | 0.795 ± 0.043 | 0.461 ± 0.067 | -0.333 ± 0.053 (20) | no | yes |
| C | 20 | 0.821 ± 0.059 | 0.933 ± 0.033 | +0.112 ± 0.050 (20) | yes | 0.568 ± 0.053 | 0.489 ± 0.042 | -0.079 ± 0.053 (20) | no | no |
| A | 0 of 20 | not scored (partial seed set) | | | | | | | | |
| L | 0 of 20 | not scored (partial seed set) | | | | | | | | |
| P2a | 0 of 20 | not scored (partial seed set) | | | | | | | | |
| P2b | 0 of 20 | not scored (partial seed set) | | | | | | | | |

Settings scored: 2 of 6. Mode beats flood by >= 2 SE (paired, mean > 0): same-site 1, full coverage 0 (need 4 of 6 on both).

**Reading: "not supported".** (provisional: not all settings complete)

Borderline settings for X3 (mean > 0, 1 SE <= mean < 2 SE on either comparison): S.


Per-setting result on the new seeds alone (the "Reading" line above is not meant as an overall verdict; PREDICTIONS_19
forms none):
- **C:** mode beats flood on the same-site comparison (+0.112 ± 0.050, 2.2 SE), but not at full coverage
  (-0.079 ± 0.053).
- **S:** mode beats flood on neither comparison (same-site +0.123 ± 0.075; full -0.333 ± 0.053).

**Not run (cut by time):** L and P2b also met the borderline rule once item 3 finished (L same-site
+0.113 ± 0.102; P2b same-site +0.078 ± 0.062). X3 was launched for S and C only, when those two finished; L and P2b
finished later. Their X3 runs would need new pods.

## X4. Item 1 on the all-fine grid (final)

Pooled fit over all 28 landscapes (P1a, P3a, P1b and P3b; 7 each; no censoring):

- **s = 0.911, 95% interval [0.758, 1.048]** (2000 landscape resamples, default_rng(14); SE 0.076).
- Under PREDICTIONS_14's rule this reads **"slope one"** (labelled extra).
- Per setting: P1a 0.647, P3a 0.903, P1b 1.004, P3b 1.091.
- It agrees with follow-up 14's pre-registered reading ("slope one", s = 0.947 [0.783, 1.094]).

**Deviation:** the P3b amp 1e-4 fine window ran past E2's last epoch, so the first attempt was rejected by symm
("--outs must be decreasing"). The fix (window epochs at or past the end epoch dropped) was rerun at 20:58 UTC
(x4_p3b_fix.sh).
