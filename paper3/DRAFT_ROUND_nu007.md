Superseded by Round 9 (STAGE11); never run.

DRAFT (2026-12-22, not pushed, for review). To be appended to PREDICTIONS.md as "Round 9" (or the next round) only
after review, and before any of its runs.

## Round <N>: nu = +0.07 and -0.07 (drafted 2026-12-22, unregistered)

Question: is the response concave beyond the measured range, and mirrored on the negative side?

- Runs: B1 and A, nu = +0.07 and nu = -0.07 onset, s8, 256^3 in a 256 Mpc/h box (round 7/8 settings, round-4 build
  ~/venv-p3r3, ~/p3/r4/cs), seeds 101-148 x 2 phases (n 96 per nu and variant; 384 runs). At nu < 0, B1 = B2 (only
  removal), checked bitwise on seed 101 as in round 8.
- Gate before production (as rounds 7-8): frozen P1 at fixed amplitude, A and B1, seed 101 both phases, each nu,
  |mean dev| < 0.3 % at every z in {2, 1, 0.5, 0}; twins round 7's twin_onset_fa_s101p/m. A gate fail stops that nu.
- Statistic: E = R - 1, R by `band` in score_production.py (sum_k N_k (P_B/P_A)_k / sum_k N_k over bin centres
  0.5 < k <= 1 h/Mpc at z = 0), B and A of the same seed, phase and nu.
- Ratios: rho+ = E(+0.07)/E(+0.05) (E(+0.05): round 5 item 3's B1 and A, n 96); rho- = E(-0.07)/E(-0.05)
  (E(-0.05): round 7 item 2). Same 96 realisations, paired delta-method SE with the covariance (round 7).
  95 % interval = rho ± 1.96 SE.
- Readings: positive side "concave" iff the 95 % interval of rho+ lies entirely below 1.4 (= 0.07/0.05, the linear
  value); otherwise "not concave". Negative side, mirrored: "concave (mirrored)" iff the 95 % interval of rho- lies
  entirely below 1.4; otherwise "not concave". (To decide in review: "mirrored" could instead mean |E| grows faster than
  linear on the negative side, i.e. rho- above 1.4, which is what rounds 7-8 suggest; the draft takes the literal
  mirror of the positive rule.)
- Also reported, no mark: E(+-0.07), and the round-8 fit a nu + b nu^2 refitted with +0.07 added.
- Sizing (round 7/8 walls at 4 threads): A ~470 s, B1 ~730 s (nu < 0) and ~1400-1600 s (nu = +0.07); ~120 lane-hours
  incl. gate; ~4 h on two pods. Disk ~0.1 GB (no snapshots).
- Cut order: nu = -0.07, then nu = +0.07 (whole), never seeds.
