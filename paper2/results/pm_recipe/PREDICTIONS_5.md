# Pre-registered expectations for follow-up 5 (instructor 2026-12-12)

Written, committed and pushed **before step 2 runs**: no symm output, flood or score at z = -0.3 or -0.4 exists for
either setting when this file is committed.

Settings (as in PREDICTIONS_4.md): **A** L_C 2, R_s 2, box 256; **control** L_C 1, R_s 1, box 128. Both 256^3,
z_star = -0.3, same flags and pipeline as r256d.

## Step 1 (analysis only, no new runs)

- **Landscapes:** the existing 20 (lseed 1-10 per setting) at z = -0.1 and -0.2.
  - Seeds 1-3: control from r256, A from r256c.
  - Seeds 4-10: r256d.
- **Columns tabulated per landscape:**
  - purity;
  - wall share / baseline;
  - predicted and measured domains;
  - broken fraction;
  - largest-piece fraction of the broken region;
  - largest predicted and largest measured domain share.
- **Statistic:** Spearman rank correlation of purity with each column, separately for A and control, per z, with n.
- **Where the numbers come from:**
  - **Broken fraction** (fraction of sites with eps < 0) and **largest-piece fraction of the broken region** (largest
    periodic connected piece of eps < 0 / all eps < 0 sites) are computed from the saved fields.
  - **Seeds 1-3 have no saved fields.** Their largest-piece fraction is missing, so that column has n = 7. Their
    broken fraction comes from the flood CSV (`broken_frac`, the same definition).
  - **Largest domain shares** for seeds 1-3 come from `r256/score.md` and `r256c/score.md`; for seeds 4-10 they are
    computed with the functions of `recipe_score.py`.
- No interpretation beyond the numbers.

## Step 2 (age test)

**Question:** is A's lower purity because the L_C = 2 field is dynamically younger at a given z?

**Runs:**
- A and control, lseed 4-10, the same landscapes (same glin seeds, same flags).
- The runs are extended to z = -0.4: `--outs 0.25,0.1,0,-0.1,-0.2,-0.3,-0.4`, z_star = -0.3 unchanged.
- `--pmsteps 226` instead of 211. The PM schedule is log-spaced from a = 0.02 to the last output, and 211 steps to
  z = -0.2 is the r256d step size. 226 keeps that step size to z = -0.4: 200 x ln(83.3) / ln(50) = 226.1.
- The z = -0.1 and -0.2 values therefore need not equal r256d's to the last digit. The differences are reported
  (reproduction check).
- Floods at z = -0.1, -0.2, -0.3, -0.4. Script `scripts/pm_recipe256e.sh`, outputs `results/pm_recipe/r256e/`.

**Reference:** C = the control's mean purity at z = -0.1 over lseed 4-10 from these runs.

**Statistics:**
- A(z) = A's mean purity at z; SE = sample std / sqrt(n), n = 7 each.
- SE_D(z) = sqrt(SE_A(z)^2 + SE_C^2).
- Domain counts: N_A(z) = A's mean measured domains at z; N_C = the control's at z = -0.1; SE_N(z) is formed the
  same way.

**Readings (fixed now):**
- **"age":** at some later z in {-0.2, -0.3, -0.4}, both of these hold:
  - |A(z) - C| < 2 SE_D(z);
  - A's measured domain count has fallen to the control's, i.e. N_A(z) <= N_C + 2 SE_N(z).
- **"not age":** A(z) <= C - 2 SE_D(z) at every z in {-0.1, -0.2, -0.3, -0.4}. A's purity stays at least 2 SE below
  at every epoch.
- **Neither:** any other outcome, stated plainly. Examples: purity comes within 2 SE but the domain count does not
  fall; or A is within 2 SE at -0.1 already.
- PASS / PARTIAL / FAIL (marks unchanged from PREDICTIONS_4.md) are reported per setting and z, but do not decide the
  reading.
