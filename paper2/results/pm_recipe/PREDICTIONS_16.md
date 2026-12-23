<!-- Redacted copy: machine names, IP addresses and home paths replaced (2 lines). sha256 of the original: 0ee1f6e316c55163635584b1afe163d76d27b6cebb5375fd40c7e38e7da601e5 -->
# Pre-registered rules for follow-up 16 (work-queue item 3, 2026-12-15): mode versus flood, decided with fresh seeds

Committed and pushed **before any run** of this item. Mean ± SE (sample sd / sqrt(n)) with n everywhere. Nulls are
reported plainly. The new seeds are never pooled with seeds 4-10.

## Question

Follow-up 12 part B was a null at n = 7, with several differences near 1 SE. The same comparison is rerun on new
seeds 11-30 (n = 20 per setting) for S, C, A, L, P2a and P2b.

## Runs, per setting

Each setting's original recipe is used exactly, with only the seed changed. Shared flags:
- n = np = 256;
- --density pm --deconv 2 --cap 30 --noise 0 (amp 1e-4), --dumpevery 4;
- glin from make_density.py --n 256 --box B --seed l --smooth 0 (into ~/runs_p2/pm256p/glin).

| setting | L_C, R_s, box | outs | pmsteps | dumpfrom | scored z (flood, chance, B) |
|---|---|---|---|---|---|
| S | 0.5, 0.5, 64 | 0.25,0.1,0,-0.1,-0.2 (follow-up 8) | 211 | 0.6 | 0.1 |
| C | 1, 1, 128 | 0.25,0.1,0,-0.013 (follow-up 7) | 200 | 0.6 | -0.013 |
| A | 2, 2, 256 | 0.25,0.1,0,-0.1,-0.117 (follow-up 7) | 206 | 0.6 | -0.117 |
| L | 4, 4, 512 | 0.25,0.1,0,-0.1,-0.2 (follow-up 8) | 211 | 0.6 | -0.2 |
| P2a | 1, 2, 128 | 0.25,0.1,0,-0.1,-0.112 (follow-up 9) | 206 | 0.3 | -0.112 |
| P2b | 2, 1, 256 | -0.054,-0.533 | 239 | 0.3 | -0.054 |

- z_star is -0.3 throughout.
- **P2b:** follow-up 10 saved 39 field epochs to z -0.533. Only the scored epoch and the end epoch are saved here,
  which keeps the same PM schedule (a_end and pmsteps). Field outputs do not change the dynamics; follow-up 15's
  regeneration check tests this byte for byte. Recorded as a deviation in saved outputs only.
- **The scored epoch is the same fixed z per setting as follow-up 12 part B**, not re-chosen from the new seeds'
  condensed fraction.
- **Flood:** flood_symm mode A at the scored z, 5 workers, as the original recipes.
- **Chance:** chance_baseline.py with 200 shifts at the scored z, with the shift seeds as chance_baseline (crc32 of
  setting, seed and z).
- **Part B:** run12.part_b unchanged (mode partition, same-site and full-coverage skills), pointed at these runs and
  this chance CSV.

## Reading (the PREDICTIONS_12 part B rule, unchanged)

**Per setting and comparison:**
- "mode beats flood" if the mean paired difference (mode - flood) is > 0 and >= 2 SE of the differences;
- the mean is over landscapes where both skills are finite, with at least 3 pairs (otherwise the setting does not
  count);
- a zero mean does not count (the follow-up 12 clarification, the stricter reading).

**Overall:**

| verdict | condition |
|---|---|
| "modes beat flood" | at least 4 of the 6 settings count on the same-site comparison AND on the full-coverage comparison |
| "partial" | the condition holds for one comparison only |
| "not supported" | it holds for neither |

Also reported per setting: each comparison's mean difference ± SE (n), the mean skills, and the number of valid
landscapes (validity as follow-up 7: meas_pieces_cond >= 1, meas_domains >= 1, finite skill).

## Budget and cuts

- **Sizing from the follow-up 7/8 logs:**
  - symm 585-935 s at 8 threads;
  - flood 350-4070 s at 5 workers.
  - About 6 core-hours per landscape, so about 720 core-hours for 120 landscapes, which is roughly 3-4 h of wall time
    on three 80-CPU pods.
- **Disk:** about 2.5 GB per landscape (dumps and fields), about 300 GB in total, with 1.5 TB free. A landscape does
  not start with < 100 GB free.
- **Hard stop tonight:** 02:45 UTC on 2026-12-16. Nothing new starts after 02:15.
- **If it does not fit, settings are cut whole, from the end of this order:** S, P2a, C, A, P2b, L. L goes first
  because it is the slowest flood. Seeds are never cut. A setting left unfinished at the stop resumes on the next pods
  (the runs are resumable); it is not scored on a partial seed set.

## Outputs

- r256p: small CSVs and logs. Runs in ~/runs_p2/pm256p (outside git).
- SUMMARY_256p.md is pushed in stages, as settings finish.
