"""Unit tests for score26x.py. python test_score26x.py (asserts; no data needed)"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score26x as x  # noqa: E402

n = 16
eps = np.full((n, n, n), 0.5); chi = np.zeros((n, n, n))
eps[0:2, 0:2, 0:4] = -0.2; chi[0:2, 0:2, 0:2] = 0.3; chi[0:2, 0:2, 2:4] = -0.3     # a + and a - block, 8 sites each, touching
eps[0:2, 0:2, 14:16] = -0.2; chi[0:2, 0:2, 14:16] = -0.3                            # - block wrapping onto the + block's x=0 side
eps[8, 8, 8:15] = -0.2; chi[8, 8, 8:15] = 0.3                                       # 7 sites: dropped
eps[5:7, 5:7, 5:7] = -0.2; chi[5:7, 5:7, 5:7] = 0.0                                 # chi = 0 counts as +; isolated
dom, sign = x.x_domains(eps, chi)
assert dom.max() == 4, dom.max()                    # +block, +isolated, -block, -wrap block (separate: not touching the other -)
assert dom[8, 8, 10] == 0 and sign[dom[5, 5, 5]] == 1
npair, nlink = x.contacts(dom, sign)
# +block touches -block (x 1|2: 4 links) and the -wrap block (x 0|15: 4 links); the isolated + touches nothing
assert npair == 2 and nlink == 8, (npair, nlink)
print('test_score26x PASS')
