# Paper 3, Stage 10: shot-noise check (2026-12-22, pods 699f4bcdc4-7nn79 / -ddmtq), from Eli's instructions

Final, 2026-12-22 ~01:25 UTC. Earlier stages are not changed. Item 4 (nu = +-0.07) was not run: its registration is a
draft for review, kept unpushed (paper3/DRAFT_ROUND_nu007.md on the Mac).

## Item 3: shot noise (seed 101 phase +, A, B1, B2; n 1 each)

- Configuration: round 7's, 256^3 in a 256 Mpc/h box, onset, s8, (J) nu = +0.05 (the round-7 reference coupling, whose
  committed runs are round 5 item 3's A and B1 and round 7's reference B2); thread counts as the committed runs (A and B1
  8, B2 4) so that the power can be bitwise.
- Code: binary = the editable build of 3a56623 in ~/venv-p3r3 (_core.abi3.so sha256
  a448bb61a9fe64593f25734d66fbd6e3afe8bd5847a36f705a1edc6cc40a86d4, from ~/p3/r3/fix at 3a56623; Rust not rebuilt);
  Python paper3 code at 75611de5 (paper3-stage0): production.py gains P3_SUMW (output only: reads pm.weights() and
  stores sum w, sum w^2, N at z = 2, 1, 0.5, 0; default off). Test test_round9_sumw_readout_leaves_power_bitwise (two
  identical small B1 runs, one reading the weights before each spectrum, give bitwise equal P(k)): paper3 tests 8/8 pass
  on the pod (out/round9/pytest.log). The B1p lines in production.py/sim.py since 3a56623 do not touch A, B1, B2.
- Runs: walls 347 s (A), 1021 s (B1), 978 s (B2), all status done (out/round9/shot/; driver.log).

GATE A: z = 0 band power bitwise equal to the committed run: True
GATE B1: z = 0 band power bitwise equal to the committed run: True
GATE B2: z = 0 band power bitwise equal to the committed run: True
GATE PASS

| variant | z | sum w | sum w^2 | N | P_shot (Mpc/h)^3 | P_band | P_shot/P_band |
|---|---|---|---|---|---|---|---|
| A | 2.0 | 16777216.0 | 16777216.0 | 16777216 | 1.0000 | 34.437 | 0.02904 |
| A | 1.0 | 16777216.0 | 16777216.0 | 16777216 | 1.0000 | 97.931 | 0.01021 |
| A | 0.5 | 16777216.0 | 16777216.0 | 16777216 | 1.0000 | 198.860 | 0.00503 |
| A | 0.0 | 16777216.0 | 16777216.0 | 16777216 | 1.0000 | 456.359 | 0.00219 |
| B1 | 2.0 | 17517039.4 | 16962171.3 | 19736518 | 0.9274 | 48.615 | 0.01908 |
| B1 | 1.0 | 18615486.7 | 17236782.4 | 24130319 | 0.8345 | 127.252 | 0.00656 |
| B1 | 0.5 | 19436372.1 | 17442003.3 | 27413868 | 0.7746 | 234.110 | 0.00331 |
| B1 | 0.0 | 20655175.8 | 17746703.6 | 32289092 | 0.6979 | 477.568 | 0.00146 |
| B2 | 2.0 | 17517039.4 | 16962171.3 | 19736518 | 0.9274 | 56.114 | 0.01653 |
| B2 | 1.0 | 18615486.7 | 17236782.4 | 24130319 | 0.8345 | 144.488 | 0.00578 |
| B2 | 0.5 | 19436372.1 | 17442003.3 | 27413868 | 0.7746 | 259.919 | 0.00298 |
| B2 | 0.0 | 20655175.8 | 17746703.6 | 32289092 | 0.6979 | 518.461 | 0.00135 |

| variant | z | E_nl | E_nl, shot-subtracted |
|---|---|---|---|
| B1 | 2.0 | +41.964 % | +43.592 % |
| B1 | 1.0 | +30.474 % | +30.992 % |
| B1 | 0.5 | +17.951 % | +18.165 % |
| B1 | 0.0 | +4.500 % | +4.579 % |
| B2 | 2.0 | +64.227 % | +66.595 % |
| B2 | 1.0 | +48.465 % | +49.184 % |
| B2 | 0.5 | +31.086 % | +31.370 % |
| B2 | 0.0 | +13.488 % | +13.587 % |

(P_shot = V sum w^2/(sum w)^2 with V = 256^3 (Mpc/h)^3; P_band = mode-weighted mean P over 0.5 < k <= 1; E_nl by
`band`, B against A of the same run set; shot-subtracted: band((P_B - Ps_B)/(P_A - Ps_A)) - 1. n 1, so no SEs.)

- **Gate PASS:** the z = 0 band power is bitwise equal to the committed value for A, B1 and B2.

## Deviations

1. No PREDICTIONS.md entry was written before item 3's runs. The instruction itself fixed the runs, the gate and the
   statistics, and item 3 has no reading, but the general rule (register before any run) was not followed; recorded
   here.
2. The driver cloned the repository from a bundle onto the shared home (bundle 0.45 GB, clone 1.3 GB, i.e. > 1 GB, so
   the 100 GB guard applied); free space was 101 GB before and 100 GB at the lowest. Both were removed by the driver's
   owner after use (bundle at 00:59, clone at 01:23 UTC); only ~/p3/r9's 0.3 MB of results and logs remain.

## Disk and pods

Shared home free: 101 GB at the start (00:57 UTC), 101 GB at the end (01:23 UTC). No round process left on 7nn79 or
ddmtq.

## Note (2026-12-22, Eli's ruling)

The shot-noise check above is an unregistered diagnostic (n 1 per variant). Asking for it without a registration was
the coordinator's error, not a deviation of the run itself; deviation 1 above stands as a record of the missing entry.
