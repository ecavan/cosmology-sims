# Paper 2: what the density field fixes about symmetron domains

The code, the pre-registrations and the result tables of the paper. The folder keeps the layout of the research
repository, so the scripts find their inputs; `crates/kz3d` (the field and particle-mesh code) is that repository's
`rust/kz3d`, with two programs renamed `kz-symm` and `kz-pm`.

| what | where |
|---|---|
| field code (prescribed density, fifth force, density dumps), particle-mesh code | `crates/kz3d` |
| flood-fill predictor | `python/flood/flood_symm.py` |
| mode partition; baselines B1 and B2; purity; ARI against single runs | `python/walls/run12.py`, `score24.py`, `chance_baseline.py` |
| blocks and all block scoring | `python/walls/analysis28e.py`, `analysis28c.py`, `readings29.py`, `analysis30.py`, `tables30.py` |
| independent check of the block scores | `paper_rewrite_2026-12/draft_2026-12-19/figures/block_check*.py` |
| **every pre-registration** | `results/pm_recipe/PREDICTIONS_*.md`, `results/pm_recipe/r512_pod*/PREDICTIONS.md` |
| the registered block readings: rules, outcomes | `PREDICTIONS_28C.md`, `PREDICTIONS_29.md`; `r256ae/C28/readings.txt`, `r256ae/C29/readings.txt` |
| block scores per landscape | `results/pm_recipe/r256ae/{E,C28,C29,F30}/*.json` and `*_tables.md` |
| earlier tests per landscape | `results/pm_recipe/r256*/` |
| reports the paper's numbers are read from | `results/pm_recipe/SUMMARY_*.md`, `REPORT_*.md` |
| the paper's numbers | `paper_rewrite_2026-12/draft_2026-12-22/draft13/src/make_numbers.py`, `numbers.tex` |
| figure scripts | `paper_rewrite_2026-12/draft_2026-12-19/figures/`, `.../draft13/src/figures/` |

The pre-registrations were committed to a private repository before the runs or the scoring they concern, and are made
public with this release. A reader cannot verify their dates independently.

## Check the results

```sh
python paper2/paper_rewrite_2026-12/draft_2026-12-22/draft13/src/make_numbers.py --check   # every number of the paper
cd paper2/python/walls
python readings29.py ../../results/pm_recipe/r256ae/C28 12 16 4 10    # registered readings C1-C5, seeds 301-304
python readings29.py ../../results/pm_recipe/r256ae/C29               # the same, seeds 307-312
```

These need numpy only. They start from the per-landscape scores. Scoring the blocks again starts from the sign and
settled maps of the 32 field runs per landscape, which are not in the release.

`docs/symmetron_domains.md` describes a small version of the predictor chain that runs in a minute
(`examples/16_kz_domains.py`), through the submodule `cosmology_sims.kz`.

## Not included

- Raw field files, sign and settled maps, density grids and label maps. `results/pm_recipe/r256ae/C/manifest_*.txt`
  lists the block maps with their sha256.
- Run logs, job scripts and machine notes. `REDACTIONS.md` lists the files in which machine names, IP addresses and home
  paths were replaced, with the sha256 of each original.

## Known items

- `python/walls/test_fu23_lattice.py` **fails** its first mark at dx/L_C = 2/3, as registered and reported
  (`REPORT_MON.md`): the eigenvalue solver undercounts exactly repeated eigenvalues on a uniform lattice. The paper's
  appendix describes this.
- `python/flood/test_checkpoint.py` needs a landscape file and arguments. The other `test_*.py` run as they are.
- The mode-partition numbers up to follow-up 23 were made with a copy of `run11.py` that kept at most 512 modes per
  component; the file here has no such cap (`PORT_PLAN.md`, section 4).
- Several scripts default to run folders under `~/runs_p2`, a stand-in for the original locations.
