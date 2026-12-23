## Per landscape

| L_C | R_s | box | lseed | z | predicted domains | measured domains | purity | share r<=3 | baseline | share / baseline | largest predicted domain share | largest measured domain share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.5 | 1 | 256 | 1 | -0.1 | 30 | 405 | 0.7804 | 0.1528 | 0.0230 | 6.65 | 0.1918 | 0.5257 |
| 1.5 | 1 | 256 | 2 | -0.1 | 40 | 389 | 0.8773 | 0.1495 | 0.0296 | 5.05 | 0.1226 | 0.5063 |
| 1.5 | 1 | 256 | 3 | -0.1 | 40 | 347 | 0.8391 | 0.1420 | 0.0261 | 5.45 | 0.1480 | 0.7088 |
| 1.5 | 1 | 256 | 1 | -0.2 | 30 | 131 | 0.7753 | 0.3036 | 0.0555 | 5.47 | 0.1909 | 0.5296 |
| 1.5 | 1 | 256 | 2 | -0.2 | 40 | 118 | 0.8656 | 0.3317 | 0.0643 | 5.16 | 0.1226 | 0.5051 |
| 1.5 | 1 | 256 | 3 | -0.2 | 40 | 161 | 0.8286 | 0.3031 | 0.0624 | 4.85 | 0.1466 | 0.7086 |

## Scoring (means over landscapes; rule fixed in advance)

| L_C | R_s | box | z | landscapes | mean purity | purity SE | mean share | mean baseline | share / baseline | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 1.5 | 1 | 256 | -0.1 | 3 of 3 | 0.8323 | 0.0282 | 0.1481 | 0.0262 | 5.65 | **PARTIAL** |
| 1.5 | 1 | 256 | -0.2 | 3 of 3 | 0.8232 | 0.0262 | 0.3128 | 0.0608 | 5.15 | **PARTIAL** |

**Overall: not PASS**
