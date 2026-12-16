---
title: "Paper 3, plain-English draft: what happens to cosmic structure when matter and vacuum energy trade places"
subtitle: "Working draft for Eli, 2026-12-16. Preliminary results from the first production round; not for circulation."
geometry: margin=2.2cm
fontsize: 11pt
---

# What this paper is about

The standard model of cosmology, ΛCDM, treats dark energy as a fixed vacuum energy, Λ. Matter only
dilutes as the universe expands: double the size of the universe and the matter density drops by a
factor of eight (a⁻³).

Paper one studied a different idea, the **running vacuum**. Here the vacuum energy slowly changes,
and matter and vacuum energy trade energy. The trade is controlled by a single small number, **ν**.
With exchange, matter dilutes as a^(−3(1−ν)), slightly slower or faster than in ΛCDM depending on the
sign of ν. Paper one fitted this model to background data, such as distances and expansion rates.

**Paper 3 asks the next question: what does this do to structure?** That is, to galaxies, clusters and
the cosmic web. Linear theory, where density ripples are small, can be done with pen and paper. But
real structure is non-linear, so we need simulations. To our knowledge these are the first non-linear
simulations of the energy-exchange running vacuum.

# The catch: "matter is created" can mean several things

If matter and vacuum exchange energy, *where does the extra matter go* (or come from)? The background
equations do not say. This is a genuine modelling choice, so we simulate several readings:

| reading | what the exchange does, in words |
|---|---|
| **A** | Every particle gets slightly heavier or lighter. Mass changes locally, and nothing moves. |
| **B1** | New particles appear (or are removed) uniformly in space. New matter moves with the local flow. |
| **B2** | As B1, but new matter starts at rest. |
| **uniform-G C** | No particles change. Instead the strength of gravity, G, slowly varies in time. This is our own variant. |
| **C_BC** | A published running-G model (Bibiano & Croton 2016), rebuilt here for a head-to-head comparison. |

Each simulation is paired with an ordinary **ΛCDM "twin"**. The twin uses the same random starting
ripples and the same early matter content, so any difference we measure is caused by the exchange,
not by luck.

# The simulations

- **Size:** 256³ = 16.7 million particles in a box 512 Mpc/h across. One Mpc is about 3 million light
  years.
- **Time:** started when the universe was about 2% of its present size (z = 49), then evolved to today
  in 200 steps.
- **Couplings:**
  - the "flipped P1" fit from paper one;
  - four "switch-on" models where ν = ±0.02 or ±0.05 turns on at z = 3, when the universe was a quarter
    of its present size.
- **Noise control:** 4 seeds, each run with its mirror image (phases flipped), giving 8 realisations
  per model. This "paired and fixed" trick cancels much of the random noise.
- **Head-to-head with the literature (H1):** a separate set with Bibiano & Croton's own cosmology and
  ν = −0.004, in a box 1024 Mpc/h across.
- **Size of the round:** 240 simulations in total, run on two 80-core machines in about 2¼ hours
  (15:29-17:45 UTC, Dec 15). None failed.

The six predictions (P1-P6) were written down and **frozen before any simulation was run**. Every
prediction that fails is reported, and no pass mark has been moved.

# What we found (preliminary)

| # | question | verdict | in plain words |
|---|---|---|---|
| P1 | Do the simulations match pen-and-paper theory on large scales, within 1%? | 60/64 pass (FAIL as frozen) | Readings A and C agree within 0.4%. The 4 misses are all reading B on the flipped coupling, off by about 1.2%. |
| P2 | At equal clumpiness today, does B1 have less small-scale structure than A? | FAIL | The opposite: B1 has 1.5-2.8% *more* small-scale power than A. |
| P3 | A velocity identity that should hold exactly for reading B | FAIL as frozen, but see below | It holds to 0.1-0.5%, but the pass mark was tighter than the measurement noise. |
| P4 | Halo (cluster) counts versus the rough halo-model guess | FAIL | The direction is often right, but the effects are much smaller than the guess. |
| P5 | Does the "removal" step misplace any mass? | PASS | Exactly zero, and we checked that this is real (below). |
| P6 | Head-to-head with Bibiano & Croton's running-G model | PASS | Both our G-varying models match their own linear theory to 0.2%, and sit where predicted relative to the published number. |

**The successes.**
- **The code reproduces linear theory** for readings A and C, and for B with the switch-on couplings,
  within a fraction of a percent. That is the basic sanity check of the whole pipeline.
- **The literature comparison works.** For ν = −0.004 on large scales:
  - our uniform-G model gives 6.6% more power than ΛCDM;
  - the rebuilt Bibiano & Croton model gives 18%;
  - Bibiano & Croton reported 14.2%.
  Both offsets (−6.4% and +4.0%) are the sizes we predicted beforehand. Cluster counts rise in the
  expected order: ΛCDM 12,982, then uniform-G 15,062, then Bibiano & Croton 18,688.

**The surprises, and what they taught us.**
- **Reading B1 makes more small-scale structure, not less.** We predicted that uniformly created
  matter would smooth things out. We checked that the new particles move exactly as designed: with the
  local flow in B1, at rest in B2. So it is not a velocity bug. The likely cause is the definition of
  B1 itself, which places new matter on a uniform pattern, and that is a modelling question for Eli.
- **The 1.2% miss in P1 is a code limitation, not physics.** When matter is *removed* (the flipped
  model), the code takes most of it uniformly per volume, but only 69-82% of each step at our grid
  resolution. The rest is taken in proportion to particle mass, and that leaves the large-scale ripples
  slightly too weak. This predicts a 1.2-2.3% deficit, matching what we see. An earlier small test
  missed it because it ran at very low clumpiness.
- **The P3 identity actually holds.** Using a statistic added after the freeze, and labelled as such,
  the identity is satisfied to 0.1-0.5% (D/ψ = 0.999-1.005). It failed only because the frozen pass
  mark was below the noise floor of the measurement.
- **One reported number was wrong because of a bug, and we found it.** The redshift-space statistic
  ("RSD") ignored particle masses, so reading B's light new particles were over-counted. The +22.8%
  number is therefore invalid. The bug is fixed and tested, but the number needs new runs, because the
  saved snapshots do not store velocities.

**Audit after the round.**
- Every measurement that involves mass was checked for using particle weights, each with a unit test.
- Only two functions were wrong (halo finding and RSD), and only RSD affected a reported number.
- Re-measuring the saved snapshots reproduced every stored spectrum and halo catalogue exactly.
- No verdict changed.

# What is still open (decisions for Eli)

1. **Fix the removal step.** Should mass be removed exactly uniformly per volume, with a test at
   realistic clumpiness, before any rerun?
2. **Rerun RSD.** Rerun the 16 B1/A simulations at z = 0.5 with the fixed RSD code? That is about
   16 × 15 minutes.
3. **The definition of B1.** Is placing new matter on a uniform pattern the definition we want? It is
   what makes B1 clumpier than A.
4. **Halo masses and P3.** Which halo-mass convention were the halo guesses meant for, and was a P3
   pass mark below the noise floor intended?
5. **The emulator round.** About 3,000 larger runs. This waits for Eli's separate go-ahead.

# Where everything lives

- **Repository:** `ecavan/cosmology-sims`, branch `paper3-stage0`, folder `paper3/`.
  - `PREDICTIONS.md`: the frozen predictions.
  - `STAGE2.md`: full scored results, with the original and re-scored tables side by side.
  - `out/production/`: every run's small result files, plus `manifest.jsonl`.
- **Snapshots:** one realisation per model at z = 0, 8 GB, on the cluster's persistent home in
  `~/p3/out/snapshots`, not in git.
