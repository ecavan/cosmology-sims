# Software-paper figures (2026-12-13)

Updated the same day: sections 2-3 done from the pod results (`paper/pod_results/`); fonts section added.

**Code:** cosmology-sims 2.1.4. No physics changes, no release, no tags moved.

**Style:** every figure here uses LaTeX (mathtext, STIX) labels, has no titles, uses Okabe-Ito colour-blind-safe colours, and
distinguishes lines by style as well as colour. Each is written as PDF, PNG and CSV.

## 1. `fig_validation_emulators` — done

**Scripts:**
- `fig_validation_emulators_run.py` reruns validation tests B7.2 and B8.3 with their own scripts and writes
  `validation_emulators.csv` and `logs/validation/`.
- `fig_validation_emulators.py` draws the figure (PDF, PNG, CSV).

**Runs.** The scripts are `validation/v2/b7_2_emantis.py` and `validation/v2/b8_3_ndgpemu.py`, executed unmodified.
- **Settings, as in the scripts:** box 512 Mpc/h, 256³ particles on a 256³ mesh, z = 0. Zel'dovich start at
  a = 0.02, 100 PM steps. Seed 1, one realisation. Each modified-gravity run is paired with a GR run from the same
  initial conditions, and P/P_GR is the ratio of the two.
- **Environment:** a separate venv with cosmology-sims 2.1.4 from PyPI, emantis 1.4.0 and nDGPemu 1.0.1 (GitHub
  commit 8b55f30, as recorded in the script). These emulators are not in the repo's development venv.
