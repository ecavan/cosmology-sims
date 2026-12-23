<!-- Redacted copy: machine names, IP addresses and home paths replaced (22 lines). sha256 of the original: 159f2928da408d6522d8277dfd1c473555aedf752c068ee4baadd156049996df -->
# Pre-registered rules for follow-up 25 (paper 2, two pods): finish FU24 item 3, and a boundary score

Written and pushed before any run of this follow-up (2026-12-20, about 16:50 UTC). Eli's text below is the source;
where it is ambiguous the stricter reading is applied and recorded here. No rule is changed after data is seen. No
extras. Nothing deleted (no rm or mv in any script; large outputs on Lustre outside git). Cuts are whole items, never
seeds: item 1 is cut first, and item 2 is never cut.

- **Pods** (paper 2 only; paper 3's pod32, pod34 and pod45 are not used):
  - pod27: item 2, then item 1's seed 109 flood resume and the 13 chance steps;
  - pod14: item 1's seeds 114-119.
  - Pod start was about 16:40 UTC; the 12 h mark is about 04:40 UTC 2026-12-21. **No new step starts after
    2026-12-21T03:10:00Z** (10.5 h). Everything is pushed by 04:10.
- **Code:** cosmology-sims 2.1.4 (~/runs_p2/venv-kz). The FU23/24 python copy is ~/runs_p2/pm256z/repo (run11 md5 9eeded4a...,
  sha256 33bc19eb..., committed in bda8819 as pod_copies/pm256z).
  - symm: ~/runs_p2/cr24/symm_saveat (sha256 4e91fb46...) for seeds 102-140, as the FU24 amendment fb26148.
- **Numbers:** mean ± SE (SE = sd/√n, ddof 1) with n; nulls are stated plainly.
- **Outputs:** small files in results/pm_recipe/r256ab; SUMMARY_256ab.md in stages; REPORT_WED.md at the end.

## Eli's text (verbatim)

> PAPER 2, FOLLOW-UP 25 (cosmology-research, pm-gravity; PREDICTIONS_25.md)
> Step 0: confirm the pods' run11.py (512-mode cap, md5 9eeded4a...; was at ~/runs_p2/pm256i/repo and ~/runs_p2/pm256z/repo) is
> committed unchanged with its sha256 and path. If not, do it first and report.
> Item 1: finish FU24 item 3 exactly as registered (seeds 114-119, 109's flood from its checkpoint, the 13 chance
> steps). Disk guard 100 GB for this window. Score as registered. Beside it, no mark: ARI skill at 512^3 against C
> seeds 31-50 at 256^3.
> Item 2: boundary score, on saved maps only (flood, mode, B1, B2; the 7 sets of n 20, plus the 512^3 set). Per
> landscape: take every pair of measured sign domains (>= 8 settled sites) that are neighbours. Fix the neighbour rule
> in the registration before running; default: their sites lie within 2 lattice sites, or are joined by a path through
> broken sites of at most 8 steps. For each pair record: signs equal or opposite, and whether the predictor gives the
> two domains the same majority label or different ones.
> Score = balanced accuracy (mean of: share of opposite-sign pairs given different labels, share of same-sign pairs
> given the same label) minus 0.5, minus its chance value from the same 200 offsets.
> Reading per predictor and set: "discriminates" if the score is > 0 and >= 2 SE; otherwise "does not".
> Report all four predictors in all sets, the pair counts, and both shares separately.
> No expectation is registered for flood or mode; for B1 and B2 the expectation is "does not".
> Cross-check: also score C seed 31 and A seed 31 and print the two shares and the score to 12 digits; the local Mac
> session will compute the same two independently from the registration text.
> Cut order: item 2 is never cut; item 1 is cut first. End with REPORT_WED.md.
> Register each before any of its runs. No extras. Nothing deleted. Cuts are whole items, never seeds.

## Step 0 (done, run-free)

The pods' run11.py is committed unchanged in bda8819 (p2-kibble-zurek/pod_copies/), with sha256 and source path in
pod_copies/README.md:
- **md5 9eeded4a494ac65cdf1c5f889f6fd7c0** is the ~/runs_p2/pm256z/repo copy (512-mode cap, lattice factor, fixed v0):
  pod_copies/pm256z/python/walls/run11.py, sha256 33bc19eb7a1bc1f703731cc9c61356916aeeba6fb064221310c27ceff9a173ff.
- The ~/runs_p2/pm256i/repo copy (512-mode cap only) has a different md5, e2570122497e9acc69e8644bafb79f76:
  pod_copies/pm256i/python/walls/run11.py, sha256 c5e6dcbd131c86cbfcba7bd1f332b6d307ec818ef9c77e96e943a6d1b32bd91f.
- Both shared-home files were re-hashed on pod27 at 16:44 UTC and are unchanged.

## Item 1: finish FU24 item 3 exactly as registered

**State** (FU24 SUMMARY_256aa):
- 21/40 seeds complete.
- 12 have the flood done and the chance skipped: 110-113, 120-122, 124, 125, 127, 133, 134.
- 109's flood was interrupted at the pod stop; its checkpoints are kept, the latest at step 36.
- 114-119 were not started.

**Runs.**
- **The driver:** scripts/fu24_c512s.sh, as registered, with one change: the free-disk guard is **100 GB** for this
  window (Eli), in a copy named fu24_c512s_g100.sh. The last start is the new 2026-12-21T03:10:00Z. Nothing else
  changes: binary, flags, --saveat -0.013, 13 symm threads, 5 flood workers, chance with 200 shifts, KZ_N=512 and
  label C512.
- **114-119** on pod14, 6 instances, one seed each: glin, symm, flood, chance.
- **109** on pod27: the driver finds the latest checkpoint and resumes the flood with flood_symm --resume (as the
  driver does for any interrupted flood), then runs chance.
- **The 13 chance steps** (109 and the 12 above) on pod27. The same driver, one instance per seed, skips glin, symm
  and flood because their outputs exist, and runs only chance.
- **Reading:** as registered in PREDICTIONS_24 item 3, on all 40 seeds 101-140 only.
  - The difference is mean flood skill (512³, finite skills) minus 0.559, with SE = √(SE_512² + 0.031²).
  - "resolution-consistent at 0.15" if |difference| + 2 SE <= 0.15; otherwise "not consistent".
  - If any of the 40 is incomplete at the last start, "not scored".

**Beside it (no mark): ARI skill at 512³ against C seeds 31-50 at 256³.**
- ARI skill as FU24 item 2 (score24): measured domains (definitions as item 2 below); sites = dm & settled & in a
  measured domain & flood > 0; ARI between the flood labels and the measured-domain labels.
- The chance is the mean ARI over the 200 offsets of chance_baseline (label C512 for 512³, the committed CSV label
  "C" for 256³); ARI skill = (ARI - chance) / (1 - chance).
- Computed for all 40 at 512³ and for C 31-50 at 256³ from saved maps, and reported as two means ± SE (n) and their
  difference. No reading.

## Item 2: boundary score (saved maps only)

Every definition below is applied at the landscape's scored z (S 0.1; C -0.013; A -0.117; L -0.2; A3s -0.17; 512³ C
-0.013), on the saved fields of that epoch.

