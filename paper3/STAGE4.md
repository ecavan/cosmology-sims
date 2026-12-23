# Paper 3, Stage 4: round 3 (2026-12-18 evening queue), scored against PREDICTIONS.md "Round 3"

Final, 2026-12-19 02:06 UTC. Rounds 1-2 (STAGE2.md, STAGE3.md) are not changed. Pods node25, node08, node11 (from
15:28 UTC); no job starts after 02:00 UTC; everything pushed by 02:45 UTC. Predictions: a27fd0c (+ (c) clarification
f378900/6fef6cc), pushed before any round-3 run. Budgets: 1.3 x STAGE3's measured peaks; jobs shared across pods
through claim files ($P3_WORK/r3/claims).

## Readings (PREDICTIONS.md "Round 3" and extras (1)-(4); all registered before their data)

| item | reading / rule | value | n | verdict |
|---|---|---|---|---|
| (a) unit test | removed field's fundamental mode < 2 % of its mean, misplaced 0 | 4/4 Rust tests pass | - | PASS |
| (a) no-change check | A, twin, creation-only B1 bitwise equal to round 1 | 3/3 bitwise | - | PASS |
| (a) gate | flipped B1 and B2 within 0.3 % of the ODE at every z (k <= 0.05) | max \|dev\| 0.28 % (B2, z = 0) | 2 each | **PASS** |
| (a) round 3: P1, flipped B (frozen 1 %) | | B1 max \|dev\| 0.15 %, B2 0.27 % | 16 | **PASS 8/8** (round 1: 4 fails) |
| (a) P2 flipped B1/A (frozen 0.93-0.99) | | 1.0428 ± 0.0016 | 16 | FAIL (round 1: 1.0225) |
| (b) B1/A at 512^3, nu = +0.05, s8 (no mark) | against 1.028 (256^3) | 1.0449 ± 0.0041; paired 512/256 +1.88 ± 0.41 % | 4 | B1's excess grows with resolution |
| (c) growth history | validity: P_hist/P_B within 0.5 % (k <= 0.05) at every z | first runs: -4.2 to -3.1 % (amplitude bug); v2: +0.70 % (z = 0.5), +1.17 % (z = 0) | 8 | **INVALID** (no reading) |
| (d) Kaiser (post hoc, no runs) | | linear +4.86 %, with measured f +4.42 ± 0.02 % vs measured +2.62 ± 0.12 % | 8 | - |
| X1 | (b) at n 8 | 1.0417 ± 0.0028; paired +1.33 ± 0.37 % | 8 | grows with resolution |
| X2 / X2-v2 | (c) at n 16 | INVALID / INVALID (+1.15 % at z = 0) | 16 | **INVALID** |
| X4 / X6 | 512^3 flipped B1 deficit within 2 SE of zero at every z (J) | -0.15 ± 0.01 % (z = 0), +0.12 % (z = 1) | 4 / 8 | **FAIL** (residual tiny but resolved; old removal -2.05 %) |
| X5 | (c) at 512^3 | validity +0.95 % at z = 0 | 4 | **INVALID** |
| X7, X11, X15 | P1 flipped B, seeds 9-40 | identical to seeds 1-8 (max 0.27 %) | 8, 24, 32 | PASS (all z) |
| X8 / X8-v2 | (c) for B2 | INVALID / INVALID | 8 | **INVALID** |
| X9 | (b) seeds 5-6 at 512^3 | 1.0368 ± 0.0043; paired +0.23 ± 0.36 % | 4 | no change at 512^3 for these seeds |
| (b) + X1 + X9 | all 512^3 B1/A, seeds 1-6 | **1.0400 ± 0.0023** vs 1.0301 ± 0.0018 at 256^3; paired **+0.96 ± 0.31 %** | 12 | grows with resolution (3.1 SE), by less than n 4 suggested |
| X13 | 256^3 R; P3 RSD (frozen +4 to +6 %) | 1.0312 ± 0.0011; +2.66 ± 0.06 % | 48 | RSD **FAIL** |
| X14 | P2 B2 below B1 | B2/A 1.1189 ± 0.0016 > B1/A 1.0312 | 48 | **FAIL** |

