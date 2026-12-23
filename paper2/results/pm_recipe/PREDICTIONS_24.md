<!-- Redacted copy: machine names, IP addresses and home paths replaced (40 lines). sha256 of the original: 6f3f13fe8ef18d54f06d23fc70e6c161564e8983a52a7a4a55cb9280595e899f -->
# Pre-registered rules for follow-up 24 (paper 2): two-sided scores, simple baselines, resolution

Written and pushed before any run of this follow-up. Eli's task text below is the source, with Eli's rulings of about
02:00 UTC 2026-12-20. Where the wording is ambiguous, the stricter reading is applied and recorded here. No rule is
changed after data is seen. No extras. Cut order if short: item 3, then item 2; never seeds.

**Rules.**
- cosmology-sims 2.1.4 (~/runs_p2/venv-kz), legacy ICs.
- No rm or mv in any script. Large outputs stay on Lustre, outside git.
- Drivers refuse to start with < 150 GB free. At most 80 threads per pod.
- Every number comes with mean ± SE (sd/√n) and n; nulls are stated plainly.
- No solver change. symm (~/runs_p2/cr7/symm_dump) and flood_symm are unchanged.

**Outputs.**
- Small files in results/pm_recipe/r256aa; SUMMARY_256aa.md pushed in stages; REPORT_TUE.md at the end.
- Fails, and "item 1 empty", are reported as such.

## Eli's text (verbatim)

> PAPER 2, FOLLOW-UP 24 (one pod). Register in PREDICTIONS_24.md, pushed before any run. No extras.
> Cut order if short: item 3, then item 2. Never seeds.
>
> Item 1: a two-sided score, on existing fields (no new simulations). Settings S, C, A, L on seeds 31-50 and
> A, L, A3s on their latest seeds, wherever the saved fields, flood maps and mode maps still exist; list what
> exists before scoring, and regenerate nothing in this item.
> For each landscape and each predictor (flood, mode at full coverage) compute, on the same scored sites:
>  (a) the number of predicted domains and of measured domains (connected same-sign settled regions, >= 8 sites);
>  (b) the adjusted Rand index (ARI) between predicted labels and measured domains, and its chance value from
>      the same 200 offsets; ARI skill = (ARI - chance)/(1 - chance).
> Readings, per setting: "advantage holds" if mode - flood in ARI skill is > 0 and >= 2 SE (paired);
> "advantage is splitting" if it is not, while the purity-skill difference on the same landscapes is.
> Registered expectation: holds in A, L and A3s; not positive in S and C.
>
> Item 2: two simple baselines, same landscapes and both scores.
>  B1: connected components of {eps < -0.1} at the scored epoch.
>  B2: watershed basins of eps smoothed at R_s (one basin per local minimum, no merging), restricted to
>      broken sites.
> Reading per setting and score: "flood better" if flood - baseline > 0 and >= 2 SE. Report every case.
>
> Item 3: resolution. Time one landscape first and report cost before launching the rest.
> Setting C at 512^3 (dx = L_C/4), box and all flags unchanged, seeds 101-140 (n 40), flood skill at the same
> scored epoch. Reference: C at 256^3 pooled over seeds 4-50 (n 47), stated here as a new registered choice.
> Reading: "resolution-consistent at 0.15" if |difference| + 2 SE <= 0.15 (SEs in quadrature); otherwise
> "not consistent", with the difference.
>
> End with REPORT_TUE.md. Fails and "advantage is splitting" are reported as such.

**Eli's rulings (about 02:00 UTC 2026-12-20).**
1. Mode maps: "Item 1 is empty." The strict reading: no mode maps exist, so item 1 is not scored, and nothing is
   rebuilt. Item 2 still runs.
2. Item 3: "Plan for more pods."

## Inventory (ls/stat only, 2026-12-20 01:30 UTC, shared Lustre home, from pod41)

At each landscape's scored z: the saved fields (eps and chi), the density dumps, and the flood map (flood_symm cache
dom_..._A_z<z>.npy).

