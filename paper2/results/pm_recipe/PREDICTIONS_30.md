<!-- Redacted copy: machine names, IP addresses and home paths replaced (4 lines). sha256 of the original: a606322ede7934472d27236f1e5190dfe6c37153af1a9caa96a8d0066ec5ec7b -->
# FU30 registration (paper 2; exploratory, NO readings): block-definition sensitivity on existing kept data

Written and pushed before any FU30 run (2026-12-22, about 15:25 UTC). The text follows the coordinator's item 2. No
readings, no thresholds and no holds/fails. Only tables.

**Data.** Existing kept data only. No new runs, no new maps.
- Seeds 31-33, S/C/A/L (12 landscapes):
  - FU27 ~/runs_p2/pm27/kept;
  - the X3 flood caches (md5-checked as PREDICTIONS_27);
  - the existing ~/runs_p2/pm24mode mode maps. All 12 exist (S, C, A, L × 31-33; Part E used them), so **no setting is
    flood-only**.
- Seeds 301-304 and 307-312, S/C/A/L (40 landscapes): ~/runs_p2/pm28/kept, with flood and mode from maps/ (sha256-checked
  against r256ae/C/manifest_maps_*.txt). All 40 are gate-passed (REPORT_SAT2 and REPORT_SUN2).
- In total: 52 landscapes.

**Statistic.** Per landscape, variant and predictor (flood, mode):
- the ARI skill against blocks, where a block is the set of eligible sites with identical sign vectors over the variant's
  runs;
- sites: eligible with P > 0;
- chance: the mean ARI over the same 200 offsets (np.roll), crc32("<setting>,<seed>,<z>"), mc = ceil(8 L_C/dx), with
  undefined offsets left out and counted.
  - For seeds 31-33 this key is byte-identical to analysis28e's CSV-row key (checked in the test).
- skill = (ARI - chance)/(1 - chance).
- Also printed: eligible sites, block counts and the largest-1/3/10 shares.
- Purity is computed by pred_scores and stored, with no reading.

**Variants.**
- (a) All 32 runs, eligible = settled in >= **24**, **28** or **32** of 32 runs (t24, t28, t32). These thresholds apply to
  the full 32 runs only.
- (b) Run subsets: **runs 0-15 only** (r0_15) and **runs 16-31 only** (r16_31).
  - The block is defined by identical **16-run** sign vectors over those runs.
  - Eligibility is **scaled to the same fraction as 28/32**: settled in **>= 14 of those 16 runs**. 14/16 = 28/32 = 7/8,
    and no other fraction is used.
- Note: t28 equals the FU28/FU29/Part E definition. It is printed beside those committed values as a consistency check
  (same inputs, same code). This is not a reading.

**Code.**
- analysis30.py (new) imports analysis28e (blocks, shares, pred_scores), analysis28c (the manifests path) and analysis27
  (load, LINE) unchanged. Its loaders repeat analysis28e's and analysis28c's input steps.
- test_analysis30.py (new) checks four things on synthetic data:
  - the variants pick the right runs and sites;
  - t28 reproduces analysis28e's own blocks and pred_scores;
  - the seed 31-33 chance key equals the CSV-row key.
- Driver: scripts/fu30_run.sh, 16 lanes on POD 1 (pod06), detached.
- No existing scoring file changes.

**Sizing.**
- Part E took 331-423 s per landscape for 4 predictors × 1 definition (12 in parallel).
- FU30 is 2 predictors × 5 definitions, so about 1000-1300 s per landscape. 52 landscapes at 16 lanes is 4 waves, so
  about 70-100 min.
- Memory: about 4-5 GB per job, so about 80 GB at 16 lanes, out of 185 GB.
- Disk: writes < 5 MB (JSON), so the 100 GB guard does not apply (390G free at 15:15).
- Last start: 2026-12-23T02:00:00Z (finish by 02:53).
- If time runs out, whole landscapes beyond the last start are recorded "not run". Nothing is cut within a landscape.

**Report** (REPORT_MON2.md):
- per-landscape tables;
- per setting and seed group (31-33 n 3; 301-312 n 10), mean ± SE with n of the flood and mode skill for each variant;
- the t28 consistency check;
- free space at start and end.
