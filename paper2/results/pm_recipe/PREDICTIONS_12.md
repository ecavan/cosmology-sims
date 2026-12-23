<!-- Redacted copy: machine names, IP addresses and home paths replaced (3 lines). sha256 of the original: 78f08911067661cde44eb2997e4845f272f880c68d0c7dcff2222d99a9ffd0bc -->
# Pre-registered rules for follow-up 12 (instructor 2026-12-13)

Committed and pushed **before any new number**. Parts A-C are analysis on saved grids and fields (follow-ups 7-11);
part D is new field runs. Mean ± SE (sample sd / sqrt(n)) with n everywhere. Validity as follow-up 7 (meas_pieces_cond
>= 1, meas_domains >= 1, finite skill). "Within 2 SE of Y": |m - Y| < 2 sqrt(SE^2 + SE_Y^2); a paired comparison uses
the mean and SE of the per-landscape differences.

**Pods**

The deployment rolled over at 19:19 UTC, so the pods are not the first three names noted:

| pod | role |
|---|---|
| 1, pod12 | part D for C |
| 2, pod10 | part D for P2a |
| 3, pod28 | B, then C, then A |

- Started 19:17 UTC.
- Budget 8 h, planned to end by 03:17 UTC.
- Nothing new after hour 9.5 (04:47 UTC).
- Off the pods and pushed by hour 11 (06:17 UTC), the hard stop.
- SUMMARY_256l.md is pushed in stages as each part finishes.

## A. Onset re-scored in conformal time

For each follow-up 11 landscape with an onset a_c (r256k/k_*.csv):

- **G** = ∫ from eta(a_c) to eta(a_m) of sqrt(-lambda_0(eta)) d eta.
  - lambda_0 is in (h/Mpc)^2 and eta is conformal time in Mpc/h, from flood_symm.Background.deta (as cosmo.rs).
  - So G is dimensionless, and the field's linear growth is exp(G), ignoring Hubble friction.
- **lambda_0** comes from linstab.lowest (follow-up 11 solver, same operator, stencil and eps) at:
  - a_c, where lambda_0 = 0 by construction;
  - every saved density grid strictly between a_c and a_m;
  - a_m itself.
- **Intermediate solves:** if sqrt(-lambda_0) at two neighbouring points differs by more than a factor 1.5, the midpoint
  in a is added, recursively, at most 3 levels deep.
- **Integration:** trapezoid in eta. The first interval, from a_c, uses (2/3) sqrt(-lambda_0(eta_1)) (eta_1 - eta_c),
  which is exact when lambda_0 is linear in eta near its zero.
- **Reading, fine-grid settings only** (P1a, P1b, P3a, P3b), landscapes not censored in follow-up 11, so n = 27:
  - quartiles by numpy.percentile (linear interpolation);
  - **"growth time predicts onset"** if the median G lies in [6, 18] AND Q3 / Q1 < 2;
  - otherwise **"not predicted"**.
- G for S, C, A, L, P2a and P2b, and for censored landscapes, is reported without a reading. For those the saved
  epochs are coarse, so a_m is only an upper bound.
- The comparison value is ln(1 / amp) = ln(1e4) = 9.21.

## B. Like-for-like mode partition

**Landscapes:** S, C, A, L, P2a, P2b, seeds 4-10, each at its scored epoch with its saved field and its cached flood
prediction:

| setting | scored epoch |
|---|---|
| S | z 0.1 (follow-up 8) |
| C | z -0.013 (follow-up 7) |
| A | z -0.117 (follow-up 7) |
| L | z -0.2 (follow-up 8) |
| P2a | z -0.112 (follow-up 9) |
| P2b | z -0.054 (follow-up 10) |

