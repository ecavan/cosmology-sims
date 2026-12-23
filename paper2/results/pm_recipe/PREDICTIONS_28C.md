<!-- Redacted copy: machine names, IP addresses and home paths replaced (7 lines). sha256 of the original: 8bd36dddf064859aba63e3c3b07b1fdcc57aa393b1f95873a16c32e374eea400 -->
# FU28 confirmatory registration (paper 2): blocks on Part C seeds 301-304

Written and pushed before anything on seeds 301-306 is scored (2026-12-22, about 01:05 UTC). The text comes from Eli's
ruling (via the coordinator) after the Part E review (5d87d1e). Where it is ambiguous, the stricter reading is applied.

**Data.**
- Part C seeds **301-304** for S, C, A and L: 16 landscapes, each with 32/32 noise runs and all four maps.
- **Gate-passed landscapes only.** The gate is the two identical reruns: noise-0 CSV == map run CSV (cmp). It was checked
  before this registration, on the CSV files only: **16/16 PASS**. Each landscape's result is in the report.
- Seeds 305-306 are **NOT RUN** (incomplete when the disk guard stopped new starts at 00:16 UTC). Their partial files are
  not opened. They are listed by ls/du only.

**Code.**
- analysis28e.py is **unchanged** (sha256 82015999fd586883...). It is imported by analysis28c.py, which only routes
  the inputs (new file). Every input-side difference from Part E is listed here:
  1. sign/settled come from ~/runs_p2/pm28/kept/<s>/l<l> instead of ~/runs_p2/pm27/kept.
  2. The flood, mode, B1 and B2 maps come from ~/runs_p2/pm28/kept/<s>/l<l>/maps.
     - Each map's sha256 is checked against the Part C maps manifests (r256ae/C/manifest_maps_*.txt). This replaces the
       md5 table of the X3 flood maps, which has no entries for these seeds.
     - B1 and B2 are **loaded**, not recomputed. They are score24.b1/b2 of the map run's scored-epoch eps, saved by
       fu28c_driver.sh, because that eps was scratch (removed). Part E computed the same functions from the X3 eps.
  3. Chance seed: crc32("<setting>,<seed>,<z>"), with the setting's label (S, C, A, L), its scored z string (0.1, -0.013,
     -0.117, -0.2) and the new seed. Part E read the same three fields from the X3 chance CSV row; none exists for these
     seeds.
- Flagged for Eli: items 2 (B1/B2 loaded) and 3 (chance key not read from a CSV) go beyond "input paths" in the
  narrowest sense. The scoring code itself is unchanged. If Eli rules that this breaks the condition, the readings
  below are void.

**Statistic.**
- Per landscape and predictor (flood, mode, B1, B2): **ARI skill** against the exact blocks. The blocks are the sites
  settled in >= 28/32 runs with identical 32-run sign vectors; the sites used are eligible sites with P > 0.
- Chance is the mean ARI over the 200 offsets (np.roll; undefined offsets left out, and counted).
- skill = (ARI - chance)/(1 - chance).
- **Purity is printed, with no reading**: it is biased by label count.
- Also printed: block counts, and the merged counts (single linkage at <= 1 differing run).
- SE = sample SD (ddof 1)/sqrt(n).

**Readings** (each "holds" or "fails"; analysis28c.readings):
- **C1** "flood predicts blocks (S, C, A)": flood ARI skill >= 0.30 in all 12 S/C/A landscapes.
- **C2** "flood beats baselines": flood ARI skill > B1's and > B2's in all 16.
- **C3** "flood beats mode at S, C, A": flood > mode in >= 10 of 12, AND the mean paired difference (flood - mode) > 2 SE
  (n 12).
- **C4** "mode beats flood at L": mode > flood in 4 of 4, AND the mean paired difference (mode - flood) > 2 SE (n 4). A
  sign test at n 4 cannot go below p = 0.0625.
- **C5** "flood keeps skill at L": flood ARI skill >= 0.10 in 4 of 4.
- If a mode map is missing, C3/C4 use the rest and state n. All 16 mode maps exist at registration.

**Report** (REPORT_SAT2.md, with the Part E tables and the Part C inventory):
- the per-landscape table;
- per-setting mean ± SE (n 4) of each predictor's ARI skill;
- block counts and merged counts.

**Run.** On pod40, detached: scripts/fu28c_score.sh, 16 jobs. Output r256ae/C28 (JSON, a few kB each). Each job reads
about 0.9 GB and writes < 1 MB, so the 100 GB guard does not apply (ruling: > 1 GB writes only).
- Hard budget: nothing starts that cannot end by 03:07 UTC. Part E took 7 min for 12 jobs.

**Independent check (Eli's item 2).**
- The local session's code, commit eb99fc6, files unmodified (block_check.py sha256 a260b9ee...): block_check.py
  --selftest, verify and C, on FU27 ~/runs_p2/pm27/kept/C/l31.
- It runs on pod40 from a git archive of eb99fc6 in ~/runs_p2/pm28chk.
- Its style.RUNS (~/runs_p2/p2figs/runs) does not exist on the pod. It is supplied as a symlink ~/runs_p2/p2figs/runs ->
  ~/runs_p2/pm256s/x3/C/runs (X3 C runs; the tag folder lc1_rs1_box128_l31 is the one its SETS names). This is a new link
  only, with no file changed.
- Its output is pushed as is. It is not compared with this session's numbers.