| set | runs | scored z | seeds | fields | dumps | flood maps | mode maps |
|---|---|---|---|---|---|---|---|
| S (X3) | ~/runs_p2/pm256s/x3/S | 0.1 | 31-50 | 20/20 | 20/20 | 20/20 | **0/20** |
| C (X3) | ~/runs_p2/pm256s/x3/C | -0.013 | 31-50 | 20/20 | 20/20 | 20/20 | **0/20** |
| A (X3, FU21 (a)) | ~/runs_p2/pm256s/x3/A | -0.117 | 31-50 | 20/20 | 20/20 | 20/20 | **0/20** |
| L (X3) | ~/runs_p2/pm256s/x3/L | -0.2 | 31-50 | 20/20 | 20/20 | 20/20 | **0/20** |
| A latest (FU22 item 3) | ~/runs_p2/pm256y/A | -0.117 | 51-70 | 20/20 | 20/20 | 20/20 | **0/20** |
| L latest (FU22 item 3) | ~/runs_p2/pm256y/L | -0.2 | 51-70 | 20/20 | 20/20 | 20/20 | **0/20** |
| A3s latest (FU23 item 2) | ~/runs_p2/pm256z/A3s | -0.17 | 71-90 | 20/20 | 20/20 | 20/20 | **0/20** |

Mode maps were never saved: run12.part_b builds the mode partition and its full-coverage map in memory and writes only
its CSV row. "Latest seeds" is read as the most recent registered scored set per setting. The A3s precision-extension
seeds (92-107 exist) are excluded, because that extension carries no reading.

## Item 1: empty (Eli's ruling)

No mode map exists for any landscape in the inventory (0/140). Item 1 is therefore **not scored**, and is reported as
"item 1 empty: no saved mode maps", with the inventory above as the evidence. Nothing is rebuilt. The registered
expectation (holds in A, L and A3s; not positive in S and C) is therefore not tested.

## Item 2: flood against two simple baselines

**Landscapes.** The 140 in the inventory, read as 7 sets of n = 20, never pooled: S, C, A and L (31-50); A and L
(51-70); A3s (71-90). Only the fields and flood maps are used; no mode map is built or used.

**Definitions.**
- **Measured domains:** face-connected, periodic, same-sign regions of settled sites (chance_baseline.parts: `settled`,
  `sgn`), keeping those of >= 8 sites.
- **B1:** connected components (face, periodic) of {eps < -0.1}, from the saved eps at the scored epoch.
- **B2:**
  - "eps smoothed at R_s" is the saved eps: symm computes it from the density smoothed at R_s (--smooth R_s), the
    recipe's own input. No second smoothing is applied.
  - Basins: steepest descent over the 6 face neighbours (periodic; ties go to the lower flat index). Every site flows to
    one local minimum, giving one basin per minimum with no merging.
  - Labels are kept only on broken sites (eps < 0).
- **Scored sites of a pair (flood, baseline):** `dm` & settled & in a measured domain & labelled by flood & labelled by
  the baseline. Both predictors of the pair are scored on exactly this set.
- **"Both scores":**
  - **Purity skill:** part B's full-coverage skill, run12.skill_on(dm, settled, sgn, map, offsets), on part B's site set
    (dm).
  - **ARI skill:** (ARI - chance) / (1 - chance). ARI is the adjusted Rand index (Hubert & Arabie 1985) between the
    predicted labels and the measured-domain labels on the pair's scored sites. The chance ARI is the mean ARI over the
    same 200 periodic rolls of the predicted map, on the same sites; a rolled-in label 0 is its own cluster.
- **"The same 200 offsets":** chance_baseline's offsets for that landscape, seeded from crc32("label,seed,z") with the
  label of the committed chance CSV that scored it, as part B.
- Also reported per landscape (no reading): the number of distinct predicted labels and of measured domains on each
  pair's scored sites, and the measured-domain count in the whole box.

**Reading,** per set, per baseline (B1, B2) and per score (purity skill, ARI skill), paired over landscapes with both
values finite (at least 3 pairs):
- **"flood better"** if flood - baseline > 0 and >= 2 SE;
- otherwise **"not better"**, with the difference.
- Every case is reported: 7 sets × 2 baselines × 2 scores = 28.

