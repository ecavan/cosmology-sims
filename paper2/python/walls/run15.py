"""Follow-up 15 (PREDICTIONS_15.md).
    run15.py M SETTING SEED AMP OUT   test A: cells in the largest condensed piece at the run's a_1 -> OUT/m_*
    run15.py B128 SEED OUT            test B: P1b at n = 128: a_1 per amp, a_c (run11.onset), G_1 per amp -> OUT/g128_*
The n = 128 analysis uses the follow-up 11-13 code (run11.onset, run12.growth, linstab, flood_symm.measured) with the
grid size and spacing passed in: the operator is -lap + dx^2 a^2 mu^2 eps with dx = box / n (a^2 / 8 at n = 256, box 128,
L_C 1; a^2 / 2 at n = 128); G_1 converts lambda with dx^2.
"""
import csv, glob, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'flood'))
import flood_symm as fs  # noqa: E402
from common import label_periodic  # noqa: E402
import run11 as r11  # noqa: E402
import run12 as r12  # noqa: E402

H, RES = r12.H, r12.RES
AMPS = ('1e-2', '1e-4', '1e-8')


def vof(dd, a_star, lc, dx):
    c = dx * dx / (2.0 * lc * lc)  # dx^2 mu^2, mu^2 = 1 / (2 L_C^2)
    return lambda a: (c * a * a) * dd.eps(a, a_star, 30.0)


def load(runs, n, box, lc, rs, zs, l, z):
    tag, ft = f'lc{lc}_rs{rs}_box{box}_l{l}', f'n{n}_box{box}_lc{lc}_zs{zs}_l{l}_noise0'
    chi = np.fromfile(f'{runs}/fields/{tag}/chi_{ft}_z{z}.i8', np.int8).reshape(n, n, n).astype(np.float64) / 100
    eps = np.fromfile(f'{runs}/fields/{tag}/eps_{ft}_z{z}.f32', '<f4').reshape(n, n, n).astype(np.float64)
    return eps, chi


def largest_piece(cm):
    lab, k = label_periodic(cm)
    if k == 0:
        return 0, 0
    sz = np.bincount(lab.ravel())[1:]
    return int(sz.max()), int(k)


def part_m(s, l, amp, out):
    _, lc, rs, box, zs = r11.SET[s]; lc, rs = r11.fmt(lc), r11.fmt(rs)
    if s in ('P1a', 'P3a') or (s == 'P3b' and amp == '1e-8'):
        g = next(csv.DictReader(open(f'{RES}/r256n/g4_{s}_a{amp}_l{l}.csv')))
        sc = f'{RES}/r256n/{s}_a{amp}/c_scan.csv' if s == 'P3b' else f'{RES}/r256n/{s}_a{amp}/c_l{l}_scan.csv'
        runs = f'{H}/pm256n/{s}_a{amp}/runs'
    else:
        g = next(csv.DictReader(open(f'{RES}/r256l/g2_{s}_l{l}.csv' if amp == '1e-4' else f'{RES}/r256m/g3_{s}_a{amp}_l{l}.csv')))
        sc = f'{RES}/r256l/E2_{s}_a1e-4/c_scan.csv' if amp == '1e-4' else f'{RES}/r256m/{s}_a{amp}/c_scan.csv'
        runs = f'{H}/pm256o/regen_{s}_a{amp}/runs'
    row = dict(setting=s, lseed=l, amp=amp, a_1=g['a_1'], runs=runs)
    if not g['a_1']:
        row.update(M=float('nan'), pieces=0, status='no a_1'); return r12.write(out, 'm', f'{s}_a{amp}', l, row)
    rr = [r for r in csv.DictReader(open(sc)) if int(r['lseed']) == l]
    r = min(rr, key=lambda r: abs(float(r['a']) - float(g['a_1'])))
    eps, chi = load(runs, 256, box, lc, rs, zs, l, r11.zstr(float(r['z'])))
    m = fs.measured(eps, chi); M, k = largest_piece(m['cm'])
    row.update(z=r['z'], cond_frac=float(m['cm'].mean()), M=M, pieces=k, status='ok')
    r12.write(out, 'm', f'{s}_a{amp}', l, row)