**Cuts:** none of the registered items. Not registered (with reasons in PREDICTIONS): B2/A at 512^3 (capacity), a
2x finer PM mesh at 256^3 (needs a code change).

## (a) Pm::remove fix: code and unit test (done 15:42 UTC)

- Commit 3a56623 (crates/gravity/src/pm.rs `remove`, crates/gravity/tests/weights_exchange.rs).
- Rust tests on the pod (cosmology-sims-gravity, tests/weights_exchange.rs): **4/4 pass**, including the new
  `removal_uniform_per_volume_clustered` (clustered box: misplaced 0; removed field's fundamental mode < 2 % of its
  mean; a numpy prototype gave 0.5 % for the new scheme and 8.5 % for the old). The two earlier removal tests pass.
- Package rebuilt from 3a56623 into $VENV_p3r3 (clone $P3_WORK/r3/fix); paper3 Python tests 6/6 pass.
- The gate scorer (round3_gate.py) was dry-run on round 1's runs (old removal): bitwise checks True, gate FAIL with
  B1 -1.27 % and B2 -1.20 % at z = 1, as expected. The gate and the no-change check are scored automatically on each
  pod when their 7 jobs finish (r3watch.sh); the 64-job rerun starts only on "GATE PASS".

## (a) Gate and no-change check (scored ~16:45 UTC by round3_gate.py on each pod; out/round3/gate.txt)

bitwise A_flipped_fa_s1p: True
bitwise twin_flipped_fa_s1p: True
bitwise B1_nu+0.05_fa_s1p: True
| reading | z | dev per realisation (s1p, s1m) | mean dev | |mean| < 0.003 |
|---|---|---|---|---|
| B1 | 2.0 | +0.00036, +0.00025 | +0.00031 | True |
| B1 | 1.0 | +0.00107, +0.00116 | +0.00112 | True |
| B1 | 0.5 | +0.00002, +0.00000 | +0.00001 | True |
| B1 | 0.0 | -0.00119, -0.00165 | -0.00142 | True |
| B2 | 2.0 | +0.00036, +0.00025 | +0.00031 | True |
| B2 | 1.0 | +0.00177, +0.00186 | +0.00182 | True |
| B2 | 0.5 | +0.00231, +0.00244 | +0.00237 | True |
| B2 | 0.0 | +0.00278, +0.00282 | +0.00280 | True |
GATE PASS

- **No change outside removal: confirmed.** With the fixed build, A_flipped_fa_s1p (no exchange),
  twin_flipped_fa_s1p and B1_nu+0.05_fa_s1p (creation only) reproduce round 1's P(k) bitwise (3/3).
- **Gate: PASS** (both B1 and B2, every z, |mean dev| < 0.3 %, n 2 each). The round-1 deficit of -1.2 % at z <= 1 is
  gone: B1 +0.11 % at z = 1, -0.14 % at z = 0; B2 +0.18 % at z = 1. B2 at z = 0 is the closest to the mark
  (+0.280 %, both phases +0.278/+0.282 %), so B2's residual is not zero but inside 0.3 %.
- The 64-job round-3 rerun started automatically on "GATE PASS" (r3watch.sh).

## (a) Round 3: flipped B1 and B2 with the fixed removal, seeds 1-8 (64 jobs, done ~18:00 UTC)

score_production.py unchanged (round3_score_P.py), B from out/round3/flipped, twins/A/C from round 1 (seeds 1-4) and
round 2 3c (seeds 5-8); full output out/round3/flipped_r3_score.md. Each cell mean ± SE (n 16).

| P1 (fa): P/P_twin (k <= 0.05) / ODE - 1 | z = 2 | z = 1 | z = 0.5 | z = 0 | frozen 1 % | 0.3 % gate |
|---|---|---|---|---|---|---|
| B1, round 3 | +0.0003 | +0.0011 | -0.0000 | -0.0015 | **PASS 4/4** | within at every z |
| B2, round 3 | +0.0003 | +0.0018 | +0.0023 | +0.0027 | **PASS 4/4** | within at every z |
| B1, round 1 (old removal; STAGE2) | -0.0013 | -0.0127 | -0.0121 | -0.0125 | FAIL 3/4 | |
| B2, round 1 | -0.0013 | -0.0121 | -0.0099 | -0.0086 | FAIL 1/4 | |