**Code** (pm-gravity 7b221ac; run from ~/runs_p2/pm256z/repo, the FU23 code copy):
- **python/walls/score24.py** computes one landscape per call.
  - It reads the eps, chi and flood map at the scored z and the committed chance CSV, as part B reads them.
  - It does not call run11, local_counts or any mode code.
- **python/walls/test_score24.py** must pass first. It checks:
  - ARI identity and permutation invariance;
  - the textbook value 0.5714 for [0,0,1,1] against [0,0,1,2];
  - an ARI near 0 for independent labels;
  - the measured-domain size filter and periodic joining;
  - B1 and B2 on a two-well field.
- **Gate (exact, before any landscape is scored):** `score24.py --regress` must reproduce, for A3s seed 71, flood's
  purity skill **exactly** (bit for bit, as Python floats) against both committed values:
  - part B's full_flood_skill in r256z/b_A3s_l71.csv;
  - the chance CSV's skill in r256z/chance_A3s.csv.
  If it does not, item 2 does not run.
- **Driver:** scripts/fu24_item2.sh PROCS LASTSTART.
  - It copies the committed chance CSVs score24 reads into the copy (cp).
  - It runs the test and the gate, then scores PROCS landscapes at a time with 1 thread each.
  - It is resumable, refuses with < 150 GB free, and starts nothing after LASTSTART.
- Small files go in r256aa/item2.

## Item 3: resolution (C at 512³)

**Settings.**
- n = np = 512, following the FU15 and FU19 X1 resolution tests, which changed both. The box stays 128 Mpc/h, so
  dx = 0.25 Mpc/h = L_C/4.
- Every other flag is C's: L_C 1, R_s 1, z_star -0.3, noise 0, cap 30, PM density with deconv 2, --pmsteps 200,
  --outs 0.25,0.1,0,-0.013, dumps from a = 0.6 every 4 PM steps.
- glin from make_density.py --n 512 --box 128 --seed l --smooth 0. These are different realisations from 256³, so the
  comparison is unpaired, as X1.
- flood_symm mode A at z -0.013 (--n 512, 5 workers).
- chance_baseline: 200 shifts, KZ_N=512, label "C512"; the minimum shift is 8 L_C = 32 cells.
- Seeds 101-140 (n = 40).
- chance_baseline.py reads N from KZ_N (545af46; default 256 unchanged; --selftest passes).

**Reference** (registered choice). C at 256³, pooled over seeds 4-50, from the committed chance CSVs (label "C", all at
z -0.013):

| seeds | source | n | flood skill |
|---|---|---|---|
| 4-10 | r256q/chance_C.csv | 7 | 0.601 ± 0.079 |
| 11-30 | r256p/chance_C.csv | 20 | 0.536 ± 0.042 |
| 31-50 | r256s/x3/chance_C.csv | 20 | 0.568 ± 0.053 |
| **pooled** | | **47** | **0.559 ± 0.031** |

FU7's "control"-label values for seeds 4-10 (FU20 item 1) are not used.

**Reading (unchanged).**
- The difference is mean flood skill at 512³ (over the finite skills of the 40) minus 0.559, with
  SE = √(SE_512² + 0.031²).
- "resolution-consistent at 0.15" if |difference| + 2 SE <= 0.15; otherwise "not consistent", with the difference.
- Scored only when all 40 seeds are complete; otherwise it is not scored.

**Output list: the full registered list, for every seed 101-140, including 101.** A reduced list does not apply,
for three reasons:
- **The density dumps cannot be cut.** flood_symm --density-dumps starts its flood at the first dump with a broken site
  (DensityDumps.first_broken) and interpolates linearly between consecutive dumps. A later first dump would miss early
  breaking (it warns when sites are already broken at the first grid), and a wider spacing changes the interpolated eps.
  Either changes the flood map, so the minimum is the registered list itself: from a = 0.6, every 4 PM steps, through
  the scored epoch.
