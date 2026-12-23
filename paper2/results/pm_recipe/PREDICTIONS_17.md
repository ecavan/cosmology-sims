<!-- Redacted copy: machine names, IP addresses and home paths replaced (1 lines). sha256 of the original: 6c41bc3d3cbee319de4f4ee022fa987a13d04b80f69e3c3336882ea7bcf3ec15 -->
# Pre-registered rules for follow-up 17 (work-queue item 4, 2026-12-15): our flood recipe against the published local criterion

Committed and pushed **before any code or run** for this item. Mean ± SE (n) everywhere. Nulls are reported plainly.

## The criterion as published

**Source:** Christiansen, Hassani & Mota, "asimulation: Domain formation and impact on observables in resolved
cosmological simulations of the (a)symmetron", arXiv:2401.02410 v2 (A&A 689, A6, 2024), Appendix B "Initialisation".
The HTML version of v2 was read; the PDF was not cross-checked.

**Appendix B has no displayed or numbered equation.** Its statement is qualitative:
- in regions where the density contrast already gives |T| < rho_* locally, the Laplacian keeps the field from breaking
  symmetry;
- this holds until the density has dropped below rho_* over a sufficiently large scale, which the authors say seems
  to be related to L_C;
- the time this takes depends on the density contrasts, and its analytic prediction is left to future work.

**Definitions from the main text:**
- L_C = 1/(sqrt 2 mu), eq. (5);
- before and after symmetry breaking, the effective mass is eq. (14) for |T_m| >= rho_* and eq. (15) for
  |T_m| < rho_*;
- rho_* = mu^2 M^2 (unnumbered text after eq. 15).

**Translation:** with T_m = -rho_m, "|T| < rho_*" is rho_m < rho_*, which is eps < 0 in our notation
(eps = rho/rho_* - 1). "About one Compton length" is the instructor's wording; the paper says only "related to" L_C.

## Judgement calls (the criterion cannot be implemented without them)

| # | choice | alternatives | run (most literal) |
|---|---|---|---|
| J1 | which density | smoothed; particle | symm's eps at the epoch, the same eps the flood recipe uses |
| J2 | the scale | diameter L_C (radius L_C/2); a Gaussian of width L_C; a cube of side L_C | a ball of **radius L_C** around the site ("over a scale ~ L_C" read as the distance from the site) |
| J3 | "density below rho_* over" the region | the ball-mean eps < 0 | **every** site in the ball has eps < 0 |
| J4 | from "which sites break" to domains (the skill scores a domain map) | time-ordered growth from the first sites to qualify | the connected components (6-neighbour, periodic) of the qualifying set at the scored epoch, one label each |
| J5 | "when" | the first-qualifying epoch per site from the density dumps | the predicted broken set at the scored epoch; its volume fraction is reported against the measured condensed fraction |

**Only the most literal combination is run and scored:** J1 eps, J2 radius L_C, J3 every site, J4 components at the
scored epoch. This is flagged in the summary as a judgement call. The alternatives are listed for you to choose from;
none of them is run.

**Ball on the lattice:** the offsets (i, j, k) with (i^2 + j^2 + k^2) dx^2 <= L_C^2, where dx = L_C / 2 in every
setting (L_C / dx = 2). That is the 33-cell ball of radius 2 cells. The qualifying set is computed by periodic
binary erosion of {eps < 0} with this ball.

## Landscapes

- Follow-up 12's: S, C, A, L, P2a, P2b, seeds 4-10, at the part B scored epochs:

| setting | S | C | A | L | P2a | P2b |
|---|---|---|---|---|---|---|
| scored z | 0.1 | -0.013 | -0.117 | -0.2 | -0.112 | -0.054 |

- **Regeneration:** the 2026-12-14 cleanup deleted most of these fields, dumps and flood caches. Every input is
  regenerated with its original recipe (the PREDICTIONS_16 table with seeds 4-10, on the restored glin) and the flood
  is rerun.
- **Check:** the regenerated flood purity and chance skill must equal the committed values (flood_*.csv,
  chance_*.csv) to printed precision. Matches are counted. A mismatching landscape uses the regenerated value and is
  flagged.
- **Chance baselines and shift seeds:** the same as the flood recipe (chance_baseline.offsets, seeded by crc32 of
  setting, seed and z; 200 shifts).

## Measures and reading

**Their skill:** computed exactly as chance_baseline.job, with the flood map replaced by the J4 component map:
- purity on deep ∩ labelled settled sites;
- 200 shifts rolling the map;
- skill = (purity - chance) / (1 - chance).

**Per setting:**
- d = flood skill - theirs, paired over landscapes with both finite;
- "flood better" if mean d >= 2 SE and > 0;
- "theirs better" if mean d <= -2 SE and < 0;
- otherwise "no difference".

**Overall:** the counts of settings in each class (no further verdict).

**Test on S (reported first):** flood skill is 1.000 on S in follow-up 8. Their skill on S is reported with n.

**Also reported:** the predicted broken fraction against the measured condensed fraction per setting, and the number
of predicted domains.

## Budget and cuts

- **Regeneration:** 42 landscapes, about 250 core-hours (follow-up 7/8 logs).
- **Ordering:** this item runs after item 3. If the hard stop (02:45 UTC) comes first, it resumes on the next pods.
- **If cut:** settings drop from the end of S, C, A, P2a, P2b, L.

## Outputs

- r256q: small files. Runs in ~/runs_p2/pm256q.
- SUMMARY_256q.md is pushed in stages.
