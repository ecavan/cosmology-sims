<!-- Redacted copy: machine names, IP addresses and home paths replaced (13 lines). sha256 of the original: 8d552a70f57f2285559d1de41dd2046011133515cd70bbdea10dc1c89db25bf6 -->
# Pre-registered procedure for follow-up 27 (paper 2; EXPLORATORY: no readings, nothing scored against a mark)

Written and pushed before any run (2026-12-21, about 03:10 UTC). Eli's text (via the coordinator) is the source; where
it is ambiguous the stricter reading is applied and recorded here. No extras. Nothing deleted except the driver's own
scratch files (rule below).

**Question.** With the density fixed, how much of the sign pattern repeats when only the field's initial noise changes?

**Precondition.** At least **150 GB free** on the shared home (df -BG on the pod) before any run. This is checked and
reported at the start; if it is not met, nothing starts. At registration there are 57-58 GB free, so **nothing starts
now**.

## Step 0: how the field's initial noise is seeded (done; no code change)

The code is p2-kibble-zurek/rust/kz3d/src/bin/symm.rs at **19c5d5b**, the source of ~/runs_p2/cr24/symm_saveat (sha256
4e91fb46...). The same lines are in 223ffef, the source of ~/runs_p2/cr7/symm_dump, which made the committed X3 runs.
- symm.rs:51 (223ffef: line 48): `let (lseed, noise) = (num("lseed", 1.0) as u64, num("noise", 0.0) as u64);`
- symm.rs:171 (223ffef: line 153): `s.seed(num("amp", 1e-4), 1000 * lseed + 7919 * noise + 13);`
- cosmo.rs:113-118, `Symmetron::seed`: chi(x) = amp × gaussian from `Rng::new(seed ^ 0xC05A_0C05_A0C0_5A00)`, then
  `start_from_rest()`.

**How the noise relates to the density seed.**
- With `--density pm`, the density comes only from the --glin file (make_density.py --seed l), through the
  particle-mesh run. lseed does not enter the PM path: in symm.rs it is used only at lines 51, 138 (non-PM landscape
  only), 171 (the field seed), 173 (the header) and 192 (the file tag).
- So the existing flag **`--noise k`** varies the field's initial noise independently of the density. The same glin
  file with the same --lseed and a different --noise gives the same density and a different field seed.
- The committed X3 runs used `--noise 0`. **No code change is needed.**

## Runs

**Settings and landscapes.**
- S, C, A and L, with the X3 lines (scripts/pm_recipe256s_x3.sh, as FU19-FU21).
- Density landscapes are seeds **31, 32 and 33**, with the existing glin files ~/runs_p2/pm256s/x3/glin/glin_n256_box<B>_s<l>.f32,
  read only.
- Field-noise seeds are **--noise 0, 1, ..., 31** (32 per landscape). noise 0 is the committed seed.
- 4 × 3 × 32 = **384 runs**.

| setting | L_C (Mpc/h) | R_s | box | --outs | pmsteps | scored z |
|---|---|---|---|---|---|---|
| S | 0.5 | 0.5 | 64 | 0.25,0.1,0,-0.1,-0.2 | 211 | 0.1 |
| C | 1 | 1 | 128 | 0.25,0.1,0,-0.013 | 200 | -0.013 |
| A | 2 | 2 | 256 | 0.25,0.1,0,-0.1,-0.117 | 206 | -0.117 |
| L | 4 | 4 | 512 | 0.25,0.1,0,-0.1,-0.2 | 211 | -0.2 |

- L_C, R_s, box, outs, pmsteps and the scored z are the case lines of scripts/pm_recipe256s_x3.sh (and
  pm_recipe256p_v2.sh). In every setting dx = box/256 = L_C/2.

**The command.**
- ~/runs_p2/cr24/symm_saveat --n 256 --np 256 --box B --lc L_C --zstar -0.3 --lseed l --noise k --cap 30 --density pm
  --deconv 2 --pmsteps P --outs <outs> --smooth R_s --threads 3 --glin <glin> --save <scratch> --saveat <scored z>
- This is the committed X3 command with two output-only changes, both documented as not changing the run:
  1. **--saveat <scored z>** (FU24 gate cc33a5b: byte-identical scored-epoch fields, CSV and dumps);
  2. **no --dumpdens**. The symm.rs header says "Writing dumps does not change the run: the CSV is bitwise the same",
     and nothing in FU27 needs the dumps.
- The gate below checks both.

