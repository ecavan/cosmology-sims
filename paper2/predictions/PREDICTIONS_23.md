> Redacted copy: pod names replaced by "pod 1" ... "pod 5"; nothing else changed. Unredacted file: cosmology-research (private), branch pm-gravity, p2-kibble-zurek/results/pm_recipe/PREDICTIONS_23.md, sha256 8cbb98a340c5cb7943df2dbb6cf26fe8cd3d4c9e879a3abd21aba8814231e735.

# Pre-registered rules for follow-up 23 (2026-12-19/20, pod 5): deterministic part B, and the scale test with everything scaled

Written and pushed before any run of this follow-up. Eli's task text (follow-up 23) is the source. Where it is
ambiguous, the stricter reading is applied and recorded here. No rule below is changed after data is seen. No extras.

- **Pod:** pod 5 = pod 5, started 14:15 UTC 2026-12-19.
  - Items 1-2: this worker, at most 64 threads.
  - Item 3 and the branch merge: the other paper 2 worker, at most 16 threads.
- **Hard limits:** no new start after 00:45 UTC; everything pushed by 01:45 UTC (2026-12-20).
- **Rules:**
  - cosmology-sims 2.1.4 (~/venv-kz), legacy ICs; symm = ~/cr7/symm_dump.
  - No rm or mv in any script. Large outputs stay on the Lustre home (~/pm256z), outside git.
  - Drivers refuse to start with < 150 GB free.
  - Every number comes with mean ± SE (SE = sd/√n) and n; nulls are stated plainly.
- **Outputs:** small files in results/pm_recipe/r256z; SUMMARY_256z.md pushed in stages; the final report is REPORT_MON.md
  (this worker assembles it, with item 3 from the other worker's summary, or "not reported" if that is missing at
  01:15 UTC).
- **Cut order if short:** item 3, then item 2.
- **No science run of any item before item 1 passes** (strict reading of "No science run before this passes"). Item 2's
  pilot (seed 91) is a setup run, but it also waits for item 1, because its scoring needs the fixed code.

## Rulings (Eli, follow-up 23)

- **The merge of fu20-rungB-fifth-force is approved.** Gate 2a passed on seeds 2, 3 and 4.
- The merge note records the shortfall of measured against predicted linear growth: 1.35 ± 0.07 % (X1 estimator) and
  1.75 ± 0.06 % (X2), n 3.
- The merge is done by the other worker, not on the pod.

## Item 1 (gate, first): fixed ARPACK start vector in run11.local_counts

**Change.**
- Both `scipy.sparse.linalg.eigsh` calls in run11.local_counts get `v0 = np.random.default_rng(0).standard_normal(m)`, a
  deterministic start vector of the component's size m. Before, ARPACK drew its own random one (the FU22 finding).
- A pseudo-random start is used, not a constant vector. A constant vector is an exact eigenvector of a uniform periodic
  block, and its Krylov space would miss degenerate modes.
- No other line changes.
- The code that runs is the pods' X3 copy with the FU22 lattice-factor patch (e3e8be3) and this change, copied to
  ~/pm256z/repo. It is identical to pm-gravity's python/walls except run11.py's LOBPCG kk cap of 512 (the copy every X3
  and FU22 run used). The commit holding this change is named in SUMMARY_256z.
- Earlier numbers are not regenerated.

**Test 1 (pass mark).** Two part B runs (run22.py --regress: X3 setting A, seed 31, ~/pm256s/x3/A) with the changed
code. Both must hold:
- (a) the two runs agree in **every** column except t_s;
- (b) the 19 deterministic columns (all except t_s and the 4 mode-chance columns same_mode_chance, same_mode_skill,
  full_mode_chance, full_mode_skill) equal the committed r256s/x3/b_A_l31.csv exactly.

**Test 2 (pass mark; the general lattice factor away from 1/8)** (python/walls/test_fu23_lattice.py, pushed with this
file).
- The case: a periodic 16³ lattice with uniform eps = -0.9 (one component, the whole torus). The operator is
  H = -lap + a² f eps, with f = run11.lattice_f(box, L_C), and its spectrum is exact:
  λ(k) = Σ_i (2 - 2 cos(2π k_i/16)) + a² f eps.
- V is built as run11.setup builds it, then passed to run11.local_counts(V, a, cap=4000, f=f), as part B does.
- Two cases: dx/L_C = 1/3 (box 256, L_C 3, a 2.2) and dx/L_C = 2/3 (box 128, L_C 0.75, a 2.0).
- Marks:
  1. N_D equals the analytic negative count exactly: **7** at 1/3 and **57** at 2/3;
  2. the lowest eigenvalue equals a² f eps to 1e-8 relative;
  3. the reported threshold is -0.5.
