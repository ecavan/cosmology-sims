<!-- Excerpt of the figure notes: the paragraph make_numbers.py reads. -->
- **Reproduction (done before drawing): PASS.** C seed 4 and L seed 4 rerun on this Mac (symm built from pm-gravity
  9bdde3c, `--threads 3` where the pods used 8): both per-epoch CSVs are byte-identical to the committed
  r256g/symm_lc1_rs1_box128_l4.csv and r256f/symm_lc4_rs4_box512_l4.csv. The linear fields reproduce their committed
  log lines (rms 4.046 and 2.484).
- **Flood fill (flood_symm.py, committed flags, 3 workers):** identical to the committed flood CSVs in every column
  except the wall-clock `flood_s` (C at z = -0.013; L at z = -0.1 and -0.2).
- **Part B (run12.py, unchanged, paths pointed at the reruns):** C seed 4: all 24 columns but `t_s` equal
  r256l/b_C_l4.csv. L seed 4: 18 equal; the 6 mode purity/chance/skill columns differ, because the committed run used
  ARPACK's random start vector (before fb56c41): same-site mode skill 0.4519 (rerun) vs 0.4396 (committed), full
  coverage 0.5495 vs 0.5639. **That is a run-to-run spread of 0.012-0.014 in mode skill, larger than the
  0.004-0.006 the draft's "Eigenvalue solver" paragraph states** (n 1 landscape; not edited in the .tex).
- **cosmology-sims 2.1.4 is not on this code path:** kz3d has no dependencies and make_density.py imports numpy only.
  2.1.4 was installed in the pods' venv. The draft's "Initial conditions use cosmology-sims 2.1.4" looks wrong.
- Panels as requested; label maps use colours distinct from the two sign colours, chosen only so that touching labels
  differ. Slice iz = 128, chosen before any field existed (above).
