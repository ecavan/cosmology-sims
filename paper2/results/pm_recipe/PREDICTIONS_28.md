<!-- Redacted copy: machine names, IP addresses and home paths replaced (10 lines). sha256 of the original: 2b9ea88718ab291c36cd88cdc3a8a03872da113d05f8b20d2bd4450165cc942e -->
# Pre-registered procedure for follow-up 28 (paper 2): Part E (exploratory) and Part C (runs only, nothing scored)

Written and pushed before any run (2026-12-21, about 16:00 UTC). Eli's text (via the coordinator) is the source; where it
is ambiguous the stricter reading is applied and recorded here. No extras. No rule is changed after data is seen.

**Disk.**
- Every driver removes only its own scratch, by full path, as FU27's driver does.
- Kept: the sign int8, the settled bits and the label maps.
- Free space is reported at the start and at the end of each part. At registration it is 184G (pod40, 15:57 UTC).

**Block** (used throughout). For a landscape with 32 noise runs (noise 0-31):
- A reliably settled site is a site settled (FU25 definition) in **>= 28 of the 32** runs.
- The site's **sign vector** is its 32 stored int8 sign values, in run order 0-31, taken in **every** run (also those
  where the site is not settled). The values are +1 and -1, and 0 where the saved chi is 0.
- A **block** is a set of reliably settled sites whose sign vectors are identical: equal vectors give one block.

## Part E (exploratory; no readings) on the FU27 kept data, 12 landscapes (S, C, A, L × seeds 31, 32, 33)

**Inputs.**
- ~/runs_p2/pm27/kept/<s>/l<l>/sign_n<k>.i8 and settled_n<k>.bits, k = 0..31 (FU27, d922890; inventory in REPORT_FRI2).
- The maps are the existing saved ones:
  - **flood:** the X3 cache dom_<ft>_A_z<z>.npy (md5s as PREDICTIONS_27);
  - **mode:** FU24 item 1b's ~/runs_p2/pm24mode/<s>/mode_<s>_l<l>_z<z>.npy;
  - **B1 and B2:** score24.b1 and score24.b2 of the X3 saved eps at the scored epoch, the noise-0 run, which FU27's
    gate shows is byte-identical in its CSV.

**(a) Blocks.**
- The number of blocks.
- The share of reliably settled sites in the largest block, and in the largest 3 and largest 10 together.

**(b) For each of flood, mode, B1 and B2** (sites: the reliably settled sites with P > 0):
- **ARI** (Hubert & Arabie; score24.ari) between the P labels and the block labels.
- **Chance.** The mean ARI over **the 200 offsets**: chance_baseline.offsets(256, mc, 200, zlib.crc32("<label>,<seed>,<z>"))
  with mc = ceil(8 L_C / dx), using the label and z of the committed X3 chance CSV row of that landscape
  (r256s/x3/chance_<s>.csv; labels S, C, A, L). These are the same offsets as part B, score24, score25 and score26x.
  For each offset o: P rolled with np.roll(P, o, axis=(0, 1, 2)) on the same sites; a rolled-in 0 is its own cluster.
  Offsets with an undefined ARI are left out of the mean, and the number of defined offsets is reported.
- **ARI skill** = (ARI - chance) / (1 - chance).
- **Purity skill** (against the blocks, on the same sites):
  - purity = Σ over P labels of (the sites of that label in its most common block) / (number of sites);
  - the chance purity is the mean over the same 200 rolled maps (in a rolled map, label 0 is a label too);
  - purity skill = (purity - chance) / (1 - chance).
- **The number of labels:** distinct P labels on the sites.

**(c) Merging at <= 1 differing run.**
- Two sign vectors are **linked** if they differ in at most 1 of the 32 entries (Hamming distance <= 1 over the int8
  values).
- Linking is not transitive, so the merged blocks are the connected components of the linkage graph on the distinct
  vectors (**single linkage**, union-find).
- Reported: the merged block count, and the merged shares of the largest 1, 3 and 10, beside (a).
- Computed by masking each position in turn: vectors equal after one position is set to a wildcard are unioned.

**Code.** analysis28e.py (new; reads only; output r256ae/E, a few kB per landscape), with test_analysis28e.py. Run
detached on the pod (setsid nohup), 12 jobs in parallel, output on the pod, pushed from the Mac afterwards.

**Size and time.** Each job reads 1.1 GB and uses about 3-4 GB of memory, for about 10-15 min (4 predictors × 201 ARIs and
purities on about 3-5 million sites). So about 15-20 min for all 12. It writes under 1 MB.

## Part C (runs only; **NOTHING is scored** until a confirmatory registration, written after Part E is reviewed, is pushed)

**Landscapes.** S, C, A and L with the X3 lines (PREDICTIONS_27 table), seeds **301-306**, never pooled with any earlier
seeds.

**Rule for the pod count, fixed now and applied at launch.**
- With **1 pod**, seeds **301-303** run for all four settings, and 304-306 are recorded as "not run".
- With **2 or more pods**, seeds **301-306** run, split into fixed, disjoint landscape lists per pod, decided by the
  order S, C, A, L × seed, dealt round-robin.

**"Fresh".**
- No glin file exists for seeds 301-306 (checked: none in ~/runs_p2/pm256s/x3/glin or elsewhere under the paper 2 run dirs).
  Each is made with the committed command: make_density.py --n 256 --box B --seed l --smooth 0, deterministic, into
  ~/runs_p2/pm28/glin/.
- The glin is scratch. It is removed by the driver after the landscape's last run.

