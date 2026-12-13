# Software-paper figures (2026-12-13)

**Code:** cosmology-sims 2.1.4. No physics changes, no release, no tags moved.

**Style:** every figure here uses LaTeX labels, has no titles, uses Okabe-Ito colour-blind-safe colours, and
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

## 2. `fig3_gravity` at 256³ (and `fig3b`, box 1024) — NOT DONE: input missing

The instruction was to copy the pod-3 results from `~/Desktop/paper_pod3` into `paper/` and redraw from them.
**`~/Desktop/paper_pod3` does not exist on this machine.** I searched:
- `~/Desktop` and `~/Desktop/Cosmology`;
- the home folder to depth 6 (Library and Trash excluded) for `*pod3*`;
- all branches of the cosmology-sims repo.

No pod-3 result was found anywhere. Nothing was redrawn; the existing `fig3_gravity` (128³, plus GR, Yukawa and
linear f(R) at 256³) is unchanged. Once the folder is copied over, the redraw needs: five models, k ≤ 1.5 h/Mpc, no
128³ curves, and the same for fig3b.

## 3. Timing table and figure — NOT DONE: input missing

- **`~/Desktop/fig6_timing_pod`** (REPORT_TIMING.md and its CSV) **does not exist on this machine.** The same searches
  found nothing, and no `REPORT_TIMING*` file exists anywhere under the home folder.
- **The 512³ report from last night's timing pod has not been copied here either.** The 30-minute poll of the
  cosmology-sims repo has also not seen `paper/REPORT_TIMING.md` arrive.
- So there is nothing to merge, and the table and figure were not made. The shared-machine timings of 2026-12-12
  (`fig6_timing_shared.*`, Apple M4 Pro) remain the only timing data in `paper/`.

## 4. README

The README line naming paper one now reads: *Would DESI's evolving dark energy look like a running vacuum?* (tag
v1.0.1, DOI 10.5281/zenodo.24347605 unchanged). No version bump.