- **P1 for flipped B now passes** (8/8 rows), so round 1's 4 P1 fails were the removal scheme. P1 overall for B
  (round 1's onset rows unchanged, flipped rows from round 3) has no fail left.
- Not changed by the fix, as before: P3 f_theta passes (max 0.0023 vs 0.0053 at z = 0.5); P5 misplaced/removed is
  1.5e-9 ± 0.9e-9 (n 16; the new counter includes empty cells), PASS.
- **Changed by the fix (reported, no new mark):** P2 flipped B1/A at fixed sigma8 rises from 1.0225 ± 0.0019 (round 1,
  n 8) to **1.0428 ± 0.0016 (n 16)**; B2/A from 1.098 to 1.1226 ± 0.0022. P2 still FAILs (B1 above A). Flipped RSD
  (no mark) +0.80 ± 0.13 %.

**X7 (extra): seeds 9-12, same code (n 8; out/round3/x7_score.md).** P1 B1 +0.0003/+0.0011/-0.0000/-0.0016, B2
+0.0003/+0.0018/+0.0023/+0.0027 at z = 2/1/0.5/0: all PASS, all within 0.3 %. P2 B1/A 1.0473 ± 0.0027, B2/A
1.1278 ± 0.0034. Same as seeds 1-8 within SEs.

## (c) Growth-history test: first runs INVALID (amplitude bug); corrected v2 runs under way

| run | validity: P_hist/P_B - 1 (k <= 0.05) at z = 2 / 1 / 0.5 / 0 | E_B | E_H | q | verdict |
|---|---|---|---|---|---|
| (c), seeds 1-4, n 8 | -4.17 / -3.89 / -3.61 / -3.14 % (mark 0.5 %) | +0.0280 ± 0.0020 | -0.0576 ± 0.0005 | -2.13 ± 0.16 | **INVALID** |
| X2 (extra), seeds 5-8, n 8 | -4.17 / -3.90 / -3.64 / -3.18 % | +0.0298 ± 0.0027 | -0.0567 ± 0.0006 | -2.03 ± 0.22 | **INVALID** |
| X8 (extra, B2), seeds 1-4, n 8 | -4.20 / -3.94 / -3.68 / -3.20 % | +0.1141 ± 0.0027 | -0.0768 ± 0.0006 | -0.68 ± 0.02 | **INVALID** |

- The registered validity check failed in every run. Cause (found 18:20 UTC, before any rerun): the runs started
  2.2 % low in delta (round3_hist.py multiplied B's s8 factor by ic_growth(tw)/ic_growth(bg) = 0.978, which the
  core's own displacement already applies). PREDICTIONS.md records the bug and registers corrected reruns
  ((c)-v2, X2-v2, X8-v2: same seeds, checks and reading) before they ran; the invalid numbers above are not a reading.
- With the start low by 4.4 % in power, the q values above mean nothing; they are listed only so the invalid runs are
  on record. Files: out/round3/c_main.txt, x2_s5-8.txt, x2_n16.txt, x8.txt.

## (b) B1/A at 512^3, nu = +0.05 onset, s8 (n 4; complete 18:4x UTC)

round3_score_b.py, out/round3/b_main.txt. R = P_B1/P_A, mode-weighted over 0.5 < k <= 1 h/Mpc, z = 0. No mark.

| | R | n |
|---|---|---|
| 512^3 | **1.0449 ± 0.0041** | 4 |
| 256^3, same realisations | 1.0256 ± 0.0025 | 4 |
| 256^3, seeds 1-4 (STAGE3 reference) | 1.028 ± 0.002 | 8 |
| 512^3 / 256^3 - 1, paired | +0.0188 ± 0.0041 | 4 |

- At n 4, B1's excess over A grows at higher resolution, from +2.6 % to +4.5 % (per realisation +1.4 to +3.0 %).
  With X1 and X9 (n 12, below) the growth is +0.96 ± 0.31 %: still there, smaller. "B1 above A" is not a resolution
  artefact; its size is not converged at 256^3.

## (c)-v2, X2-v2, X8-v2: growth-history test, corrected runs (done ~19:30 UTC)

round3_score_c.py; out/round3/c_v2.txt, x2_v2_s5-8.txt, x2_v2_n16.txt, x8_v2.txt.

| run | validity: P_hist/P_B - 1 (k <= 0.05) at z = 2 / 1 / 0.5 / 0 | E_B | E_H | q = E_H/E_B | verdict |
|---|---|---|---|---|---|
| (c)-v2, seeds 1-4 | +0.15 / +0.43 / **+0.70** / **+1.17 %** (mark 0.5 %) | +0.0280 ± 0.0020 | +0.0073 ± 0.0002 | 0.269 ± 0.019 (n 8) | **INVALID** |
| X2-v2 (extra), seeds 5-8 | +0.15 / +0.42 / +0.68 / +1.13 % | +0.0298 ± 0.0027 | +0.0072 ± 0.0002 | 0.256 ± 0.026 (n 8) | **INVALID** |
| X2-v2, seeds 1-8 | +0.15 / +0.42 / +0.69 / +1.15 % | +0.0289 ± 0.0016 | +0.0072 ± 0.0001 | 0.262 ± 0.016 (n 16) | **INVALID** |
| X8-v2 (extra, B2), seeds 1-4 | +0.12 / +0.37 / +0.63 / +1.10 % | +0.1141 ± 0.0027 | -0.0138 ± 0.0004 | -0.122 ± 0.005 (n 8) | **INVALID** |

- **As registered, all four are INVALID:** the large-scale match to B fails at z <= 0.5 (0.6-1.2 % against 0.5 %).
  No "history explains it" reading is made.
- Post hoc (not a reading): the history runs match B's *linear theory*, and B's own run does not. At z = 0, s1p:
  P_B1/P_twin = 0.9881 against the ODE's 1.000 (the round-1 normalisation offset of B at s8, STAGE2: 0.4-2.2 % low),
  and P_hist/P_twin = 0.9881 x 1.0117 = 0.9997. So the check fails on B's known large-scale offset, which builds up
  after onset (+0.15 % at z = 2 to +1.2 % at z = 0), not on the history run.
- Post hoc, for orientation only: q is 0.26 ± 0.02 (n 16) for B1 and negative for B2, far from 0.70. Correcting the
  history runs down by B's 1.2 % large-scale offset would lower E_H, not raise it. On these numbers growth history
  would account for about a quarter of B1's small-scale excess and none of B2's; that is not a registered result.
- The first (c)/X2/X8 runs (amplitude bug) stay INVALID as reported above.

## Extras X1, X4-X6, X11 (scored 23:50 UTC)

**X1: (b) with seeds 3-4 (n 8, seeds 1-4; out/round3/x1_n8.txt).** R = P_B1/P_A (0.5 < k <= 1, z = 0, s8) at 512^3 =
**1.0417 ± 0.0028 (n 8)**, against 1.0280 ± 0.0020 at 256^3 for the same realisations; paired 512/256 - 1 =
**+1.33 ± 0.37 %** (n 8). Seeds 3-4 alone shift less than seeds 1-2 (s4p and s4m: -0.3 % and +0.2 %), so the main
n 4 value (+1.9 %) was on the high side; the growth with resolution holds at n 8 (3.6 SE).

**X4 / X6: 512^3 flipped B1 with the fixed removal (out/round3/x4.txt (n 4), x6_n8.txt (n 8)).**

| z | ODE | deficit (mean ± SE, n) | \|mean\| <= 2 SE |
|---|---|---|---|
| 2.0 | 1.0085 | +0.031 ± 0.003 % (n 8) | False |
| 1.0 | 1.0872 | +0.124 ± 0.002 % (n 8) | False |
| 0.5 | 0.9253 | +0.008 ± 0.004 % (n 8) | False |
| 0.0 | 0.7695 | -0.152 ± 0.012 % (n 8) | False |

reading (J, every z): NOT within 2 SE of zero

- **As registered (J: within 2 SE of zero at every z): FAIL** at n 4 and n 8. The residual is tiny but resolved,
  because the paired phases make the SE ~0.01 %: -0.15 % at z = 0, +0.12 % at z = 1.
- Against round 2's old-removal deficit at the same mesh (-2.05 % at z = 0, n 4) it is 14x smaller, and it equals the
  256^3 round-3 residual (B1 -0.15 % at z = 0, +0.11 % at z = 1, (a) above): it no longer depends on the mesh. So the
  mesh-dependent removal deficit is gone; what is left is a ~0.1 % mesh-independent offset from the linear ODE, below
  the 0.3 % gate but not zero.

**X5: (c) at 512^3 (n 4; out/round3/x5.txt): INVALID** by the registered check (P_hist/P_B over k <= 0.05: +0.58 % at
z = 0.5, +0.95 % at z = 0, mark 0.5 %), as at 256^3. Post hoc only: q = 0.053 ± 0.007, i.e. at 512^3 the matched
growth history gives about 5 % of B1's (larger) excess.

**X11: round-3 flipped B, seeds 13-24 (n 24; out/round3/x11_score.md).** P1 B1 +0.0003/+0.0011/-0.0000/-0.0015 and B2
+0.0003/+0.0018/+0.0023/+0.0027 at z = 2/1/0.5/0: all PASS and within 0.3 %, identical to seeds 1-12. P2 flipped B1/A
1.0460 ± 0.0018, B2/A 1.1283 ± 0.0024 (n 24).

**X9: (b) with seeds 5-6 (n 4; out/round3/x9_s5-6.txt, x9_n8.txt, x9_n12.txt).** B1 walls 8403-8793 s (77.6 GB
estimate held). R at 512^3 = 1.0368 ± 0.0043 against 1.0344 ± 0.0029 at 256^3 for the same realisations; paired
+0.23 ± 0.36 % (n 4): no resolution change for these seeds. Seeds 1-2 + 5-6 (n 8): 1.0408 ± 0.0032, paired
+1.06 ± 0.40 %. **All 512^3 realisations (seeds 1-6, n 12): R = 1.0400 ± 0.0023 against 1.0301 ± 0.0018 at 256^3;
paired +0.96 ± 0.31 %.** The excess still grows with resolution (3.1 SE), but by about 1 %, not the +1.9 % of the
main n 4: seed-to-seed scatter of the change is large (per seed pair +1.9, +0.8, +0.2 %).

## Extras X13-X15 (256^3; done ~01:40 UTC)

**X13 + X14 (nu = +0.05 onset, s8, seeds 1-24, n 48; round3_score_x13.py, out/round3/x13_x14.txt).** Seeds 1-4:
round 1 (B1's RSD from step 2's weighted rerun), 5-8: X2, 9-24: X13 (A, B1) and X14 (B2, seeds 5-24).

| reading (extra, beside the main ones) | value (n 48) | frozen mark | verdict |
|---|---|---|---|
| 256^3 reference R = P_B1/P_A, 0.5 < k <= 1, z = 0 | **1.0312 ± 0.0011** | (P2: 0.95-0.99) | P2 FAIL, as in round 1 (1.028 ± 0.002, n 8) |
| P3 RSD (P2/P0)_B1/(P2/P0)_A - 1, k <= 0.1, z = 0.5 | **+2.66 ± 0.06 %** | +4 to +6 % | **FAIL**, as step 2 (+2.62 ± 0.12 %, n 8) |
| P2 B2/A | **1.1189 ± 0.0016** | B2 below B1 | **FAIL** (B2 above B1), as round 1 |

**X15 (round-3 flipped B, seeds 25-40, n 32; out/round3/x15_score.md).** P1 B1 +0.0003/+0.0011/-0.0000/-0.0015 and
B2 +0.0003/+0.0018/+0.0023/+0.0027 at z = 2/1/0.5/0: all PASS and within 0.3 %, identical to seeds 1-24. P2 flipped
B1/A 1.0422 ± 0.0013, B2/A 1.1241 ± 0.0016; P3 f_theta PASS.

## (d) Linear RSD quadrupole prediction (POST HOC: written after the +2.62 % measurement; no runs)

round3_kaiser.py, out/round3/kaiser_posthoc.txt. Kaiser, b = 1, z = 0.5, nu = +0.05 onset, s8:

| input for f | f_theta B1 | f_theta A | (P2/P0)_B1/(P2/P0)_A - 1 |
|---|---|---|---|
| linear.solve | 0.8091 | 0.7616 | +4.86 % |
| measured f_theta_pi (k <= 0.1), n 8 | 0.7953 ± 0.0010 | 0.7528 ± 0.0010 | +4.42 ± 0.02 % |
| **measured RSD (STAGE3 step 2)** | | | **+2.62 ± 0.12 % (n 8)** |

- Linear Kaiser predicts +4.4 to +4.9 %, inside the frozen +4 to +6 % mark: the frozen mark is the linear expectation.
  The measurement is about 40 % below it.
- Measured sigma8(z = 0.5) is 3.95 ± 0.02 % higher in B1 than in A (same sigma8 today), and B1's f is ~6 % higher, so
  B1's f sigma8 at z = 0.5 is ~10 % above A's. In linear Kaiser theory the amplitude cancels from P2/P0; the
  non-linear velocity dispersion (Fingers of God), which scales with f sigma8, suppresses the quadrupole more in B1,
  which goes in the direction of the shortfall. This is a qualitative, post hoc reading; no dispersion model was fitted.

## Deviations

1. Item (b) and (c) runs use the round-2 build ($VENV_p3r2, package from 02c8caa), not the fixed removal: neither
   removes mass (onset creation only, or no exchange); the bitwise check in (a) tests that the fix does not change
   such runs.
2. Item (b)'s outputs are in $P3_WORK/r2/out/r3b_512 (the spec tool's output root), not $P3_WORK/r3/out.
3. Several pools share each pod (b, c, a-gate, a-rerun), each counting every job process on the pod against the
   163 GB budget; two pools can start jobs in the same 15 s poll, so the budget can be exceeded by one small job
   (<= 12.7 GB estimate) for a while.
4. **A fourth pod lent from paper 2:** node16 from 16:26 UTC, after paper 2's AsGRD item ended; paper 2's setting-A X3
   (8 lanes, <= 40 threads, ~50 GB) keeps running there and was not touched. My pool there is not pod-wide (it cannot
   see paper 2's processes): own budget 110 GB and 40 threads, shared claims, taking 512^3 jobs only: (b)'s last B1
   (s2m, started 16:26) first, then X1.
5. **A fifth pod lent from paper 2:** node01 from 17:23 UTC (idle after paper 2's queue; paper 2's worker only pulls
   files there). Pod-wide pool on the shared claims with the round-3 rerun, X1 and X4 lists.
6. node16: a second pool from 20:10 UTC (not pod-wide; 105 GB, 40 threads; paper 2's X6 there uses <= 40 threads and
   ~54 GB) taking the X4/X5/X6 512^3 list on the shared claims.
7. node16 at 00:23 UTC (paper 2's X6 had ended at 00:06): my capped pool controller there (105 GB / 40 threads) was
   stopped and replaced by a pod-wide one (163 GB / 80 threads) on the same X13-X15 list and claims; its five running
   children kept running (rc 0).

## Open questions for Eli

1. **Pm::remove is fixed (commit 3a56623 on paper3-stage0; main untouched).** P1 for flipped B now passes everywhere; a ~0.1-0.15 %
   mesh-independent residual from the linear ODE remains (X4/X6 "within 2 SE of zero" fails because the SE is
   ~0.01 %). Accept 0.3 % as the accuracy statement, or chase the residual?
2. **P2 is resolution-dependent:** B1/A is 1.031 ± 0.001 at 256^3 (n 48) and 1.040 ± 0.002 at 512^3 (n 12; paired
   +0.96 ± 0.31 %). The paper
   needs a converged value (1024^3, or a 512^3 box study) or a stated resolution caveat. And should B1's definition
   (uniform-position creation) stay?
3. **Growth-history test is invalid as designed:** B's own run sits ~1.2 % below its linear ODE at z = 0 at fixed
   sigma8, so the registered 0.5 % match to B cannot be met by a history-matched run that follows linear theory.
   Post hoc only, the matched history gives ~26 % (256^3) and ~5 % (512^3) of B1's excess. Re-register against B's
   linear theory instead?
4. **P3 RSD:** +2.66 ± 0.06 % (n 48) against the frozen linear-theory mark of +4 to +6 %; post hoc Kaiser gives +4.4
   to +4.9 %, so the shortfall is non-linear. Present as a fail with that explanation?
5. **B2 lies above B1** (B2/A 1.12 at s8, n 48), against the frozen expectation that B2 lies below B1.
