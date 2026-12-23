"""test_merge6.py: two predicted domains (slabs) in a 16^3 box: one merged domain when the signs match, two when
they differ; B equals the hand count of links between the slabs."""
import numpy as np
import merge6 as M

n = 16
dom = np.ones((n, n, n), np.int64); dom[:, :, 8:] = 2          # slabs x < 8 and x >= 8
idx, vol, e = M.edges_of(dom)
assert vol.tolist() == [8 * n * n, 8 * n * n] and e.tolist() == [[0, 1]], (vol, e)
assert M.merge_draw(vol.astype(float), e, np.array([0, 0])).tolist() == [2 * 8 * n * n]   # same sign: one domain
assert sorted(M.merge_draw(vol.astype(float), e, np.array([0, 1])).tolist()) == [8 * n * n, 8 * n * n]  # two
cm = np.ones((n, n, n), bool)
sgn = dom == 1                                                    # walls exactly on both slab faces (periodic)
w = M.wall_stats(dom, cm, sgn)
assert w['B'] == 2 * n * n, w                                    # hand count: faces at x = 7|8 and x = 15|0
assert w['W'] == 2 * n * n and w['B_wall_share'] == 1.0 and w['q'] == 1.0 and w['W_over_halfB'] == 2.0, w
s = M.merge_stats(dom, 1.0, draws=400)
assert abs(s['m_n'] - 1.5) < 0.1 and abs(s['m_top1'] - 0.75) < 0.05, s    # half the draws merge
print('test_merge6 ok')