def part_b128(l, out, n=128, T=None, base=None):
    """P1b at n^3 (128: follow-up 15 test B; 192: follow-up 19 X1). T: folder with zlist.txt; base: run folders prefix"""
    t0 = time.time(); box, lc, rs, zs = 128, 1, 1, 1.5; dx = box / n; ast = 1 / (1 + zs)
    T = T or f'{RES}/r256o/n{n}'; base = base or f'{H}/pm256o/n{n}'
    dd = fs.DensityDumps(f'{base}_a1e-4/runs/dumps/lc{lc}_rs{rs}_box{box}_l{l}', n)
    V = vof(dd, ast, lc, dx)
    rows = []
    for amp in AMPS:
        runs = f'{base}_a{amp}/runs'
        zl = [x for x in open(f'{T}/zlist.txt').read().split(',') if x.strip()]
        a1 = None; am = None; first = None
        for z in zl:  # increasing a
            zz = r11.zstr(float(z)); eps, chi = load(runs, n, box, lc, rs, r11.fmt(zs), l, zz)
            cf = float(fs.measured(eps, chi)['cm'].mean())
            first = first if first is not None else (z, cf)
            if a1 is None and cf > 0:
                a1 = 1 / (1 + float(z)); a1_first = z == zl[0]
            if am is None and cf > 0.01:
                am = 1 / (1 + float(z)); break
        rows.append(dict(amp=amp, a_1=a1, left=bool(a1 is not None and a1_first), a_m=am))
    a_m = min(r['a_m'] for r in rows if r['a_m']) if any(r['a_m'] for r in rows) else dd.a[-1]
    a_c, status, ns = r11.onset(V, dd, a_m)
    res = []
    for r in rows:
        row = dict(n=n, setting='P1b', lseed=l, amp=r['amp'], a_c=a_c, onset_status=status, a_1=r['a_1'], a_m=r['a_m'])
        if status != 'ok':
            row.update(G1=float('nan'), status='no onset')
        elif r['a_1'] is None:
            row.update(G1=float('nan'), status='right-censored')
        elif r['left']:
            row.update(G1=float('nan'), status='left-censored')
        elif r['a_1'] <= a_c:
            row.update(G1=0.0, status='before onset')
        else:
            G, nsg, pts, L, _ = r12.growth(V, dd, a_c, r['a_1'], 0.0, dx * dx)
            row.update(G1=G, status='ok', solves=nsg)
        row['t_s'] = round(time.time() - t0); res.append(row)
        r12.write(out, f'g{n}', f"P1b_a{r['amp']}", l, row)


def _check():
    # the generalised operator reproduces run11's a^2/8 at n = 256, box 128, L_C 1 (dx = L_C / 2)
    class D:
        def eps(self, a, s, c): return np.full((2, 2, 2), -0.5)
    assert np.allclose(vof(D(), 0.4, 1.0, 0.5)(0.37), (0.37 ** 2 / 8.0) * -0.5)
    assert np.allclose(vof(D(), 0.4, 2.0, 1.0)(0.37), (0.37 ** 2 / 8.0) * -0.5)  # L_C 2, box 256: dx = L_C / 2 too
    assert np.allclose(vof(D(), 0.4, 1.0, 1.0)(0.37), (0.37 ** 2 / 2.0) * -0.5)  # n = 128, box 128
    cm = np.zeros((6, 6, 6), bool); cm[0, 0, 0] = cm[5, 0, 0] = True; cm[3, 3, 3] = True  # periodic pair + single
    assert largest_piece(cm) == (2, 2)


if __name__ == '__main__':
    _check()
    if sys.argv[1] == 'M':
        os.makedirs(sys.argv[5], exist_ok=True); part_m(sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5])
    elif sys.argv[1] == 'B128':
        os.makedirs(sys.argv[3], exist_ok=True); part_b128(int(sys.argv[2]), sys.argv[3])
    elif sys.argv[1] == 'B192':
        os.makedirs(sys.argv[3], exist_ok=True)
        part_b128(int(sys.argv[2]), sys.argv[3], n=192, T=f'{RES}/r256s/n192', base=f'{H}/pm256s/n192')
    elif sys.argv[1] == 'check':
        print('ok')