**Gate (before the analysis uses any run).**
- For each of the 12 landscapes, the run with **--noise 0** must reproduce the committed per-epoch CSV **byte for byte**
  (cmp): r256s/x3/<S|C|A|L>/symm_<tag>.csv, as made by ~/runs_p2/cr7/symm_dump in X3.
- A landscape whose gate fails is reported, and its 32 runs are not analysed.

**What is kept per run** (in ~/runs_p2/pm27/kept/<setting>/l<l>/):
- `sign_n<k>.i8`: np.sign(chi) at the scored epoch, from the saved chi (int8 = round(100 chi)): +1, -1, and **0 where the
  saved chi is 0**. 16,777,216 bytes.
- `settled_n<k>.bits`: np.packbits of the settled mask (C order, 256³ bits); np.unpackbits(...)[:256**3] restores it
  exactly. 2,097,152 bytes.
- `symm_n<k>.csv`: symm's per-epoch CSV, about 1 kB.
- Per run that is **18.9 MB**; all 384 runs come to **7.25 GB**, under the 10 GB cap.
- The int8 mask (another 16.8 MB per run) would give 12.9 GB, over the cap. The packed mask is the proposal, and Eli's
  disk rule is followed as written: no fewer seeds, no other compression.
- Settled sites never have sign 0: they are deep (eps < -0.1), so |chi| > 0.5 √0.1 ≈ 0.158, and the int8 value is at
  least 16 there.

**Scratch and cleanup** (Eli's explicit rule for this follow-up, scratch only).
- Per run, symm writes to ~/runs_p2/pm27/scratch/<setting>/l<l>_n<k>/:
  - fields/<tag>/chi_<ft>_z<z>.i8 (16.8 MB) and fields/<tag>/eps_<ft>_z<z>.f32 (67.1 MB);
  - stdout to symm.csv and stderr to symm.err.
- When the run's kept files are written and verified (sizes, and the mask round-trip), the driver removes **exactly
  these four files by full path**:
  - ~/runs_p2/pm27/scratch/<setting>/l<l>_n<k>/fields/<tag>/chi_<ft>_z<z>.i8
  - ~/runs_p2/pm27/scratch/<setting>/l<l>_n<k>/fields/<tag>/eps_<ft>_z<z>.f32
  - ~/runs_p2/pm27/scratch/<setting>/l<l>_n<k>/symm.csv (after it is copied to kept/)
  - ~/runs_p2/pm27/scratch/<setting>/l<l>_n<k>/symm.err (after it is copied to the log dir)
- It then removes the now-empty directories fields/<tag>, fields and l<l>_n<k> with rmdir only.
- It removes nothing else: no glob outside that run's own directory, never under ~/runs_p2/pm27/kept, never any earlier file.
- The peak scratch is 84 MB per run; with 26 runs at a time per pod, about 2.2 GB.
- Free space is reported at the start and at the end.

## Analysis (per setting and landscape; exploratory)

All analysis is on the kept files of the 32 runs (noise 0-31). The flood map is the existing X3 one (not rerun).

**Settled** (FU25 definition): chance_baseline.parts, chance_baseline.py:30:
`settled = m['cm'] & (np.abs(chi) > frac * np.sqrt(np.maximum(-eps, 0)))`, with frac = 0.5 and m =
flood_symm.measured(eps, chi, deep=0.1).
- cm is the condensed region: the deep pieces, face-connected components of eps < -0.1, with Σ chi² > 0.25 Σ(-eps).
- It is computed from the run's own saved eps and chi at the scored epoch, by the driver, before the scratch is removed.

**Eligible sites:** sites settled in **>= 28 of the 32** runs.

**(a) p per site.**
- p = (runs in which the site is settled and chi > 0) / (runs in which it is settled). This is the stricter reading:
  the sign counts only where it is settled.
- Reported:
  - the histogram of p over the eligible sites, in 20 bins of width 0.05;
  - the share with p < 0.1 or p > 0.9, "sign fixed by the density";
  - the number of eligible sites.

**(b) Pairwise agreement at separations d L_C, for d = 1, 2, 4, 8, 16** (= 2, 4, 8, 16 and 32 lattice sites, since
dx = L_C/2).
- **Drawing the pairs:**
  - RNG numpy default_rng(zlib.crc32("FU27,<setting>,<l>,<d>"));
  - draw 200,000 candidate first sites uniformly among the eligible sites (with replacement);
  - draw for each an axis (x, y or z) and a direction (+ or -), uniformly;
  - the partner is the site at d·L_C/dx lattice sites along that axis and direction (periodic);
  - keep the pair if the partner is also eligible. Kept counts are reported.
- **Per pair**, over the runs where both sites are settled:
  - **agreement** = the mean of [sign_i = sign_j];
  - **fluctuation correlation** = the Pearson correlation over those runs of s_i(r) and s_j(r) (s = ±1), i.e. the
    agreement after removing each site's own mean. A pair whose s_i or s_j has zero variance over those runs (a fixed
    sign) has no defined correlation; it is left out of the correlation mean and counted.
