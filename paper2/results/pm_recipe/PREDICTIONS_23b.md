<!-- Redacted copy: machine names, IP addresses and home paths replaced (8 lines). sha256 of the original: 0dab53df4a527c2867ffccaac0813c0720ddd74ec8daa98f04849aa2354aa59e -->
# Pre-registered rules for follow-up 23b (2026-12-19, about 14:30 UTC, pod 5 = pod38)

Written and pushed before any FU23b run. Eli's FU23b ruling is the source. Everything in PREDICTIONS_23.md not changed
here stands. The last-start limit is unchanged: no new start after 00:45 UTC; everything pushed by 01:45 UTC
(2026-12-20). No extras.

FU23 item 1 is recorded as FAILED (test 2 mark 1); nothing ran under it.

## Item 3 (skill-and-force grid)

Written by the item 3 worker, before any item 3 run.

**Released from the gate.** Eli's ruling releases item 3 from item 1 because it does not call run11.local_counts. That
was checked in the scripts (scripts/fu23_item3/), by grep for imports and calls:
- symm (Rust);
- flood_symm.py, which imports common;
- chance_baseline.py's functions through score.py: chance_baseline imports common and flood_symm;
- a1scan.py, which imports flood_symm;
- geff_pred_chi.py: numpy and scipy only.

None imports run11 or calls local_counts. Item 3 starts now, beside the gates, within 16 threads.

**Grid (changed from 26f07a4 only in the L_C 4 box).**

| L_C (Mpc/h) | box (Mpc/h) | n | dx | z_star | scored epochs |
|---|---|---|---|---|---|
| 8 | 512 | 128 | 4 = L_C/2 | 1, 0.5, 0.2 | 1.05 a*, 1.15 a* |
| 4 | **256** | 128 | 2 = L_C/2 | 1, 0.5, 0.2 | 1.05 a*, 1.15 a* |

- So all 12 cells now run. 26f07a4's "not runnable" for L_C 4 is withdrawn by the ruling.
- For L_C 4, every run is at box 256: the beta = 0 runs, the beta = 1 runs whose fields give the boost, and any
  step 2 runs.
- The boost is geff_pred_chi.py DIR 256 128 4 z* 1, mode-weighted over k <= 0.1 h/Mpc at box 256: k_f = 0.0245, so
  bins 1-4.
- glin: make_density.py --n 128 --box B --seed s --smooth 0, for B = 512 and 256.

**Unchanged from 26f07a4:**
- seeds 11-17; beta 0 and 1;
- 36 outputs every 0.01 a* from 0.80 a* to 1.15 a*, and the pmsteps rule at 1.15 a*;
- flood mode A and chance (200 shifts, at least 8 L_C, label "G5Z<L_C>_<z*>");
- the usable rule:
  - skill: mean >= 0.3, mean - 2 SE > 0, at least 5 of 7 finite;
  - force: mean boost - 2 SE >= 1 % (X2);
- the outcome "no setting with skill and force on this grid" if no cell is usable;
- step 2:
  - selection: the usable cell with the largest mean boost; ties to the earlier epoch, then the larger z*;
  - runs: beta 1 and 2, the beta 1 grid runs reused;
  - FU22's survives / degrades / unclear marks.

**Sizing** (FU22 item 2 timings: n 128 symm 50 s on 8 threads; floods 200-335 s with 4 workers):
- 6 setups × 7 seeds × 2 betas = 84 symm runs, 60-90 s each on 2 lanes of 8 threads: about 55 min.
- 42 beta = 0 floods with chance at 2 epochs, 4 at a time with 4 workers each: about 65 min.
- The boosts: about 10 min.
- So the grid takes about 2.2 h from launch.
- Step 2, if any cell is usable: 7 symm runs and 14 floods, about 35 min.
- At most 16 threads throughout. Disk: about 10 GB.
- Item 3 remains first in the cut order.

**Outputs.** Small files in results/pm_recipe/r256z/item3; SUMMARY_256z_item3.md, pushed in stages, final by 00:30 UTC.

## Gates B1, B2 and item 2 (written by the items 1-2 worker, 2026-12-19 about 14:35 UTC, before any B1, B2 or item 2 run)

**Finding (FU23, recorded as a finding).** Single-vector eigsh, as run11.local_counts uses it, undercounts exactly
repeated eigenvalues on the uniform torus: 3 vs 7 (dx/L_C = 1/3) and 45 vs 57 (2/3). Dense diagonalisation gives 7
and 57 (r256z/item1/test2_diag.log). The undercount also happens with ARPACK's own random start: 7, 7, 7 and 48, 45, 45.

