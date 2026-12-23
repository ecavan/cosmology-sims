<!-- Redacted copy: machine names, IP addresses and home paths replaced (9 lines). sha256 of the original: c27dd064e1663ebfc9c2bf9b867ca64d049ff584f231514f037a88fe1c2e9c59 -->
# Pre-registered rules for follow-up 22 (2026-12-19): fifth-force gate on two more seeds, and the recipe with a fifth force that matters

Written and pushed before any run of this follow-up. Eli's task text (follow-up 22) is the source; where it is
ambiguous the stricter reading is applied and recorded here. No rule below is changed after data is seen.

- **Pods:** two, started 02:48 UTC 2026-12-19.
  - Pod 1 = pod30: items 1-2, pod 1 worker.
  - Pod 2 = pod42: item 3, pod 2 worker.
- **Hard limits:** nothing new starts after 13:18 UTC (10.5 h); everything is pushed by 14:18 UTC (11.5 h).
- **Code:** cosmology-sims 2.1.4 (~/runs_p2/venv-kz) with the legacy ICs.
  - symm for items 1-2 = the fu20-rungB-fifth-force branch build, 8247524 (~/runs_p2/br20/rungB/symm_8247524; FU20 gate 1:
    beta = 0 is bitwise the pm-gravity symm).
  - The branch stays unmerged until item 1 passes; merging is not done overnight.
- **Rules:**
  - No rm or mv in any script; large outputs stay on the Lustre home, outside git.
  - Free disk is checked first; drivers refuse with < 150 GB free.
  - Every number comes with mean ± SE (SE = sd/√n) and n; nulls are stated plainly.
  - Cuts are whole settings, never seeds.
  - No extras beyond Eli's list.
- **Eli's rulings (2026-12-19):**
  - The AsGRD test is closed: no further AsGRD runs.
  - Same-site mode vs flood is reported but carries no claim.
  - The fifth-force branch stays unmerged until item 1 passes.
- **Outputs:** small files in results/pm_recipe/r256x, summary SUMMARY_256x.md (pod 1, pushed in stages), final report
  REPORT_SUN.md.

---

## Item 1 (pod 1): gate 2a on seeds 3 and 4

**Setup.** Exactly PREDICTIONS_21's new gate 2a, with the pod 1 addendum of f3f6c84 (script g2a21.sh); only the seed
changes. Each seed is a separate gate:
- G5: n 128, box 512 Mpc/h, L_C 8, z_star 1, --smooth 0, --deconv 2, --cap 30, --pmsteps 200, noise 0.
- beta = 1 against no --beta.
- Outputs every 0.01 in a from 0.50 to 1.00, fields saved; dumps from 0.6 every 4; checkpoints every 10 PM steps.
- Seed 3: lseed 3, glin make_density.py --n 128 --box 512 --seed 3 --smooth 0. Seed 4: the same with 4.
- Neither seed has been used in any G5 run; FU20 used 1 and FU21 used 2.

**Prediction.** geff_pred_chi.py: G_eff/G = 1 + 2 beta² X(a) k²/(k² + a² m²) (DLMW12 eqs. 39-40), with
m² = (1 - (a*/a)³)/L_C² (eq. 10, background). X is from the beta = 1 run's saved chi, in two estimators:
- X1 = (mean |chi|)²;
- X2 = mean(chi²).

**Measured.** pk_ratio.py: P_beta/P_0 at a = 1, mode-weighted over k_f-wide bins with mean k <= 0.1 h/Mpc.

**Pass.** Seed s passes if |measured/predicted - 1| < 0.02 with X1 **and** with X2. Item 1 passes only if **both seeds
pass**.

**Reported also.** The dropped phi-dot p term (dropterm.py, as FU21), with no reading.

---

## Item 2 (pod 1): the recipe in the gate's setup, with beta = 0, 1, 2

**Order (stricter reading of "Both must pass before item 2 runs").** No item 2 run, step 1 included, starts before
both item 1 gates have passed and the result is pushed. If item 1 fails, item 2 is not run, and the report says so.