- **Reported per d:** the mean ± SE over pairs of the agreement, and of the correlation (with the count of defined pairs).

**(c) Dominant sign per run.**
- For each run, the dominant-sign share is max(f, 1 - f), with f the fraction of that run's settled sites with chi > 0.
  It is reported as mean ± SE over the 32 runs.
- **Flips of the overall majority sign:** the number of runs whose majority sign (f > 0.5 is +, f < 0.5 is -, f = 0.5
  tied) differs from the modal majority sign of the 32. Also the counts of +, - and tied runs.

**(d) Using the existing flood map.**
- The pairs of (b) are split into **same flood label** (both sites labelled > 0, equal labels) and **different flood
  labels** (both labelled, unequal). A pair with an unlabelled site is in neither group (counted).
- Per d and group: the mean ± SE of the fluctuation correlation, and the agreement.
- **Flood maps** (the X3 runs, ~/runs_p2/pm256s/x3/<s>/runs/cache/<tag>/dom_<ft>_A_z<z>.npy), md5:

| setting | seed 31 | seed 32 | seed 33 |
|---|---|---|---|
| S | e88cb21d59029d522897ce1137f18702 | c2b9b3dde824c7549a71440108ec7d85 | 260d51e190c2009ce19c0d91c58a2735 |
| C | 8ac73cff35f696e1e5e8d5b35d2ccd22 | e4cad8d87502251f1370318ac1db6af3 | fbaa7abf0d31967f79dda63354616788 |
| A | 9e2ff7fb02445164c32dcf97d5e6da27 | 68d3825b5ea4f392e32579a8400a82b9 | 670123ee19900f3ff097d94588b8c270 |
| L | 498b53e2e8207c9ee70e00282df8df36 | c1a4d91f8a769325bbfc4863d8f44443 | 2b6f4bf10dccd53da17c90249e8f8896 |

The flood map is the noise-0 field's flood prediction (flood depends only on the density). The analysis checks the md5
before use.

**Everything is reported per setting and landscape** (n 1 each), so there is no SE across landscapes. The SEs above are
over pairs or over runs.

## Sizing (from logs of past runs)

| setting | symm wall, 3 threads, 256³, to the last output (mean / max of 20) | source |
|---|---|---|
| S | 1935 / 1993 s | X3, 7 lanes |
| C | 1581 / 2266 s | X3 |
| A | 892 / 970 s | FU21 (a), 8 lanes |
| L | 958 / 1034 s | X3, 14 lanes |

- symm must run through the full --outs list (the trajectory depends on it, FU20 item 3), so the time to the scored
  epoch is the time to the last output for S. For C, A and L the scored epoch is the last output.
- Post-processing (settled mask, sign, packbits) takes about 30 s per run.
- Memory is about 3 GB per symm at 256³ (X3 lanes).
- **Plan:** 2 new pods, 26 lanes each (3 threads each, at most 78 threads), with a fixed, disjoint half of the 384 runs
  per pod. Gate runs first.
- 192 runs per pod, 26 at a time, is about 7.4 rounds of about 1.0-2.3 h by setting (contended), so **about 9 h worst
  case** and about 5-6 h typical. That is inside a new pod's 12 h.
- Drivers are detached (setsid nohup), resumable (a run with kept files present is skipped), and finish on their own.
  They start nothing after 10.5 h from the pod start.
- **Disk:** kept 7.25 GB; peak scratch about 2.2 GB per pod. The 150 GB precondition is checked at the start; free space
  is reported at the start and the end.

## Code (committed before any run)
- **scripts/fu27_driver.sh:** the runs, the post-processing (fu27_post.py) and the scratch cleanup above.
- **python/walls/fu27_post.py:** sign int8 and packed settled mask from one run's saved eps and chi, with a self-check
  of the packbits round-trip.
- **python/walls/analysis27.py:** (a)-(d), with test_analysis27.py on synthetic runs.

## Report
REPORT_FRI2.md, with the kept-file inventory: path, size and sha256 per file, from the driver's manifest.
