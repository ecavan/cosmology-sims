<!-- Redacted copy: machine names, IP addresses and home paths replaced (10 lines). sha256 of the original: 3813cc60fb1ac6c904d121f82d3120a398414bc9a600acdfa645f82323ac24b7 -->
# Pre-registered rules for follow-up 26 (paper 2): Part X (exploratory) and Part R (runs only, nothing scored)

Written and pushed before any run of this follow-up (2026-12-20, about 21:15 UTC). Eli's text below is the source;
where it is ambiguous the stricter reading is applied and recorded here. No rule is changed after data is seen. No
extras. Nothing deleted (no rm or mv in any script; large outputs on Lustre outside git).

**Disk guard: 100 GB** (Eli, 21:10 UTC). No step of Part X or Part R starts unless the shared home has >= 100 GB free
at that step's start (df -BG on the pod). At registration it has about 69 GB free, so **neither part starts now**. They
may run later tonight, possibly on new pods, under the same check. If a step would breach the guard, it stops and is
reported.

**FU24 item 3** is recorded as not completed; there are no further runs. **FU25 item 2** stands as reported, with no new
variant.

**Pods:** paper 2's pods only, never paper 3's. Last start: 10.5 h after the pods' start (stated in the summary at
launch). Every number is mean ± SE (sd/√n, ddof 1) with n.

## Eli's text (verbatim)

> FOLLOW-UP 26. Register PREDICTIONS_26.md before any run.
> Part X (exploratory, labelled as such; no readings): on the saved fields and maps of the 7 sets of n 20, define
> measured domains WITHOUT the settled cut: connected regions of one sign of chi over all broken sites (eps < 0), at
> least 8 sites. Report per set: number of such domains, number of opposite-sign contacts, and the ARI skill (same 200
> offsets) of flood, mode, B1 and B2 against them, beside the FU24 values.
> Part R (runs only, nothing scored): generate fresh landscapes for S, C, A and L, seeds 201-220, with the committed
> commands and output lists; save fields at the scored epoch, flood maps and mode maps. These are the confirmation set.
> No score of any kind is computed on them until a confirmatory registration, written after Part X is reviewed, is
> pushed.
> End with REPORT_THU.md: A-D, Part X tables, and the Part R inventory.

## Part X (exploratory; no readings)

**Landscapes.** The 7 sets of n 20 of FU24/FU25:
- S, C, A, L, seeds 31-50 (~/runs_p2/pm256s/x3/<s>/runs);
- A, L, seeds 51-70 (~/runs_p2/pm256y/<s>/runs);
- A3s, seeds 71-90 (~/runs_p2/pm256z/A3s/runs).

All at their scored z (S 0.1, C -0.013, A -0.117, L -0.2, A3s -0.17), from the saved eps (f32) and chi (int8/100) of
that epoch. Lattice 256³, periodic; face neighbours are the 6 sites at ±1 along one axis.

**X-domains (measured domains without the settled cut).**
- Broken sites: B = {eps < 0}.
- X-domains: the face-connected periodic components of B ∩ {chi >= 0} and of B ∩ {chi < 0}, separately, keeping those
  with at least 8 sites. Each has the sign of its sites.
- No deep cut, no condensed cut, no settled cut.

**Opposite-sign contacts.**
- The number of unordered pairs of X-domains of opposite sign that touch: some site of one is a face neighbour of some
  site of the other.
- The number of face links between opposite-sign X-domain sites is also reported.

**ARI skill of a predictor P against the X-domains.**
- Sites: the X-domain sites with P > 0.
- ARI (Hubert & Arabie) between the P labels and the X-domain labels on those sites.
- Chance: the mean ARI over the **same 200 offsets** as part B, score24 and score25: chance_baseline.offsets(256, mc,
  200, crc32("<label>,<seed>,<z>")) with the committed chance CSV's label and z. Each offset applies
  np.roll(P, o, axis=(0, 1, 2)) on the same sites; a rolled-in 0 is its own cluster.
- ARI skill = (ARI - chance) / (1 - chance).

**Predictors (saved maps; nothing is rebuilt).**
- flood: the flood_symm cache dom_<ft>_A_z<z>.npy;
- mode: the FU24 item 1b maps ~/runs_p2/pm24mode/<set>/mode_<s>_l<seed>_z<z>.npy;
- B1 and B2: score24.b1 and score24.b2 of the saved eps (as FU24 item 2 and FU25).

**Reported, per set** (exploratory, labelled so; no readings, no marks):
- the number of X-domains (mean ± SE, n 20), beside FU25's measured-domain count;
- the opposite-sign contacts (mean ± SE), beside FU25's opposite-sign neighbour pairs;
- the ARI skill of flood, mode, B1 and B2 (mean ± SE, n with a defined skill), beside the FU24 values on the settled
  domains:
  - flood and mode from FU24 item 1b step 3 (r256aa/item1b/s3);
  - flood, B1 and B2 from FU24 item 2 (r256aa/item2).

**Code.** score26x.py (new), committed before any Part X run, with test_score26x.py. The test covers:
- X-domains on a small lattice, with a sign split, the 8-site cut and periodic joining;
- the contact count;
- the ARI path being score24's ari_skill.

**Size and time.**
- Reads only. Output: one CSV row per landscape and predictor, under 1 MB in all, in r256ac/x.
- About 9 min per landscape (4 predictors × 201 ARIs on about 5-10 million sites). 140 landscapes at 24 processes
  (about 3 GB each) take **about 1 h**.

## Part R (runs only; nothing scored)