- Design checks, already true before the run:
  - the counts with f = 1/8 would be 27 and 19, so a factor stuck at 1/8 fails mark 1;
  - the count threshold is at least 0.06 from every lattice level.

**Item 1 passes** only if tests 1 and 2 both pass. If it fails, no science run of any item starts. Item 2 is then
reported "not run (item 1 failed)".

## Item 2: the scale test with everything scaled together

**Setting A3s.**
- L_C 3, R_s 3, box 384, n = np = 256 (dx = 1.5 Mpc/h = L_C/2), z_star -0.3.
- Other flags as A and L: noise 0, cap 30, PM density with deconv 2, dumps from a = 0.6 every 4 PM steps, symm with
  3 threads, flood mode A with 5 workers, chance_baseline with 200 shifts (label "A3s"), and part B.
- glin from make_density.py --n 256 --box 384 --seed l --smooth 0, into ~/pm256z/glin.
- Seeds 71-90 (n = 20), never pooled with other seed sets.

**Fixing the scored z (pilot seed 91, not scored).**
- The pilot runs with outputs every 0.01 in z from 0.25 to -0.30 (56 epochs). pmsteps comes from the follow-up 10 rule,
  round(211 ln(a_end/0.02)/ln 62.5), with a_end at z = -0.30: 218.
- At each output, condensed_frac is computed as chance_baseline computes it, from the saved eps and chi:
  flood_symm.measured's condensed region, as a fraction of the box.
- **z_s = the first output, in time order (decreasing z), with condensed_frac >= 0.39.** It is written into
  SUMMARY_256z and pushed before any scored seed starts.
- If no output up to z = -0.30 reaches 0.39, item 2 stops and is reported "no scored z".
- The pilot's flood and skill are not computed or used.

**Scored runs (seeds 71-90).**
- --outs is {0.25, 0.1, 0, -0.1} ∪ {z_s}, in decreasing order. That is the form of A's and L's lists: their scored z is
  last.
- pmsteps comes from the same rule, with a_end at the last output.
- Flood, chance and part B are at z_s.

