"""Unit tests for analysis28e.py. python test_analysis28e.py (asserts; no data needed)"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis28e as e  # noqa: E402

v1 = np.ones(32, np.int8); v2 = v1.copy(); v2[5] = -1; v3 = v2.copy(); v3[9] = -1; v4 = -v1
V = np.array([v1, v1, v2, v3, v3, v3, v4], np.int8)
blk, cnt, U = e.blocks(V)
assert U.shape[0] == 4 and sorted(cnt.tolist()) == [1, 1, 2, 3]
assert blk[0] == blk[1] and blk[3] == blk[4] == blk[5] and len({blk[0], blk[2], blk[3], blk[6]}) == 4
m = e.merge_single_linkage(U)
# v1-v2 differ in 1, v2-v3 differ in 1 (v1-v3 differ in 2): single linkage joins all three; v4 stays apart
mb = m[blk]
assert mb[0] == mb[2] == mb[3] and mb[6] != mb[0] and len(set(mb.tolist())) == 2
S = e.shares(np.bincount(mb))
assert S['blocks'] == 2 and abs(S['top1'] - 6 / 7) < 1e-12 and S['top3'] == 1.0
# purity: labels [1,1,2,2] vs blocks [0,1,1,1] -> (1 + 2) / 4
assert abs(e.purity(np.array([1, 1, 2, 2]), np.array([0, 1, 1, 1])) - 0.75) < 1e-12
assert e.purity(np.array([3, 3, 3]), np.array([0, 0, 0])) == 1.0
print('test_analysis28e PASS')