### Inputs
- eps: the saved eps_<tag>_z<z>.f32, as float64.
- chi: the saved chi_<tag>_z<z>.i8 divided by 100.
- Lattice n³: n = 256, or 512 for the 512³ set. Arrays are indexed [z, y, x] as saved, and every neighbourhood is
  periodic.
- **Face neighbours** of a site are the 6 sites at ±1 along one axis, periodic.

### Settled sites, measured sign domains, domain sign (as chance_baseline.parts / flood_symm.measured)
1. **Deep sites:** D = {eps < -0.1}.
2. **Pieces:** the face-connected periodic components of D.
3. **Condensed pieces:** a piece is condensed if Σ chi² over its sites > 0.25 × Σ (-eps) over its sites. The condensed
   region C is the union of condensed pieces.
4. **Settled sites:** S = C ∩ {|chi| > 0.5 × √max(-eps, 0)}.
5. **Site sign:** + if chi >= 0, - if chi < 0.
6. **Measured sign domains:** the face-connected periodic components of S ∩ {chi >= 0} and of S ∩ {chi < 0},
   separately, keeping only those with **at least 8 sites**. Each has the sign of its sites.

### Neighbour rule (fixed here: Eli's default, made exact)
Two different measured sign domains a and b are **neighbours** if (i) or (ii) holds:
- **(i) Within 2 lattice sites:** some site of a and some site of b have periodic lattice (L1, face-step) distance
  <= 2. That is, b meets the set obtained from a by two face dilations, with no condition on the sites in between.