**Code and "the production call".**
- Code: ~/runs_p2/pm256z/repo, the FU23 code (r256z/item1/code_md5.txt). That is the pods' X3 copy plus the lattice factor
  (e3e8be3) plus the fixed v0 (fb56c41). The solver is not changed tonight.
- The production call for one component is run11.local_counts' eigen lines, unchanged:
  - v0 = default_rng(0).standard_normal(m);
  - eigsh(which='SA', tol=1e-10), with k = 1, then 4, 16, 64, ..., capped at 512 and at need;
  - scipy's default ncv = min(m, max(2k + 1, 20));
  - dense eigh for m <= 400;
  - N_D = the number of returned eigenvalues < 0.
- need = 4001, i.e. part B's cap of 4000 plus 1. So every component gets an exact count up to the cap.
- These lines are reproduced verbatim in python/walls/gate_fu23b.py (prod_count, components). A consistency check sums
  prod_count over the components in local_counts' order (deepest first) with its cap of 4000, and must equal
  local_counts' own N_D. If it does not, the gate's mirror of the production call is wrong, and that gate fails.

### Gate B1 (replaces FU23 test 2)

**Cases.** The two torus cases of test_fu23_lattice.py:
- dx/L_C = 1/3: box 256, L_C 3, a 2.2, f = 1/18;
- dx/L_C = 2/3: box 128, L_C 0.75, a 2.0, f = 2/9.

Each uses a periodic 16³ lattice with eps_i = -0.9 + 0.05 xi_i, where xi = default_rng(seed).standard_normal((16, 16, 16)),
for seeds 0, 1 and 2. eps is used as given, without clipping to [-1, cap].

**V and the production count.** V = (a² f) eps, as run11.setup builds it, then run11.local_counts(V, a, cap=4000, f=f).

**Dense threshold rule.**
- The dense count is the number of eigenvalues < 0 of numpy.linalg.eigvalsh, on the same matrix local_counts builds:
  H = -lap + V restricted to its component.
- Here every eps_i < -0.5, so the first threshold (-0.5) selects the whole torus as one component of 4096 sites. The
  dense count uses that component's matrix, and the same threshold, eigenvalue < 0.
- If local_counts does not return exactly one component of 4096 sites at threshold -0.5, the mark cannot be evaluated,
  and it counts as failed.

**Marks, per case and seed** (6 in all):
1. N_D from run11.local_counts equals the dense count exactly;
2. the lowest eigenvalue local_counts returns equals the dense lowest eigenvalue to 1e-8 relative.

B1 passes only if both marks hold in all 6.

### Gate B2 (real landscapes)

**Landscapes** (named before running).
- X3 setting A, seed 31: ~/runs_p2/pm256s/x3/A/runs, scored z -0.117 (FU21 (a)).
- X3 setting L, seed **31**: ~/runs_p2/pm256s/x3/L/runs, scored z -0.2.
- Why L seed 31: it is the first X3 L seed and the same seed index as the A landscape. It is chosen before any
  component of it is examined, and its density dumps (17) and fields are on Lustre (checked 14:29 UTC), so no
  regeneration is needed.

**The operator.** Exactly as part B builds it: V = run11.setup(...)[-1](a) at the scored a, from the density dumps,
with f = lattice_f(box, L_C) = 1/8. The components and their matrices come from local_counts' own thresholding and
dilation.

**(a) Every component with m <= 5000 sites.**
- Compare the production call's N_D with the number of eigenvalues < 0 of numpy.linalg.eigvalsh on the same matrix.
- **Mark: identical in every component.**
- Reported: the components compared, total N_D (production and dense), and every mismatch (component, m, both counts).

**(b) Every component with m > 5000 sites.**
- Compare the production call's N_D with the same call with k and ncv doubled, for start seeds 0, 1 and 2.
- "The same call with k and ncv doubled" means every eigsh call of the production sequence with k doubled (2, then 8,
  32, ..., cap 1024, need doubled) and ncv = 2 × min(m, max(2k_prod + 1, 20)), with v0 = default_rng(s).standard_normal(m).
- **Mark: identical in every component and seed.**

**B2 passes** only if (a) and (b) both hold for both landscapes, and both consistency checks hold.

### Item 2: A3s, exactly as registered in PREDICTIONS_23

- **Runs only if FU23 test 1 (passed, 37c65ef), B1 and B2 all pass.** Then: the pilot seed 91, the scored z fixed and
  pushed, then seeds 71-90, with nothing new after 00:45 UTC.
