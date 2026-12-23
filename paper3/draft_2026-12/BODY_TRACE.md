# Trace of the prose rewrite of Sections 2 and 3 (2026-12-22)

Files: methods.tex and results.tex (coordinator), checked against rev 6, the STAGE files and out/. One phrase was changed, as BODY_NOTES item 6
allowed ("at every spacing tested" to "at 2 Mpc/h"). Everything else is a proposal.

## 1. Numbers

Every number matches its source at the printed rounding, with one exception: fixed-amplitude offsets "at most 0.3 %" (0.31 %, see 3).

## 2. Statements that are wrong or say more than their source

| where | text | source | proposal |
|---|---|---|---|
| 2.7 | "A set of production runs at a new coupling was started only if two test realisations ..."; "passed for all couplings up to 0.05" | The check was registered and run only at nu = -0.05, -0.02, -0.01 and +-0.07. None was run at +0.01, +0.02 or +0.035; +0.05 was tested in the first production runs, against a 1 % mark | "Before the runs at negative couplings, and at 0.07 in either direction, ..."; "The check passed at -0.01, -0.02 and -0.05" |
| 3.1 heading, 1st paragraph | "The homogeneous rules have more small-scale power" | New Fig. 1: for the homogeneous rule R(k) is above 1 only for about 0.2 < k < 1.2 h/Mpc. It is 0.957 +- 0.002 at k = 1.57 (half Nyquist) and 0.984 at k = 0.1. The rule at rest also falls, to 1.033 at 1.57. Both peak near k = 0.6-0.75. | Name the band in the heading, and say in the text that the excess peaks inside it and falls at larger k, where the mesh is not tested. Section 4.4 says nothing is quoted above k = 1: either cut the figure at k = 1 or say why the rest is shown |
| 3.4 | "we do not use it [2 Mpc/h] for results" | The offset analysis of 3.6 (except Table 7), the earlier history test and the frozen predictions are all at 2 Mpc/h | "we do not use it for the small-scale excess" |
| 3.6 | "independent runs at fixed sigma8" | They use the same seeds and phases (5-8) as the runs that gave the coefficient | "separate runs, from the same seeds, at fixed sigma8" |
| 3.6 | 0.74 % in the headline configuration, then 0.99 % "against -0.17 %" | 0.99 % is from 2 Mpc/h in the 512 box (seeds 1-4). A reader sees two values for one offset | give the configuration beside 0.99 % |
| 3.6 | "scales roughly in proportion to nu" | True for nu > 0 (0.379 and 0.186 of the +0.05 value; 0.4 and 0.2 expected). At -0.05 it is +0.487, against -0.742 at +0.05 | add "for nu > 0" |
| 3.2 | seven-coupling fit "a = 0.985 +- 0.016, b = -3.60 +- 0.43" | the seven means share realisations and were treated as independent | say so; the errors are not reliable without it |
| 3.5 | "Dividing by the linear ratio leaves 12.7 % at z = 2 and 4.0 % at z = 0" | 13.1 % at z = 1: not a steady fall | none needed if Table 6 is cited there |
| 3.5 | "An earlier test ... gave the same verdict" | the first set of history runs was INVALID under its registered check; this is the re-registered test | add "after a first set of runs failed its validity check (Supplement)" |

## 3. The six items of BODY_NOTES item 6

1. **"-0.22 %, at nu = -0.05": correct** (-0.217 %, z = 0) over the couplings that had the check. See the first row above.
2. **"0.04 % at every spacing tested": only 2 Mpc/h exists.** 0.035 % at fixed amplitude (n 4) and 0.036 % at fixed sigma8 (n 8). The other two spacings are in the 128 Mpc/h box, which
   has no mode with k <= 0.05. Changed to "at 2 Mpc/h".
3. **"The coarser spacing underestimates the effect": supported relative to 1 Mpc/h only.** 0.5 Mpc/h does not resolve a further change. Proposal: "gives a smaller excess than 1 Mpc/h".
4. **"At most 0.3 %": 0.31 %** (+0.3075, the rule at rest at 1.5 times the amplitude), at 2 Mpc/h in the 512 box, not the headline configuration. At the standard amplitude: -0.20 % and +0.09 %.
5. **"Most of the frozen predictions failed": correct.** As first scored, 4 of 6 failed (P1-P4), and P5 and P6 passed. P1 passed after the removal code was fixed. By rows of Table 8, 9 of 11.
6. **"0.5, 1 and 1.5 times the amplitude": correct** for the curve of the first explanation (out/round4/item1.txt).

## 4. The CHECK in Section 3.3

**Explained by the normalisation; rev 6's "not resolved" was wrong.** Recomputed from the committed spectra, on the same four realisations (seeds 1-2, both phases, 2 Mpc/h):
3.096 +- 0.028 % at fixed primordial amplitude and 2.125 +- 0.015 % at fixed sigma8. All eight fixed-sigma8 realisations give 2.137 +- 0.012 %. Only the initial amplitude differs. Why the
difference is smaller at a larger amplitude was not studied. Proposed sentence: "The two values differ because of the normalisation: on the same four realisations the difference is $3.10\pm0.03\,\%$ at fixed primordial
amplitude and $2.12\pm0.02\,\%$ at fixed $\sigma_8$." This is a comparison made afterwards, not registered.

## 5. Tables and figures

- Table 1 rebuilt. n counts different realisations used anywhere in the article: 100, 16, 192, 22, 400 and 64.
- Fig. 1 (fig9_rk) and Fig. 2 (fig10_excess_nu7) are new; definitions were written in FIGURE_NOTES before computing. Fig. 1's band means reproduce +4.012 +- 0.201 and +13.011 +- 0.272 %.
- Table 5: names replaced by descriptions. Rev 6's Figure 4 is only in the Supplement now (it was already there).
- **Internal labels still visible, left because the notes say "content unchanged".** Table 2: "X13", "X14", "(cut, round 4)". Table 8: "round 3", "X13", "R2 3b", "R4 item 3", "R7 items 1, 3" and similar; also
  "flipped" and "extra" terms from the Supplement. Appendix A: "not registered on pods", "s8", "onset". Section 4 (discussion): "the early rounds". Proposal: replace them as in Table 5.
- Fig. 5's axis label uses P_fa; the caption defines it.

## 6. Abstract

JCAP gives no word limit: its author template says the abstract must fit on the first page and that formulas should be avoided. The guidelines page gives none either. arXiv allows 1920
characters; ours has about 1500. So nothing was cut. The abstract has formulas (Q = 3 nu H rho_m, nu, k ranges). Removing the last sentence alone would leave about 210 words, not 200.
