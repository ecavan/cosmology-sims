# REFS_REPORT: references, number trace and over-claiming check for intro.tex and discussion.tex

Date 2026-12-22. `intro.tex`, `discussion.tex` and `REFS_TODO.md` in this folder are byte-identical copies of the
coordinator's draft (checked with `cmp`), and none of them has been reworded. Before they were copied, all three
were checked for pod names, hostnames, home paths, e-mail addresses and private notes. None was found.
The bibliography file is `refs.bib`, a new file: no `refs.bib` or `refs_*.bib` existed in this folder.

Sources read: `paper3/STAGE0.md`-`STAGE11.md` (STAGE11 merged into paper3-draft at 3c7a5d06), `paper3/PREDICTIONS.md`,
`paper3/PREDICTIONS_B1PRIME.md`, `paper3/REPORT_B1PRIME.md` and `paper3/draft_2026-12/main.tex` (labels, Appendix A,
settings table), plus `fit_enu.txt`. For "paper 1" the files are paper 1's current journal source (refs.bib,
sections/discussion.tex, numbers.tex, numbers_flipped.tex, in the private research repository). The line numbers
for main.tex are as of 2026-12-22 ~09:00 UTC; another agent is editing it, so they may shift.

Counts: **16 references built, 1 not built (Cavan2026: no public identifier), 0 not found**. **63 numbers and verdicts
checked (19 in intro.tex, 44 in discussion.tex): 40 match, 12 partial (the value matches but the context or wording
does not), 10 marked X, 1 not traced**. The 10 X rows are 7 real mismatches (listed below the tables), one source
comment that names the wrong STAGE file (i19), and two statements with no source (d29 and d41, the "about 1 %"
resolution uncertainty). **29 sentences
flagged**.

## 1. References

Every `\cite` key in the two files (17 keys) is listed below. Each entry was built from the arXiv API record
(`https://export.arxiv.org/api/query?id_list=<id>`): authors, title, category, journal-ref and DOI. The published
volume, issue and pages come from the Crossref record of that DOI (`https://api.crossref.org/works/<doi>`). No entry
was added that the files do not cite. Queries used only arXiv ids, titles and author names.

