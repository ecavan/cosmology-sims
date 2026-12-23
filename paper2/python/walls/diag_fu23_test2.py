"""Follow-up 23 item 1, test 2 diagnosis (no reading; run after test 2 failed): why local_counts' N_D is below the analytic count.
For the same two analytic cases: (1) dense eigh of the same H (exact count); (2) local_counts with the unpatched random
ARPACK start (FU22 code path, v0 = None), 3 runs; (3) the multiplicities of the negative lattice levels.
    python diag_fu23_test2.py
"""
import os, sys
import numpy as np
import scipy.sparse.linalg as sla
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run11 as r11  # noqa: E402
import test_fu23_lattice as t  # noqa: E402

lv = t.levels()
for name, (box, lc, a) in t.CASES.items():
    f = r11.lattice_f(box, lc); V = np.full((t.n,) * 3, a * a * f * t.EPS0); thr = -a * a * f * t.EPS0
    neg = np.round(lv[lv < thr], 9); u, c = np.unique(neg, return_counts=True)
    print(f'{name}: analytic {int((lv < thr).sum())}; negative levels (value: multiplicity) '
          + ', '.join(f'{x - thr:+.4f}: {m}' for x, m in zip(u, c)))
    # dense H of the torus (the matrix local_counts builds for this one component)
    n = t.n; N3 = n ** 3; idx = np.arange(N3).reshape(n, n, n); H = np.zeros((N3, N3))
    for ax in range(3):
        H[idx.ravel(), np.roll(idx, 1, axis=ax).ravel()] -= 1; H[idx.ravel(), np.roll(idx, -1, axis=ax).ravel()] -= 1
    H[np.arange(N3), np.arange(N3)] += 6 + V.ravel()
    w = np.linalg.eigvalsh(H); print(f'  dense eigh: {int((w < 0).sum())} negative')
    nd, _, _ = r11.local_counts(V, a, cap=4000, f=f); print(f'  local_counts, fixed v0: {nd}')
    orig = sla.eigsh
    for i in range(3):   # the FU22 path: ARPACK's own random start
        sla.eigsh = lambda *x, v0=None, **k: orig(*x, **k)
        nd, _, _ = r11.local_counts(V, a, cap=4000, f=f); print(f'  local_counts, random start, run {i + 1}: {nd}')
    sla.eigsh = orig
