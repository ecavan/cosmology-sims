# Paper 3: journal-article version (article.tex) and supplement (supplement.tex)

Built 2026-12-22 on branch paper3-draft at a07b20a. New files only: `article.tex`, `supplement.tex`, this file.
`main.tex`, `intro.tex`, `discussion.tex`, `refs.bib` are unchanged (sha1 c92decf1, 75fe3edc, 8a8010f7, 30c13b9f at
build time). Nothing committed.

Compile (from this folder, so that `figures/`, `intro.tex`, `discussion.tex`, `refs.bib` resolve):
`nice -n 15 tectonic --keep-logs -o <outdir> supplement.tex` and the same for `article.tex`. Both compile with
0 LaTeX warnings, 0 undefined references or citations, 0 overfull boxes in article.tex.

## Page counts

| PDF | total pages | before references |
|---|---|---|
| article.pdf | 12 | about 9.8 (references start near the foot of page 10, after Declarations) |
| supplement.pdf | 48 | about 46.5 (as main.tex: references start on p. 47 after the Conclusions, appendix A on p. 48) |

The article is shorter than the 15-page target. It has one table per results subsection and no figures (see "Not
placed"). Adding figures 1-4 and 8 would fit inside 15 pages if the one-item-per-subsection rule is relaxed.

## supplement.tex

`cp main.tex supplement.tex`, then one line changed. `diff main.tex supplement.tex`:

```
23c23
< \title{Energy-exchange running vacuum in N-body simulations:\\ methods and registered results (first draft)}
---
> \title{Energy-exchange running vacuum in N-body simulations:\\ Supplementary material (full record of methods and registered results)}
```

It still \input s intro.tex and discussion.tex and keeps the scope paragraph, the date line and "first draft"
wording elsewhere, as main.tex does. If main.tex changes, supplement.tex must be copied again by hand: it is a copy,
not an \input.

## Plain-name mapping

Local = A, homogeneous = B1, homogeneous at rest = B2. This is not a guess: intro.tex (revision 2) states it
explicitly ("Local transfer (A)", "Homogeneous transfer (B1)", "Homogeneous transfer at rest (B2)"), and it
agrees with main.tex's Readings (A "local creation"; B1 "uniform, created with the flow"; B2 "uniform, created at
rest"). The article's Methods use the same names with the letters in brackets ("Local (A)", "Homogeneous (B1)",
"Homogeneous at rest (B2)"). B1p is labelled "B1p (homogeneous, second particle scheme)".

Not done: the letters were **not** replaced by the plain names inside the reused main.tex sentences and tables
(e.g. "B1 and B1p read 'mesh-converged at 1 %'", "B2/A", "E(B1)"). The ratios and the scheme distinction (B1 vs B1p)
need the letters, and replacing them would turn verbatim sentences into rewordings. Eli to decide whether to
substitute names in prose.

## Labels

intro.tex and discussion.tex are \input unchanged. Labels they reference and where article.tex defines them:

| label | used in | defined in article.tex as |
|---|---|---|
| sec:intro | (intro itself) | intro.tex |
| sec:readings | intro | Sect. 2.1 "The three rules and the two particle schemes" |
| sec:results | intro | Sect. 3 "Results" |
| sec:failed | intro, discussion | Sect. 3.7 "Failed predictions" |
| sec:continuum | intro, discussion | Appendix A "Continuum-extrapolation test" |
| sec:discussion | intro | discussion.tex |
| sec:rounds | discussion ("a sign-changing history was run in the first round only (Section~\ref{sec:rounds})") | points to the Supplement: renders "Section 3.9 of the Supplement" |

