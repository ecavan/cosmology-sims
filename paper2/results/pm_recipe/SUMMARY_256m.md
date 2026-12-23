<!-- Redacted copy: machine names, IP addresses and home paths replaced (2 lines). sha256 of the original: dfcb59fabc4a34aeb3ab732fc8d81c41b5344987310f03fe85848ded89829d20 -->
# Follow-up 13: does the seed amplitude set the time of first condensation?

Pre-registered rules: PREDICTIONS_13.md (d0e5215, pushed 00:07 UTC, before any run). Code: 79e74a9.

**Pods and timing**
- Pods pod12 (P1b), pod10 (P3b) and pod28 (P3a, P1a).
- 56 symm runs (amp 1e-8 and 1e-2 × 4 settings × seeds 4-10), 00:08-00:38 UTC, all rc 0.
- G_1 solves until 01:07; clock scans until 01:11.
- Nothing was cut.

**Disk**
- No density dumps were written; dumps/ links to E2's, since the density does not depend on amp.
- Fields (about 168 GB) are in ~/runs_p2/pm256m, outside git.
- Small CSVs and logs are in r256m/.

## 1. Runs and censoring

Run logs: r256m/run_log_<setting>.txt. Each row: amp, then counts of included (ok + before onset), before onset (a_1 <= a_c, G_1 = 0), left-censored (a_1 = first saved epoch), right-censored (no condensed site by 1.05 a_star), no onset, missing; then the median [Q1, Q3] of a_1 / a_star over runs with an a_1.

| setting | amp | included | before onset | left-cens. | right-cens. | no onset | missing | a_1 / a_star |
|---|---|---|---|---|---|---|---|---|
| P1b | 1e-2 | 7 | 0 | 0 | 0 | 0 | 0 | 0.91 [0.89, 0.91] (n 7) |
| P1b | 1e-4 | 7 | 0 | 0 | 0 | 0 | 0 | 0.92 [0.92, 0.93] (n 7) |
| P1b | 1e-8 | 7 | 0 | 0 | 0 | 0 | 0 | 0.94 [0.93, 0.95] (n 7) |
| P3b | 1e-2 | 7 | 0 | 0 | 0 | 0 | 0 | 1.00 [1.00, 1.01] (n 7) |
| P3b | 1e-4 | 7 | 0 | 0 | 0 | 0 | 0 | 1.03 [1.02, 1.03] (n 7) |
| P3b | 1e-8 | 0 | 0 | 0 | 7 | 0 | 0 | n 0 |
| P3a | 1e-2 | 7 | 0 | 0 | 0 | 0 | 0 | 0.86 [0.86, 0.88] (n 7) |
| P3a | 1e-4 | 7 | 0 | 0 | 0 | 0 | 0 | 0.87 [0.87, 0.88] (n 7) |
| P3a | 1e-8 | 7 | 0 | 0 | 0 | 0 | 0 | 0.88 [0.88, 0.89] (n 7) |
| P1a | 1e-2 | 7 | 0 | 0 | 0 | 0 | 0 | 0.77 [0.76, 0.77] (n 7) |
| P1a | 1e-4 | 7 | 0 | 0 | 0 | 0 | 0 | 0.78 [0.76, 0.79] (n 7) |
| P1a | 1e-8 | 7 | 0 | 0 | 0 | 0 | 0 | 0.78 [0.78, 0.80] (n 7) |

Notes:
- At amp 1e-2 no run condensed before a_c or before the first saved field.
- **P3b at amp 1e-8 is right-censored in all 7 runs:** no condensed site by 1.05 a_star, the last saved field. So P3b
  is fitted on two amplitudes.
- **a_1 moves very little with amplitude:** factor 1e6 is about 1-4 saved epochs (0.01-0.03 a_star), so a_1 sits on
  the 0.01 a_star grid with large steps in G per epoch.

## 2. G_1 and the reading

G_1 = ∫ from a_c to a_1 of sqrt(-lambda_0) d eta, median [Q1, Q3] (n) over included runs. Slope s by least squares of the medians on ln(1/amp) = 4.61, 9.21, 18.42; bootstrap SE over seeds (2000 paired resamples, default_rng(13)).