- **Thread cap:** the scripts pass 14 threads to `_core.Pm`. The runner wraps `_core.Pm` to cap that at 10 (this
  machine's limit). Results do not depend on the thread count, and the rerun reproduces the recorded spectra file
  `validation/v2/b7_2_emantis_pk.csv` bit for bit (git shows no change).
- **Wall time:** B7.2 1262 s, B8.3 4815 s, at 10 threads on a shared machine.

**Panels:**
- Left: screened Hu-Sawicki f(R), |f_R0| = 1e-5, against e-MANTIS 1.4.0.
- Right: nDGP with Vainshtein screening, r_c H0 = 1, against nDGPemu 1.0.1.
- Upper panels show P/P_GR from the package (solid) and the emulator (dashed, over the emulator's k range up to 0.5).
- Lower panels show 100 (P/P_emu − 1), with the ±2 % band and k = 0.5 h/Mpc marked.

**Numbers (one seed, so no SE; n = 1 realisation):**

| test | model vs emulator | k range compared | shells | max abs(sim/emu − 1) | at k | recorded (STATUS.md) |
|---|---|---|---|---|---|---|
| B7.2 | f(R), \|f_R0\| = 1e-5 vs e-MANTIS 1.4.0 | 0.0385 ≤ k ≤ 0.5 | 38 | **1.32 %** | 0.454 h/Mpc | 1.32 % (PASS, mark 2 %) |
| B8.3 | nDGP, r_c H0 = 1 vs nDGPemu 1.0.1 | 0.0157 ≤ k ≤ 0.5 | 40 | **0.83 %** | 0.124 h/Mpc | 0.83 % (PASS, mark 2 %) |

Both reproduce the recorded results exactly.

The f(R) difference grows steadily with k, from 0.2 % at k = 0.04 to 1.3 % at k ≈ 0.45. The nDGP difference
scatters around zero, within −0.8 % to +0.7 %.

## 2. `fig3_gravity` and `fig3b_gravity_large` from the pod-3 runs — done (2026-12-13, no new runs)

**Source.** The pod results came from the private repo ecavan/cosmology-research, branch `pod-results`, commit
2834e44: one commit on top of main that adds only `pod_results/`. They were read with `git archive` from the local
clone (`~/code/personal/cosmology-research`), so no branch was switched, and copied unchanged to
`paper/pod_results/` (`diff -r` identical).
- **Size:** 96 files, 416 KB. That is one fewer than expected: the commit has no `timing_512/timing.out`. The
  512³ logs are in `timing_512/out/` (`timing_log.txt` and the stdout/stderr files).
- **Not on this machine:** the `.npz` spectra and the pod's own scripts and figures were not copied back.
- **Desktop:** nothing under `~/Desktop/Cosmology/` holds these files. `paper/pod_results/` is the only copy here.

**Runs** (`pod_results/paper_pod3/REPORT_POD.md`): pod 3 (96-core Neoverse-V3), cosmology-sims 2.1.3 (pip),
PM-200, 256³ particles, seeds 1-3, z = 0. Each model is run against GR from the same seed:
- Yukawa (β 0.3, range 20 Mpc/h);
- linear Hu-Sawicki f(R) (|f_R0| = 1e-5, unscreened);
- screened f(R) (|f_R0| = 1e-5);
- nDGP (r_c H0 = 1).

All 30 runs (box 256 and box 1024, 15 each) have rc = 0.

**Script:** `fig3_gravity.py`, rewritten; the 128³ version is in git history. It writes `fig3_gravity.pdf/.png/.csv`
(box 256) and `fig3b_gravity_large.pdf/.png/.csv` (box 1024).
- **What it plots:** the pod kept only the per-seed P/P_GR at k = 0.1, 0.3 and 1.0 h/Mpc (box 1024: 0.1 and 0.3;
  Nyquist 0.785). So the figure shows markers with ±1 SE bars at those k, joined by lines, not continuous spectra.
  The x axis stops at k = 1.5.
- **Check:** the script recomputes mean and SE from the per-seed values and asserts both agree with the CSV's own
  columns to 1e-12 (they do), and that n_seeds = 3 for every model.
- **Continuous curves** would need the pod's `.npz` files.

**P/P_GR at k = 0.3 h/Mpc, box 256 Mpc/h (mean ± SE, n = 3 seeds):**

| model | P/P_GR | seeds 1 / 2 / 3 |
|---|---|---|
| Yukawa | 1.0121 ± 0.0012 | 1.0128 / 1.0137 / 1.0098 |
| linear f(R) | 1.1689 ± 0.0017 | 1.1720 / 1.1661 / 1.1685 |
| screened f(R) | 1.1079 ± 0.0012 | 1.1100 / 1.1057 / 1.1080 |
| nDGP | 1.1571 ± 0.0041 | 1.1651 / 1.1545 / 1.1516 |

These are the same as the pod's `fig3_gravity.csv` and `REPORT_POD.md`.

Checked against this machine's own 256³ runs of 2026-12-12 (Yukawa and linear f(R), same settings): the pod
reproduces them to all printed digits (k = 0.1: 1.0200 and 1.0553; k = 0.3: 1.0121 and 1.1689).

**Box 1024 Mpc/h, k = 0.3 (n = 3):**
- Yukawa 1.0155 ± 0.0005
- linear f(R) 1.1525 ± 0.0003
- screened f(R) 1.1170 ± 0.0004
- nDGP 1.1647 ± 0.0008

## 3. Timing table and figure — done (2026-12-13, no new runs)

**Script:** `timing_pod.py`. It writes `timing_table.csv`, `timing_table.tex` (LaTeX, `tab:timing`) and
`fig6_timing_pod.pdf/.png/.csv`.

**Sources:**
- `pod_results/fig6_timing_pod/`: REPORT_TIMING.md and fig6_timing.csv, 2026-12-12. 9 configurations × 3 repeats.
  The copy in `paper_pod3/` is byte-identical apart from one "ALL DONE" log line.
- `pod_results/timing_512/`: REPORT_TIMING_512.md and timing_512.csv, 2026-12-13. PM-200 at 512³ × 3 repeats, plus
  one repeat of every other configuration.
- **Not used:** the one-step 512³ probe that sized the repeats.

**Machine:** a 96-core Arm Neoverse-V3 pod (cgroup cpu.max unlimited, no other workload pod on the node), 185 GB RAM,
Debian 12, Linux 6.12 aarch64, Python 3.11.18, cosmology-sims 2.1.3 (pip).

**Run settings:** GR unless stated, box 256 Mpc/h, seed 1, z = 0, 8 threads, one run at a time.

**How each row is computed:**
- Every row is recomputed from the per-run JSONs: wall time is the `run_to` call; peak RSS is Linux `ru_maxrss` in
  KiB × 1024.
- Wall mean, wall SE, RSS mean and RSS SE are asserted equal to the pod's CSV to 1e-9.
- The RSS / estimate column uses the method-matched `cs.memory_estimate` from the pod CSV. The run JSONs store the
  generic "gravity" estimate, which would understate the COLA, f(R) and nDGP ratios.

**Table** (mean ± SE, n = repeats; n = 1 rows have no SE):

| set | method | N | n | wall (s) | peak RSS (GB) | RSS / estimate |
|---|---|---|---|---|---|---|
| fig. 6 | PM-200 | 64³ | 3 | 4.614 ± 0.019 | 0.051 ± 0.000 | 0.30 |
| fig. 6 | PM-200 | 128³ | 3 | 34.96 ± 0.02 | 0.250 ± 0.000 | 0.78 |
| fig. 6 | PM-200 | 256³ | 3 | 294.65 ± 0.73 | 1.835 ± 0.000 | 1.20 |
| fig. 6 | COLA-20 | 64³ | 3 | 0.684 ± 0.001 | 0.067 ± 0.000 | 0.68 |
| fig. 6 | COLA-20 | 128³ | 3 | 5.337 ± 0.012 | 0.360 ± 0.000 | 0.87 |
| fig. 6 | COLA-20 | 256³ | 3 | 45.19 ± 0.13 | 2.709 ± 0.000 | 0.92 |
| fig. 6 | COLA-20 | 512³ | 3 | 381.74 ± 0.96 | 21.499 ± 0.000 | 0.92 |
| fig. 6 | screened f(R), PM-200 | 128³ | 3 | 154.60 ± 0.29 | 0.343 ± 0.000 | 0.83 |
| fig. 6 | nDGP, PM-200 | 128³ | 3 | 1000.26 ± 1.24 | 0.437 ± 0.001 | 0.89 |
| 512³ | PM-200 | 64³ | 1 | 4.661 | 0.051 | 0.30 |
| 512³ | PM-200 | 128³ | 1 | 34.96 | 0.250 | 0.78 |
| 512³ | PM-200 | 256³ | 1 | 296.32 | 1.836 | 1.20 |
| 512³ | PM-200 | **512³** | 3 | **2490.37 ± 2.37** | **14.518 ± 0.000** | 1.30 |
| 512³ | COLA-20 | 64³ | 1 | 0.697 | 0.067 | 0.68 |
| 512³ | COLA-20 | 128³ | 1 | 5.515 | 0.360 | 0.87 |
| 512³ | COLA-20 | 256³ | 1 | 46.25 | 2.707 | 0.92 |
| 512³ | COLA-20 | 512³ | 1 | 389.47 | 21.499 | 0.92 |
| 512³ | screened f(R), PM-200 | 128³ | 1 | 154.78 | 0.343 | 0.83 |
| 512³ | nDGP, PM-200 | 128³ | 1 | 1017.87 | 0.436 | 0.88 |

**Figure** `fig6_timing_pod`: wall time and peak RSS against particle number for the 3-repeat rows. That is the fig. 6
set plus PM-200 at 512³ from the 512³ set. The machine is named in the table caption (`timing_table.tex`). It
supersedes `fig6_timing_shared` (Apple M4 Pro, shared machine, 2026-12-12), which stays in the repo as a record.

## Fonts

All figures made or remade here use `pdf.fonttype` 42 and `mathtext.fontset` stix (STIXGeneral). `pdffonts` shows only
CID TrueType (Type 42) fonts, STIXGeneral-Regular and -Italic, in `fig3_gravity.pdf`, `fig3b_gravity_large.pdf`,
`fig6_timing_pod.pdf` and `fig_validation_emulators.pdf`. The last was redrawn from its existing CSV with the new fonts;
its numbers are unchanged (1.32 %, 0.83 %).

## 4. README

The README line naming paper one now reads: *Would DESI's evolving dark energy look like a running vacuum?* (tag
v1.0.1, DOI 10.5281/zenodo.24347605 unchanged). No version bump.
