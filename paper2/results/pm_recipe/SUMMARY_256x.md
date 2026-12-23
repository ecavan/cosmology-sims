<!-- Redacted copy: machine names, IP addresses and home paths replaced (2 lines). sha256 of the original: c7e82959da7fbd75f60eed09c408d490958aa209201e55687be074dbe1c042fe -->
# Follow-up 22, pod 1 (pod30): fifth-force gate on seeds 3 and 4; the recipe in the gate's setup at beta 0, 1, 2

Rules: PREDICTIONS_22.md (e4616b5), pushed before any run. Pushed in stages. Small files in r256x; scripts in
scripts/fu22_pod1/. Pod: cpu.max shows no quota (96 CPUs); the 80-thread rule is kept. 809 GB free at the start.

## Item 1. Gate 2a on seeds 3 and 4: **PASS** (both seeds; 02:55 UTC)

g2a22.sh, launched 02:52 UTC. 4 runs, all rc 0, about 3 min. Files: r256x/gate2a/.

| seed | measured P_beta/P_0 (k <= 0.1, 2552 modes) | predicted, X1 | measured/predicted, X1 | predicted, X2 | measured/predicted, X2 | pass (< 2 % with both) |
|---|---|---|---|---|---|---|
| 3 | 1.06953 | 1.08300 | 0.98756 (1.24 %) | 1.08785 | 0.98316 (1.68 %) | **yes** |
| 4 | 1.06966 | 1.08573 | 0.98520 (1.48 %) | 1.09010 | 0.98125 (1.88 %) | **yes** |

- With FU21's seed 2 (0.9867 and 0.9831), all three seeds sit below the prediction:
  - X1: 1.35 ± 0.07 % low (mean ± SE, n 3);
  - X2: 1.75 ± 0.06 % low.
- Seed 4's X2 is the narrowest pass, at 1.88 % against the 2 % mark. A systematic shortfall of about 1.5 % is noted;
  the mark is unchanged.
- **Dropped phi-dot p term**, no reading. Its rms against the rms of the kept fifth-force term is at most 1.5e-3
  (seed 3) and 2.1e-3 (seed 4) with the registered finite-difference estimator, and at most 4.0e-3 with the
  checkpoint's chi'. Against the Hubble drag it is at most 9.6e-4.

**Item 1 passes.** Item 2 step 1 starts after this push.

## Item 2. Step 1 (beta = 0): **"no usable skill in this setting"**; item 2 stops (03:10 UTC)

it2.sh step 1, launched 02:56 UTC after item 1's push (70fb3dd). 7 symm runs (50 s each on 8 threads), floods and
chance all rc 0; done 03:03 UTC. Files: r256x/it2/res/ (symm, a_1 scans, flood, chance CSVs, logs),
r256x/it2/step1_reading.txt.

| quantity at a = 1.3 a* = 0.65 (beta = 0) | value |
|---|---|
| flood skill per seed (4-10) | +0.0013, -0.0013, -0.0025, -0.0004, +0.0036, -0.0035, -0.0009 |
| mean skill | **-0.0005 ± 0.0009** (n 7, all finite) |
| rule | mean >= 0.3 AND mean - 2 SE > 0 (at least 5 finite) |
| verdict | **no usable skill in this setting**: no beta = 1 or 2 run |

**Why** (diagnostics from the same files, no reading):
- By a = 0.65 the field has condensed almost everywhere. Condensed fraction 0.903 ± 0.000; one sign holds 0.975 ±
  0.006 of it (range 0.947-0.994), in 7.9 ± 0.8 domains.
- a_1 = 0.595-0.600 (1.19-1.20 a*) in every landscape; none censored.
- The flood predicts **one domain** in every landscape (pred_domains = 1). Purity = chance purity = 0.996 ± 0.001, so
  the skill is 0 by construction.
- At L_C = 8 Mpc/h in a 512 Mpc/h box, with a* = 0.5, the broken region is connected across the box when the field
  condenses. The same degenerate regime as FU20's AsGRD run and FU21's (b).

So the fifth-force setting where the force matters (gate 2a: +7 % linear power) is one where the recipe has no skill
to test. Item 2's step 2 (beta = 1 and 2) is not run, as registered. No onset-shift or rms-density numbers exist.

**Pod 1 is done** at 03:10 UTC: item 1 passed, item 2 stopped at step 1. No other pod 1 work ran ("no extras"). From 07:20 UTC, pod30 hosted pod 2's A3 helper (SUMMARY_256y addenda a2fa21f, 2081807).
REPORT_SUN.md is assembled once pod 2's item 3 summary is pushed (or at 13:45 UTC).