- **The field outputs cannot be cut** without changing the trajectory or the code. symm saves fields at every --outs
  epoch, and changing --outs changes the field trajectory (FU20 item 3).
- **The flood checkpoints** are small (MB) and are kept for resume.
- Estimated disk per 512³ landscape:
  - fields: 4 × (128 MB chi + 512 MB eps) = 2.5 GB;
  - dumps: about 11-12 × 512 MB = 5.5-6 GB;
  - flood cache: about 0.5 GB;
  - about **9 GB in all**, measured on seed 101 (driver du).
- So the 40 seeds need about 360 GB, against 468 GB free (01:30 UTC) with the 150 GB guard. Either space is freed, or
  an output-only symm flag that saves fields at the scored epoch only (with a byte-identity test; saves about
  2 GB/landscape) is approved by Eli. Until then, the driver's free-disk guard stops new seeds.

**Timing (seed 101 first, as Eli wrote).**
- scripts/fu24_c512.sh LASTSTART 16 5 101 runs glin, then symm with 16 threads, then flood with 5 workers, then chance
  for seed 101.
- Every step goes through python/walls/meter.py: wall time and the step's own peak RSS (maxrss of its process tree).
  The pod-wide cgroup peak is not used, because item 2 shares the pod.
- The disk before and after, and the landscape's du, are logged.
- The measured cost is reported before any other item 3 seed starts.

**Plan for seeds 102-140 on extra pods.**
- With measured cost T (h) and peak memory M (GB) per landscape, each 80-thread pod runs k = min(floor(80/16),
  floor(170/M)) landscapes at a time, with symm at 16 threads and floods at 5 workers.
- The 39 seeds need ceil(39/k) rounds of T h, split over P pods, so P is chosen with ceil(39/(k P)) × T <= the pods'
  window minus 1 h.
- Each pod gets a fixed, disjoint list of seeds, given as fu24_c512.sh arguments before launch, so no seed runs twice.
- The driver is resumable per step, so a pod that stops leaves its finished steps.
- Expected from the scaling estimate (symm about 1.5-2.5 h; flood about 2-6 h; up to about 60 GB): T ≈ 4-7 h and
  k ≈ 2-3, so about 5-8 pods for one 12 h window. This is replaced by the measured numbers.

## Scheduling on the first pod (item 2 together with item 3's seed 101)

- **Item 2:** 30 single-thread processes, about 2-4 GB each, so about 60-120 GB in all.
- **Seed 101:** symm with 16 threads (estimated 15-25 GB), then flood with 5 workers (estimated 40-60 GB).
- So at most 46 threads and about 145 GB during item 2.
- Item 2 is expected to finish before seed 101's flood starts. The flood then has the pod's memory to itself.

## Item 1b (replaces the empty item 1), written by the items 1-2 worker, 2026-12-20 04:05 UTC, before any item 1b run

Item 1 stays recorded as "item 1 empty: no saved mode maps" (b074176). Item 1b replaces it.

### Eli's text (verbatim)

> PAPER 2, FU24 item 1b (replaces the empty item 1). Register in PREDICTIONS_24.md before any run. No extras.
>
> Step 0: commit the pods' run11.py (512-mode cap) and any scorer that exists only on the shared home,
> unchanged, with sha256 and source path.
>
> Step 1 (gate): add an option to part B that saves the full-coverage mode label map. Output-only.
> Test: on A seed 31, every column of the part B table is identical with and without the option
> (fixed start vector in both). No science run before this passes.
>
> Step 2: rerun part B with the option on the saved fields of S, C, A, L (seeds 31-50) and A, L (seeds 51-70)
> and A3s (seeds 71-90), wherever fields exist; list what exists first. Fixed start vector. Report the new
> purity-skill differences beside the committed ones; they may differ by solver-start noise.
>
> Step 3: for flood and mode on the same scored sites, per landscape:
>  (a) number of predicted labels and of measured sign domains (>= 8 sites);
>  (b) adjusted Rand index against the measured domains, its chance value from the same 200 offsets, and
>      ARI skill = (ARI - chance)/(1 - chance).
> Reading per setting and seed set: "advantage holds" if mode - flood in ARI skill is > 0 and >= 2 SE (paired);
> "advantage is splitting" if it is not while the purity-skill difference on the same landscapes is.
> Registered expectation: holds in A, L and A3s; not positive in S and C.
> Report every case, and the label counts, whatever the reading.