- **(ii) A broken path of at most 8 steps:** there is a face-step path x0, x1, ..., xk with x0 in a and xk in b, k <= 8,
  where every intermediate site x1 ... x(k-1) is a **gap site**: broken (eps < 0) and not in any measured sign domain.
  - Stricter reading: a path through a third domain does not join a and b, so intermediate sites may not lie in any
    measured domain.
  - Computed as: R = a; repeat 7 times, R := R ∪ (face-dilation(R) ∩ G), with G the gap sites; then b is reached if
    face-dilation(R) meets b.
- Pairs are unordered and counted once.
- A pair is **opposite-sign** if the two domain signs differ, **same-sign** otherwise.

### Predictors and their saved maps
- **flood:** the flood_symm mode-A map, the cache file dom_<ft>_A_z<z>.npy, in:
  - <runs>/cache/<tag> for the 7 sets (~/runs_p2/pm256s/x3/{S,C,A,L}/runs, ~/runs_p2/pm256y/{A,L}/runs, ~/runs_p2/pm256z/A3s/runs);
  - ~/runs_p2/pm512c/C/runs/cache/<tag> for 512³.
- **mode:** the FU24 item 1b full-coverage mode maps, ~/runs_p2/pm24mode/<set>/mode_<s>_l<seed>_z<z>.npy, for the 7 sets.
  **No mode map exists at 512³**, so mode is reported "not available" for the 512³ set; nothing is rebuilt.
- **B1:** face-connected periodic components of {eps < -0.1}; label = component index (1, 2, ...).
- **B2:** steepest-descent basins of eps. Every site points to the lowest of itself and its 6 face neighbours (ties to
  the lower flat index, z·n² + y·n + x), and follows the pointers to a fixed point (a local minimum). One label per
  minimum, with no merging. Labels are kept only on broken sites (eps < 0); other sites get 0.
- B1 and B2 are deterministic functions of the saved eps (score24.b1, score24.b2, as FU24 item 2); they are not
  stored.
- Label 0 means unlabelled in every map.

### Majority label of a domain
- For predictor P and domain d: among the sites of d with P > 0, the most frequent P label.
- **Ties go to the smallest label value.**
- If d has **no** site with P > 0, its majority is "none".
- A pair in which either domain's majority is "none" is **excluded** for that predictor; excluded pairs are counted
  and reported.

### Shares, balanced accuracy, score (per landscape and predictor)
Over the included pairs:
- **s_opp** = (opposite-sign pairs whose two majorities differ) / (opposite-sign pairs);
- **s_same** = (same-sign pairs whose two majorities are equal) / (same-sign pairs);
- **BA** = (s_opp + s_same) / 2; **raw** = BA - 0.5.
- If either denominator is 0, the landscape's score is undefined for that predictor, and it is left out of the set
  mean (counted).

**Chance (the same 200 offsets).**
- The offsets are chance_baseline.offsets(n, mc, 200, seed):
  - mc = ceil(8 L_C / dx - 1e-9);
  - seed = zlib.crc32("<label>,<lseed>,<z>") with the label and z of the committed chance CSV row for that landscape,
    as part B and score24. The labels are S, C, A, L, A, L and A3s (the committed CSV labels), and C512 for 512³.
  - offsets draws 3 integers in [mc, n - mc] per offset with numpy default_rng(seed).integers(mc, n - mc + 1, 3).
- For each offset o, the predicted map is rolled periodically: P_o = np.roll(P, o, axis=(0, 1, 2)), i.e.
  P_o[x] = P[x - o].
- The **same domains and the same pair list** are kept. Majorities, the exclusions and s_opp, s_same and BA_o are
  recomputed from P_o.
- **chance** = the mean of (BA_o - 0.5) over the offsets where BA_o is defined. The count of defined offsets is
  reported.
- **Score** = raw - chance.

**Set score.**
- The mean of the per-landscape scores over the landscapes where the score is defined, with SE = sd (ddof 1)/√n.
- **"discriminates"** if mean > 0 and mean >= 2 SE, with n >= 3; otherwise **"does not"**.
- Also reported per set and predictor (mean ± SE, n):
  - s_opp and s_same;
  - raw and chance;
  - the numbers of opposite-sign, same-sign and excluded pairs.