Method for sec:rounds (least invasive; no xr package, which would need supplement.aux on the search path and would
clash with the article's own labels of the same names): a macro `\supplabel{label}{number}` in article.tex's preamble
defines a label whose printed text is "<number> of the Supplement". Two such labels are placed (in 3.7):
`sec:rounds` = "3.9" and `supp:failed` = "4". Both numbers were checked against supplement.aux
(`\newlabel{sec:rounds}{{3.9}...}`, `\newlabel{sec:failed}{{4}...}`). **They are hard-coded: re-check them if
main.tex's sections change.** The hyperlink of these two labels goes to Sect. 3.7 of the article, not to the
Supplement.

discussion.tex has two \section commands (Discussion, Conclusions), so they number 4 and 5. Declarations is an
unnumbered \section*. Bibliography: `\bibliographystyle{unsrt}`, `\bibliography{refs}`, as main.tex.

## Source map

| article | source in main.tex (label) |
|---|---|
| title | main.tex title, "(first draft)" and subtitle dropped |
| abstract | slot "[Abstract: to be written]" (new) |
| 1 Introduction | intro.tex, \input unchanged |
| 2.1 Rules and schemes | sec:readings (A, B1, B1p, B2, twin; couplings paragraph); C, C_BC, H1, flipped: one pointer sentence each (new, below) |
| 2.2 Linear equations | sec:linear (start condition kept without its equation; onset background; growth-history test) |
| 2.3 Normalisation | sec:settings first paragraph (base cosmology, fa, s8, extra_scale values); last sentence from sec:notfinal "E(z) as measured" |
| 2.4 Simulations | sec:settings "All runs" sentence; intro.tex's sentence on the PM code of cosmology-sims; Table 1 compiled from tab:settings (rows regrouped by configuration; build/commit column dropped; H1 1024 box and rounds not used in the article dropped) |
| 2.5 Statistics | sec:stats (Realisations, Pairing, Band estimator, Statistics list trimmed to P1 dev, R/E/q/c/g, rho; Two-SE rules) |
| 2.6 Validity gate | sec:r7 "Item 2 gate", sec:r8 "Gate and B1 = B2 check", sec:r9 "Item A" and "Validity range" |
| 3 intro | sec:mesh first sentence |
| 3.1 Excess at nu = +0.05 | tab:r7E (+0.05 row); sec:rounds round 5 item 1 ("ordering holds"); Table 2 = tab:ba_spacing without the source column |
| 3.2 nu dependence | sec:r7 (Registration, Readings, tab:r7 rho values), sec:r8 (Registration, Readings, tab:r8 fit), post hoc fit (tab:enufit); Table 3 = tab:r7E (source column cut to "round, item") |
| 3.3 Particle schemes | sec:b1p (intro, gate, 1c, round 6 g, "two values ... not resolved"); Table 4 = tab:r6g |
| 3.4 Box and mesh | sec:mesh paragraphs; sec:r9 Item B and its "No mark" pooled comparisons; Table 5 = tab:meshbox without source column plus 3 rows (R9 item B; the two unregistered pooled comparisons), numbers from sec:r9 |
| 3.5 Growth history | sec:rounds round 3 summary and sec:r4hist (registered q); sec:notfinal "Growth-history runs" paragraph (+ L_X definition from "Linear check"); Table 6 = tab:histfrac (keeps "Not final"); slot "[Round 10: to be added]" |
| 3.6 Large-scale offset | sec:offset (size, round 4, round 5, per-k sentence, round 7); Table 7 = tab:r7off |
| 3.7 Failed predictions | sec:rounds round 1 summary; Table 8 compiled from tab:r1verdicts, tab:r1rescore, tab:r2, tab:r3, tab:r3x13, tab:r4, tab:r5, tab:r7, tab:r8, sec:r9 |
| 4-5 Discussion, Conclusions | discussion.tex, \input unchanged |
| Declarations | new (below) |
| Appendix A | sec:continuum, tab:cx |

## Sentences not verbatim from main.tex / intro.tex / discussion.tex

Edits applied throughout and not repeated per sentence:
- (E1) `\src{...}` source lines, `\path{...}` file names, STAGE file names, commit hashes, UTC registration times
  and "(ruling ...)" / "(clarification of ...)" parentheticals were cut from sentences that are otherwise kept.
- (E2) Quotation marks and attributions around quoted definitions (from linear.py, STAGE0/1,
  PREDICTIONS_B1PRIME) were removed where the quoted content is kept; code identifiers were removed or replaced
  (`\texttt{Pm::remove}` kernel -> "removal kernel"; `linear.solve(bg, "B1")`, `production.s8_scale`,
  `Cosmology(E=, matter=)` removed).
- (E3) Quotations of STAGE files that only restate a number or add interpretation ("STAGE7 states: ...",
  "STAGE8: ...", "STAGE5: ...", REPORT_B1PRIME quotes) were dropped.
- (E4) Cross-references to tables and figures not in the article were dropped or pointed to the article's tables.
- (E5) Tables: source columns dropped; captions shortened ("Computed in this draft;" dropped; "given in the
  source as" -> "given as").

Sentences that are new or reworded beyond E1-E5 (all of them):

2.1
1. "In the N-body code: equal-mass particles, Poisson source × m(a)." (from STAGE1 quote "the package as is ...")
2. The first lines of Local, Homogeneous, Homogeneous at rest are STAGE0's quoted equations without quotation
   marks; item headings use the plain names (intro.tex's wording).
3. B1p heading "(homogeneous, second particle scheme)"; "the round-3 removal kernel with the sign reversed"
   (was "the round-3 `Pm::remove` kernel"); "Its linear theory is B1's ODE; the s8 normalisation uses B1's
   extra_scale computation." (code call removed). main.tex's sentence on misplaced mass in empty cells is dropped.
4. "Couplings: 'onset' = constant nu for z <= z_on = 3, ΛCDM before." (trimmed from the couplings paragraph)
5. NEW: "'Flipped' is paper one's flipped RVM best fit, a sign-changing history, whose runs are reported in the
   Supplement."
6. NEW: "Uniform-G C (running G, matter conserved) is this paper's own model, not a published one; it was run in
   round 1 only and is reported in the Supplement."
7. NEW: "C_BC is Bibiano & Croton's running-G model with their δG/G; it was run in round 1 only and is reported in
   the Supplement."
8. NEW: "H1 is Bibiano & Croton's nu = −0.004 case, run in round 1 as a head-to-head comparison and reported in the
   Supplement."

2.2
9. NEW (structural): "The linear equations are those of Section 1, with Ω_m(a) = Ω_m0 m(a)/(a^3 E^2)."
10. "Start: the growing mode with frozen coefficients at a = 10^-3, or a given (a_0, f_δ0) (an N-body run's
    start)." (main.tex's equation for the growing mode dropped)

2.3
11. "Base cosmology of twin and model: Ω_m = the twin's, σ8 = 0.811." ("× P3_AMP" and "(other parameters: ...)"
    dropped)
12. "The s8 normalisation fixes the linear σ8 at z = 0 only, so at z > 0 R contains the linear growth difference."
    (from sec:notfinal, moved)

2.4
13. "All runs: PM, ... outputs at z = 2, 1, 0.5, 0." (the neighbour outputs dropped)
14. "The simulations use the particle-mesh code of the open-source package cosmology-sims." (intro.tex's sentence,
    repeated)
15. NEW (structural): "Rounds are numbered as registered: round 1 = the frozen predictions P1–P6, rounds 2–9 the
    rounds registered after it."
16. NEW (structural): "Table 1 lists the configurations used in this article." Table 1 and its caption are new
    compilations (every entry from tab:settings).

2.5
17. Band estimator: "STAGE8's clarification (...) states the estimator used since round 1:" -> "Over the bins whose
    centre k_i lies in the band,"
18. Statistics list: "As defined in the registrations" dropped; rho item reworded: "Ratio of means and its SE
    (round 7): ρ = ..., the two means over the same 96 realisations, with the SE by the paired delta method."
    (equation dropped). P3 and P4 items dropped.
19. Two-SE rules: "(J)" and the closing "(J) marks the stricter reading ..." sentence dropped.

2.6
20. First sentence composed from round 8's gate sentence and round 9's "a gate fail stops that ν's production".
21. "Round 7's gate (ν = −0.05, A, B1 and B2) passed; the largest deviation is B1/B2 −0.22 % at z = 0 (A −0.09 %)."
22. "Round 8's gate (ν = −0.02 and −0.01, A and B1) passed (16/16); the largest |mean dev| is B1 +0.081 % at
    ν = −0.02, z = 0."
23. "Round 9's gate failed at ν = +0.07 (...) and at ν = −0.07 (...); A and B2 pass at every z."
24. "As registered, item A's production at ν = +0.07 and −0.07 was not run."
25. "... their P(k) are bitwise equal (checked in rounds 7, 8 and 9)." (the parenthesis is new)

3
26. "Values are mean ± SE with n as given." (from sec:results intro)

3.1
27. NEW (composed): "The reference at ν = +0.05 is 256^3 in a 256 Mpc/h box (1 Mpc/h), seeds 101–148 × 2 phases
    (n 96): E(B1) = +4.012 ± 0.201 % and E(B2) = +13.011 ± 0.272 % (Table 2)."
28. "At 512^3/512 Mpc/h, d = B2/A − B1/A = +0.0917 ± 0.0009 (n 8, paired; ...): 'ordering holds'." (reordered
    from the round 5 summary)

3.2
29. "Registered before any round-7 run." (from "Round 7 was registered at ... before any round-7 run.")
30. NEW (composed from tab:r7): "Measured (n 96): ρ(+0.02) = 0.454 ± 0.016 (B1) and 0.406 ± 0.008 (B2);
    ρ(+0.01) = 0.233 ± 0.010 (B1) and 0.203 ± 0.005 (B2)."
31. Round 8 item 1 definition trimmed (the source of E(−0.05) and "otherwise 'not linear'" dropped).
32. NEW (composed from tab:r8): "Measured: ρ(−0.02) = 0.366 ± 0.010, ρ(−0.01) = 0.180 ± 0.006 (n 96)."
33. NEW (composed from tab:r8): "The registered fit gives, for B1, a = 0.9838 ± 0.0597, b = −3.612 ± 0.988,
    corr(a, b) = −0.74, and for B2, a = 2.6564 ± 0.0879, b = −1.085 ± 1.668, corr(a, b) = −0.79."
34. NEW (composed from tab:enufit): "B1: a = 0.9846 ± 0.0155, b = −3.599 ± 0.427, χ²/dof = 0.35/5; B2:
    a = 1.8322 ± 0.0186, b = +17.305 ± 0.502, χ²/dof = 469.91/5."

3.3
35. "Unit tests and gate: all PASS." (condensed from the gate paragraph)
36. "Measured (Table 4): ..." (Figure reference dropped)

3.4
37. "Table 5 lists every registered or reported comparison between configurations, with its rule and reading."
    (adapted from sec:mesh's first paragraph)
38. "There is no box test for B2/A." (moved from the systematic list)
39. Round 9 item B paragraph: registration sentence and reading composed from sec:r9 (per-realisation values,
    "STAGE11's registered wording" and the same-box pairing note dropped).
40. NEW: "A continuum extrapolation of B/A in k × spacing is given in Appendix A; it is not used as a correction."
41. Table 5 caption: "The last two rows were not registered." added; the three new rows' cells are composed from
    sec:r9 numbers.

3.5
42. "Every growth-history validity check of round 3 was INVALID, so no 'history explains it' reading is made in
    round 3." ("of round 3" inserted)
43. "The matched linear growth history reproduces about a quarter of B1's small-scale excess over A (E_H = +0.72 %
    against E_B1 = +2.88 %)." (STAGE5 quote without quotation marks)
44. Fraction paragraph: L_X definition inserted from "Linear check"; "Rule written before computing." (path dropped)
45. NEW: slot "[Round 10: to be added]".

3.6
46. "At 256^3 in the 512 Mpc/h box," prefixed (from the section's opening sentence).
47. "B1p at s8 (seed 1, n 2): −1.04 %, against B1 −1.08 % (n 2)." (per-phase values and SE arithmetic dropped)
48. "Per k bin (no mark), the offset grows from about −0.2 % at the fundamental to about −1 % at k = 0.05–0.09."
    (reworded from the STAGE6 quotation in main.tex)
49. "... are from different boxes, mesh spacings and seeds." ("; no file compares them" dropped)

3.7
50. "The round-1 P1 fails of flipped B were traced to the removal kernel and do not occur after its fix in round 3."
    (`Pm::remove`'s TSC kernel -> "the removal kernel")
51. NEW (structural): "Table 8 gives each frozen prediction, and the registered predictions of later rounds, with
    its outcome."
52. NEW (structural): "The complete list of failed registered tests, negative outcomes and failed pre-production
    code tests is in Section 4 of the Supplement."
53. Table 8 and caption: new compilation; cell texts copied from the source tables named in the source map.

Declarations (all new)
54. Data and code availability: "The simulations use the particle-mesh code of the open-source package
    cosmology-sims. The code, the run drivers and scorers, and the pre-registered test records are in the public
    GitHub repository https://github.com/ecavan/cosmology-sims. Release used: [release DOI: to be added]."
55. Use of AI tools: paper 1's statement (epjc_source/sections/acknowledgments.tex) with two changes, **for Eli to
    confirm**: "to write and test the background code, likelihoods and analysis scripts" -> "to write and test the
    simulation, scoring and analysis code"; "to edit the text" -> "to draft and edit the text" (this article was
    assembled, and intro/discussion drafted, with Claude). The rest is paper 1's wording.
56. "Funding. None." "Competing interests. None."

Appendix A
57. Title "Continuum-extrapolation test" (Eli's name; main.tex: "Continuum extrapolation (analysis, not registered
    on pods)").
58. "Method, test and verdict rule were written down before any spectrum was loaded; no deviation." (file, commit
    and "pushed as" dropped)
59. "for every s8 N^3/box configuration" ("in git" dropped); the closing sentence pointing to residuals, figure 5 and
    the text files dropped.

## Content of the article that is not in main.tex

- Abstract slot, Round 10 slot, release-DOI slot.
- The Declarations section (data statement with the repository URL, AI statement, funding, competing interests).
- Table 1 and Table 8 as tables (every value in them is in main.tex), the three added rows of Table 5 (values in
  main.tex Sect. 3.7), and sentences 5-8, 15, 25, 27, 30, 32-34, 40, 51-52 above. No number appears in the article
  that is not in main.tex, intro.tex or discussion.tex.

## Not placed (Supplement only)

- Figures: none of figures 1-8 is in the article (one table per subsection was chosen; see page counts). Fig. 5 is
  out by the author's ruling anyway.
- Halo mass function ratio (main Sect. 3.8, tab:hmf).
- B1/A by configuration and fa rows, corrections table (Sect. 3.3: tab:b1a_conf, tab:b1a_fa, tab:corr3).
- Round-by-round readings (Sect. 3.9) except those quoted in 3.2-3.7; gate tables (tab:r7gate, tab:r8gate,
  tab:r9gate); round 4 and round 5 tables (tab:r4i1, tab:r5i2, tab:offk), the per-k offset table.
- E(z), L_X, E_nl(k), E_nl by configuration, shot-noise check (Sect. 7, "Not final") except tab:histfrac.
- Registration status notes (Sect. 6), registered items with no result (Sect. 5), failed-test Parts A-C (Sect. 4).
- The ratio-of-sums estimator note and round-7 deviation 1; round 9 runs and deviations.
- Mean ± 2 SE interval arithmetic of the systematic list.

## Points for Eli or the coordinator (not edited; intro.tex and discussion.tex are unchanged)

1. discussion.tex, "What this paper does not show": "a sign-changing history was run in the first round only". In
   main.tex the flipped coupling also ran in round 2 (3b, 3c) and round 3 ((a), X4/X6, X7, X11, X15). The article
   says "reported in the Supplement" without a round count.
2. discussion.tex, "Range of the coupling": "the large-scale consistency gate that every production run must pass".
   In main.tex, round 7's gate covers item 2 (ν = −0.05) only, round 8's covers item 1 only, round 9's every
   production variant. Rounds 1-6 have no such gate.
3. Table 6 (growth-history fraction) keeps main.tex's "Not final" label, because main.tex's Sect. 7 says nothing in
   it is a result of the draft. Eli asked for it in 3.5; the label should go only when Round 10 or a ruling clears
   it.
4. The supplement's title says "Supplementary material", but its scope paragraph still says "this draft" and the
   date line says "Draft of 2026-12-20" (unchanged, as instructed).

## Round 13 update (2026-12-22): revision 4, figures, round 10

This section supersedes the page counts, the "Not done" note on names, source-map row 3.5, items 42-45 and points 1-3 above.

- article.pdf: 15 pages; Declarations end on p. 13, references p. 14, Appendix A p. 15. supplement.pdf: 51 pages (longer
  than before because it inputs intro.tex and discussion.tex). Supplement numbers 3.9 and 4 re-checked in supplement.aux.
- intro.tex and discussion.tex are revision 4. discussion.tex is byte-identical. intro.tex differs by ONE LINE BREAK:
  in the source a TODO comment ran into the text, so "For the running vacuum itself we have found only
  spherical-collapse" was commented out and the PDF read "... perturbation theory [14]. calculations [15]". No word changed.
- Plain names in prose, letters in tables, figures and symbols. Every prose sentence of 2.6-3.7 and Appendix A that
  named A, B1, B2 or B1p is therefore reworded in the names only; no number, sign, rule or verdict changed (checked by a
  number diff against the previous article.tex).
- 2.1: the weight-update formula of the second scheme and code symbols dropped; meaning kept (Supplement has them).
- Figures 1-4 and 8 added with captions written for the article (contents from FIGURE_NOTES.md).
- 3.5 "Growth history and redshift dependence": new, from STAGE12, ez_checks.txt (E_nl) and STAGE10 (shot noise, one
  sentence). Table 6 is new. E and E_H are STAGE12's fractions times 100. "Not final" removed by ruling. The previous
  2 Mpc/h fraction table is replaced by Fig. 4 (fig8) and one sentence with the round 4 band values; the round 3 band
  values and component E_nl are in the Supplement only.
- "Ratio of the means = 0.06": confirmed. 0.0023/0.0401 = 0.057 from the printed values; 0.0574 +- 0.0043 recomputed
  from the 96 committed realisations. Labelled arithmetic. STAGE12 gives the same number as an unregistered remark.
- Every STAGE12 E, E_H and q (both rules, four redshifts) was recomputed from the committed spectra and agrees.

Not placed: round 10 is in the article, while main.tex (and so supplement.tex) has no round 10 section,
so the Supplement is not yet the full record. STAGE12's q(k) tables are in neither.

## Round 14 update (2026-12-22): revision 5, abstract, round 10 in the Supplement

- article.pdf 15 pages (main text ends at the top of p. 14, references p. 14, Appendix A p. 15); supplement.pdf 52 pages.
- intro.tex, discussion.tex and abstract.tex are byte-identical to the coordinator's revision 5.
- 3.5: 0.80, 0.75, 0.06 and -0.17 added, labelled arithmetic (r10_enl_fraction.py/.txt; one new sentence).
- main.tex: new Section 3.8 "Growth history at the production configuration (round 10)" with the validity, q and q(k)
  tables (q(k) read from out/round10/score.txt by script), a settings row, a "no result" entry and the scope line.
  supplement.tex re-copied (title only differs). "Other registered readings, by round" is now 3.10; the article's pointer
  is updated. The "Not placed" entry of round 13 is closed.
- Article tables are ordinary floats now (were longtable): with floats nearby, longtable pushed text off the page in a
  first build of this round. The committed round 13 article did not have the fault. No table content changed.

## Round 15-16 update (2026-12-22): title, revision 6

- Title: "N-body simulations of a homogeneous interacting vacuum". main.tex and supplement.tex: the same title with
  ": supplementary record". The two files are now identical.
- abstract.tex, intro.tex, discussion.tex and the rulings are byte-identical to the coordinator's revision 6.
- The comment in abstract.tex still says 196 words; it is about 229 now (each formula counted as one word).
- article.pdf 15 pages, supplement.pdf 52 pages.

## Round 17 update (2026-12-22): Sections 2 and 3 as prose

- methods.tex and results.tex are the coordinator's text with the floats inserted; article.tex inputs them. The only word change is in BODY_TRACE.md.
- The notes above on Sections 2 and 3, and on which sentences are non-verbatim, describe the earlier version. article.pdf: 14 pages.

## Round 18 update (2026-12-22): R(k) against mesh spacing, rulings on round 17

- r_of_k.py/.txt: R(k) in three configurations and the agreement limits (rules in FIGURE_NOTES, written first). Fig. 1 redrawn with the
  spacing-0.5 curve. After the first run the script's list of failing bins was extended from k <= 1.6 to every bin; no rule changed.
- "Power in the band" replaced "small-scale power" in three places: heading of 3.1, heading of 4.2, and the sentence of 4.2 on the
  frozen prediction. The introduction, conclusions and abstract did not contain the phrase. The Supplement's own headings keep it.
- 2.7, 3.2-3.6: rulings applied (word diff against the coordinator's text checked). Slots at the end of 3.1 and in 4.4.
- Tables 2 and 8, Appendix A and the discussion: internal labels replaced; main.tex and supplement.tex have a new last section with the map.
- discussion.tex is no longer byte-identical to revision 6 (two headings/phrases, "early sets of runs", one slot).
- article.pdf 14 pages, supplement.pdf 52 pages.

## Round 19 (2026-12-22): the coordinator writes the text, the local session supplies numbers

- Source: the coordinator's revision 9 (commit b55f7a88), prose unchanged.
- make_numbers.py writes numbers.tex from committed outputs; the six .tex files use its macros. To change a number, change the
  outputs or the script, run `python make_numbers.py`, and compile. `--check` tells whether numbers.tex is current. It stops if
  a source line is missing or if a number printed without its sign changes sign.
- Macro names: the longest form has no suffix; "Short", "Shorter", "Shortest" have fewer decimals; "Plain" drops the sign; SE and N are the
  standard error and the number of realisations.
- Not macros: equations, exponents, R = 1 and nu = 0 as thresholds, "2 SE" and "1 SE", layout, labels, chapter numbers, numbers written as
  words, and the counts "1 pass / 1 fail" in Appendix A.
- fit_continuum_digits.txt: two exponents with more digits.
