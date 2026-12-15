# Paper 3 production runbook: the frozen prediction set

For a fresh Claude Code session on the pod machine. Everything this round needs is in this repo, on branch
`paper3-stage0`. Start with `git pull origin paper3-stage0` and read this file through before doing anything.

## What paper 3 is

Paper 3 is the first set of nonlinear simulations of the energy-exchange running vacuum, the model in paper one where
matter and vacuum energy trade, so that matter dilutes as a^(-3(1-nu)) and not a^-3. It covers five readings of how
the exchange acts on structure:
- **A**: mass scaling, local exchange.
- **B1** and **B2**: uniform creation and removal of particles. New matter moves with the local flow in B1 and starts at rest in B2.
- **Uniform-G C**: this paper's own running-G model.
- **C_BC**: Bibiano & Croton's (1605.00714) running G with their delta G/G term. Their unpublished f(a) table was rebuilt here, for constant nu only.

Each run is compared with an LCDM twin from the same phases. The predictions were frozen before any production run:
see `paper3/PREDICTIONS.md` (P1-P6). The code tests and every ruling so far are in `paper3/STAGE0.md` and
`paper3/STAGE1.md` (rulings 1-6). The code is `paper3/sim.py`, `paper3/linear.py` and `paper3/stats.py`, plus the
reading B exchange in `crates/gravity/src/pm.rs`.

`PROPOSAL.md` is not in the repo yet. For this round, `PREDICTIONS.md` and this runbook are complete. The emulator
round waits for the proposal and for Eli's next ruling.

## Authorisation and limits

- Eli has given the go for production (proposal section 8) for **this round only**: the matrix below. No emulator
  runs and nothing beyond this matrix.
- CPU only. No GPU or other paid compute.
- Branch rules: commit and push to `paper3-stage0` only. Never touch `main`, tags or `v2.2-dev`, and never force-push.
  Eli doesn't commit or push himself, so the session does it.
- **Pod limits:** 80 CPUs and 160 GB RAM per pod, with a hard stop at 12 hours. The pod's disk is lost at the stop,
  so anything not pushed is gone.

## Pod advice

- **How many pods:** 2 pods for one 12-hour window. Eli runs other experiments on the remaining pods.
- **Load per pod:** 10 workers at a time, 8 threads each. Memory is not the limit (about 2-4 GB per 256^3 run);
  CPU is.
- **Estimate:** about 240 runs, roughly 5 pod-hours on one pod. This is an estimate, not a measurement; step 5
  measures it.
- **Reading B cannot resume:** `Pm.from_state` needs exactly n^3 particles, and B runs have injected particles.
  Every B run has to start and finish inside one pod window.

## Instructions

1. **Build.**
   - `pip install maturin`, then build the extension from this branch (`pip install -e .` or
     `maturin develop --release`). The bindings `set_exchange`, `weights`, `exchange_stats` and `scale_momenta`
     exist only on this branch, so a PyPI install will not work.
   - Smoke check: run `pytest paper3/test_linear.py` and the S1 test from `paper3/stage1_tests.py`.
   - Stop and report if either fails.

2. **Write `paper3/production.py`, a job queue.**
   - One job is one run, run as its own process, with a stable id: reading, coupling, seed, phase, normalisation.
   - A job counts as done when its output file exists, so it is skipped on restart.
   - Shard the jobs with `--pod i --of N`. Workers and threads are flags, defaulting to 10 and 8.
   - Never start a B job that can't finish before the pod's 12-hour stop. A and C runs may use checkpoints.
   - `sim.run` builds the twin with `fixed=True` and no phase flip. Add the flip (`Gravity(..., paired=True)`) for
     the flipped member of each pair, and check that the model run inherits it (it copies the twin's `delta0`).

3. **The matrix** (the production setup in `PREDICTIONS.md`).
   - **Setup:** 256^3 particles, 512 Mpc/h, 200 steps from z = 49, fixed amplitude and paired phases. Seeds 1-4,
     each with its phase-flipped partner: 8 realisations.
   - **Couplings:** the flipped P1 fit, and onset nu = +0.02, +0.05, -0.02, -0.05 with z_on = 3.
   - **Twins:** LCDM via `linear.twin(bg)`. Dedupe where the onset couplings share one twin.
   - **A:** all 5 couplings.
   - **Uniform-G C** (`running_g_own`): all 5 couplings, with `ic_f` set to C's growing-mode f_delta at a_init (S7).
   - **B1 and B2:** flipped, +0.02 and +0.05 only, with split = 4 (ruling 4).
   - **P2 runs:** A, B1 and B2 on those 3 couplings again, with `extra_scale` set so that sigma8(z = 0) matches the twin.
   - **H1 head-to-head (P6):** LCDM, uniform-G C and C_BC at nu = -0.004, with S5b's cosmology and setup (256^3,
     1024 Mpc/h, normalised at z ~ 1000, `ic_f` on).
   - Count the jobs and print the list before starting.

4. **Outputs.** Every run writes small files to `paper3/out/production/<job_id>.json` or `.npz`:
   - P(k) at z = 2, 1, 0.5 and 0, plus closely spaced outputs around 0.5 and 0 (d ln a about 0.02) for
     f_delta = (1/2) dlnP/dlna;
   - the theta_pi spectra from `stats.py` at z = 0.5 and 0;
   - RSD multipoles (`cs.rsd_multipoles`) at z = 0.5;
   - FoF haloes (b = 0.2, at least 100 particles) as a mass function at z = 0;
   - `exchange_stats` for B runs, including the misplaced mass;
   - wall time and peak RSS.

   Do not commit particle snapshots.

5. **Time first.** Before launching everything, time one job each of A, B1 and C at production size. Report the
   timings, the projected pod-hours, and the number of pods needed to finish in one 12-hour window. Then launch.

6. **Push as you go.** Commit and push the results to `paper3-stage0` after each batch finishes, so nothing is lost
   when a pod stops.

7. **Score the predictions.** When all jobs are done, write `paper3/PRODUCTION.md`.
   - Score P1-P6 against `PREDICTIONS.md` exactly as frozen: pass or fail for each item, with the numbers, fails
     included.
   - Use the realisation-to-realisation scatter as the error bar.
   - Report C_BC against Bibiano & Croton as the recorded comparison, not a pass mark.
   - Then commit, push, stop and report. Do not start emulator runs or anything beyond this matrix.