| key | record | source URL(s) | status | note on what the text uses it for |
|---|---|---|---|---|
| WangWandsZhaoXu2014 | Wang, Wands, Zhao, Xu, "Post-Planck constraints on interacting vacuum energy", PRD 90, 023502 (2014) | export.arxiv.org/api/query?id_list=1404.5706; api.crossref.org/works/10.1103/PhysRevD.90.023502 | built | abstract: interacting vacuum, zero sound speed (geodesic) perturbations. Fits "interacting vacuum with geodesic dark matter". |
| BorgesWands2020 | Borges, Wands, "Growth of structure in interacting vacuum cosmologies", PRD 101, 103519 (2020) | id_list=1709.08933; works/10.1103/PhysRevD.101.103519 | built (same as paper 1's entry, issue added) | abstract: geodesic dark matter case discussed. OK. |
| Martinelli2019 | Martinelli, Hogg, Peirone, Bruni, Wands, MNRAS 488, 3423-3438 (2019) | id_list=1902.10694; works/10.1093/mnras/stz1915 | built (same as paper 1's entry, issue added) | OK |
| Baldi2010 | Baldi, Pettorino, Robbers, Springel, "Hydrodynamical N-body simulations of coupled dark energy cosmologies", MNRAS 403, 1684-1702 (2010) | id_list=0812.3901; works/10.1111/j.1365-2966.2009.15987.x | built | coupled (scalar-field) dark energy: a fifth force as well as particle masses that vary with time. See flag S1. |
| Baldi2011 | Baldi, "Clarifying the effects of interacting dark energy on linear and non-linear structure formation processes", MNRAS 414, 116-128 (2011) | id_list=1012.0002; works/10.1111/j.1365-2966.2011.18263.x | built | abstract: "the velocity-dependent acceleration is the leading effect acting at nonlinear scales". See S3. |
| MEGADGET | Zhang, An, Liao, Luo, Li, Wang, "Fully self-consistent cosmological simulation pipeline for interacting dark energy models", PRD 98, 103530 (2018) | id_list=1811.01519; works/10.1103/PhysRevD.98.103530 | built (published title used; arXiv title begins "A Fully Self-Consistent...") | the abstract does not name the code (ME-Gadget) or say how the particle masses are treated. See S1. |
| Silva2024 | Silva, Zúñiga-Bolaño, Nunes, Di Valentino, EPJC 84, 1104 (2024) | id_list=2403.19590; works/10.1140/epjc/s10052-024-13487-x | built | the abstract does not say how the simulations treat the particle masses. See S1. |
| Zhai2026 | Zhai, van de Bruck, Di Valentino, Li, Nunes, "Non-linear Structure Formation in Planck+DESI Favoured Interacting Dark Energy Cosmologies" | id_list=2606.11368 | built as @misc (arXiv record has no journal-ref or DOI) | abstract: "an effective time-dependent dark matter particle mass", Q = xi H rho_x. This supports the local rule. |
| BibianoCroton2016 | Bibiano, Croton, MNRAS 460, 729-741 (2016) | id_list=1605.00714; works/10.1093/mnras/stw1047 | built | N-body simulations of running FLRW (running G and Lambda). OK. |
| BibianoCroton2017 | Bibiano, Croton, "Pairwise velocities in the 'Running FLRW' cosmological model", MNRAS (2017), doi 10.1093/mnras/stx070 | id_list=1701.04453; works/10.1093/mnras/stx070 | built; **volume and pages missing** (the Crossref record has none; a note is in the entry) | OK |
| Grande2011 | Grande, Solà, Basilakos, Plionis, JCAP 08 (2011) 007 | id_list=1103.4632; works/10.1088/1475-7516/2011/08/007 | built | the model is running FLRW, in which G and Lambda both run, not Q = 3 nu H rho_m. See S4. |
| BasilakosPlionisSola2010 | Basilakos, Plionis, Solà, "Spherical collapse model in time varying vacuum cosmologies", PRD 82, 083512 (2010) | export.arxiv.org/api/query?search_query=au:Basilakos+AND+au:Plionis+AND+au:Sola -> arXiv:1005.5592; works/10.1103/PhysRevD.82.083512 | **found** (arXiv:1005.5592) | Lambda(H) = n0 + n2 H^2, spherical collapse. Matches "Basilakos, Plionis & Sola 2010, spherical collapse". The same search also returned their 2009 paper, arXiv:0907.4555 (PRD 80, 083511), which is not used. |
| KaeonikhomThesis | Kaeonikhom, C., "Interacting vacuum cosmology", PhD thesis, University of Portsmouth, 2023 | arXiv search au:Kaeonikhom (7 papers, no thesis); api.crossref.org/works?query.author=Kaeonikhom (no thesis); inspirehep.net/api/literature?q=a Kaeonikhom and tc thesis -> record 2698467 (PhD, Portsmouth, 2023; EThOS uk.bl.ethos.887088); Portsmouth research portal page "studentTheses/interacting-vacuum-cosmology" (blocked to scripts, title seen in the search result) | **found, not on arXiv**; built as @phdthesis from the INSPIRE record | the content was **not verified**: there is no abstract in INSPIRE, and the portal page could not be read. A web-search summary says the final part treats non-linear inhomogeneities in a Newtonian fluid framework. That does not establish "for N-body use", "left the simulations to future work" or the weight-growth scheme. PREDICTIONS_B1PRIME.md line 15 attributes B1p to "Kaeonikhom (Portsmouth thesis 2023, ch. 4)". See S2. |
| SolaReview | Solà Peracaula, "The cosmological constant problem and running vacuum in the expanding universe", Phil. Trans. R. Soc. A 380, 20210182 (2022) | id_list=2203.13757; works/10.1098/rsta.2021.0182 | built (paper 1's SolaPeracaula2022review, issue 2230 added) | Q = 3 nu H rho_m and the a^{3 nu} growth are not in the abstract; they need checking in the text. |
| SolaGomezValentDESI | de Cruz Pérez, Gómez-Valent, Solà Peracaula, "Dynamical dark energy models in light of the latest observations", PRD 113, 083521 (2026) | id_list=2512.20616; works/10.1103/xchk-xlk1 | built (= paper 1's deCruzPerez2025ddewithRVM) | chosen because it is paper 1's DESI-era RVM paper with Gómez-Valent and Solà, and its abstract covers RVM and the "flipped RVM" with DESI DR2. The other candidate is paper 1's SolaPeracaula2026LXCDM (arXiv:2607.26050, ΛXCDM crossing the phantom divide; arXiv record checked, no journal-ref). Paper 1's SolaPeracaula2023status (2304.11157) is from before DESI. **Decide whether the key should be one or two entries.** |
| DESIDR2 | DESI Collaboration, Abdul-Karim, M. et al., "DESI DR2 Results II", PRD 112, 083515 (2025) | id_list=2503.14738; works/10.1103/tr6y-kpc6 | built (paper 1's entry; its reportNumber was removed because it is not in the arXiv record) | 186 authors in Crossref, so "and others" is used |
| Cavan2026 | paper 1 | arXiv search au:Cavan_E: no paper-1 preprint; paper 1's source folder has no arXiv id or DOI | **not built**: no public identifier | REFS_TODO says to remove the citation until there is one. The `\cite{SolaGomezValentDESI,Cavan2026}` in discussion.tex line 10 will show as undefined. |

## 2. Number trace

M = match, P = partial (the value matches but the wording or context does not), X = mismatch. "L" is the line in
the .tex file; source lines are in the files named.

### intro.tex

| # | L | text | source (file:line) | source value | verdict |
|---|---|---|---|---|---|
| i1 | 7 | Q = 3 nu H rho_m, matter in a comoving volume grows as a^{3 nu} | main.tex sec:linear ("Onset background ... m = a^{3nu}, psi = 3nu"); linear.onset | m = a^{3 nu} only after the onset (z <= 3) | P (holds after the onset; before it psi = 0) |
| i2 | 28 | psi = d ln m/d ln a = 3 nu | same | 3 nu for a >= a_on, 0 before | P |
| i3 | 31-33 | (s_B, s_D) = (0,0) A, (1,0) B1, (1,1) B2; drag term s_D psi | main.tex sec:linear; linear.py | (0,0), (1,0), (1,1) match, but the code's drag term is **s_D max(psi, 0)** (B2 = B1 for psi < 0) | P (the equation as written would put a drag on B2 for nu < 0, which contradicts discussion L12 "the same by construction") |
| i4 | 47-48 | z = 0, 0.5 < k <= 1, same linear sigma8 | STAGE8.md:51, 111-113 | as stated | M |
| i5 | 50 | nu = +0.05 | STAGE8.md:55 | +0.05 | M |
| i6 | 50 | B1 4.0 ± 0.2 % | STAGE8.md:55; STAGE9.md:72 | +4.012 ± 0.201 % | M |
| i7 | 51 | B2 13.0 ± 0.3 % | STAGE8.md:55 | +13.011 ± 0.272 % | M |
| i8 | 51 | n = 96 | STAGE8.md:18 | n 96 | M |
| i9 | 52 | "close to linear in nu for \|nu\| <= 0.05" | STAGE8.md:12,16 ("linear in nu", +0.02, +0.01); STAGE9.md:15,66 ("linear in nu (negative side)") | registered "linear in nu" on both sides. STAGE9.md:79 has B1 concave, b = -3.6 ± 1.0 (3.7 SE) | M (the registered wording); see S9 |
| i10 | 52 | "changes sign with nu" | STAGE8.md:14 ("sign flips") | E(-0.05) = -5.799 ± 0.148 % | M |
| i11 | 54 | two schemes agree to 0.3 % | STAGE7.md:17, 86-92 | g = +0.274 ± 0.003 % (1 Mpc/h, 128^3/128, n 192), +0.252 ± 0.001 % (0.5, 256^3/128, n 400); fixed sigma8; registered reading "numerical" at 0.5 only | M (value). The .tex comment names "REPORT_B1PRIME / STAGE6", but the source is **STAGE7** (REPORT_B1PRIME 1c is +3.096 % at 2 Mpc/h, fa) |
| i12 | 55 | "1 h^-1 Mpc or finer" | STAGE7.md:88-90 | at 2 Mpc/h g = +2.137 ± 0.012 % | M |
| i13 | 56 | "about a quarter" | STAGE5.md:17, 55, 59-61 | q = 0.269 ± 0.017 (n 16) | M (value). But it was measured at **256^3/512 Mpc/h, a 2 Mpc/h spacing** (main.tex settings table "R4 item 3"), where E_B1 = +2.88 %, not the 4.0 % at 1 Mpc/h of item 1. What was reproduced: E_H/E_B1 at z = 0, 0.5 < k <= 1, using LCDM runs given B1's linear D(a) through a scale-independent G_eff and LCDM velocities (PREDICTIONS.md Round 3 (c), Round 4 item 3) |
| i14 | 57 | "n 16" (comment) | STAGE5.md:55 | n 16 | M |
| i15 | 56-57 | "The rest is not explained by linear growth" | STAGE5.md:17, 56 | registered verdict "history does not explain it" (q + 2 SE = 0.302 < 0.5) | M |
| i16 | 58 | "the three rules differ by about 1 % at fixed sigma8" | STAGE5.md:13, 33-35 (B1 -0.99 ± 0.04 %, B2 -0.91 ± 0.07 %, 256^3/512); STAGE6.md:47; STAGE8.md:75 (n 96, 256^3/256: A +0.035 %, B1 -0.742 %, B2 -0.682 %) | B1 and B2 are about 0.7-1 % below the ODE and A is within 0.04 %. **B1 and B2 differ from each other by under 0.1 %** | X ("three rules differ" is wrong. About 1 % holds in the 512 box; it is about 0.7 % in the 256 box) |
| i17 | 58-59 | "second order in the coupling" | STAGE6.md:13-14, 27-31 ("second order in the model's amplitude"); STAGE8.md:86-88 (offset "roughly proportional to nu") | second order in the **initial amplitude**, while the dependence on nu is roughly **linear** | **X** |
| i18 | 59 | "predicted by the model's own linear theory" | STAGE6.md:30-32 | predicted to 0.03 % using each model's coefficient m **measured from the 1.5x/1x pair of simulations** ("non-linear coupling reaching the k <= 0.05 band, not a normalisation error") | **X** |
| i19 | 59 | (comment) "STAGE6 item 2, STAGE5 round 5" | STAGE6 is round 5; STAGE5 is round 4 | - | X (comment only) |

### discussion.tex

| # | L | text | source (file:line) | source value | verdict |
|---|---|---|---|---|---|
| d1 | 7 | 4 % without drag, 13 % with | STAGE8.md:55 | +4.012, +13.011 % | M |
| d2 | 7-8 | band and z = 0 | STAGE8.md:51 | as stated | M |
| d3 | 8-9 | nu = 0.05 "larger than fits to background data prefer for the minimal model" | paper 1 numbers.tex:30 (10^3 nu = -0.49 ± 0.33); paper 1 discussion.tex:29 ("20 to 100 times larger than the minimal model allows") | minimal-model nu ~ 10^-3 | M |
| d4 | 9 | "the size at which a sign-changing variant reproduces the DESI signal" | paper 1 discussion.tex:28-29 (flipped nu ≈ 0.12 with the compressed CMB prior, "somewhat less with the full Planck likelihood"); paper 1 appendix_methods.tex:153 / numbers.tex:190 (nu = 0.020 ± 0.007 at the switches of SolaGomezValentDESI); main.tex settings (production flipped nu = 0.0880, z1 1.22, z2 2.16) | flipped nu 0.02-0.12, confined to 1 ≲ z ≲ 2, against a constant 0.05 from z = 3 here | P (0.05 is in the range, but it is not "the size", and the coupling history is different) |
| d5 | 10-11 | nu = +0.01: 0.94 ± 0.05 % (B1) | STAGE8.md:57 | +0.936 ± 0.046 % | M |
| d6 | 11 | 2.64 ± 0.06 % (B2) | STAGE8.md:57; STAGE8.md:125 (band estimator) | +2.635 ± 0.064 % | M |
| d7 | 10 | "scales nearly in proportion to nu" | STAGE8.md:64-67 (rho 0.454/0.233 B1, 0.406/0.203 B2 against 0.4/0.2); STAGE9.md:79 (B1 E/nu falls from 0.94 to 0.80) | B2 is within about 2 % of proportional; B1 is up to 17 % above it | P |
| d8 | 12-13 | nu < 0: two homogeneous rules the same by construction | STAGE8.md:42-44, 83; STAGE9.md:47 | bitwise equal | M |
| d9 | 13 | -5.80 ± 0.15 % at nu = -0.05 | STAGE8.md:58 | -5.799 ± 0.148 % | M |
| d10 | 22 | "must start with a larger amplitude" | STAGE6.md:27 (B1 extra_scale 1.194) | 1.194 | M |
| d11 | 22-23 | "Structure therefore forms earlier" | STAGE5.md:49 (B1 linear power / twin at z = 2: 1.276) | earlier linear amplitude | M (fact); the causal link is flagged in S12 |
| d12 | 24 | 0.27 ± 0.02 | STAGE5.md:55 | 0.269 ± 0.017 | M (at 2 Mpc/h, see i13) |
| d13 | 24 | n = 16 | STAGE5.md:55 | 16 | M |
| d14 | 26 | "remaining three quarters" | 1 - 0.269 = 0.731 (arithmetic) | 0.73 | M |
| d15 | 31 | "Two of our own predictions failed" | STAGE2.md:125-138 (Verdicts: P1 FAIL, P2 FAIL (all 3), P3 FAIL, P3 RSD FAIL, P4 sign/size/deeper/fixed-sigma8 FAIL); main.tex sec:failed Part A | at least 8 frozen readings failed, plus later registered failures | **X** |
| d16 | 31-32 | "predicted before the first runs that the rule at rest would have less small-scale power than the rule without drag" | PREDICTIONS.md:3, 51 ("B2 lies below B1, by about half again of the B1-A gap"; frozen 2026-12-15 before any production run) | as stated | M |
| d17 | 32 | "It has more" | STAGE4.md:29, 194 (B2/A 1.1189 ± 0.0016 > B1/A 1.0312 ± 0.0011, n 48); STAGE6.md:11 (512^3: d = +0.0917 ± 0.0009) | as stated | M |
| d18 | 32-33 | the redshift-space signal: "found about half of it" | PREDICTIONS.md:72-74 (+4 to +6 %); STAGE4.md:193 (+2.66 ± 0.06 %, n 48); STAGE3.md:18 (+2.62 ± 0.12 %, n 8) | measured/predicted = 0.44-0.67 (0.53 at the midpoint) | M (loose); "signal" means (P2/P0)_B1/(P2/P0)_A - 1 at k <= 0.1, z = 0.5 |
| d19 | 40-41 | the two schemes are new particles at low-discrepancy points, and weight growth "as in Kaeonikhom" | PREDICTIONS_B1PRIME.md:9-16 | as stated (an attribution in the project file; the thesis was not checked) | M (to the project file) |
| d20 | 41 | 2.1 % at 2 h^-1 Mpc | STAGE7.md:88 | +2.137 ± 0.012 % (s8, n 8) | M (the fa value is +3.096 ± 0.028 %, REPORT_B1PRIME 1c "discretisation-dependent") |
| d21 | 41 | 0.3 % at 1 and 0.5 | STAGE7.md:89-90 | +0.274, +0.252 % | M |
| d22 | 42 | "numerical and small at the production spacing" | STAGE7.md:17, 92-96 | the registered reading "numerical" is at **0.5 Mpc/h only** ("No reading from the trend"); production is 1 Mpc/h | P |
| d23 | 44-45 | 128, 256 and 512 boxes the same at 1 Mpc/h "to within the errors" | STAGE7.md:13, 30 (128 vs 256: -0.05 ± 0.41 %, "128 box usable"); STAGE6.md:15, 61 (256 vs 512: +0.01 ± 0.30 %, "box-converged at 1 %") | B1 only. The pairs compared were 128-256 and 256-512; 128 and 512 were not compared directly | M for B1 (this is the "which pairs" item in REFS_TODO) |
| d24 | 45 | "between the two smaller boxes the difference is 0.01 ± 0.30 %" | STAGE6.md:15, 61 | +0.01 ± 0.30 % is **256 vs 512**. 128 vs 256 is **-0.05 ± 0.41 %** (STAGE7.md:13) | **X** (the comment "STAGE7 (round 6)" also gives the wrong source: the value is STAGE6, round 5) |
| d25 | 49 | 128 box, 1 -> 0.5: -0.05 ± 0.46 % | STAGE7.md:14, 72, 77 | c = -0.054 ± 0.459 % (B1, paired n 192), "mesh-converged at 1 %" | M |
| d26 | 50 | 256 box registered paired test +2.1 ± 1.2 %, n = 4, failed its pass mark | STAGE11.md:15, 67, 73 | +2.099 ± 1.231 %, 95 % [-0.31, +4.51] %, "not spacing-converged in the 256 box" | M ("inconclusive" is the coordinator's word) |
| d27 | 51 | "all available runs together give -0.25 ± 0.46 %, not registered" | STAGE11.md:69-70, 78-80 | -0.254 ± 0.459 % (pooled h = 0.5, seeds 1-9 + 41-42, n 22, against the same-box h = 1, n 96, unpaired, no mark). Against the 512-box reference it is -0.351 ± 0.453 % | P ("all available runs together" does not describe this). The registered R6 item 3 is also omitted: c3 = -0.92 ± 0.43 %, "not converged" (STAGE7.md:18) |
| d28 | 52 | B2 +0.57 ± 0.62 % "not shown to be converged" | STAGE7.md:15, 73, 78-79 | +0.569 ± 0.619 % (paired n 192), "not converged" | M. **Box: 128 Mpc/h** (256^3/128 against 128^3/128), not the 256 box of the sentence before it |
| d29 | 53 | "resolution uncertainty of about 1 %" | none | no STAGE file assigns one | X (no source; see S20) |
| d30 | 54-55 | the extrapolation "failed one of its two hold-out tests" | main.tex Appendix A (tab:cx and the note after it) | B1: 128 box pass, 256 box FAIL. B2: 128 box pass, 256 not possible. B1p: not possible | P (1 failure out of 3 tests possible; the "two" is B1's) |
| d31 | 57 | at \|nu\| = 0.07 "the homogeneous scheme failed the large-scale consistency gate" | STAGE11.md:12-13, 30-37, 49-53 | B1 FAIL at +0.07 (-0.334 %) and at -0.07 (-1.633 %); **B2 PASS at +0.07** (max \|mean\| 0.039 %); A PASS | P |
| d32 | 58 | "The results hold for \|nu\| <= 0.05" | STAGE8.md:53-58; STAGE9.md:63-73 | measured at nu = -0.05, -0.02, -0.01, +0.01, +0.02, +0.035, +0.05 | P (see S23) |
| d33 | 59-60 | "a fit shows a small negative curvature for the rule without drag. The fit was made after seeing the data and is not a registered result" | STAGE9.md:17, 72, 79; PREDICTIONS.md Round 8 Item 2 (fit and bootstrap fixed at 15:31 UTC, before any round-8 run, no mark); main.tex tab:enufit / fit_enu.txt:3 (7-point fit, post hoc) | 4-point fit, **registered without a mark before the runs**: b = -3.612 ± 0.988 (3.7 SE). 7-point fit, post hoc: b = -3.599 ± 0.427 | X for the 4-point fit, M for the 7-point fit |
| d34 | 65 | PM, spacing 1 h^-1 Mpc | STAGE6.md:58; STAGE8.md (256^3/256) | 1 Mpc/h | M |
| d35 | 65-66 | nothing above k = 1 | STAGE8.md:51 | band <= 1 | M |
| d36 | 67 | no baryons, no neutrinos | no STAGE line states it | - | not traced (no source line; consistent with the PM N-body setup) |
| d37 | 68-69 | E(z) measured but "not yet understood", not a result | main.tex sec:notfinal ("Not final: E(z) pending linear and shot-noise checks"; "Nothing in this section is a result") | the source says the checks are pending | P (the source says "pending checks", not "not understood") |
| d38 | 70 | switch on at z = 3, constant nu afterwards | main.tex sec:settings (onset z_on = 3) | as stated | M |
| d39 | 70-71 | "Other histories were not run in production" | PREDICTIONS.md:15 (production couplings include the flipped P1 fit); STAGE2.md Verdicts (flipped and H1 production runs, e.g. P2 flipped B1/A 1.0225) | the flipped history (nu 0.0880, z1 1.22, z2 2.16) and H1 were run in production in round 1 | **X** |
| d40 | 81-83 | conclusions: 4 %, 13 %, band, today | STAGE8.md:55 | as d1 | M |
| d41 | 83 | "resolution uncertainty of about 1 %" | none | - | X (as d29) |
| d42 | 83-84 | "nearly linear in the coupling and reverses with its sign" | STAGE8.md:12-16; STAGE9.md:15 | "linear in nu", "sign flips" | M |
| d43 | 84 | "Two particle schemes ... agree" | STAGE7.md:17, 88-90; REPORT_B1PRIME 1c | they agree to 0.3 % at <= 1 Mpc/h and differ by 2.1 % (s8) or 3.1 % (fa, "discretisation-dependent") at 2 Mpc/h | P |
| d44 | 84-85 | "A quarter of the effect follows from the growth history" | STAGE5.md:55 | q = 0.269 ± 0.017 at 2 Mpc/h | M (see i13) |

Also checked, all M (not repeated above): the discussion's Section, Appendix and label references (sec:failed,
sec:continuum, sec:readings, sec:results exist in main.tex; sec:intro and sec:discussion are defined in the new
files); STAGE8's estimator (`band`); the n 192 / n 400 / n 8 / n 18 counts behind d20-d28.

**Mismatches (X), in full:** i16 (three rules about 1 % apart); i17 (second order in the coupling); i18 (predicted
by linear theory); d15 (two failed predictions); d24 (0.01 ± 0.30 % between the two smaller boxes; it is 256 vs
512); d33 (fit "not registered"; the 4-point fit was registered without a mark); d39 (no other histories run in
production). d29/d41 (resolution uncertainty, no source) are counted once, under flagged sentences. The .tex comments
that name the wrong source (i11, i19, d24) are reported as notes, not as separate mismatches.

## 3. Sentences that say more than their source (proposed changes only; nothing edited)

| # | file:L | sentence (abridged) | what it would need | proposed change |
|---|---|---|---|---|
| S1 | intro:16-18 | "This is the standard method for interacting dark energy and decaying dark matter \cite{Baldi2010,MEGADGET,Silva2024,Zhai2026}." | Among these abstracts, only Zhai2026 says it uses a time-varying particle mass with an unchanged Euler equation. Baldi2010 is coupled quintessence with a fifth force as well as varying mass. MEGADGET and Silva2024 do not say. No reference covers decaying dark matter. It also contradicts discussion:74-75 ("We make no statement about which rule published simulations ... implement") | "A time-dependent particle mass is used in N-body simulations of interacting dark energy \cite{Zhai2026} and, with an additional fifth force, of coupled dark energy \cite{Baldi2010}." Drop "decaying dark matter", or add a reference that has been checked. Cite MEGADGET and Silva2024 only after their particle equations have been read. Otherwise reconcile with the discussion bullet |
| S2 | intro:20-22 | "Its Newtonian equations were written down for N-body use by Kaeonikhom \cite{KaeonikhomThesis}, who left the simulations to future work." | the thesis text (ch. 4; PREDICTIONS_B1PRIME.md:15); not verified | after the thesis is checked, give the chapter or page. Until then: "Kaeonikhom studied the Newtonian equations of this case \cite{KaeonikhomThesis}." |
| S3 | intro:23-25 | "A term of this form is the leading non-linear effect in coupled quintessence \cite{Baldi2011}." | Baldi2011: "velocity-dependent acceleration is the leading effect acting at nonlinear scales". Whether it has the same form and sign as the B2 drag is not shown | "A velocity-dependent term of this kind is the leading non-linear effect in the coupled dark energy simulations of \cite{Baldi2011}." |
| S4 | intro:37-38 | "For the running vacuum itself we have found only spherical-collapse and Press--Schechter calculations \cite{BasilakosPlionisSola2010,Grande2011}." | Grande2011 is running FLRW, in which G and Lambda both run, the model that BibianoCroton2016 simulated, so it is not "the running vacuum itself" | Move Grande2011 to the running-G sentence ("...a model with a running gravitational constant, studied with halo mass functions \cite{Grande2011} and simulated \cite{BibianoCroton2016,BibianoCroton2017}"). Keep BasilakosPlionisSola2010 for spherical collapse |
| S5 | intro:36, 40-41 | "We have found no N-body simulation of the homogeneous case ... the first simulations of a homogeneous interacting vacuum" | a literature search, including the thesis (S2) | keep the hedge ("to our knowledge"); confirm that the thesis has no simulations before submission |
| S6 | intro:56-57 | item 4, "About a quarter of the excess of the homogeneous rule comes from its different growth history." | STAGE5 measured this at 2 Mpc/h (E_B1 = +2.88 %), with velocities left at LCDM's | "In runs at a spacing of $2\,h^{-1}$Mpc, where the excess is 2.9 %, about a quarter of it ($q = 0.27 \pm 0.02$, $n = 16$) is reproduced by ΛCDM runs given the homogeneous rule's linear growth history." |
| S7 | intro:58-59 | item 5, "the three rules differ by about 1 % ... second order in the coupling and is predicted by the model's own linear theory." | STAGE6 item 2, STAGE8 large-scale table | "On large scales ($k \le 0.05$) at fixed $\sigma_8$ the homogeneous rules lie 0.7--1 % below linear theory, and the local rule lies within 0.04 % of it. Each model's own amplitude dependence, measured in the simulations, reproduces this offset to 0.03 % (registered reading 'second order in the model's amplitude'). It scales roughly in proportion to $\nu$." |
| S8 | intro:62 | "Every test in this paper was written down, with its pass mark, before the runs it concerns." | Appendix A's hold-out test was registered before the spectra were loaded but after the runs. STAGE10's shot-noise item had no registration before its runs (STAGE10.md:57-58, no reading). There are post hoc items (the Kaiser comparison, the 7-point fit) | "Every registered test was written down, with its pass mark, before the runs it concerns; the analyses labelled post hoc, and the extrapolation test of Appendix~\ref{sec:continuum} (registered before the data were loaded, after the runs), are marked as such." |
| S9 | discussion:10 | "The excess scales nearly in proportion to $\nu$" | STAGE9.md:79: B1's E/nu falls from 0.94 to 0.80; b = -3.6 ± 1.0 | "The excess is close to linear in $\nu$ (registered reading 'linear in nu'); for the rule without drag $E/\nu$ falls from 0.94 at $\nu = 0.01$ to 0.80 at $0.05$." |
| S10 | discussion:8-10 | "...it is the size at which a sign-changing variant reproduces the DESI signal \cite{SolaGomezValentDESI,Cavan2026}." | paper 1: nu ≈ 0.12 (compressed CMB), less with full Planck, 0.020 ± 0.007 at the switches of SolaGomezValentDESI, confined to 1 ≲ z ≲ 2. Paper 1 is not public | "...but it is of the order of the coupling ($\nu \approx 0.02$--$0.1$, active only at $1 \lesssim z \lesssim 2$) with which the flipped running vacuum fits the DESI data \cite{SolaGomezValentDESI}." Add Cavan2026 when it has an identifier |
| S11 | discussion:15-16 | "A survey analysis that aims at per-cent accuracy on these scales cannot therefore treat 'the running vacuum' as one model." | measured only for \|nu\| >= 0.01, where the excess is >= 0.9 %. At the minimal-model nu (~10^-3) a linear extrapolation gives ~0.1 % | "For couplings $|\nu| \gtrsim 0.01$, a survey analysis that aims at per-cent accuracy on these scales cannot treat..." |
| S12 | discussion:22-23 | "Structure therefore forms earlier, and earlier formation leaves more power on small scales today." | earlier linear amplitude: STAGE5.md:49 (1.276 at z = 2). The causal step to more small-scale power is not in any STAGE file; the test reproduces only 27 % | "Its linear power at $z = 2$ is then 28 % above the ΛCDM twin's. If earlier formation were the whole story, a ΛCDM run with the same growth history would reproduce the excess." (then the measured q) |
| S13 | discussion:27-29 | "One candidate is that uniform creation adds mass to voids and to the outskirts of haloes at the expense of their centres..." | STAGE5.md:107-109 names the created matter's velocity structure, or the uniform placement itself | Keep it labelled untested, and add the STAGE5 candidate: "...or the velocity given to the created matter". "At the expense of their centres" is not supported by anything; drop it |
| S14 | discussion:31-33 | "Two of our own predictions failed and are worth stating." | STAGE2 verdicts: P1, P2 (all 3), P3, P3 RSD and P4 failed. The main P2 failure is that B1 has more power than A (frozen 0.95-0.99, measured 1.028 ± 0.002), and it is not mentioned | "Several frozen predictions failed (Section~\ref{sec:failed}). Two bear on the main result: we predicted that the homogeneous rule would have less small-scale power than the local rule, and the rule at rest less than the rule without drag; both have more. We also predicted the size of the redshift-space signal and found about half of it." |
| S15 | discussion:34-35 | "They show that intuition from linear theory is a poor guide here, which is the reason to simulate." | P2 was a halo-model guess (PREDICTIONS.md:43-49) and the RSD mark was linear Kaiser (STAGE4.md:210) | "They show that the linear-theory and halo-model expectations we wrote down did not predict the sign or the size of these effects." |
| S16 | discussion:42 | "The difference is numerical and small at the production spacing." | the registered "numerical" reading is at 0.5 Mpc/h only | "At $0.5\,h^{-1}$Mpc the registered reading is 'numerical'; at the production spacing the difference is 0.27 %." |
| S17 | discussion:44-45 | box-size paragraph | STAGE6 item 3, STAGE7 item 1; B1 only | "For the rule without drag at a spacing of $1\,h^{-1}$Mpc, the 128 and 256 boxes differ by $-0.05 \pm 0.41$ % and the 256 and 512 boxes by $+0.01 \pm 0.30$ %." |
| S18 | discussion:49-51 | "...inconclusive (+2.1 ± 1.2 %, n = 4) and failed its pass mark; all available runs together give -0.25 ± 0.46 %..." | STAGE11 and STAGE7 item 3 | "...failed its pass mark. The pooled runs at $0.5\,h^{-1}$Mpc in that box ($n = 22$) against those at $1\,h^{-1}$Mpc ($n = 96$), unpaired, give $-0.25 \pm 0.46$ % (not registered). An earlier registered comparison against the $512\,h^{-1}$Mpc box at $1\,h^{-1}$Mpc gave $-0.92 \pm 0.43$ % ('not converged')." |
| S19 | discussion:52 | "For the rule at rest the corresponding change is +0.57 ± 0.62 %" | STAGE7 item 2 (the 128 box) | "For the rule at rest, in the $128\,h^{-1}$Mpc box, the change is..." |
| S20 | discussion:53, 83 | "We therefore assign a resolution uncertainty of about 1 % of the power ratio..." | no source. The registered bounds are B2 \|c\| + 2 SE = 1.81 %, the 256 box 95 % up to +4.5 %, and R6 item 3 1.78 % | state it as the authors' choice and give its basis, or quote the largest registered bound (for example "the registered tests bound the resolution change at 1--2 %, and less well in the 256 box") |
| S21 | discussion:54-55 | "...failed one of its two hold-out tests..." | Appendix A: B1 1 pass, 1 fail; B2 1 pass | "...failed one of its three hold-out tests (B1 in the 256 box)..." |
| S22 | discussion:57-58 | "At \|nu\| = 0.07 the homogeneous scheme failed the large-scale consistency gate..." | STAGE11: B1 failed at both signs and B2 passed at +0.07 | "At $\nu = \pm 0.07$ the rule without drag failed the large-scale gate (the rule at rest passed at $+0.07$), so no production was run there." |
| S23 | discussion:58 | "The results hold for \|nu\| <= 0.05." | measured at 7 values of nu | "The results are for $\nu = -0.05, -0.02, -0.01, +0.01, +0.02, +0.035$ and $+0.05$." |
| S24 | discussion:59-60 | "Within that range a fit shows a small negative curvature ... The fit was made after seeing the data and is not a registered result." | STAGE9 item 2 (registered method, no mark); main.tex tab:enufit (post hoc) | "A fit registered without a pass mark (four positive points) gives a negative curvature for the rule without drag, $b = -3.6 \pm 1.0$; a fit to all seven points, made after seeing the data, gives $-3.60 \pm 0.43$." |
| S25 | discussion:68-69 | "The redshift dependence ... is not yet understood" | main.tex sec:notfinal says the linear and shot-noise checks are pending | "...was measured but awaits linear and shot-noise checks, and is not reported as a result." |
| S26 | discussion:70-71 | "Other histories were not run in production." | false: flipped and H1 were run in round 1 (STAGE2) | "The results quoted here use this history; the flipped history of paper 1 was run in the first round only (Section~\ref{sec:rounds})." |
| S27 | discussion:87-88 | "...the local rule, which is the easiest to code, is not interchangeable..." | no source for "easiest to code" | drop the clause, or replace it with "which needs only a time-dependent particle mass" |
| S28 | discussion:84 | "Two particle schemes for the homogeneous rule agree." | STAGE7 g table | "...agree to 0.3 % at mesh spacings of $1\,h^{-1}$Mpc and finer." |
| S29 | intro:27-33 | the linear equations with "$s_D\,\psi$" | linear.py / main.tex sec:linear: $s_D \max(\psi,0)$, with psi = 3 nu only after the onset | write $s_D\max(\psi,0)$ (or state "for $\psi > 0$"), and "$\psi = 3\nu$ after the onset at $z = 3$" (this is consistency, not over-claiming, but discussion:12 depends on it) |

## 4. Not done / for the coordinator

- Cavan2026 has no entry (no public identifier). The citation in discussion:10 needs removing or an identifier.
- KaeonikhomThesis: the bibliographic record was found (INSPIRE 2698467), but the content claims (S2, d19) need the
  thesis itself.
- SolaGomezValentDESI is mapped to one paper (arXiv:2512.20616). If the intended reference is the ΛXCDM paper
  (arXiv:2607.26050) or both, the key needs splitting.
- BibianoCroton2017: volume and pages are not in Crossref. Add them from the journal page.
- main.tex has no `\bibliography` and does not `\input` the new files. Wiring them in is left to whoever edits
  main.tex.

## Revision 2 (2026-12-22)

`intro.tex`, `discussion.tex` and `RULINGS_2026-12-22.md` were copied from the coordinator's revision-2 folder and
checked byte for byte with `cmp` (all three identical). Before copying, all three were checked for pod names,
hostnames, home paths, e-mail addresses and private notes; none was found. Nothing in the .tex files was reworded.

### References

- Renamed `SolaGomezValentDESI` -> `deCruzPerez2025` (arXiv:2512.20616; entry unchanged; checked again against
  `https://export.arxiv.org/api/query?id_list=2512.20616` and `https://api.crossref.org/works/10.1103/xchk-xlk1`:
  PRD 113, 083521, 2026).
- Added `SolaLXCDM2026`: Solà Peracaula, Gómez-Valent, González-Fuentes, "ΛXCDM: a running vacuum strategy for
  crossing the phantom divide", arXiv:2607.26050 (v2), astro-ph.CO, from
  `https://export.arxiv.org/api/query?id_list=2607.26050`. The arXiv record has no journal-ref or DOI, and a Crossref
  bibliographic search found no record, so it is built as @misc like Zhai2026.
- `Cavan2026`: no entry existed; none added. Revision 2 has no active `\cite{Cavan2026}`; it appears only in the
  comment at discussion.tex:11. `SolaGomezValentDESI` does not appear in revision 2.
- Every `\cite` key in revision 2 (17 keys, comments excluded) has exactly one entry in refs.bib (17 entries). No
  unused entries.

### Number re-trace: mismatches only

| file:L | text | source (file:line) | source value |
|---|---|---|---|
| discussion:9-10 | "$\nu \approx 0.02$--$0.1$ and active only at $1 \lesssim z \lesssim 2$ ... a sign-changing variant fits the DESI data \cite{deCruzPerez2025,SolaLXCDM2026}" | paper 1 (EPJC source 2026-12-21) appendix_methods.tex:141, 153 and numbers (`NfcaflMnu`); results.tex:171-175 | nu = 0.020 ± 0.007 is at the posterior-mean switches of deCruzPerez2025, (z1, z2) = (2.58, 6.1), i.e. not at 1 ≲ z ≲ 2. At 1 ≲ z ≲ 2 paper 1 has 0.074 ± 0.026 (1.22, 2.16), 0.095 ± 0.025 (1.1, 1.8), compressed prior 0.12, ACT 0.109 ± 0.032. Neither cited abstract gives a value of nu; arXiv:2607.26050 is the ΛXCDM model (running vacuum plus a cosmon X), not the flipped (sign-changing) RVM |
| discussion:46 (comment) | "% STAGE6" for 2.1 % / 0.3 % between the two schemes | STAGE7.md:17, 88-90 | +2.137 ± 0.012 %, +0.274 ± 0.003 %, +0.252 ± 0.001 %; STAGE6.md has no B1p rows (comment names the wrong file) |

All other numbers and verdict words in revision 2, including the new ones listed in RULINGS_2026-12-22.md (1.028 ±
0.002, 0.95-0.99, 28 %, 2.9 %, 0.7-1 %, 0.04 %, 0.03 %, 0.27 %, -0.05 ± 0.41, -0.92 ± 0.43, n 22, n 96, 0.94 and
0.80, -3.60 ± 0.43), match their sources (STAGE2.md:131, PREDICTIONS.md:47, STAGE5.md:49/55/61, STAGE8.md:55-58/75,
STAGE6.md:13-15/31, STAGE7.md:13-18/72-73/88-90, STAGE9.md:72/79, STAGE11.md:12-16/50-53/67-70, fit_enu.txt:3,
main.tex Appendix A hold-out note).

### The three places that differ from the proposals

- S5 (hedge kept, intro:37-43): consistent with its source; the thesis has still not been read (see below).
- S20 (discussion:61-63): "bound ... at 1--2 %, and less well in the 256 box" matches the registered bounds (STAGE7.md:15
  1.81 %, STAGE7.md:18 1.78 %, STAGE11.md:15 95 % up to +4.51 %), and it is larger than the statistical errors (0.2-0.3 %).
  Note: the conclusions (discussion:94) repeat "bounded at 1--2 %" without the 256-box qualifier.
- S2 and d19 (intro:21-22, discussion:45): the weakened wording and TODO match the only source,
  PREDICTIONS_B1PRIME.md:15; it remains unverified against the thesis.

### Kaeonikhom thesis

Not obtained. EThOS (`https://ethos.bl.uk/OrderDetails.do?uin=uk.bl.ethos.887088`, redirected to
`ethos.bl.uk/concern/thesis_or_dissertations/887088`) returned the record and abstract only, with "Access thesis
from university" pointing to the Portsmouth portal; no PDF is held there. The portal (both the
`interacting-vacuum-cosmology` and the `15af9ef0-...` URL) returned HTTP 403 with a bot-verification page, in a
script and in a browser; it was not bypassed. The abstract says the last part studies "non-linear inhomogeneities in
the context of the Newtonian fluid equations"; it does not mention particles or N-body simulations.

# Revision 4 (2026-12-22): trace against STAGE12, thesis, new citation

**Mismatch.** discussion.tex, "Why the homogeneous rule has more small-scale power": "even after the linear growth is divided
out, and the growth-history runs reproduce about nine tenths of that difference (0.93 and 0.90 ...)". STAGE12's q = E_H/E_B
with E = R - 1 is NOT divided by the linear growth: 0.93 and 0.90 are fractions of the total difference, linear part
included. With the linear growth divided out, the same runs give (arithmetic on committed spectra, ratio of means, n 96):

| rule | z = 2 | z = 1 | z = 0.5 | z = 0 |
|---|---|---|---|---|
| B1 | 0.804 | 0.670 | 0.642 | 0.057 |
| B2 | 0.754 | 0.526 | 0.393 | -0.165 |

The next sentence ("mostly the non-linear response to a larger amplitude") therefore cannot rest on 0.93/0.90: of B1's
+42.3 % at z = 2, linear theory alone gives +26.3 % (L = 1.26338). Proposed: "... reproduce about nine tenths of the whole
difference, linear growth included (0.93 and 0.90 for the two rules; not a registered reading)", and either drop the
"mostly" sentence or support it with 0.80 and 0.75. The introduction's item 4 and the conclusions are correct as written.
All other revision 3/4 numbers match STAGE12 and STAGE5.

**Thesis (Kaeonikhom 2023), spot-checked on the page.** Agree: Sec. 4.1.3, p. 89 (delta V = 0, so delta Q = 0 and f = 0;
eqs. 4.23-4.25); Sec. 4.3, pp. 93-94 (eq. 4.60, Q = -rho D ln m/Dt; homogeneous vacuum makes the mass inhomogeneous,
eqs. 4.62-4.64); Sec. 4.5, pp. 100-101, and p. 107 (N-body and COLA as future work; no simulation). No disagreement. Scope: the
growing modes are solved for Q = alpha H rho_m in the early matter-dominated era only (pp. 86, 100). The introduction calls
the author "he/his"; "the thesis" avoids assuming.

**SPTInteractingDarkSector** = Wolney et al., arXiv:2603.12431, JCAP 09 (2026) 019. Compares one interacting model with
LambdaCDM, and time-dependent with Einstein-de Sitter kernels, in one-loop SPT. One rule only: geodesic, delta Q ~ 0 (our
homogeneous rule). No simulation. The sentence citing it is wrong: it does not compare perturbation rules. Proposed:
"Homogeneous and inhomogeneous transfer at one background have been compared in linear theory \cite{BorgesPigozzo2023}, and
the homogeneous case has been treated in one-loop perturbation theory \cite{SPTInteractingDarkSector}."
BorgesPigozzo2023 = arXiv:2303.04793, JCAP 06 (2023) 009: geodesic/homogeneous vacuum against a covariant ansatz for vacuum
perturbations, same background; linear growth, no simulation. Its second case is not our local rule.

**arXiv search, since 2023** (titles and abstracts, 2026-12-22): nothing found, i.e. no N-body or COLA simulation of a
homogeneous or geodesic interacting vacuum, by Kaeonikhom, Assadullahi, Wands, Schewtschenko, Borges, Wolney, Sampaio,
Baranov or von Marttens, or in topic searches. Nearby: 2606.11368 (Zhai et al., already cited: time-dependent particle
mass) and 2607.13362 (Luo et al.: voids, momentum-coupled Type 3 dark energy). Abstract-level only; not exhaustive.

# Revision 5 (2026-12-22): abstract trace and BorgesPigozzo2023 read in full

**Abstract.** Every number matches its source: 4.0 +- 0.2, 13.0 +- 0.3 (STAGE8), nu range (STAGE8, STAGE9), 0.3 % (STAGE7),
1-2 % (STAGE7), growth history at z = 2 and today (STAGE12). Three statements are broader than the sources:
1. "agree to 0.3 %" holds at spacings of 1 Mpc/h and finer; at 2 Mpc/h the schemes differ by 2.1 %.
2. "dependence on mesh spacing is bounded at 1-2 %": the discussion adds "less well in the 256 box", which is the box of the
   headline numbers (95 % interval up to +4.51 %, STAGE11).
3. "Each registered test had its pass mark fixed": some registered items had no mark (e.g. round 8 item 2).

**BorgesPigozzo2023** (arXiv:2303.04793v1, all sections). Linear perturbation theory only: Sec. 3, "linear perturbations";
no non-linear calculation and no simulation. Two cases at one background (a decomposed generalised Chaplygin gas):
(i) geodesic, homogeneous vacuum, no momentum transfer (Sec. 3.1, eq. 3.12), our homogeneous rule; (ii) non-geodesic: a
covariant ansatz ties the vacuum density to the expansion scalar (eqs. 2.7, 3.13), with energy and momentum transfer
(Sec. 3.2, eq. 3.20). Case (ii) is not our local rule. The equations are derived analytically and solved numerically, and
compared with CMB, supernova and redshift-space data (CLASS). "Analytically" is therefore not the right word. Proposed:
"Homogeneous transfer has been compared with one form of inhomogeneous transfer at the same background in linear
perturbation theory \cite{BorgesPigozzo2023}, and has been treated in one-loop perturbation theory
\cite{SPTInteractingDarkSector}." The "abstract read only" comment in intro.tex can go.