**Landscapes.** S, C, A and L, seeds **201-220** (n 20 each; 80 runs). These are the confirmation set, never pooled
with any earlier seeds.

**The committed commands and output lists.** These are the X3 lines (scripts/pm_recipe256s_x3.sh, as FU19-FU21), with
symm's output-only --saveat:

| setting | L_C | R_s | box | --outs | pmsteps | dumpfrom | scored z |
|---|---|---|---|---|---|---|---|
| S | 0.5 | 0.5 | 64 | 0.25,0.1,0,-0.1,-0.2 | 211 | 0.6 | 0.1 |
| C | 1 | 1 | 128 | 0.25,0.1,0,-0.013 | 200 | 0.6 | -0.013 |
| A | 2 | 2 | 256 | 0.25,0.1,0,-0.1,-0.117 | 206 | 0.6 | -0.117 |
| L | 4 | 4 | 512 | 0.25,0.1,0,-0.1,-0.2 | 211 | 0.6 | -0.2 |

- glin: make_density.py --n 256 --box B --seed l --smooth 0.
- symm: ~/runs_p2/cr24/symm_saveat (sha256 4e91fb46..., built from 19c5d5b) with the committed flags:
  - --n 256 --np 256, z_star -0.3, noise 0, cap 30, --density pm --deconv 2, --smooth R_s, 3 threads;
  - --dumpdens from a = 0.6 every 4 PM steps;
  - --save with **--saveat <scored z>**: fields only at the scored epoch.
  - The FU24 gate (cc33a5b) showed the scored-epoch fields, the dumps and the flood map are byte-identical to the
    full-output binary.
- **Flood map:** flood_symm.py mode A at the scored z, 5 workers, cached map. It is run with **--fields pointing to an
  empty directory**, so flood_symm computes no comparison with the field and writes no CSV row. Only the map is saved.
- **Mode map:** the full-coverage mode map, built by a **map-only runner**, modemap26.py (new). It runs exactly part B's
  map lines (run11.setup, run11.local_counts with the FU23 fixed v0, the |u| winner fill, flood_symm.spread over
  run12.THR) and saves the map. It computes no skill, purity, chance or ARI, and needs no chance CSV.
  - **Gate before any Part R run:** modemap26.py on X3 A seed 31 must give a map byte-identical (np.array_equal) to
    FU24 item 1b's saved ~/runs_p2/pm24mode/A/mode_A_l31_z-0.117.npy.
- **Nothing is scored:** no chance_baseline, no part B skill, no score24/25/26x on seeds 201-220, until a confirmatory
  registration (written after Part X is reviewed) is pushed.
- **Code copy:** ~/runs_p2/pm256z/repo (the FU23-25 code; run11 md5 9eeded4a...).
- **Runs and maps:** ~/runs_p2/pm256r/<s>/runs. Logs and an inventory go in r256ac/R: per seed, which files exist, with sizes
  and sha256.

**Size and time** (from X3 and FU22 on 256³ grids).
- Per landscape: glin 64 MB + dumps about 0.9 GB + scored-epoch fields 80 MB + flood map 64 MB + mode map 64 MB, so
  **about 1.2 GB**.
- 80 landscapes: **about 95 GB**. With the 100 GB guard at every step, **all 80 need about 195 GB free at the start**;
  with less, the guard stops the later steps.
- Time:
  - symm 900-1600 s, flood 800-3700 s, mode map 70-230 s;
  - on 2 pods at 16 lanes each (one symm with 3 threads, or one flood with 5 workers, per lane; at most 80 threads per
    pod): about 2.5 rounds of about 1.3 h, so **about 3.5-4 h**.
- Order: whole settings, S, C, A, L. A setting left unfinished is reported as such, never scored on a partial set.

## REPORT_THU.md
A-D (the FU25 follow-ups), the Part X tables and the Part R inventory.

## Deviation note (2026-12-21, about 02:25 UTC), before any Part X run. The registered text above is not edited

**Part X below the 100 GB guard: approved by Eli.** The shared home has about **59 GB** free (02:17 UTC; df at
02:22 also shows 59G). Part X only reads saved fields and maps, and writes < 1 MB of CSVs. So Eli approves running it
below the 100 GB guard, as a recorded deviation.
- **Free space** is recorded (df -h $HOME) immediately before and immediately after Part X, and both are reported.
- **Stop rule:** if any step would write more than **10 MB**, it stops and is reported. du of the output directory is
  checked before each step that writes. Part X output (r256ac/x and r256ac/x_extra, small CSVs, under the pod copy
  ~/runs_p2/pm256z/repo) is capped at 10 MB in total.
- **Code:** score26x.py at **1842f14**, unchanged.
- **Pods:** paper 2's pod14 and pod27 only, until about 04:40 UTC.

**Approved extra (no mark): the largest X-domain's share of its sign's sites.**
- Per landscape, and separately for chi < 0 and chi >= 0: the size of the largest X-domain of that sign, divided by the
  number of broken sites (eps < 0) of that sign (all of them, including pieces under 8 sites).
- Reported per set as mean ± SE (n 20), next to the X-domain counts.
- Computed by python/walls/x26extra.py (new; reads only).
- For the cross-check landscapes (C and A seed 31), x26extra.py also records:
  - the broken-site count;
  - the largest X-domain's size and sign;
  - the number of offsets with a defined ARI, for flood, B1 and B2.

**Part R: cancelled by Eli: disk, and the Part X definition is under review.** No Part R step runs. No Part R launch
script is written. modemap26.py stays committed and unrun.
