## Per landscape

| L_C | R_s | box | lseed | z | predicted domains | measured domains | purity | share r<=3 | baseline | share / baseline | largest predicted domain share | largest measured domain share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 128 | 1 | -0.1 | 29 | 67 | 0.8837 | 0.1775 | 0.0408 | 4.35 | 0.0986 | 0.7504 |
| 1 | 1 | 128 | 2 | -0.1 | 33 | 82 | 0.9114 | 0.1596 | 0.0295 | 5.40 | 0.1389 | 0.6633 |
| 1 | 1 | 128 | 3 | -0.1 | 31 | 85 | 0.9087 | 0.1756 | 0.0306 | 5.73 | 0.1443 | 0.6151 |
| 1 | 1 | 128 | 1 | -0.2 | 29 | 29 | 0.8820 | 0.3200 | 0.0730 | 4.38 | 0.0986 | 0.7553 |
| 1 | 1 | 128 | 2 | -0.2 | 33 | 25 | 0.9016 | 0.2923 | 0.0596 | 4.91 | 0.1345 | 0.6690 |
| 1 | 1 | 128 | 3 | -0.2 | 31 | 33 | 0.8979 | 0.3232 | 0.0596 | 5.42 | 0.1453 | 0.6157 |

## Scoring (means over landscapes; rule fixed in advance)

| L_C | R_s | box | z | landscapes | mean purity | purity SE | mean share | mean baseline | share / baseline | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 128 | -0.1 | 3 of 3 | 0.9013 | 0.0088 | 0.1709 | 0.0337 | 5.08 | **PASS** |
| 1 | 1 | 128 | -0.2 | 3 of 3 | 0.8938 | 0.0060 | 0.3118 | 0.0641 | 4.87 | **PARTIAL** |

**Overall: not PASS**
