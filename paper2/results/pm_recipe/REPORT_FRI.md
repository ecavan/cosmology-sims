<!-- Redacted copy: machine names, IP addresses and home paths replaced (6 lines). sha256 of the original: b7fd15b8b5f6d571311b14c5c6de6d711be6fb26d2ea8931e42e48e6f1220344 -->
# Paper two overnight: report for Friday (final, 2026-12-18 09:35 UTC)

**Budget.** Two of the four pods, pod21 (pod 1) and pod33 (pod 2), up from about 03:37 UTC. Hard limits: no new start
after 14:00 UTC, and everything pushed by 15:00 UTC.

**Rules.** PREDICTIONS_20.md was pushed in 2e50e4a at 03:47 UTC, before any run. Pod 1's addendum (b63e207) fixed the
rung B gate details before any gate run. No rule was changed after seeing data.

**Details.**
- SUMMARY_256u.md: pod 1, the back-reaction ladder.
- SUMMARY_256t.md: pod 2, the loose ends.
- X3 files: r256s/x3.

**Status.** Every item has a result.
- X3 P2b finished at 09:25 UTC (ALL DONE); its results were pulled and pushed with this report.
- Pod 2's own runs are all complete.
- Large outputs stay on the Lustre home (~/runs_p2/pm256s/x3, ~/runs_p2/pm256t, ~/runs_p2/br20).

## Readings

| item | reading | rule | number | n | verdict |
|---|---|---|---|---|---|
| Pod 1, rung A: AsGRD (back-reaction on), our flood recipe on their density | skill above chance on scored epochs | z_score >= 2 on >= 75 % (and >= 3) of the scored epochs | 0 of 27 scored epochs (a = 0.61-0.84); z_score -0.19 to +0.15 on the 14 where it is defined, 13 undefined (purity = chance = 1) | 1 run (seed 4), 27 epochs | **"does not transfer", but degenerate** (see below) |
| Rung A: back-reaction on vs off (no reading) | domain-map change | none | sign differs in 0-0.26 % of cells condensed in both; 0.001-0.25 % condensed in only one run | 36 epochs, seed 4 | reported only |
| Pod 1, rung B gate 1 | beta = 0 reproduces the existing run | bitwise | CSV, 8/8 fields, 12/12 dump files byte-identical (C seed 11), with no --beta and with --beta 0 | 1 landscape | **PASS** |
| Rung B gate 2a (G5: L_C 8, z_star 1; addendum b63e207) | linear growth vs DLMW12 linear G_eff | \|measured/predicted - 1\| < 0.02 | 1.0724 against 1.1433 (ratio 0.938); post hoc with the measured field amplitude: 1.0786 (ratio 0.994), labelled, no reading | 2552 modes, k <= 0.1 | **FAIL** → rung B stops; no science run |
| Rung B gate 2b (C seed 4) | the same | the same | 1.00000 against 1 | 1 bin, 18 modes | PASS |
| Pod 1, rung C | limitation paragraph | none | SUMMARY_256u, "Rung C" | - | drafted |
| Pod 2, item 1: C chance mismatch | cause | 7/7 exact match on relabelling | label "control" reproduces r256g/chance_control.csv 7/7 exactly; label "C" reproduces r256q/chance_C.csv 7/7 | 7 | **explained: the shift-seed label** ("control" vs "C"); skill difference -0.0016 ± 0.0031, max 0.016 |
| Pod 2, item 2: X3 L, seeds 31-50 | mode vs flood, per comparison | mean > 0 and >= 2 SE, paired | same-site -0.066 ± 0.182; full coverage +0.166 ± 0.034 | 20 | mode beats flood at **full coverage only** |
| Pod 2, item 2: X3 P2b, seeds 31-50 | the same | the same | same-site +0.393 ± 0.142 (13 pairs with both skills finite); full coverage -0.016 ± 0.033 (20) | 20 | mode beats flood **same-site only** (2.8 SE) |
| Pod 2, item 3: output list | cause named if: checkpoints equal before the first extra output, field differs after it, and the refresh-1 control is equal | all three | equal at PM step 189; chi and pi differ in every cell at 190 (max 6.4e-5), particles and density equal; refresh-1 control bitwise equal | 1 landscape (C seed 11) | **cause named**: the eps refresh phase restarts at every output (run_with_pm_hook) |
| Item 3: effect | none | none | condensed fraction and piece counts equal at 30/30 epochs; flood skill 0.567226 against 0.567202 (Δ -2.4e-5); up to 0.9 % of cells move by 1-2 int8 steps by the scored epoch; a_1 left-censored on this grid | 1 | reported only |

## Deviations

1. **Rung A: the field substep.** AsGRD's As_Courant was set to 0.05, not the shipped 0.2. At our dx = L_C/2 the field
   went NaN within one cycle of switch-on with 0.2, in every 128³ test. This is a time-step setting, not physics.
