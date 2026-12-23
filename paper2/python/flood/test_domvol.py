"""test_domvol.py: two slabs of opposite sign in an all-condensed box: 2 domains of half the volume each."""
import numpy as np
import domvol

n, dx = 32, 1.0
cm = np.ones((n, n, n), bool)
chi = np.ones((n, n, n)); chi[:, :, :16] = -1
lab = domvol.measured_labels(cm, chi)
s = domvol.stats(lab, cm, chi >= 0, dx)
v = 16 * 32 * 32
assert s['n_dom'] == 2 and abs(s['top1'] - 0.5) < 1e-12 and abs(s['top2'] - 1) < 1e-12, s
assert abs(s['vw_deq'] - (6 * v / np.pi) ** (1 / 3)) < 1e-9, s
assert s['n_ge10'] == 2 and s['n_ge20'] == 2 and s['walls'] == 2 * 32 * 32 and s['walls_small'] == 0, s
# a 3x3x3 speck of the other sign inside one slab: a domain < 10 bounding its 54 links
chi[5:8, 5:8, 20:23] = -1
lab = domvol.measured_labels(cm, chi); s = domvol.stats(lab, cm, chi >= 0, dx)
assert s['n_dom'] == 3 and s['walls'] == 2048 + 54 and abs(s['walls_small'] - 54 / 2102) < 1e-12, s
print('test_domvol ok')