### Step 0 (done, run-free): bda8819

p2-kibble-zurek/pod_copies/ holds the five shared-home files that were in no git history, copied byte for byte. Each is
listed with its sha256, source path and mtime in pod_copies/README.md:
- the pods' run11.py, with the LOBPCG cap of 512 (~/runs_p2/pm256i/repo; X3), sha256 c5e6dcbd...;
- the FU22 and FU23/24 run11.py copies (~/runs_p2/pm256y/repo, ~/runs_p2/pm256z/repo), sha256 5a9d18b4... and 33bc19eb...;
- two pod-only scripts: pm_recipe256l_D.sh and run11_pod.sh.

No other scorer exists only on the shared home. Every other python file of the three copies is a blob already in git.

### Code

- **Where it runs:** ~/runs_p2/pm256z/repo, the FU23 code. That is the pods' run11.py with the 512 cap, plus the lattice factor,
  plus the fixed start vector (v0 = default_rng(0)); sha256 33bc19eb....
- **run12.part_b** has a new option, KZ_SAVE_MODE=<dir> (65d38ee). It saves part B's full-coverage map ("grown") to
  <dir>/mode_<setting>_l<seed>_z<z>.npy and changes nothing else. With the variable unset, part B is unchanged.
- **Step 3:** score24.py 1b SET SEED OUT MODEFILE (65d38ee). Driver: scripts/fu24_1b.sh LASTSTART B_PROCS S3_PROCS
  (517016e).
- Step 3's definitions are **exactly item 2's** (the same functions in score24.py). The only difference is the
  predictor pair, (flood, mode) instead of (flood, baseline):
  - measured domains: face-connected, periodic, same-sign settled regions, >= 8 sites;
  - scored sites: dm & settled & in a measured domain & flood > 0 & mode > 0;
  - ARI against the measured-domain labels on those sites;
  - chance: the mean ARI over the same 200 periodic rolls of the predicted map. These are chance_baseline's offsets,
    seeded from crc32("label,seed,z") with the label of the committed chance CSV; a rolled-in label 0 is its own
    cluster.
  - ARI skill = (ARI - chance) / (1 - chance).
  - Purity skill: part B's full-coverage skill (run12.skill_on on site set dm).

### Step 1 (gate)

**Run.** Part B (run16.py, X3 A seed 31, ~/runs_p2/pm256s/x3/A) twice with the FU23 code (fixed v0 in both): once without
KZ_SAVE_MODE and once with it.

**Marks** (both must hold):
1. **Every column of the two part B rows is identical, except t_s.** t_s is the wall time, which cannot repeat. This is
   the only exception, as in FU23 test 1.
2. **The saved map is the scored map** (an added check; stricter reading). Re-scoring it with run12.skill_on on the
   same sites and offsets gives exactly the row's full_mode_skill.

If the gate fails, no step 2 or step 3 run starts, and item 1b is reported as failed at step 1.

### Step 2

**Inventory** (ls/stat, 01:30 UTC; listed again in the summary at launch). Fields (eps and chi at the scored z),
density dumps and flood maps exist for all 140 landscapes:

| set | seeds | runs |
|---|---|---|
| S | 31-50 | ~/runs_p2/pm256s/x3/S |
| C | 31-50 | ~/runs_p2/pm256s/x3/C |
| A | 31-50 | ~/runs_p2/pm256s/x3/A |
| L | 31-50 | ~/runs_p2/pm256s/x3/L |
| A | 51-70 | ~/runs_p2/pm256y/A |
| L | 51-70 | ~/runs_p2/pm256y/L |
| A3s | 71-90 | ~/runs_p2/pm256z/A3s |