**Setup** (all runs identical except --beta):
- The gate's setup: n = np = 128, box 512, L_C 8, z_star 1 (a* = 0.5), --smooth 0, --deconv 2, --cap 30, amp 1e-4,
  noise 0, 8 threads.
- **Seeds 4-10** (lseed = glin seed = 4..10, glin from make_density.py --n 128 --box 512 --seed s --smooth 0).
- **Outputs:** every 0.01 a* (Δa = 0.005) from a = 0.40 (0.8 a*) to a = 0.65 (1.3 a*), 51 outputs, fields saved. The
  last output is the scored epoch a = 1.3 a* = 0.65 (z = 0.5385).
- --pmsteps 178, the 211 ln(a_end/0.02)/ln 62.5 rule at a_end = 0.65.
- Dumps from a = 0.2 (the field's start, a_init = 0.4 a*) every 4 PM steps, so that flood_symm --density-dumps sees
  the density from before the first broken site.

**Flood skill and chance.**
- flood_symm.py mode A with --density-dumps at z = 0.5385 (--n 128 --box 512 --lc 8 --zstar 1 --cap 30 --da 0.005).
- Chance: chance_baseline.py's functions (parts, purity, offsets, chance, stats), unchanged, through FU20's score.py,
  because chance_baseline.py's command line fixes n = 256.
- 200 periodic shifts of at least 8 L_C (16 cells), seeded from crc32("G5,seed,z"), the same label for every beta, so
  paired runs get the same shifts.
- skill = (purity - chance purity)/(1 - chance purity), as always.

**Step 1 (beta = 0 only).**
- Usable if **mean skill >= 0.3** AND the **mean skill exceeds chance by 2 SE**: mean skill - 2 SE > 0, over the
  landscapes with a finite skill (SE = sd/√n). Chance is skill 0 by construction.
- Stricter reading on undefined skills: at least 5 of the 7 landscapes must have a finite skill.
- Otherwise the report says **"no usable skill in this setting"** and item 2 stops: no beta = 1 or 2 run.

**Step 2 (only if step 1 is usable).**
- The same 7 seeds at beta = 1 and at beta = 2, each paired with its step 1 run.
- Per beta: Δskill = skill(beta) - skill(0) per landscape, over landscapes with a finite skill in both members (at
  least 5 pairs, else "unclear"). m = mean, SE = sd/√n.

| verdict | condition |
|---|---|
| "survives" | m - 2 SE > -0.05 and m + 2 SE < +0.05 (the 2 SE interval lies inside ±0.05) |
| "degrades" | m + 2 SE < -0.05 (the interval lies wholly below -0.05) |
| "unclear" | otherwise |

**Reported beside the readings (no pass marks).**
- **Onset shift.** a_1 = the first saved output with cond_frac > 0 (run13's definition) on the 51-output grid.
  - Δa_1 = a_1(beta) - a_1(0), per landscape; mean ± SE (n 7), in a and in saved epochs.
  - A landscape with a_1 at the first output (a = 0.40), or never condensed by a = 0.65, is listed as censored.
- **Linear prediction of the onset shift.**
  - Δa_1^lin = -(D_beta/D_0 - 1)/(d ln D_0/da), evaluated at the beta = 0 run's a_1. It is the change in a at which
    the linear growth factor reaches its beta = 0 value at a_1.
  - D from the growth equation with the k → ∞ limit of G_eff, 1 + 2 beta² X2(a) (an upper bound on the enhancement at
    any k).
  - X2(a) = mean(chi²) of the beta run's saved fields.
  - Mean ± SE over landscapes. If the field is ~0 before a_1, this prediction is ~0. That is the expected answer,
    because the force needs a condensed field.
- **rms density change** at a = 0.65: rms over cells of (1+delta)_beta - (1+delta)_0, from the dump grids at the last
  output, divided by the rms of delta_0. Mean ± SE (n 7) per beta.

**Sizing** (from FU21 gate 2a on this setup: two n = 128 runs, 51 outputs to a = 1, about 2 min each on 8 threads):
- 21 item 2 runs (7 at each beta) end at a = 0.65, so each takes about 2 min; floods at n = 128 take minutes.
- Item 1 is 4 runs.
- Everything fits in about 2 h on pod 1 with at most 80 threads (cpu.max shows no quota; the 80-thread rule is kept).
- No cut is expected.

---

## Item 3 (pod 2): the scale rule, out of sample

Written by the pod 2 worker (2026-12-19, about 03:00 UTC) before any item 3 run. Pod 2 = pod42.
- Small files: results/pm_recipe/r256y (r256x is pod 1's).
- Summary: SUMMARY_256y.md, pushed in stages, with a final item 3 summary by 13:30 UTC.

**The scale rule under test** (REPORT_SAT question 5): mode beats flood at full coverage in the large-L_C settings, and
not in the small ones.

### Settings (fixed here, before any run)

All four use the shared recipe of FU16 and X3: n = np = 256, z_star -0.3, noise 0, cap 30, PM density with deconv 2,
fields saved at the listed outputs, density dumps from a = dumpfrom every 4 PM steps, flood mode A at the scored z,
chance_baseline with 200 shifts, and run12.part_b.

| setting | role | L_C (Mpc/h) | R_s (Mpc/h) | box (Mpc/h) | dx / L_C | --outs | pmsteps | dumpfrom | scored z |
|---|---|---|---|---|---|---|---|---|---|
| A | large (existing) | 2 | 2 | 256 | 0.5 | 0.25,0.1,0,-0.1,-0.117 | 206 | 0.6 | -0.117 |
| L | large (existing) | 4 | 4 | 512 | 0.5 | 0.25,0.1,0,-0.1,-0.2 | 211 | 0.6 | -0.2 |
| **A3** | large (**new**) | **3** | 2 | 256 | 0.333 | as A | 206 | 0.6 | -0.117 |
| **C075** | small (**new**) | **0.75** | 1 | 128 | 0.667 | 0.25,0.1,0,-0.013 (as C) | 200 | 0.6 | -0.013 |

- **A3:** "L_C at least A's, other parameters as A". L_C = 3 lies between A (2) and L (4), and everything else is A's
  line, including R_s, box, the output list and the scored z.
- **C075:** "L_C at most C's, other parameters as C". L_C = 0.75 is the smallest value symm accepts in C's box: its
  wall-resolution guard needs dx <= 0.75 L_C (FU15), and dx = 0.5 Mpc/h. Everything else is C's line.
- Stricter reading of "other parameters as A / as C": the box is **not** rescaled with L_C. So dx/L_C is no longer the
  1/2 of every earlier setting.
- **Seeds:** 51-70 (n = 20 per setting). glin comes from make_density.py --n 256 --box B --seed l --smooth 0
  (deterministic), into ~/runs_p2/pm256y/glin. These seeds are never pooled with seeds 4-50.

### Code change needed for dx != L_C/2 (with a test, before any science run)

- run11.setup and run11.local_counts hard-code the lattice factor dx² a² mu² = a²/8, which holds only at dx = L_C/2.
  flood_symm.py and chance_baseline.py already use the general dx² a² mu² with mu² = 1/(2 L_C²).
- The change uses the general factor f = (dx/L_C)²/2 in both places, with f passed from run12.part_b. At dx = L_C/2,
  f = 1/8 exactly, and multiplying by 0.125 equals dividing by 8 in floating point, so every earlier setting is
  unchanged.
- **Test (gate; must pass before any item 3 science run):** run12.part_b with the changed code on setting A seed 31 (X3
  run, FU21) must reproduce the committed r256s/x3/b_A_l31.csv exactly, every column except t_s. A self-check asserts
  f = 0.125 for A, C and L.
- The changed code runs from a separate copy at ~/runs_p2/pm256y/repo, so other workers are not affected. It is committed on
  pm-gravity (python/walls) with the test script.

### Reading (fixed here)

Per setting, the X3 per-setting rule (PREDICTIONS_16 / PREDICTIONS_19) on full coverage:
- "positive at 2 SE" means the mean paired difference (mode - flood) is > 0 and >= 2 SE of the differences, over
  landscapes where both skills are finite, with at least 3 pairs.

| setting | predicted |
|---|---|
| A, L, A3 | full coverage positive at 2 SE |
| C075 | **not** positive at 2 SE (the mean is <= 0, or < 2 SE) |

| verdict | condition |
|---|---|
| **"rule holds"** | all four settings match their prediction |
| "rule fails" | any setting does not match; the report names which did not |
| (the rule is not decided) | any of the four settings is unfinished. An unfinished setting is not scored on a partial seed set (stricter reading). |

- Same-site mode - flood is reported for every setting and carries **no claim** (Eli's ruling).
- Also reported per setting: the mean flood and mode skills ± SE, and n of valid pairs.

### Running (sized from earlier logs)

| setting | symm mean (s) | flood mean (s) | flood max (s) | from |
|---|---|---|---|---|
| A | 892 | 1378 | 2161 | FU21 (a), 8 lanes |
| L | 958 | 3625 | 8335 | X3, 14 lanes |
| C | 1581 | 812 | 1525 | X3 C |

- About 2.3k (A), 4.6k (L), 2.4k (C) lane-seconds per landscape. A3 is estimated between A and L, C075 as C.
- 80 landscapes ≈ 280k lane-s. On 16 lanes (one symm with 3 threads or one flood with 5 workers each, so at most
  80 threads) that is about 5 h, plus the tail of the slowest floods: about 7-8 h.
- One driver per setting: L 5 lanes, A3 5, A 3, C075 3. chance_baseline uses 8 workers, and part_b runs 2 at a time with
  4 threads each, inside the lanes the setting has freed.
- Disk: about 27 GB per setting (X3 A 26 GB, L 27 GB, C 21 GB), about 110 GB in all, on ~/runs_p2/pm256y. Drivers refuse to
  start a landscape with < 150 GB free.
- No new start after 13:18 UTC, including chance and part_b. If the time does not fit, a whole setting is cut, never
  seeds. The cut setting is then reported as unfinished, and the rule is not decided.

### Item 3 addendum (pod 2 worker, 2026-12-19 about 03:05 UTC): gate result and decision, before any science run

**The lattice-factor gate FAILED as written.** run22.py --regress reproduced 19 of 23 columns of r256s/x3/b_A_l31.csv
exactly. The 4 mode-chance columns differ: same_mode_chance, same_mode_skill, full_mode_chance and full_mode_skill.

**The cause is not the patch.** Two diagnostic reruns (~/runs_p2/pm256y/regress_orig, regress_new2; outside git) show:
- the **unchanged original** pods' code (run16.py) differs from the committed row in the same 4 columns, and only
  those;
- two runs of the patched code differ from each other in the same 4 columns.

So part B's mode partition is not run-to-run reproducible. run11.local_counts calls scipy's eigsh with no start vector
(ARPACK draws a random one). The eigenvector entries then vary slightly, and so does the |u| winner at shared cells.
The mode support (same_sites, cm_sites) and every flood column are identical.

Spread over the 4 runs of A seed 31 (committed, patched, original, patched again):

| column | values |
|---|---|
| same_mode_skill | 0.7240, 0.7296, 0.7285, 0.7256 |
| full_mode_skill | 0.5351, 0.5310, 0.5323, 0.5341 |

That is a spread of about 0.004-0.006. Every earlier part B mode number carries this run-to-run noise, at about 1/10
of the per-setting SEs (0.03-0.05).

**Decision (a judgement call, flagged for Eli; no rule or pass mark changed).**
- Item 3's science runs go ahead with the patched code. The failed gate is reported as a failed gate.
- The patch is shown to change nothing deterministic: 19/23 columns are identical, and f = 1/8 exactly for every earlier
  setting.
- The 4 differing columns differ equally under the unchanged code.
- The ARPACK nondeterminism is **not** fixed overnight. Fixing it would change part B relative to every earlier X3
  number. It is a question for Eli.
