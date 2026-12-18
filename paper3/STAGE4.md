# Paper 3, Stage 4: round 3 (2026-12-18 evening queue), scored against PREDICTIONS.md "Round 3"

In progress; filled in stages. Rounds 1-2 (STAGE2.md, STAGE3.md) are not changed. Pods lch8n, 6qj8w, 7p2k6 (from
15:28 UTC); no job starts after 02:00 UTC; everything pushed by 02:45 UTC. Predictions: a27fd0c (+ (c) clarification
f378900/6fef6cc), pushed before any round-3 run. Budgets: 1.3 x STAGE3's measured peaks; jobs shared across pods
through claim files (~/p3/r3/claims).

## (a) Pm::remove fix: code and unit test (done 15:42 UTC)

- Commit 3a56623 (crates/gravity/src/pm.rs `remove`, crates/gravity/tests/weights_exchange.rs).
- Rust tests on the pod (cosmology-sims-gravity, tests/weights_exchange.rs): **4/4 pass**, including the new
  `removal_uniform_per_volume_clustered` (clustered box: misplaced 0; removed field's fundamental mode < 2 % of its
  mean; a numpy prototype gave 0.5 % for the new scheme and 8.5 % for the old). The two earlier removal tests pass.
- Package rebuilt from 3a56623 into ~/venv-p3r3 (clone ~/p3/r3/fix); paper3 Python tests 6/6 pass.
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

## Deviations (so far)

1. Item (b) and (c) runs use the round-2 build (~/venv-p3r2, package from 02c8caa), not the fixed removal: neither
   removes mass (onset creation only, or no exchange); the bitwise check in (a) tests that the fix does not change
   such runs.
2. Item (b)'s outputs are in ~/p3/r2/out/r3b_512 (the spec tool's output root), not ~/p3/r3/out.
3. Several pools share each pod (b, c, a-gate, a-rerun), each counting every job process on the pod against the
   163 GB budget; two pools can start jobs in the same 15 s poll, so the budget can be exceeded by one small job
   (<= 12.7 GB estimate) for a while.
4. **A fourth pod lent from paper 2:** 9n2wq from 16:26 UTC, after paper 2's AsGRD item ended; paper 2's setting-A X3
   (8 lanes, <= 40 threads, ~50 GB) keeps running there and was not touched. My pool there is not pod-wide (it cannot
   see paper 2's processes): own budget 110 GB and 40 threads, shared claims, taking 512^3 jobs only: (b)'s last B1
   (s2m, started 16:26) first, then X1.
5. **A fifth pod lent from paper 2:** 2g8nw from 17:23 UTC (idle after paper 2's queue; paper 2's worker only pulls
   files there). Pod-wide pool on the shared claims with the round-3 rerun, X1 and X4 lists.