### Sets
- The 7 sets of n 20: S, C, A, L (seeds 31-50); A, L (51-70); A3s (71-90).
- The 512³ set: C at 512³, seeds 101-140. It is scored only when all 40 have flood maps; if not, it is reported
  "not available (item 1 incomplete)". Mode is not available there in any case.
- Never pooled.

### Expectations
None for flood or mode. For B1 and B2: "does not".

### Cross-check (for the independent reimplementation)
- For C seed 31 and A seed 31 (X3 runs), all four predictors.
- Printed to 12 significant digits: s_opp, s_same and the score; also the pair counts and raw and chance.

### Code
- **score25.py** (new; commit named in SUMMARY_256ab before any item 2 run) implements the above, with a unit test
  (test_score25.py) on small synthetic lattices. The test covers:
  - neighbour rules (i) and (ii), including periodic wrap and blocking by a third domain;
  - majority ties;
  - exclusion of "none";
  - s_opp and s_same on a hand-counted case;
  - roll direction.
- It must pass before any run.
- It reuses score24.measured_domains, b1, b2 and maps (FU24), and chance_baseline.parts and offsets.

## Estimates and the 12 h plan

**pod27: item 2.**
- Per 256³ landscape:
  - neighbour pairs: about 200 domains × (7 restricted + 3 plain dilations, about 0.15 s each), about 5 min;
  - majorities for 4 predictors × 201 maps on domain sites only, about 1-2 min;
  - B2 about 1 min.
  - So about 8 min and about 3 GB.
- 140 landscapes at 24 processes: **about 50 min**.
- The 512³ set is 8× the sites, so about 1 h and about 12 GB per landscape. 40 at 8 processes is **about 5 h**,
  starting once item 1's floods are all done (about 22:00), so it ends about 03:00.
- Alongside: 109's flood resume (5 workers, about 1-2 h) and the 13 chance steps (about 90 s each).

**pod14: item 1, seeds 114-119.**
- 6 instances at 13 threads; measured in FU24: symm about 2.7 h, flood 1-2.5 h, chance about 90 s.
- Launched about 17:00, they end about 21:00-22:30.
- Disk: 6 × 8.2 GB ≈ 49 GB, against 164 GB free (16:44 UTC), with the 100 GB guard.

**Cut order:** if time runs short, item 1 is cut first (whole). Item 2's 7 sets are never cut; its 512³ set exists
only if item 1 completes.

## Correction note (2026-12-20, about 21:10 UTC; FU25 follow-up B). The registered text above is not edited

The registration says "cosmology-sims 2.1.4 (~/runs_p2/venv-kz)". **cosmology-sims is not on this code path.** Nothing in
items 1-2 imports it, and `pip show cosmology-sims` in ~/runs_p2/venv-kz finds no package. ~/runs_p2/venv-kz is only the Python
interpreter: Python 3.11.18, numpy 2.4.6, scipy 1.17.1.

**The code that ran:** repo ecavan/cosmology-research, branch pm-gravity.
- Python, from the pod copy ~/runs_p2/pm256z/repo/p2-kibble-zurek/python (md5 as run, from r256ab/code_md5_*.txt and
  re-hashed on pod27):

| file | md5 |
|---|---|
| walls/score25.py | 6e1667d3ec884caae0ef643d26197437 (committed ff6cdc1) |
| walls/test_score25.py | 7b6fdd57af9437233c27febf89f5ff0f (ff6cdc1) |
| walls/score24.py | 0292adc87f1aa9a1f12abf85eb920893 (65d38ee) |
| walls/run12.py | 1eedd5817c215c746ea30e1a6b89d7bb (65d38ee, with KZ_SAVE_MODE) |
| walls/run11.py | 9eeded4a494ac65cdf1c5f889f6fd7c0 (pod_copies/pm256z, bda8819) |
| walls/chance_baseline.py | 897148161da27436e2208935141178cb (545af46, KZ_N) |
| flood/flood_symm.py | 54cd014dfa9d6f95c4f014f4aeeba0e3 |
| flood/common.py | 1a6b9d338ff04772a8c732a1492ed981 |

- Item 1's simulation steps: symm ~/runs_p2/cr24/symm_saveat (sha256 4e91fb46b4437d74fea21228e049db2ae225195371f0a32c3fed223df885be0f,
  built from 19c5d5b), through scripts/fu24_c512s_g100.sh (65a3cb9). Python as above.