**Mode partition (as follow-up 11's exploratory part):**
- The negative modes of the local Dirichlet problems on the components of dilate({eps < thr}, 1).
  - thr: the first of -0.5 ... -0.9 whose largest component has <= 200,000 sites.
  - Up to 4000 modes, at most 512 per component.
- Each site gets the label of the mode with the largest |psi| there. L = the labelled sites.

**Same-site comparison:**
- Site set: the deep measured region (eps < -0.1 pieces, chance_baseline.parts) ∩ L.
- On that same set, purity of the flood map and of the mode map.
- Each against its own 200-shift baseline:
  - the label map is rolled by the shift (chance_baseline.offsets, each component >= 8 L_C, seed as chance_baseline);
  - the purity is evaluated on the same fixed site set.
- skill = (purity - chance) / (1 - chance).

**Full coverage:**
- Rule (fixed now): mode labels grow through the condensed region cm (flood_symm.measured) in order of eps.
  - For thresholds t = -0.9, -0.8, ..., -0.2, -0.1, in turn, flood_symm.spread(labels, cm & (eps < t)) is applied.
  - spread is the flood recipe's own rule: unlabelled sites next to a label join it, layer by layer, taking the
    largest neighbouring label.
  - cm lies inside eps < -0.1, so after the last threshold every cm site connected to a mode label is labelled.
  - The labelled share of cm is reported.
- Then both maps are scored as in chance_baseline.job:
  - purity on deep ∩ labelled settled sites;
  - 200 rolled shifts with the site set moving with the map.
- The flood map's value is recomputed the same way (it equals the existing chance CSV value).

**Reading, per setting:**
- A setting counts as "mode beats flood" on a comparison if the mean paired difference (mode - flood) >= 2 SE of the
  differences, over landscapes where both skills are finite (at least 3 pairs; otherwise it does not count).
- **"modes beat flood"** if at least 4 of the 6 settings count on the same-site comparison AND on the full-coverage
  comparison.
- **"partial"** if this holds for one comparison only; **"not supported"** if for neither.

## C. The narrow-well case (P2b)

**"scale mismatch"** if P2b's same-site mode skill (mean) is > 0.5 AND at least 2 SE (paired) above its same-site
flood skill; **"not explained"** otherwise.

## D. Seed-amplitude sensitivity (new runs)

**Runs:**
- C (L_C 1, R_s 1, box 128) and P2a (L_C 1, R_s 2, box 128), z_star -0.3, seeds 4-10, amp 1e-8 and amp 1e-2.
- Otherwise the follow-up 9/10 flags: --density pm --deconv 2 --cap 30, the same glin landscapes, dumps every 4 PM steps
  from a_init = 0.3.
- Run to 1.5 a_star (z -0.533, pmsteps 239 by the step rule), with fields at a = k * 0.02 a_star, k = 25 ... 75
  (0.5-1.5 a_star; z rounded to 3 decimals).
- The density grids do not depend on amp, so lambda_0 from part A applies to every amplitude.

**Per landscape:**
- condensation epoch a_m = first saved epoch with condensed fraction > 0.01;
- scored epoch = first saved epoch with condensed fraction > 0.36;
- flood_symm mode A at the scored epoch;
- chance_baseline with 200 shifts at that epoch;
- if a landscape never reaches 0.36 by 1.5 a_star, it is reported as such and not scored.

**Fixed reading, per setting:**
- **"robust to amp"** if the mean skill at amp 1e-8 and at amp 1e-2 are both within 2 SE of the amp 1e-4 value
  (C 0.602 ± 0.080, P2a 0.691 ± 0.051);
- **"depends on amp"** otherwise;
- fewer than 3 valid landscapes at an amplitude makes that setting "not evaluable".

**The shift (reported, criterion fixed now):**
- Per landscape, the growth between the two condensation epochs is
  Delta G = ∫ from eta(a_m at 1e-2) to eta(a_m at 1e-8) of sqrt(-lambda_0) d eta.
- lambda_0 comes from extra solves on the shared density grids, run when pods 1-2 finish (as in part A).
- The comparison value is ln(1e-2 / 1e-8) = ln(1e6) = 13.8.
- **"follows ln(1/amp)"** if the median Delta G / 13.8 is within [0.5, 2]; otherwise **"does not follow"**.
- Both condensation epochs are known only to the 0.02 a_star grid, and this is reported with them.
- The amp 1e-4 condensation epochs (follow-up 11; coarse grid) are listed for reference.

## Order and cuts

- Pod 3 runs B, then C, then A. Pods 1 and 2 run D (symm, then the condensed-fraction scan, then floods, then chance),
  then part A's and D's extra eigen-solves.
- If time runs short:
  1. part A's coarse-grid settings are dropped first (they enter no reading);
  2. then D's Delta G.
- SUMMARY_256l.md is committed after each part.
