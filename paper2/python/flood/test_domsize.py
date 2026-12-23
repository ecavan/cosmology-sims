"""Test for domsize.py: two condensed slabs of opposite sign in one deep region give two domains of the right
volume, a small speck below 8 sites is not counted, and the bins hold every domain once."""
import numpy as np
import domsize


def test_two_domains():
    n = 16
    eps = np.full((n, n, n), 1.0); eps[2:10, 2:10, 2:10] = -1.0       # one deep piece of 512 sites
    chi = np.zeros((n, n, n)); chi[2:10, 2:10, 2:6] = 1.0; chi[2:10, 2:10, 6:10] = -1.0
    eps[12:14, 12:14, 12:13] = -1.0; chi[12:14, 12:14, 12:13] = 1.0   # 4-site speck: too small to count
    s = np.sort(domsize.sizes(eps, chi))
    assert list(s) == [256, 256], s
    rows = domsize.table(s.astype(float), 0.5, 512.0)
    assert sum(c for _, c, _ in rows) == 2 and abs(sum(sh for _, _, sh in rows) - 1.0) < 1e-12


if __name__ == '__main__':
    test_two_domains(); print('domsize ok')