2. **Rung A: variant "amg".** The pre-registered flood, stepping from a = 0.30, could not finish before 14:00 (10 steps
   took about 37 min; 161 remained). The reading was taken from variant amg, written down before any score: the flood
   steps from a = 0.56, the last dump before AsGRD switches its field on. Nothing else changed. The two all-dumps
   floods were stopped at about 07:00 UTC; they were this session's own jobs, and their outputs are unused.
3. **Rung A is degenerate.**
   - At L_C = 1 Mpc/h, z_star = 0.5 and dx = 0.5 Mpc/h, 69 % of their box is broken when the field switches on, and
     74-94 % is condensed afterwards. Ours is 0.38-0.44 at the scored epochs.
   - The broken region percolates, so the flood predicts one box-filling domain at every step.
   - Their field takes one sign: 99.9 % of condensed cells are positive by a = 0.75.
   - Skill is therefore about 0 by construction. The test cannot separate a working recipe from a failing one.
4. **Ladder order (the parent session's call, flagged for Eli).** Because rung A's null is degenerate, it was not
   treated as the rung "succeeding", and rung B's gates were run. Gate 2a failed, so rung B stopped before any science
   run, and rung C was written.
5. **Rung B gate 2a.**
   - The failure traces to the field lagging its background minimum, not to a code error. symm's field grows from the
     seed amplitude and reaches the minimum only by a ≈ 0.8, while the frozen prediction assumes it sits there from
     a* = 0.5.
   - The force normalisation was checked against DLMW12 eqs. (8), (17), (39)-(40) and (55)-(57). The branch implements
     eq. (57) without its phi-dot p term.
   - The gate was not changed. The code is on branch fu20-rungB-fifth-force (8247524), unmerged.
6. **Item 2 code.** The pods' copy (~/runs_p2/pm256i/repo) is identical to pm-gravity except run11.py's LOBPCG cap of 512. That
   is the copy item 3 and X3 S/C ran with. The driver is pm_recipe256s_x3.sh with only the last-start time changed.
7. **Item 3, a_1.** a_1 could not be compared: L1's first epoch (a = 0.80) already has a condensed site in both runs,
   so a_1 is left-censored.
8. **Pod 2 capacity.** X3 ran on 14 lanes (load about 31 of 80). A second driver instance was not added: the driver
   has no lock and would rerun landscapes in progress. Spare capacity on pod33, and pod 1 once its ladder ended at
   about 07:30, were lent to paper 3's overnight queue (recorded in cosmology-sims paper3/STAGE3.md).

## Open questions for Eli

1. **Rung A regime.** Rerun AsGRD in our regime, with a broken fraction near 0.4 when domains form? Options: a later
   aMG relative to astar, coarser cells, or a smoothed source. All are setup choices.
2. **Rung A and the ladder.** Does a degenerate null end the ladder ("first rung that succeeds"), or move it on, as the
   parent session decided overnight?
3. **Rung B validation.** Accept the post-hoc 0.994 match (measured field amplitude) as validation of the force? Or
   pre-register a new gate 2a with the field starting at its minimum, or a larger seed amplitude, and then run the C
   and P2a science (seeds 4-10, beta = 1)?
4. **Item 1.** Which shift-seed label should the paper's C numbers use? Follow-up 7's tables used "control" (skill
   0.602); follow-ups 12, 16, 17 and X3 used "C" (0.601). The difference is well inside every SE.
5. **Item 3.** Apply the proposed fix, which keeps the refresh state (k, a_ref, stale) across outputs and stores a_ref
   in the checkpoint, with its test? It changes all future trajectories at the float level relative to committed
   runs, so byte-identity checks would need a new baseline. At this landscape the effect on the measured quantities is
   at most 2.4e-5 in skill.
6. **X3 pattern.** Mode beats flood at full coverage in A (seeds 11-30) and L (seeds 11-30 and again on
   31-50), the large-L_C settings. On seeds 31-50, P2b (narrow wells) beats flood same-site only, at n = 13 pairs, where item 3's seeds
   11-30 gave +0.078 ± 0.062. Pre-register a scale-dependent rule? This repeats REPORT_THU question 5.

## Where things are

| what | where |
|---|---|
| Rules | PREDICTIONS_20.md (2e50e4a), pod 1 addendum (b63e207) |
| Pod 1 | SUMMARY_256u.md; r256u/; scripts/fu20_pod1/; runs in ~/runs_p2/br20 on Lustre; rung B branch fu20-rungB-fifth-force (8247524) |
| Pod 2 | SUMMARY_256t.md; r256t/ (item1, outlist); r256s/x3 (X3 L, P2b); scripts/pm_recipe256t_x3.sh, outlist_diag_pod.sh, item1_chance_label.sh; runs in ~/runs_p2/pm256s/x3, ~/runs_p2/pm256t |

All on branch pm-gravity of ecavan/cosmology-research.
