"""Unit tests for score24.py (FU24 items 1-2 scoring code). python test_score24.py  (asserts; no data needed)"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score24 as s  # noqa: E402

# ARI: identity, label permutation, a known value, independence
x = np.array([0, 0, 1, 1]); assert s.ari(x, x) == 1.0
assert s.ari(x, np.array([5, 5, 2, 2])) == 1.0
assert abs(s.ari(x, np.array([0, 0, 1, 2])) - 0.5714285714285715) < 1e-12      # the standard textbook example
rng = np.random.default_rng(0); a = rng.integers(0, 5, 200000); b = rng.integers(0, 5, 200000)
assert abs(s.ari(a, b)) < 0.002

# measured domains: two same-sign blocks, one opposite-sign block, one 7-site piece dropped, periodic wrap joins
n = 16; settled = np.zeros((n, n, n), bool); sgn = np.zeros((n, n, n), bool)
settled[0:2, 0:2, 0:2] = True; sgn[0:2, 0:2, 0:2] = True                     # 8 sites, +
settled[14:16, 0:2, 0:2] = True; sgn[14:16, 0:2, 0:2] = True                 # wraps onto the first: one domain of 16
settled[5:7, 5:7, 5:7] = True                                                # 8 sites, -
settled[10, 10, 3:10] = True; sgn[10, 10, 3:10] = True                       # 7 sites: dropped
d = s.measured_domains(settled, sgn)
assert d.max() == 2 and (d > 0).sum() == 24 and d[10, 10, 5] == 0 and d[0, 0, 0] == d[15, 0, 0] != d[5, 5, 5]

# B2: two wells -> two basins; broken sites only
eps = np.full((n, n, n), 0.5); g = np.indices((n, n, n))
d1 = ((g - 4) ** 2).sum(0); d2 = ((g - 12) ** 2).sum(0)
eps = np.minimum(d1, d2) * 0.01 - 0.5
lab = s.b2(eps)
assert lab[4, 4, 4] != lab[12, 12, 12] and lab[4, 4, 4] > 0 and lab[12, 12, 12] > 0
assert len(np.unique(lab[eps < 0])) == 2 and (lab[eps >= 0] == 0).all()
# B1: components of eps < -0.1
assert s.b1(eps).max() == 2
print('test_score24 PASS')
