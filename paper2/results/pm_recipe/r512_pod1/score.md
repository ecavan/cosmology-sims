## Per landscape

| L_C | R_s | box | lseed | z | predicted domains | measured domains | purity | share r<=3 | baseline | share / baseline | largest predicted domain share | largest measured domain share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 1 | 256 | 1 | -0.1 | 3 | 521 | 0.6145 | 0.0041 | 0.0022 | 1.85 | 0.9389 | 0.5935 |
| 2 | 1 | 256 | 2 | -0.1 | 3 | 434 | 0.6713 | 0.0399 | 0.0104 | 3.82 | 0.4108 | 0.5820 |
| 2 | 1 | 256 | 3 | -0.1 | 2 | 395 | 0.5791 | 0.0051 | 0.0009 | 5.73 | 0.9784 | 0.5507 |
| 2 | 1 | 256 | 1 | -0.2 | 3 | 156 | 0.6258 | 0.0149 | 0.0071 | 2.10 | 0.9381 | 0.6011 |
| 2 | 1 | 256 | 2 | -0.2 | 3 | 124 | 0.6697 | 0.1240 | 0.0290 | 4.28 | 0.4142 | 0.5879 |
| 2 | 1 | 256 | 3 | -0.2 | 2 | 185 | 0.5747 | 0.0130 | 0.0030 | 4.39 | 0.9779 | 0.5564 |

## Scoring (means over landscapes; rule fixed in advance)

| L_C | R_s | box | z | landscapes | mean purity | purity SE | mean share | mean baseline | share / baseline | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 1 | 256 | -0.1 | 3 of 3 | 0.6217 | 0.0269 | 0.0164 | 0.0045 | 3.62 | **FAIL** |
| 2 | 1 | 256 | -0.2 | 3 of 3 | 0.6234 | 0.0275 | 0.0506 | 0.0130 | 3.89 | **FAIL** |

**Overall: not PASS**
