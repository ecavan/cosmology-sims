"""Follow-up 23 item 1, second test (PREDICTIONS_23.md): the general lattice factor of part B's mode partition away from 1/8.

Analytic case: a periodic 16^3 lattice with uniform eps = EPS0 (one component, the whole torus). Part B's operator on it is
H = -lap_lattice + a^2 f eps, f = run11.lattice_f(box, lc) = (dx/L_C)^2 / 2, whose spectrum is exact:
    lambda(k) = sum_i (2 - 2 cos(2 pi k_i / 16)) + a^2 f EPS0,   k in Z_16^3.
For dx/L_C = 1/3 (box 256, L_C 3) and 2/3 (box 128, L_C 0.75), V is built as run11.setup builds it (a^2 f eps) and passed to
run11.local_counts(V, a, cap=4000, f=f), as run12.part_b does. Marks (fixed before running):
  (1) local_counts' negative count N_D equals the analytic count of lambda(k) < 0, exactly;
  (2) its lowest eigenvalue equals a^2 f EPS0 (the k = 0 mode) to 1e-8 relative;
  (3) the threshold it reports is -0.5 (eps recovered in eps units, so the first threshold already holds the torus);
  (4) the design check: the analytic counts at the two factors differ from each other and from the f = 1/8 count, and
      the threshold -a^2 f EPS0 lies at least 0.02 from every lattice level (no near-degenerate count).
    python test_fu23_lattice.py design      the parameters and analytic counts only (no local_counts call)
    python test_fu23_lattice.py             the test (asserts; exits non-zero on failure)
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

n = 16; EPS0 = -0.9
CASES = {'dx/L_C = 1/3': (256, 3, 2.2), 'dx/L_C = 2/3': (128, 0.75, 2.0)}   # box, L_C, a


def levels():
    c = 2 - 2 * np.cos(2 * np.pi * np.arange(n) / n)
    return (c[:, None, None] + c[None, :, None] + c[None, None, :]).ravel()


def analytic(a, f):
    t = -a * a * f * EPS0            # count of lambda < 0  <=>  lattice level < t
    lv = levels()
    return int((lv < t).sum()), float(np.min(np.abs(lv - t))), t


def design():
    out = {}
    for name, (box, lc, a) in CASES.items():
        f = (float(box) / 256 / float(lc)) ** 2 / 2
        cnt, gap, t = analytic(a, f); c8, _, _ = analytic(a, 0.125)
        out[name] = (box, lc, a, f, cnt, gap, c8)
        print(f'{name}: box {box}, L_C {lc}, a {a}, f {f:.6f}, threshold {t:.4f}, analytic N_D {cnt}, '
              f'min gap {gap:.4f}; with f = 1/8: {c8}')
    cs = [v[4] for v in out.values()]
    assert len(set(cs)) == 2 and all(v[4] != v[6] for v in out.values()), 'design: counts not distinguishing'
    assert all(v[5] >= 0.02 for v in out.values()), 'design: threshold too close to a level'
    assert all(1 <= v[4] <= 400 for v in out.values()), 'design: count out of range'
    return out


if __name__ == '__main__':
    out = design()
    if sys.argv[1:] == ['design']:
        sys.exit(0)
    import run11 as r11
    ok = True
    for name, (box, lc, a, f, cnt, gap, c8) in out.items():
        assert r11.lattice_f(box, lc) == f
        V = np.full((n, n, n), a * a * f * EPS0)          # as run11.setup: (a * a * f) * eps
        nd, thr, vecs = r11.local_counts(V, a, cap=4000, f=f)
        lam0 = min(w for w, _, _ in vecs) if vecs else float('nan')
        r1 = nd == cnt; r2 = abs(lam0 - a * a * f * EPS0) <= 1e-8 * abs(a * a * f * EPS0); r3 = thr == -0.5
        print(f'{name}: N_D {nd} (analytic {cnt}) {"PASS" if r1 else "FAIL"}; lowest {lam0:.10f} '
              f'(analytic {a * a * f * EPS0:.10f}) {"PASS" if r2 else "FAIL"}; thr {thr} {"PASS" if r3 else "FAIL"}')
        ok &= r1 and r2 and r3
    print('ALL PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)
