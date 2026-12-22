# Citation keys used in intro.tex and discussion.tex

Build each BibTeX entry from the arXiv record itself (not from memory) and check authors, title, journal, year.
Keys marked (find) have no arXiv number in the coordinator's notes and must be located and verified, or the
citation removed.

| key | source |
|---|---|
| WangWandsZhaoXu2014 | arXiv:1404.5706 |
| BorgesWands2020 | arXiv:1709.08933 |
| Martinelli2019 | arXiv:1902.10694 |
| Baldi2010 | arXiv:0812.3901 |
| Baldi2011 | arXiv:1012.0002 |
| MEGADGET | arXiv:1811.01519 |
| Silva2024 | arXiv:2403.19590 |
| Zhai2026 | arXiv:2606.11368 |
| BibianoCroton2016 | arXiv:1605.00714 |
| BibianoCroton2017 | arXiv:1701.04453 |
| Grande2011 | arXiv:1103.4632 |
| BasilakosPlionisSola2010 | (find) Basilakos, Plionis & Sola 2010, spherical collapse in running vacuum |
| KaeonikhomThesis | (find) Kaeonikhom, PhD thesis, University of Portsmouth, 2023 |
| SolaReview | (find) use the running-vacuum review already cited in paper 1's refs.bib |
| SolaGomezValentDESI | (find) use the DESI-era running-vacuum paper(s) already cited in paper 1's refs.bib |
| DESIDR2 | use paper 1's refs.bib entry |
| Cavan2026 | paper 1; cite only once it has a public identifier, otherwise remove the citation |

# Numbers to trace (each has a comment beside it in the .tex)

Every number in the two files must be matched to its STAGE file. Report any that does not match exactly, and any
sentence that says more than its source does. In particular check:
- "agree to 0.3 %" for the two schemes (which spacings, which normalisation);
- "about 1 %" large-scale offset and "second order" (STAGE6 item 2 wording);
- "a quarter" (q = 0.269 +- 0.017, n 16) and exactly what was reproduced;
- the two failed predictions as worded in the frozen predictions file;
- "the same in boxes of 128, 256 and 512" (which pairs were actually compared);
- "+0.57 +- 0.62 %" for B2 and which box it is from.
- "larger than fits to background data prefer for the minimal model, but ... the size at which a sign-changing variant reproduces the DESI signal": check against paper 1 (flipped fit nu = 0.088) and soften if not supported.
