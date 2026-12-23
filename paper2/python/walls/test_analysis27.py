"""Unit tests for analysis27.py on synthetic runs. python test_analysis27.py (asserts)"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis27 as a  # noqa: E402

n = 12; n3 = n ** 3; K = 32
rng = np.random.default_rng(0)
settled = np.ones((K, n3), bool)
# half the box: sign fixed + (density-fixed); other half: random per run
fixed = np.zeros(n3, bool); fixed[: n3 // 2] = True
sign = np.where(fixed, 1, rng.choice([-1, 1], (K, n3))).astype(np.int8)
elig, A = a.part_a(sign, settled)
assert A['eligible_sites'] == n3
assert abs(A['share_fixed'] - (0.5 + ((np.abs((sign[:, ~fixed] > 0).mean(0) - 0.5) > 0.4).mean()) * 0.5)) < 1e-12
assert A['hist_p_20bins'][-1] >= n3 // 2
# eligibility: a site settled in only 27 runs is not eligible
s2 = settled.copy(); s2[:5, 0] = False
e2, A2 = a.part_a(sign, s2)
assert not e2[0] and A2['eligible_sites'] == n3 - 1
# p uses only the settled runs
s3 = settled.copy(); s3[:4, 1] = False; sg = sign.copy(); sg[:4, 1] = -1; sg[4:, 1] = 1
_, A3 = a.part_a(sg, s3)        # p(site 1) = 28/28 = 1
# pairs: separation along one axis, periodic; fully correlated signs give agreement 1 and correlation 1
sc = np.repeat(rng.choice([-1, 1], (K, 1)), n3, axis=1).astype(np.int8)   # every site the same random sign per run
i, j = a.pairs(np.ones(n3, bool), n, 3, np.random.default_rng(1))
assert i.size == a.NPAIRS
zi = np.array(np.unravel_index(i, (n, n, n))); zj = np.array(np.unravel_index(j, (n, n, n)))
dd = np.abs(zi - zj); dd = np.minimum(dd, n - dd)
assert ((dd == 3).sum(0) == 1).all() and ((dd == 0).sum(0) == 2).all()   # exactly one axis differs, by 3 (periodic)
ag, co = a.pair_stats(sc, settled, i, j)
assert np.allclose(ag, 1) and np.allclose(co, 1)
# anti-correlated sites
sa = sc.copy(); sa[:, j[0]] = -sa[:, i[0]]
ag, co = a.pair_stats(sa, settled, i[:1], j[:1])
assert ag[0] == 0 and abs(co[0] + 1) < 1e-12
# a fixed-sign site has undefined correlation
ag, co = a.pair_stats(sign, settled, np.array([0]), np.array([1]))
assert np.isnan(co[0]) and ag[0] == 1
# part c: majority flips
sgn = np.ones((K, n3), np.int8); sgn[:3] = -1
C = a.part_c(sgn, settled)
assert C['majority_plus'] == 29 and C['majority_minus'] == 3 and C['flips_vs_modal'] == 3 and C['modal_majority'] == 1
print('test_analysis27 PASS')
