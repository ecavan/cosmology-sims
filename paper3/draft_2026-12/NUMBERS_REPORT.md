# numbers.tex for paper 3 (revision 9), 2026-12-22

536 macros, 479 values, 1044 uses in the six files. Expanding the macros gives back revision 9 except for the four literals below.

| place | old | new | source |
|---|---|---|---|
| results.tex 16, upper end of the peak of R(k) for B1 | 0.75 | 0.66 | r_of_k.py, 256^3/256: bins within 1 SE of the maximum are 0.565-0.663 (B2: 0.589-0.761) |
| results.tex 78, error of a, seven-coupling fit | 0.016 | 0.015 | 0.01549 from the unrounded E values |
| results.tex 107, error at fixed sigma8, same four realisations | 0.02 | 0.01 | 0.01496 (my 0.02 was 0.015 rounded twice) |
| results.tex 208, large-scale offset of the local rule | +0.04 | +0.03 | 0.0347 % (0.035 rounded twice) |

intro.tex 72, "within 0.04 % of it", is an upper bound and keeps 0.04 through its own macro (oLocBound, rounded up).

**Sources that are records, not script output:** the counts and values of the frozen predictions in Table 8 (STAGE2.md), the shot noise (STAGE10.md) and two pass marks (STAGE5.md, STAGE7.md).
**Definitions of mine, with no output behind them before:** "peak" = bins within 1 SE of the maximum; k = 1.5 as the place where R(k) is quoted.
**Left as literals:** see ARTICLE_NOTES.md, round 19.
