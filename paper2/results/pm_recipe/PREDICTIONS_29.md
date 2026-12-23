<!-- Redacted copy: machine names, IP addresses and home paths replaced (4 lines). sha256 of the original: 0ea4c7ef4c227aa704a2533c0c3d2a7f8e2c7d53c7cdd8e17e9d28882188f044 -->
# FU29 registration (paper 2): fresh seeds 307-312, Part C procedure, and the C1-C5 confirmatory readings on them

Written and pushed before any FU29 run and before any scoring (2026-12-22, about 03:15 UTC). The text follows Eli's
rulings via the coordinator: FU28C's readings stand; analysis28c.py is input routing only; and the FU29 readings rulings
(a)-(c).

## Runs (exactly the Part C procedure, PREDICTIONS_28.md)

**Landscapes.** S, C, A and L with the X3 lines, seeds **307-312**: 24 landscapes. They are never pooled into a reading
with earlier seeds.

**Pods and dealing.** Three pods, all ending ~14:53 UTC:
- pod19 = POD 3: seeds 307, 310;
- -pod26 = POD 4: seeds 308, 311;
- -pod36 = POD 5: seeds 309, 312.

The landscapes are listed setting-major and dealt round-robin. Each pod works seed by seed in ascending order, so 310,
311 and 312 come last.

**Driver.** scripts/fu29_driver.sh, a copy of fu28c_driver.sh (a8b6335e). Its diff from that file is only:
- the header comment;
- the seed list (307-312);
- the dealing over 3 pods (POD ids 3-5);
- its own name in the code-sha256 log.

Everything else is the same as Part C:
- glin by make_density.py;
- the map run (noise 0, --dumpdens, --saveat);
- flood (mode A, empty --fields), with the modemap26.py map behind its gate;
- B1/B2 by score24;
- 32 noise runs with fu27_post.py;
- the gate (noise-0 CSV == map-run CSV, cmp);
- the scratch and glin cleanup by full path.

Outputs go to ~/runs_p2/pm28/kept/<s>/l<l> and r256ae/C/*_<POD>.txt, so that analysis28c.py runs **unchanged**. The pod ids 3-5
keep every file distinct from Part C's 1-2.

**Lanes.** 26 noise + 2 map per pod, as in Part C.

**Disk.**
- Launch only with >= 150 GB free, after the approved deletion (results/pm_recipe/deletions/2026-12-22).
- The 100 GB guard stays for every start.
- Kept data is about 0.87 GB per landscape, about 21 GB for 24.

**Time and cut rule.**
- Nothing may start that cannot finish by 14:33 UTC. The longest Part C/FU27 noise run was 4262 s, so
  **LASTSTART = 2026-12-22T13:15:00Z**.
- Sizing: Part C ran one seed (4 settings × 32 runs + maps) in about 3.2 h per pod. Two seeds per pod is about 6.5-7 h,
  so a launch by about 06:00-07:00 finishes before LASTSTART.
- If time or disk runs out, whole seeds are cut from the top: 312 first, then 311, and so on.
  - A seed counts only if all 4 settings have 32/32 runs, all 4 maps, and gate PASS.
  - If seed m is incomplete, every seed above m is recorded NOT RUN, even if it is complete.
  - Partial files are kept, listed by ls/du only, and not opened.

## Scoring (after the runs; nothing is scored before this registration is pushed)

**Data.** Seeds 307-312 that count under the cut rule, with only gate-passed landscapes.

**Per landscape.** analysis28c.py **unchanged** (sha256 050c59605bcfa17c...), `analysis28c.py S L r256ae/C29`. It gives:
- the ARI skill of flood, mode, B1 and B2 against the exact blocks (sites settled in >= 28/32 runs, identical 32-run sign
  vectors);
- chance from the same 200 offsets, seeded crc32("<setting>,<seed>,<z>");
- purity, printed with no reading;
- block and merged block counts.

If any change to analysis28c.py is needed, I STOP AND ASK.

**Readings: readings29.py** (new). It is analysis28c.readings with the counts as parameters, and is committed with
test_readings29.py, which checks that it reproduces the committed FU28C readings exactly (r256ae/C28/readings.txt) when
given FU28C's counts (12, 16, 4, 10) on the 301-304 JSONs. Each reading is "holds" or "fails", with n stated:
- **C1** "flood predicts blocks (S, C, A)": flood ARI skill >= 0.30 in **18/18**.
- **C2** "flood beats baselines": flood > B1 and > B2 in **all 24**.
- **C3** "flood beats mode at S, C, A": flood > mode in **>= 14/18**, AND the mean paired difference (flood - mode) > 2 SE
  (n 18).
- **C4** "mode beats flood at L": mode > flood in **6/6**, AND the mean paired difference (mode - flood) > 2 SE (n 6). A sign
  test at n 6 cannot go below p = 1/64 (one-sided).
- **C5** "flood keeps skill at L": flood ARI skill >= 0.10 in **6/6**.

**If seeds are cut** (the coordinator's reading, ruling (c); Eli can overrule before scoring):
- each count becomes "all of the landscapes present";
- C3 needs ceil(14/18 × n_SCA) wins;
- n is stated for every reading.

This is readings29.py's default mode (`readings29.py r256ae/C29`).

**Pooled 301-312.** Reported separately and marked **descriptive**: per setting mean ± SE with n, and the same five
statistics computed without a reading.

**Report.** REPORT_SUN2.md:
- per-landscape table, per-setting mean ± SE (n), block and merged counts, the readings, the pooled descriptive table;
- the Part C/FU29 inventory and gates;
- the deletion record;
- free space at start and end;
- "C not run: block_check.py (eb99fc6) supports only C and A seed 31; it needs a version from the local session that
  takes setting and seed as inputs".