**Per landscape, in this order:**
1. **The map run (noise 0).** The committed X3 command, with --dumpdens (from 0.6 every 4 PM steps, as committed:
   flood and mode need the dumps) and with --save --saveat <scored z>. Binary ~/runs_p2/cr24/symm_saveat. The scored-epoch eps
   and chi, and the dumps, are scratch.
2. **The maps, from that run:**
   - **flood:** flood_symm.py mode A at the scored z, 5 workers, --fields pointing to an empty directory, so no
     comparison with the field is computed and no CSV row is written. Only the cached map is saved (PREDICTIONS_26
     Part R rule).
   - **mode:** modemap26.py, the map-only runner (part B's map lines; no skill, chance or ARI). **Its gate applies
     first:** modemap26.py --gate must give the map of X3 A seed 31 byte-identical to ~/runs_p2/pm24mode/A/mode_A_l31_z-0.117.npy.
     If it fails, no mode map is made, and mode is recorded "not made".
   - **B1 and B2:** score24.b1 and score24.b2 of the run's scored-epoch eps.
   - All four are saved as int32 .npy (64 MB each).
3. **The 32 noise runs, noise 0-31,** with the FU27 driver's run step: the committed command with --saveat, without
   --dumpdens. It keeps sign_n<k>.i8 and settled_n<k>.bits, and cleans its scratch as FU27.
4. **Gate (no committed CSV exists for these seeds, so "two identical reruns").** The noise-0 CSV of step 3 must equal
   the map run's CSV of step 1 byte for byte (cmp). A landscape whose gate fails is reported, and its data is not
   used later.
5. When the landscape's 32 runs and its maps are done, the driver removes its scratch, by full path, and only its own:
   the map run's eps, chi and dumps, the flood checkpoints, and the glin file.

**No score of any kind is computed on seeds 301-306:** no chance, ARI, purity, part B skill, or score24/25/26x/27/28e,
until the confirmatory registration is pushed.

**Kept per landscape:**
- 32 × (sign 16,777,216 B + bits 2,097,152 B) = 603,979,776 B;
- the 4 label maps as int32 .npy, 4 × 67,108,992 B = 268,435,968 B;
- symm CSVs, about 33 kB;
- so about **872 MB**.

**Sizing** (FU27 measured: 384 noise runs took 5.5 h and 4.6 h on two pods of 26 lanes; per run 1240-3000 s by setting
under that load; FU22-24 maps: symm 900-2300 s and flood 800-3700 s at 256³):

| plan | landscapes | noise runs | map runs | kept | time |
|---|---|---|---|---|---|
| 1 pod (301-303) | 12 | 384 | 12 | 10.5 GB | maps about 1.5 h, plus noise runs about 10-11 h on 26 lanes: **about 11.5-12.5 h** |
| 2 pods (301-306) | 24 | 768 | 24 | 20.9 GB | per pod 12 landscapes: **about 11.5-12.5 h** |
| 2 pods (301-303 only) | 12 | 384 | 12 | 10.5 GB | per pod about 6-7 h |

- Peak scratch per pod is about 26 × 84 MB for the noise runs, plus about 1 GB per landscape for the maps (dumps, eps
  and checkpoints), so a few GB. The precondition is >= 150 GB free at launch (184G now).
- Last start is 10.5 h after the pod's start.

## Report
REPORT_SAT2.md: the Part E tables and the Part C inventory (path, size and sha256 per kept file; the gates; the "not run"
records).

## Part C at launch (filled in before any Part C run, 2026-12-21 ~16:10 UTC)

**Pods: 2**, so seeds **301-306** under the rule above:
- pod15 = POD 1;
- pod39 = POD 2.
- Both have 96 cores and end ~03:57 UTC Dec 22.

**Dealing.** The 24 landscapes are listed setting-major (S301..S306, C301.., A.., L..) and dealt round-robin. So POD 1
has seeds 301, 303 and 305, and POD 2 has 302, 304 and 306, each for S, C, A and L.

**Driver.** scripts/fu28c_driver.sh POD LASTSTART 26 2; its sha256 is in the commit that adds it.
- Each pod works seed by seed in ascending order: noise runs k-major over S, C, A, L.
- Two map lanes run beside the noise lanes. Background jobs are at most 26 + 2 + 1 (about 89 threads).
- The glin files are removed at the driver's end, not after each landscape's last run.
- The kept maps are in ~/runs_p2/pm28/kept/<s>/l<l>/maps/: dom_<ft>_A_z<z>.npy (the flood cache), mode.npy, B1.npy, B2.npy
  and symm_map.csv.
- The mode gate runs once per pod.

**Deadline (coordinator, Eli's ruling).**
- Part C must finish before ~03:00 UTC, so **LASTSTART = 2026-12-22T01:45:00Z** (the longest FU27 run is 4262 s).
- If time runs out, whole seeds are cut from the top: 306 first, then 305, and so on.
- A seed counts only if all 4 settings × 32 runs and its maps are complete with the gate PASS on both pods' share.
  - If seed m is incomplete, every seed above m is also recorded "not run", even if it is complete.
  - The partial files of a seed recorded "not run" are listed in the inventory and are not used.

**Sizing at launch.**
- FU27 medians at 26 lanes: S 4096 s, C 2230 s, A 1750 s, L 1365 s.
- Per pod 384 runs × 2360 s / 26 lanes = about 9.7 h, so the last starts come at about 01:30-02:30 UTC if the maps
  slow nothing.
- Seeds 301-304 are expected by about 23:00 UTC. 305/306 are the marginal ones.
- Kept: about 20.9 GB total, against 184G free.