**Runs.**
- Part B with KZ_SAVE_MODE on each landscape, with the fixed v0, using the same runners that made the committed rows:
  - run16.py for S, C, A, L (31-50), with the x3 paths;
  - run22.py for A, L (51-70);
  - run23.py for A3s (71-90), at z -0.17.
- Maps go to ~/runs_p2/pm24mode/<set> (64 MB each, about 9 GB in all); rows go to r256aa/item1b/b/<set>.

**Reported, per landscape and per set** (mean ± SE, n):
- the new purity-skill difference, full_mode_skill - full_flood_skill;
- beside it, the committed one (r256s/x3/b_*, r256y/b_*, r256z/b_A3s_*);
- and new - committed, paired.

The new and committed values can differ by solver-start noise: the committed rows of S, C, A, L and A, L used ARPACK's
random start. A3s's committed rows were already made with the fixed v0, so they are expected to match exactly. The
flood columns are expected to match exactly everywhere.

### Step 3 and the readings

**Per landscape** (every case reported):
- (a) the number of distinct predicted labels of flood and of mode on the scored sites, the number of measured sign
  domains on the scored sites, and the number in the whole box;
- (b) for flood and for mode: ARI, chance ARI and ARI skill.

**Per set** (7 sets: S, C, A and L 31-50; A and L 51-70; A3s 71-90; never pooled), paired over landscapes with both
values finite, at least 3 pairs:

