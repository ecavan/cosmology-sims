<!-- Redacted copy: machine names, IP addresses and home paths replaced (7 lines). sha256 of the original: 32ad7a1d78d335685d9002dd3c7804d2cd2803bea4d2530343b4b6e2cfbf68e5 -->
# Paper two, follow-up 22: report for Sunday (pods 02:48 UTC 2026-12-19; last start 13:18, push 14:18)

Rules: PREDICTIONS_22.md: e4616b5 (items 1-2) and 8d516b3 (item 3), each pushed before its runs. Item 3 addenda:
e3e8be3 (gate result, decision to proceed), a2fa21f and 2081807 (A3 helper on pod30).
Summaries: SUMMARY_256x.md (pod 1, items 1-2); SUMMARY_256y.md (pod 2, item 3; final 193a3fc, 11:10 UTC).

Final. Items 1-2 are by the pod 1 worker; item 3 is copied from SUMMARY_256y.

## Readings

| item | reading | rule | number | n | verdict |
|---|---|---|---|---|---|
| 1, seed 3 | P_beta/P_0 (k <= 0.1) against the linear prediction from the measured field | \|measured/predicted - 1\| < 0.02 with X1 and X2 | 1.06953; ratios 0.9876 (X1), 0.9832 (X2) | 1 pair | **pass** |
| 1, seed 4 | as seed 3 | as seed 3 | 1.06966; ratios 0.9852 (X1), 0.9813 (X2) | 1 pair | **pass** |
| 1 overall | both seeds pass | both | | 2 | **PASS** |
| 2, step 1 (beta = 0, L_C 8, z* 1, a = 1.3 a*) | flood skill against chance | mean >= 0.3 and mean - 2 SE > 0 | -0.0005 ± 0.0009 | 7 | **no usable skill in this setting** |
| 2, step 2 (beta = 1, 2) | paired Δskill | survives / degrades / unclear | not run (step 1 not usable) | - | **not run** |
| 3, A (large) | full coverage, mode - flood, paired | positive at 2 SE predicted | +0.145 ± 0.038 (3.8 SE) | 20 | match |
| 3, L (large) | as A | positive predicted | +0.153 ± 0.032 (4.7 SE) | 20 | match |
| 3, A3 (new, L_C 3) | as A | positive predicted | +0.010 ± 0.034 (0.3 SE) | 19 | **no match** |
| 3, C075 (new, L_C 0.75) | as A | not positive predicted | -0.041 ± 0.027 (-1.5 SE) | 20 | match |
| 3 overall | the scale rule out of sample, seeds 51-70 | "rule holds" if all four match | A3 does not match | 4 settings | **rule fails** |

## Deviations

1. **Pod 1: none.** Item 2 step 1 waited for item 1's pushed result (the stricter reading of "Both must pass before
   item 2 runs"). It added 4 min.
2. **Item 3: the lattice-factor gate failed as written** (e3e8be3).
   - With the code change (general dx² a² mu² in run11), part B on X3 A seed 31 reproduced 19/23 columns exactly. The
     4 mode-chance columns differed.
   - The unchanged code differs in the same 4 columns from run to run, because of ARPACK's random start vector in
     run11.local_counts. Mode skill spread over 4 runs: same-site 0.7240-0.7296, full 0.5310-0.5351.
   - The science runs went ahead as a flagged judgement call by pod 2, recorded before any science run.