| setting | amp 1e-2 | amp 1e-4 | amp 1e-8 | amps used | s ± SE | band |
|---|---|---|---|---|---|---|
| P1b | 13.25 [12.72, 13.74] (n 7) | 18.01 [17.10, 20.17] (n 7) | 29.30 [27.44, 29.89] (n 7) | 1e-2,1e-4,1e-8 | 1.171 ± 0.088 (2000 resamples) | linear [0.8,1.2] |
| P3b | 12.30 [12.14, 14.30] (n 7) | 17.91 [16.72, 19.76] (n 7) | n 0 | 1e-2,1e-4 | 1.217 ± 0.191 (2000 resamples) | none |
| P3a | 19.00 [15.98, 26.22] (n 7) | 22.40 [19.23, 29.34] (n 7) | 32.44 [29.23, 33.28] (n 7) | 1e-2,1e-4,1e-8 | 0.990 ± 0.282 (2000 resamples) | linear [0.8,1.2] |
| P1a | 27.01 [16.88, 37.30] (n 7) | 27.01 [20.84, 47.46] (n 7) | 37.88 [35.43, 47.51] (n 7) | 1e-2,1e-4,1e-8 | 0.843 ± 0.812 (2000 resamples) | linear [0.8,1.2] |

Settings run 4, evaluable 4; s in [0.8,1.2]: 3, in [1.6,2.4]: 0, |s| < 0.3: 0.

**Reading: "linear growth as computed".**

Secondary (no reading): left-censored runs set to G_1 = 0.

| setting | amp 1e-2 | amp 1e-4 | amp 1e-8 |
|---|---|---|---|
| P1b | 13.25 [12.72, 13.74] (n 7) | 18.01 [17.10, 20.17] (n 7) | 29.30 [27.44, 29.89] (n 7) |
| P3b | 12.30 [12.14, 14.30] (n 7) | 17.91 [16.72, 19.76] (n 7) | n 0 |
| P3a | 19.00 [15.98, 26.22] (n 7) | 22.40 [19.23, 29.34] (n 7) | 32.44 [29.23, 33.28] (n 7) |
| P1a | 27.01 [16.88, 37.30] (n 7) | 27.01 [20.84, 47.46] (n 7) | 37.88 [35.43, 47.51] (n 7) |

Notes (reported plainly):
- **Fit quality differs a lot by setting.**
  - P1b is clean: medians rise monotonically, and every landscape's G_1 rises as amp falls.
  - P3a: s 0.99 ± 0.28.
  - **P1a: s 0.84 ± 0.81.** The amp 1e-2 and 1e-4 medians are both 27.01, from the same landscape (seed 4, whose a_1
    is the same epoch at both). The bootstrap SE covers 0 to 2.
- **G_1 falls as amp falls in some landscapes:** 2 in P3a and 1 in P1a (for example P1a seed 7: 46.3 at 1e-2, 37.9 at
  1e-8). The other 25 landscapes are monotone.
- **The reading passes with no margin.** It needs 3 settings; P1b sits at 1.17 against the 1.2 edge, P1a has a huge SE,
  and P3b (1.22, two amplitudes) is just outside.
- **Pooling:** read together, the slopes are near 1 rather than 2 or 0. The P1b fit is the only well-determined one.

## 3. Second clock (exploratory, labelled; no reading)

p_f = share of all sites with eps < 0 and |chi| > f sqrt(-eps). Test at follow-up 11 a_m: d = p_f - measured condensed fraction, mean ± SE (n).

| f | S: measured | S: p_f | S: d | P2a: measured | P2a: p_f | P2a: d | passes |
|---|---|---|---|---|---|---|---|
| 0.25 | 0.1476 ± 0.0498 | 0.1703 ± 0.0389 | +0.0227 ± 0.0206 (n 7) | 0.0498 ± 0.0059 | 0.0698 ± 0.0042 | +0.0199 ± 0.0027 (n 7) | no |
| 0.5 | 0.1476 ± 0.0498 | 0.1143 ± 0.0367 | -0.0333 ± 0.0213 (n 7) | 0.0498 ± 0.0059 | 0.0457 ± 0.0035 | -0.0041 ± 0.0025 (n 7) | yes |
| 0.75 | 0.1476 ± 0.0498 | 0.0584 ± 0.0253 | -0.0892 ± 0.0284 (n 7) | 0.0498 ± 0.0059 | 0.0197 ± 0.0021 | -0.0301 ± 0.0039 (n 7) | no |

**f = 0.5:** a_1^f (first p_f > 0) and a_0.01^f (first p_f > 0.01), in units of a_star, median [Q1, Q3] (n); "cens" = already true at the first saved epoch, "never" = not by 1.05 a_star. Measured-clock a_1 alongside.