| verdict | condition |
|---|---|
| "advantage holds" | mode - flood in ARI skill is > 0 and >= 2 SE |
| "advantage is splitting" | not, while mode - flood in purity skill (step 2's new part B values on the same landscapes) is > 0 and >= 2 SE |
| "no advantage" | both fail |

- The registered expectation (holds in A, L and A3s; not positive in S and C) is compared with A's and L's two sets
  separately.
- Every case is reported, with the label counts, whatever the reading.

### Estimates (pod pod43, shared with item 2 and item 3's seed 101)

- Step 1: about 3-5 min (2 part B runs in parallel, 4 LOBPCG threads each).
- Step 2: 70-230 s per landscape (FU22 and FU23 part B), 8 at a time with 4 threads each (32 threads): **about 45 min**
  for 140.
- Step 3: 2 predictors × 201 ARIs on 5-8 million sites, about 5-7 min per landscape, at 16 single-thread processes:
  **about 55 min**.
- Disk: about 9 GB of mode maps.

## Item 3 amendment (2026-12-20, 06:58 UTC): output-only symm --saveat for seeds 102-140, before any run with it

**Why.** Eli approved this at about 06:25 UTC, instead of lowering the 150 GB guard or freeing disk by hand. Seed 101's
measured disk was 10.2 GB per 512³ landscape (fields 2.9 GB, dumps 7.3 GB). 39 more would need about 400 GB, against
453 GB free with the 150 GB guard.

**The option.**
- `symm --saveat Z1,..`, with --save, writes the chi/eps fields only at the listed output redshifts. Source: pm-gravity
  19c5d5b (rust/kz3d/src/bin/symm.rs).
- symm still integrates through the full --outs list (0.25, 0.1, 0, -0.013), so the trajectory, the timestep sequence,
  the CSV and the density dumps are unchanged. Only the field writes at z 0.25, 0.1 and 0 are skipped.
- Unset, it behaves as before. It refuses a --saveat value that is not in --outs.

**Binary.** ~/runs_p2/cr24/symm_saveat, sha256 4e91fb46b4437d74fea21228e049db2ae225195371f0a32c3fed223df885be0f.
- Built from 19c5d5b by scripts/fu24_build_symm.sh with the aarch64 toolchain (~/runs_p2/p3/rustup).
- 19c5d5b includes the merged fifth-force option (d16fe4c), off by default; gate (d) covers it.
- ~/runs_p2/cr7/symm_dump (sha256 e7fc24e3772a27dca5bb8a1617387f30a0d76267c98715755cdb200e66462fad), used by seed 101 and every
  earlier run, is unchanged.

**Gate: PASS** (scripts/fu24_saveat_gate.sh; log r256aa/item3/saveat_gate/compare.txt, cc33a5b).
- The case: n = np = 128, box 64 (dx = 0.5 = L_C/2), L_C 1, R_s 1, z_star -0.3, C's flags and --outs, glin seed 4.
- Three runs: old = ~/runs_p2/cr7/symm_dump; new0 = the new binary without the option; newS = the new binary with --saveat
  -0.013.

| check | result |
|---|---|
| (a) scored-epoch chi and eps, old vs newS | byte-identical (2/2). newS wrote only those 2 field files. |
| (b) density dumps, old vs newS | 12/12 files byte-identical, including dumps.txt |
| (c) flood_symm mode A at z -0.013, old vs newS | flood map (cache .npy) byte-identical; flood CSV identical in every column except flood_s, the wall time |
| chance (200 shifts, KZ_N=128), old vs newS | rows byte-identical |
| symm CSV, old vs newS | identical |
| (d) new0 vs old, every output | CSV identical; 8/8 field files and every dump byte-identical |

Caveat: this landscape has a single condensed sign at z -0.013 (purity 1, skill undefined). So the chance check is
trivial here; the flood-map identity is the decisive check.

Flood and chance need nothing from the skipped epochs:
- flood_symm reads fields only at its --outs (here -0.013) and steps on the density dumps;
- chance_baseline reads eps/chi only at its zs (-0.013).

**Per-seed disk with --saveat** (from seed 101's files): dumps 7.42 GB + scored fields 0.77 GB + cache and checkpoints
about 0.03 GB = **about 8.2 GB**.
- 39 seeds need about 320 GB, against 452 GB free (06:55 UTC).
- The guard is checked at each step's start, so it allows starts down to 150 GB free, with seeds in flight. That is
  about 302-350 GB usable.
- So it **should fit, but only just**. If other users fill the shared home, the guard stops the last seeds, and item 3
  is then not scored (n 40 incomplete).

**Seeds.**
- Seeds 102-140 use ~/runs_p2/cr24/symm_saveat --saveat -0.013, through scripts/fu24_c512s.sh (0d9b5f7; sha256
  5968a39350d8b7c75e2dec99ee3ec9ccb05176f03f02e573e978314fbb87030a).
- That driver is fu24_c512.sh with only the binary and the --saveat flag changed. All other flags, the flood (5 workers)
  and the chance (KZ_N=512, label C512) are unchanged.
- Seed 101 is kept as it ran: full outputs, ~/runs_p2/cr7/symm_dump. By gate (a)-(c), its scored-epoch fields, dumps and flood
  map are what the new binary would give.

**Pod plan** (set by the coordinator so that every seed ends before these pods' 12 h mark, about 15:57 UTC).
LASTSTART 2026-12-20T14:27:00Z; 150 GB guard unchanged. Each driver instance has a fixed, disjoint seed list; no seed is
in two lists.
- **pod43: seeds 102-119.** 6 instances at a time, symm at 13 threads (78 threads), flood at 5 workers. Instance i
  (i = 0-5) takes seeds 102+i, 108+i and 114+i.
  - That is 3 rounds of about 2.3 h (measured on seed 101), so it ends about 7 h after launch: about 14:05 if launched
    about 07:05.
- **The 5 paper 3 pods: seeds 120-140** (21 seeds), one seed per instance, one round of about 2.3 h:
  - pod03: 120-124 (5); pod11: 125-128; pod18: 129-132; pod23: 133-136; pod31: 137-140 (4 each).
  - At most 5 × 13 = 65 threads and about 5 × 28 = 140 GB per pod.
  - **Only after the coordinator confirms paper 3 Round 6 has finished on each pod** (expected about 10:45 UTC); ends
    about 13:15.
- **Item 3 reading** as registered: only on all 40 (101-140), against the 256³ pooled 0.559 ± 0.031 (n 47).

## Item 3 deviation 1 (2026-12-20, about 10:00 UTC): seed-to-pod reassignment, before any seed 114+ starts

This is logistics only. No seed is cut. The 14:27 last-start rule, the scores, the readings and the requirement of n = 40 for scoring are all unchanged.

- **Measured.** Round 1 (102-107, 6 at once on pod43, 13 threads each) took a mean of about 9660 s of symm (2.68 h), against 1.65 h for seed 101. So not all of 101-140 can finish before the 14:27 last start today. Item 3 stays "not scored" today, as registered.
- **pod43.** Seeds 102-107 and 108-113 run there in full. Seeds 114-119 do not run on pod43. The coordinator kills each driver's top-level bash, which is that instance's process only, after its second seed's symm has started. The running symm is left alive. Once each 108+i symm has written its scored row, the coordinator relaunches `fu24_c512s.sh 2026-12-20T14:27:00Z 13 5 <108+i>` for that seed's flood and chance. That relaunch skips the steps already done. Any step refused by the 14:27 guard is reported as skipped.
- **Paper 3 pods.** These start after Round 6 finishes on each pod, at about 11:30, with 3 seeds per pod at 13 threads each, in seed order: pod03 114-116, pod11 117-119, pod18 120-122, pod23 123-125, pod31 126-128. This replaces the fb26148 assignment of 120-140.
- **Deferred.** Seeds 129-140 wait for a later pod window, with the same binary (sha256 4e91fb46...), the same driver (sha256 5968a393...) and the same rules.

## Item 3 deviation 2 (2026-12-20, about 10:00 UTC): paper 3 pods free at about 10:27, so 6 seeds per pod, before any seed 114+ starts

This replaces deviation 1's assignment for the paper 3 pods. It is logistics only. No seed is cut. The 14:27 last-start rule, the scores, the readings and n = 40 are unchanged.

- **Why.** Paper 3 Round 6 ends on the pods at 10:15-10:27 UTC (STAGE6/7 worker), about an hour earlier than deviation 1 assumed.
- **Timing.** The measured round of 6 at once at 13 threads each on pod43 was 2.68 h of symm, with 6 concurrent floods at 83/185 GB. On the same pod spec, a 10:30 start gives symm ending about 13:15, before the 14:27 last start, and flood and chance by about 14:15. The pods' 12 h mark is about 15:57.
- **Assignment.** Each pod gets 6 or 5 separate instances, `fu24_c512s.sh 2026-12-20T14:27:00Z 13 5 <seed>`, launched once no Round 6 process is left on that pod. pod03 gets 114-119; pod11 120-125; pod18 126-130; pod23 131-135; pod31 136-140. That is 27 seeds.
- **pod43.** As in deviation 1: 102-113, with the third seeds stopped by fu24_stop3.sh (7d2b42d), and the flood and chance relaunched per seed for 108-113.
- **Disk.** 27 × 7.4 GB ≈ 200 GB, against 401 GB free at 09:41. The driver's disk guard is unchanged.
- **Outcome.** If every step starts before 14:27, all 40 seeds complete today and item 3 is scored as registered. Any step the guard refuses is reported as skipped, and item 3 then stays "not scored".

## Item 3 deviation 3 (2026-12-20, about 10:50 UTC): seeds 114-119 held for a later window because of disk, before they start

Deviation 2's disk line was wrong. It counted the 27 paper 3 pod seeds but not pod43's round 2 (108-113), and it left out the 150 GB guard. Corrected: there were 385 GB free at 10:44. The 27 seeds in flight (108-113 and 120-140) still have about 220 GB to write, so about 165 GB would be free when the floods start at about 13:00-13:20. Adding 114-119 (about 49 GB) gives about 115 GB, below the driver's 150 GB guard, which would refuse every flood after that point on every pod.

- **Seeds 114-119 do not start today.** pod03 stays idle for item 3. They wait for a later window with the same binary, driver and rules. The pod43 third-seed kills (fu24_stop3.sh) go ahead as before.
- **Unchanged.** The guard (150 GB), the 14:27 last start, the scores and n = 40. No data is deleted to make room.
- **Outcome today.** At most 34 of the 40 seeds complete (101-113 and 120-140), so item 3 stays "not scored" today, as registered.
