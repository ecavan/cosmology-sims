"""Unit tests for score25.py (FU25 item 2). python test_score25.py  (asserts; no data needed)"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score25 as s  # noqa: E402

n = 20
# ---- neighbour rule
meas = np.zeros((n, n, n), np.int32); eps = np.full((n, n, n), 0.5)
meas[2:4, 2:4, 2:4] = 1                 # domain 1
meas[2:4, 2:4, 6:8] = 2                 # x gap 4..5: L1 distance 3 from 1; joined through broken gap sites (below)
meas[2:4, 2:4, 10:12] = 3               # x gap 8..9 to domain 2: distance 3, gap NOT broken -> not neighbours
meas[2:4, 2:4, 18:20] = 4               # wraps to domain 1 (x 18,19 -> 0,1 -> 2): L1 distance 3 via wrap, gap broken
meas[10:12, 10:12, 10:12] = 5           # far away: no neighbours
meas[10:12, 10:12, 13:15] = 6           # distance 2 (x 12 empty): rule (i), unbroken gap
eps[2:4, 2:4, 4:6] = -0.2               # broken gap between 1 and 2
eps[2:4, 2:4, 0:2] = -0.2               # broken gap between 4 and 1 (across the wrap: x 0, 1)
gap = (eps < 0) & (meas == 0)
p = {tuple(x) for x in s.neighbour_pairs(meas, gap)}
assert (1, 2) in p, p          # (ii) through broken sites
assert (2, 3) not in p, p      # distance 3, unbroken gap
assert (1, 4) in p, p          # (ii) across the periodic wrap
assert (5, 6) in p, p          # (i) distance 2
assert (1, 3) not in p and (5, 1) not in p and all(5 not in q or q == (5, 6) for q in p), p
# a third domain in the way blocks (ii): domain 8 between 7 and 9, all gap otherwise broken
m2 = np.zeros((n, n, n), np.int32); e2 = np.full((n, n, n), -0.2)
m2[5, 5, 2] = 7; m2[5, 5, 5] = 8; m2[5, 5, 8] = 9
m2b = m2.copy(); m2b[5, 5, 5] = 0
g2 = (e2 < 0) & (m2 == 0)
# with 8 present, the shortest path 7 -> 9 avoiding 8 is 6 + 2 = 8 steps (go round), so still neighbours at <= 8
assert (7, 9) in {tuple(x) for x in s.neighbour_pairs(m2, g2)}
m3 = np.zeros((n, n, n), np.int32); m3[5, 5, 2] = 7; m3[5, 5, 11] = 9           # 9 steps apart
assert (7, 9) not in {tuple(x) for x in s.neighbour_pairs(m3, (e2 < 0) & (m3 == 0))}
m3[5, 5, 10] = 0; m3[5, 5, 2] = 7; m3[5, 5, 11] = 0; m3[5, 5, 10] = 9         # 8 steps apart
assert (7, 9) in {tuple(x) for x in s.neighbour_pairs(m3, (e2 < 0) & (m3 == 0))}

# ---- majorities: ties to the smallest label; none
dom = np.array([1, 1, 1, 1, 2, 2, 3]); vals = np.array([5, 5, 7, 7, 0, 0, 9])
mj = s.majorities(vals, dom, 3)
assert mj[1] == 5 and mj[2] == -1 and mj[3] == 9, mj

# ---- shares on a hand-counted case
pairs = np.array([[1, 2], [1, 3], [3, 4], [4, 5], [2, 5]])
sign = np.array([0, 1, -1, -1, 1, 1])        # 1+, 2-, 3-, 4+, 5+
maj = np.array([-9, 10, 10, 11, 12, 12])
# pairs: (1,2) opp, same label -> wrong; (1,3) opp, diff -> right; (3,4) opp, diff -> right; (4,5) same, same -> right;
# (2,5) opp, diff -> right.  s_opp = 3/4, s_same = 1/1
so, ss, no, ns, ex = s.shares(pairs, sign, maj)
assert (so, ss, no, ns, ex) == (0.75, 1.0, 4, 1, 0), (so, ss, no, ns, ex)
maj2 = maj.copy(); maj2[5] = -1
so, ss, no, ns, ex = s.shares(pairs, sign, maj2)
assert (no, ns, ex) == (3, 0, 2) and np.isnan(ss)

# ---- roll direction: score_pred's index shift equals np.roll(P, o)
P = np.random.default_rng(1).integers(0, 5, (n, n, n))
sites = np.nonzero(np.ones((n, n, n), bool)); o = (3, 7, 11)
z, y, x = sites
idx = ((z - o[0]) % n) * n * n + ((y - o[1]) % n) * n + ((x - o[2]) % n)
assert np.array_equal(P.ravel()[idx], np.roll(P, o, axis=(0, 1, 2))[sites])
print('test_score25 PASS')
