"""Tests for analysis30 (no data needed). python test_analysis30.py
1. variant() on a synthetic landscape: run subsets and thresholds pick the right runs and sites;
2. the t28 variant reproduces analysis28e's own blocks and pred_scores on the same inputs;
3. the chance key equals the one analysis28e builds from the X3 chance CSV rows for seeds 31-33."""
import csv, os, sys, zlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis30 as f30  # noqa: E402
import analysis28e as e  # noqa: E402
import analysis27 as a27  # noqa: E402
import chance_baseline as cb  # noqa: E402

N = f30.N; rng = np.random.default_rng(3); n3 = N ** 3
settled = np.zeros((32, n3), bool); idx = rng.choice(n3, 20000, replace=False)
cnt = np.array([32, 31, 28, 27, 24, 23, 16, 14, 13])                       # settled counts for 9 site groups
grp = np.array_split(idx, cnt.size)
for c, g in zip(cnt, grp):
    for k in range(32):
        settled[k, g] = k < c if c > 16 else (k < c)                       # settled in runs 0..c-1
sign = np.where(rng.random((32, n3)) < 0.5, 1, -1).astype(np.int8)
sign[:, idx] = np.where(np.arange(idx.size) % 3 == 0, 1, -1)[None, :]      # 3-block pattern, identical in every run
maps = {'flood': (np.arange(n3) % 5 + 1).reshape(N, N, N), 'mode': (np.arange(n3) % 7 + 1).reshape(N, N, N)}
offs = cb.offsets(N, 16, 5, 1)
el = lambda thr, runs: int((settled[list(runs)].sum(0) >= thr).sum())
for name, (runs, thr) in f30.VARIANTS.items():
    v = f30.variant(sign, settled, runs, thr, maps, offs)
    assert v['eligible_sites'] == el(thr, runs), name
    assert v['runs'] == [list(runs)[0], list(runs)[-1]] and v['threshold'] == thr
want = {'t24': sum(g.size for c, g in zip(cnt, grp) if c >= 24), 't32': grp[0].size,
        'r0_15': sum(g.size for c, g in zip(cnt, grp) if c >= 14), 'r16_31': sum(g.size for c, g in zip(cnt, grp) if c - 16 >= 14)}
for k, w in want.items():
    assert el(f30.VARIANTS[k][1], f30.VARIANTS[k][0]) == w, k
# t28 == analysis28e's own computation
v = f30.variant(sign, settled, range(32), 28, maps, offs)
elig = settled.sum(0) >= 28; blk, c2, U = e.blocks(sign[:, elig].T)
sites = np.unravel_index(np.flatnonzero(elig), (N, N, N))
assert v['b']['flood'] == e.pred_scores(maps['flood'], sites, blk, offs) and v['a'] == e.shares(c2)
# chance key for seeds 31-33 equals analysis28e's CSV-row key
RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'results', 'pm_recipe')
for s in 'SCAL':
    z = a27.LINE[s][3]
    for l in (31, 32, 33):
        crow = next(r for r in csv.DictReader(open(f'{RES}/r256s/x3/chance_{s}.csv')) if int(r['lseed']) == l and float(r['z']) == float(z))
        assert f"{crow['setting']},{l},{crow['z']}" == f'{s},{l},{z}', (s, l)
print('test_analysis30 PASS')
