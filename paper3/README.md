# Paper 3: a homogeneous interacting vacuum in N-body simulations

Scripts, registrations and records for *N-body simulations of a homogeneous interacting vacuum*. The vacuum and matter
exchange energy at a rate Q = 3νHρ_m. The runs compare three rules for where the exchanged matter appears:

- **A, local:** every particle mass is rescaled (the package's own running vacuum).
- **B1, homogeneous:** matter appears or disappears uniformly in space and moves with the local flow. **B1p** is a second
  particle scheme for the same rule.
- **B2, homogeneous at rest:** the same, but created matter starts at rest.

The code is in the package: `set_exchange` (see [docs/exchange.md](../docs/exchange.md)).

| what | where |
|---|---|
| Predictions and pass marks, by round | `PREDICTIONS.md`, `PREDICTIONS_B1PRIME.md` |
| Results, by round, failures included | `STAGE0.md` to `STAGE12.md`, `REPORT_B1PRIME.md` |
| Linear theory and backgrounds | `linear.py` |
| One run; the production jobs | `sim.py`, `production.py` |
| Job lists and pools used on the compute nodes | `round*_specs.py`, `round*_pool*.sh`, `round2_pool.py` |
| Gates and scorers | `round*_gate.py`, `round*_score*.py`, `score_production.py` |
| Analysis and figures for the article | `draft_2026-12/` |
| Scores as text | `out/` |
| Bitwise check of the release build | `RELEASE_CHECK.md`, `check_release_run.py` |

**Not here:** the power spectra (5,890 files, 1.0 GB) and the run logs. They are available on request. The scorers, the analysis and the
figure scripts read them, so those scripts do not run from this folder alone. A STAGE file may name a log or spectrum that is not here.

**Builds.** Rounds 4 to 10 used core 3a56623 with scripts 950543b; B1p used the merged build 1fd3c94, whose Rust and Python package
sources are the ones released here. Rounds 1 to 3 used earlier builds, listed in the STAGE files. Commit hashes in the records
refer to the development branch.

**Machine names and paths** were removed from these copies: see [REDACTIONS.md](REDACTIONS.md).

```bash
export P3_WORK=/path/for/results                          # default ./p3_work
python production.py list                                  # the first round's jobs
P3_N=64 python production.py job B1_nu+0.05_s8_s1p --threads 4
pytest test_linear.py test_production.py test_weights.py test_round10_score.py
```