3. **Item 3: an A3 helper ran on pod30** (pod 1's pod, idle after 03:10), under addenda a2fa21f (seeds 69-70) and
   2081807 (seeds 64-68), each pushed before any helper data for its seeds.
   - It used the same binary, code copy, glin and flags, under separate output roots.
   - Scored A3 set: driver seeds 51-63 plus helper seeds 64-70.
   - Byte comparison of the driver's and helper's seeds 64-70: symm CSV, every saved field, the flood cache and all 15
     density dumps identical in 7/7. The flood CSVs differ only in wall time.
   - The driver's own complete A3 set gives the same full-coverage result to 3 decimals.
4. **Item 3: part B rerun on the combined A3 set.** The combined scorer linked fields and caches but not the density
   dumps, so the first part B runs all exited at once (rc 1, 09:58 UTC). pm_recipe256y_combB.sh added the dump links
   and reran part B only, from 11:02: 20/20 rc 0. The combined chance (rc 0) was kept.
5. **Item 3: a first launch at 03:00 exited at once** (bad driver argument), and a 3-second trace at 03:01 started and
   killed L seeds 51-55. Those symm runs restarted from scratch.

## What the numbers mean

- **The fifth-force code passes its linear test on three seeds** (2, 3, 4). It falls short of the prediction by a
  consistent 1.35 ± 0.07 % (X1) and 1.75 ± 0.06 % (X2) (n 3). Seed 4's X2 margin is 1.88 % against the 2 % mark.
  Under Eli's ruling, item 1 passing is the condition for merging fu20-rungB-fifth-force. The merge is left to Eli and
  not done overnight.
- **But the setting where the force matters has no recipe skill to protect.**
  - At L_C 8, z* 1 and a = 1.3 a*, 90 % of the box is condensed, 97 % of that in one sign. The flood predicts a
    single domain in all 7 landscapes, so skill = 0 by construction.
  - The same degenerate, percolating regime blocked FU20's and FU21's AsGRD tests and gives near-zero skill at a* < 1
    (FU21 X6).
  - In the settings where the recipe has skill (C, P2a, with a* > 1), the force barely acts (FU21: Δskill ~1e-6).
  - So a beta = 1-2 symmetron fifth force cannot be tested against the recipe in the settings run so far: where it
    acts, there is nothing to test; where there is skill, it does not act.

- **The scale rule out of sample (item 3): it fails, in one setting.**
  - Full-coverage mode beats flood again in A (third seed set) and L (second) on seeds 51-70, and not in the new
    small setting C075, all as predicted.
  - It does not in the new large setting A3 (L_C 3, A's box and epoch). There both recipes score near chance at full
    coverage (flood 0.020 ± 0.023, mode 0.030 ± 0.025), so mode has nothing to beat.
  - A3 also differs from every earlier setting in dx/L_C (1/3, not 1/2). Whether that or the scored epoch inherited
    from A is the reason was not tested; no reading is made of it.
  - Same-site (no claim, by Eli's ruling): A +0.074 ± 0.071 (20), L -0.517 ± 0.292 (20), A3 +0.495 ± 0.187 (8), C075
    +0.122 ± 0.031 (20).

## Open questions for Eli

1. Merge fu20-rungB-fifth-force now that gate 2a has passed on seeds 2, 3 and 4, given the consistent ~1.5 % shortfall?
2. A fifth-force test of the recipe needs a setting with both real skill and a non-negligible force: a* < 1 with
   isolated broken regions at condensation (smaller L_C/box, or larger R_s), scored at a few a*. Worth designing, or
   does the paper state the limitation (rung C paragraph, FU20) and stop here?

3. (pod 2) A3's near-chance skills: is the scored epoch -0.117 (chosen for A) appropriate at L_C = 3? Or should the
   next test rescale the box with L_C (dx = L_C/2 as in every earlier setting), so that only L_C changes?
4. (pod 2) part B's ARPACK nondeterminism: fix it with a fixed start vector, at the cost of changing every earlier
   part B mode number by about 0.005?

## Run record

| item | start (UTC) | end (UTC) | pod |
|---|---|---|---|
| 1 (gate, seeds 3 and 4) | 02:52 | 02:55 | pod30 |
| 2 step 1 | 02:56 | 03:03 | pod30 |
| 3: L, C075, A | 03:01 | 08:38, 08:45, 09:24 | pod42 |
| 3: A3 | 03:01 | 10:58 (driver); 11:05 (combined part B) | pod42; helper seeds 64-70 on pod30 |

Nothing started after 13:18 UTC. Large outputs: ~/runs_p2/br22x (pod 1) and ~/runs_p2/pm256y, ~/runs_p2/pm256y_help (item 3), on Lustre.