- **If B1 or B2 fails,** item 2 is not run. The report gives by how much N_D differs and in which components. Replacing
  the solver is a new item for Eli, with its own regression check, and is not done tonight.

**Sizing.**
- B1: seconds (six 4096-site eigvalsh).
- B2: production part B on one landscape takes about 80 s. Dense eigvalsh is about 1-60 s per component, for components
  up to 5000 sites. The components with m > 5000 take up to about 20 eigsh calls each (3 seeds, doubled).
- B2 runs as 6 worker processes with 8 BLAS threads each, at most 48 threads, next to the other worker's 16. Estimated
  0.5-2 h for both landscapes.
- Item 2, if it runs: as PREDICTIONS_23. 12 lanes (at most 60 threads, fewer while the other worker runs), about 0.5 h
  for the pilot plus 3.5-4.5 h. It must start by about 19:00 UTC to finish well before 00:45.


## FU23b extension (precision only, no reading), written by the items 1-2 worker, 2026-12-19 20:55 UTC, before any extension run

**Why.** Eli, 20:05 UTC: "Keep running stuff until the pods die or I tell you to stop." Pod 5 (pod38) has been idle
since 18:23 UTC.

**Scope.**
- This adds seeds to a measurement that already ran under FU23b: item 2, setting A3s. It adds no reading and changes no
  rule. There is no new setting, and no solver or v0 change.
- Item 3's step 2 stays unrun: its gate failed. Gates B1 and B2 are not rerun.

**Runs.**
- A3s exactly as item 2: L_C 3, R_s 3, box 384, n = np = 256, z_star -0.3, noise 0, cap 30, deconv 2, dumps from
  a = 0.6 every 4 PM steps; --outs 0.25,0.1,0,-0.1,-0.17; pmsteps 209; scored z -0.17 (the pilot's, unchanged).
- symm with 3 threads, then flood mode A with 5 workers. chance_baseline with 200 shifts, label "A3s". Part B through
  run23.py.
- The code is the one item 2 ran: ~/runs_p2/pm256z/repo, run11.py md5 9eeded4a494ac65cdf1c5f889f6fd7c0, as
  r256z/gates/code_md5.txt.
- **Seeds 92-139** (n = 48). These are new seeds: 71-90 are item 2's, and 91 was the pilot, which is never scored.
  glin comes from make_density.py --n 256 --box 384 --seed l --smooth 0.
- Driver: scripts/pm_recipe256z_ext.sh 16 (6608317). 16 lanes, at most 80 threads; the other worker has nothing
  running.
- Outputs:
  - floods in r256z/A3s next to item 2's (new file names only);
  - chance in r256z/chance_A3s_ext.csv;
  - part B in r256z/ext.
- Item 2's files are never written.

**Time guards.**
- No seed starts after 23:45 UTC. The slowest item 2 seed took 981 + 3716 s, so any seed ends by about 01:05.
- chance and part B do not start after 01:05 UTC. Everything else follows PREDICTIONS_23 (00:45 last start for the
  rest, >= 150 GB free).

**What is scored.**
- If every seed 92-139 finishes, all 48 are scored.
- If not, only the contiguous block 92..k of seeds whose floods completed is scored (at least 3 seeds), so that the
  seeds scored do not depend on which ran fastest. This rule is fixed now.

**Reported (no reading, no claim).**

Every number is mean ± SE (sd/√n) with n, over landscapes with finite skill (both skills finite for differences):

| quantity | sets |
|---|---|
| full-coverage flood skill | (i) extension alone; (ii) pooled with item 2 (seeds 71-90 + the extension) |
| full-coverage mode skill and mode - flood (paired) | (i) and (ii) |
| same-site mode - flood (no claim) | (i) and (ii) |

**Item 2's registered reading stays on n 20** ("matches": +0.119 ± 0.031, n 20). The extension and pooled numbers are
reported separately and do not change it. The FU22 verdict "rule fails" stands.

**Extension stopped, 2026-12-19 21:22 UTC.** Eli, about 21:20 UTC, decided to give all five pods, pod38 included,
to paper 3 Round 6. The driver's process group on pod38 was stopped at 21:22 UTC, about 25 min after launch. At that
point seeds 92-107 were in their first flood; no seed had finished its flood.
- Per the contiguous-block rule above (at least 3 complete seeds), nothing from the extension is scored. All 48 seeds
  92-139 are "not done".
- The partial fields and dumps stay on disk; nothing was deleted.
- Item 2's registered reading (n 20) is unaffected.
