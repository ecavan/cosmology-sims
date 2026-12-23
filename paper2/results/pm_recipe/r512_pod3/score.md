## Per landscape

| L_C | R_s | box | lseed | z | predicted domains | measured domains | purity | share r<=3 | baseline | share / baseline | largest predicted domain share | largest measured domain share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.5 | 128 | 1 | -0.1 | 9 | 168 | 0.7584 | 0.0652 | 0.0185 | 3.52 | 0.4399 | 0.6397 |
| 1 | 0.5 | 128 | 2 | -0.1 | 11 | 149 | 0.8762 | 0.1006 | 0.0203 | 4.97 | 0.3120 | 0.7936 |
| 1 | 0.5 | 128 | 3 | -0.1 | 14 | 239 | 0.7632 | 0.1064 | 0.0184 | 5.78 | 0.4224 | 0.5100 |
| 1 | 0.5 | 128 | 1 | -0.2 | 9 | 67 | 0.7547 | 0.1408 | 0.0357 | 3.94 | 0.4379 | 0.6405 |
| 1 | 0.5 | 128 | 2 | -0.2 | 11 | 56 | 0.8716 | 0.1778 | 0.0382 | 4.65 | 0.3096 | 0.7936 |
| 1 | 0.5 | 128 | 3 | -0.2 | 14 | 100 | 0.7537 | 0.2243 | 0.0359 | 6.25 | 0.4214 | 0.5110 |

## Scoring (means over landscapes; rule fixed in advance)

| L_C | R_s | box | z | landscapes | mean purity | purity SE | mean share | mean baseline | share / baseline | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.5 | 128 | -0.1 | 3 of 3 | 0.7993 | 0.0385 | 0.0907 | 0.0191 | 4.76 | **PARTIAL** |
| 1 | 0.5 | 128 | -0.2 | 3 of 3 | 0.7933 | 0.0391 | 0.1810 | 0.0366 | 4.94 | **PARTIAL** |

**Overall: not PASS**