| setting | amp | a_1^f | cens/never | a_0.01^f | cens/never | measured a_1 |
|---|---|---|---|---|---|---|
| P1b | 1e-2 | n 0 | 7/0 | 0.91 [0.89, 0.91] (n 7) | 0/0 | 0.91 [0.89, 0.91] (n 7) |
| P1b | 1e-4 | 0.90 [0.89, 0.91] (n 7) | 0/0 | 0.92 [0.91, 0.92] (n 7) | 0/0 | 0.92 [0.92, 0.93] (n 7) |
| P1b | 1e-8 | 0.93 [0.92, 0.93] (n 7) | 0/0 | 0.94 [0.93, 0.95] (n 7) | 0/0 | 0.94 [0.93, 0.95] (n 7) |
| P3b | 1e-2 | n 0 | 7/0 | 1.00 [1.00, 1.01] (n 7) | 0/0 | 1.00 [1.00, 1.01] (n 7) |
| P3b | 1e-4 | 1.00 [1.00, 1.01] (n 7) | 0/0 | 1.02 [1.02, 1.03] (n 7) | 0/0 | 1.03 [1.02, 1.03] (n 7) |
| P3b | 1e-8 | 1.04 [1.04, 1.05] (n 7) | 0/0 | 1.05 [1.05, 1.05] (n 2) | 0/5 | n 0 |
| P3a | 1e-2 | n 0 | 7/0 | 0.86 [0.85, 0.86] (n 7) | 0/0 | 0.86 [0.86, 0.88] (n 7) |
| P3a | 1e-4 | 0.84 [0.84, 0.85] (n 7) | 0/0 | 0.86 [0.86, 0.87] (n 7) | 0/0 | 0.87 [0.87, 0.88] (n 7) |
| P3a | 1e-8 | 0.87 [0.87, 0.88] (n 7) | 0/0 | 0.88 [0.88, 0.89] (n 7) | 0/0 | 0.88 [0.88, 0.89] (n 7) |
| P1a | 1e-2 | n 0 | 7/0 | 0.76 [0.75, 0.76] (n 7) | 0/0 | 0.77 [0.76, 0.77] (n 7) |
| P1a | 1e-4 | 0.75 [0.74, 0.75] (n 7) | 0/0 | 0.77 [0.75, 0.77] (n 7) | 0/0 | 0.78 [0.76, 0.79] (n 7) |
| P1a | 1e-8 | 0.76 [0.75, 0.76] (n 7) | 0/0 | 0.78 [0.76, 0.78] (n 7) | 0/0 | 0.78 [0.78, 0.80] (n 7) |


Notes:
- **f = 0.5 passes narrowly.**
  - On P2a, d is -0.0041 ± 0.0025, under the 2 SE limit of 0.0050.
  - On S, d is -0.033 ± 0.021: it passes because S's SE is large.
- **a_1^f at amp 1e-2 is left-censored in every run, an artefact:** white noise of amp 1e-2 already exceeds
  0.5 sqrt(-eps) at sites where eps is just below 0.
- **a_0.01^f agrees with the measured-clock a_1 to within about one saved epoch everywhere.** So on these runs the
  per-site clock does not separate "first site" from "1% of sites".

## 4. The field equation the PM code integrates (no reading)

**Source:** cr7/p2-kibble-zurek/rust/kz3d/src/cosmo.rs, used by bin/symm.rs (the symm_dump binary) through
Symmetron::step_with_by. Notation:
- ' = d/d eta (conformal time);
- H_c = a H = a H0 sqrt(Om a^-3 + 1 - Om);
- chi = phi / phi_0.

**Equation:**

    chi'' + 2 H_c chi' = lap(chi) - a^2 mu^2 [ eps(x, a) chi + chi^3 ],   mu^2 = 1 / (2 L_C^2)
    eps = clamp(rho_m / rho_* - 1, -1, eps_cap = 30)

- With --density pm, rho_m comes from the PM particle density at the two PM steps bracketing the time, linear in a.
- The field does not act on the particles.
- The Laplacian is the periodic 7-point stencil / dx^2.

**Integrator:** leapfrog (kick-drift) with the friction term centred.

    pi <- (1 - h)/(1 + h) pi + dt/(1 + h) F,   h = H_c dt
    chi <- chi + dt pi

- dt = 0.4 dx.
- Start: chi = amp × Gaussian white noise (seeded by --noise; 0 here), chi' = 0, at a_init = min(0.4 a_star, 0.3)
  (P1b/P3b 0.16, P1a/P3a 0.267).

**Linearised:** chi'' + 2 H_c chi' + H chi = 0, where H = -lap + a^2 mu^2 eps is the operator whose lowest eigenvalue
lambda_0 the linstab solver computes.

**Friction term: yes, 2 H_c chi', and G leaves it out.**
- For one mode, the adiabatic growth rate is -H_c + sqrt(H_c^2 - lambda_0); G integrates sqrt(-lambda_0) only.
- The friction's share alone is ∫ H_c d eta = ln(a_1 / a_c), which is 0.041-0.148 here (median 0.092, Q1 0.073, Q3 0.109; n 77 runs with a_1 > a_c, follow-ups 12-13).
- G also leaves out two things:
  - the overlap of the white-noise seed with the unstable mode;
  - the field's evolution before a_c, when the mode is stable and oscillates while friction damps it.