**Precondition.**
- The mean full-coverage flood skill over seeds 71-90 (landscapes with finite skill; chance_baseline's skill, equal to
  part B's full_flood_skill) must be > 0 and >= 2 SE, with at least 3 landscapes.
- If not, the reading is **"uninformative"**, and nothing else is read.

**Prediction and reading (the X3 rule, full coverage).**
- Paired mode - flood, over landscapes with both skills finite, at least 3 pairs.

| verdict | condition |
|---|---|
| **"matches"** | mean > 0 and >= 2 SE |
| **"does not match"** | otherwise |

- Same-site is reported and carries no claim.
- Item 2 is one setting. If all 20 seeds are not scored within the limits, it is reported "unfinished" (it is not
  scored on a partial seed set).
- The FU22 verdict "rule fails" stands whatever this gives.

**Sizing** (from FU22 on pod 4, 256³ grids at dx = L_C/2):

| setting | symm (s) | flood mean (s) | flood max (s) |
|---|---|---|---|
| A | 1196 | ~2400 | 3719 |
| L | 1000 | ~3700 | 6026 |

- A3s (n 256, box 384, L_C 3, dx = L_C/2) is expected between A and L: about 1100 s symm and 2500-4500 s flood.
- Lanes: 12 for the scored seeds (at most 60 threads; part B 2 at a time with 4 threads; chance with 8 workers).
- Two rounds of about 1.2-1.6 h, plus the tail: about 3.5-4.5 h after the pilot.
- Disk: about 30 GB in ~/pm256z.

## Item 3

Written by the other paper 2 worker (pod 1's worker of FU20-22), under this heading, before any item 3 run.

**Question.** Is there any setting with both recipe skill and a real force?

**Code.**
- symm = ~/br20/rungB/symm_8247524, the fifth-force build of fu20-rungB-fifth-force 8247524. Its source is merged
  unchanged into pm-gravity as d16fe4c (kz3d tests on the merged tree: all pass, 31 tests, including tests/fifth.rs).
- beta = 0 runs use no --beta, which is byte-identical to ~/cr7/symm_dump (FU20 gate 1).
- Python: flood_symm.py and chance_baseline.py unchanged (~/pm256i/repo); geff_pred_chi.py (FU21) unchanged.

**Grid (as Eli's text):** L_C ∈ {4, 8} × z_star ∈ {1, 0.5, 0.2}, n = np = 128, box 512, beta 0, seeds 11-17 (n 7),
scored at a = 1.05 a* and 1.15 a*: 12 cells.

**The L_C = 4 cells cannot run.**
- symm refuses a lattice coarser than dx <= 0.75 L_C (the wall-resolution guard, FU15).
- At n 128 and box 512, dx = 4 Mpc/h = L_C.
- The stricter reading of "n 128, box 512" keeps n and box. So the 6 L_C = 4 cells are reported **"not runnable (dx =
  L_C, symm's guard)"**, not usable. No code change is made (no extras).
- The 6 L_C = 8 cells (dx = L_C/2) are run.

**Runs per (z_star, seed)** (it3_run.sh):
- --n 128 --np 128 --box 512 --lc 8 --zstar z* --lseed s --noise 0 --amp 1e-4 --cap 30 --density pm --deconv 2
  --smooth 0 --threads 8, glin from make_density.py --n 128 --box 512 --seed s --smooth 0.
- Outputs every 0.01 a* from 0.80 a* to 1.15 a* (36; both scored epochs are on the grid), fields saved.
- --pmsteps by the 211 ln(a_end/0.02)/ln 62.5 rule at a_end = 1.15 a*: 171, 186 and 197 for z* = 1, 0.5 and 0.2.
- Dumps from the field's start every 4 PM steps.
- **beta = 0:** flood_symm mode A with --density-dumps at both scored epochs (--da 0.005, 4 workers). Then chance:
  chance_baseline's functions through FU20's score.py (n 128), 200 shifts of at least 8 L_C, label "G5Z<z*>".
- **beta = 1:** the same command with --beta 1. Its saved field gives the predicted boost. Its flood is run only in
  step 2.

**"Usable" cell** (L_C, z*, epoch). All of these must hold:
1. **Skill:** mean beta = 0 flood skill >= 0.3 AND mean - 2 SE > 0 (SE = sd/√n), over landscapes with a finite
   skill. At least 5 of 7 must be finite.
2. **Force:** the linear boost predicted from the beta = 1 field is >= 1 % at that epoch.
   - Per seed, it3_boost.sh makes a directory of links to that seed's beta = 1 chi fields at outputs with a <= the
     scored epoch, so that geff_pred_chi.py's last output is the scored epoch.
   - It then runs geff_pred_chi.py DIR 512 128 8 z* 1 (FU21's script, unchanged): the X2 = mean(chi²) prediction of
     P_beta/P_0, mode-weighted over k_f-wide bins with mean k <= 0.1 h/Mpc.
   - boost = prediction - 1. Stricter reading of ">= 1 %": the mean over the 7 seeds minus 2 SE must be >= 0.01.

**Outcomes.**
- If no cell is usable: **"no setting with skill and force on this grid"**. No further fifth-force runs.
- If any cell is usable, **step 2** runs on the usable cell with the **largest mean predicted boost**. A tie, to 4
  decimals, goes to the earlier epoch, then to the larger z*.
  - beta = 1 and beta = 2 on seeds 11-17, each paired with the beta = 0 run. The commands are identical apart from
    --beta. The beta = 1 runs are those of the grid; they are deterministic, so they are flooded, not rerun.
  - Flood and chance at the cell's epoch, same label.
  - FU22's marks, unchanged. Per beta, over pairs with a finite skill in both members (at least 5, else "unclear"):
    - **"survives"** if the 2 SE interval of the mean paired Δskill lies inside ±0.05;
    - **"degrades"** if it lies wholly below -0.05;
    - **"unclear"** otherwise.
  - Reported beside, as FU22:
    - the a_1 shift (first output with cond_frac > 0) in epochs and in a, with its linear prediction;
    - the rms density change at the scored epoch, divided by the rms of delta_0.

**Sizing** (FU22 item 2: n 128, 51 outputs, 50 s per symm on 8 threads; floods 200-335 s with 4 workers):
- Grid: 3 z* × 7 seeds × 2 betas = 42 symm runs, about 60-90 s each, and 21 floods with chance at 2 epochs, about
  5-7 min each.
- At most 16 threads: 2 lanes, each one 8-thread symm or one 4-worker flood. About 1.5 h, plus the boost (minutes).
- Step 2, if any cell is usable: 7 beta = 2 runs and 14 floods, about 50 min.
- Total under 3 h. Disk: about 0.1 GB per run, about 6 GB.
- If time runs short, item 3 is the first cut (Eli's order).

**Order.** Nothing of item 3 starts before item 1's pass is pushed (this file's strict reading).

**Outputs.** Small files in results/pm_recipe/r256z/item3; summary **SUMMARY_256z_item3.md** (the other worker owns
SUMMARY_256z.md), pushed by 00:30 UTC.
