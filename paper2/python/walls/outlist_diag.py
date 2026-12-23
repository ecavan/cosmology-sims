"""REPORT_THU deviation 2: does the --outs list change the symm trajectory, where, and by how much?

    outlist_diag.py lists ZSTAR                      print L1 and L2 (--outs strings) and the PM steps bracketing L2's
                                                     first extra epoch: "L1 L2 J_BEFORE J_AFTER"
    outlist_diag.py ck A.bin B.bin                   compare chi (and pi, particles, density bracket) of two checkpoints
    outlist_diag.py compare R1 R2 TAG FT L1 SCORED DOM SETTING LSEED LC BOX
        chi at every L1 epoch in both runs (cells that differ, max |delta| in int8 steps), a_1 (first epoch with a
        condensed site), condensed fraction, and flood skill at SCORED (chance_baseline: 200 periodic shifts, same
        offsets for both runs) with the same predicted map DOM (flood_symm cache) for both.

L1 = epochs every 0.005 a_star from 0.56 to 0.70 a_star plus the scored and last epoch (setting C: -0.013);
L2 = L1 plus the midpoints of consecutive L1 epochs. Both end at the same epoch, so the PM schedule is the same.
"""
import math, sys, zlib
import numpy as np

PMSTEPS, A0 = 200, 0.02


def fz(z):
    s = f'{z:.4f}'.rstrip('0').rstrip('.')
    return '0' if float(s) == 0 else s


def lists(zs, zend=-0.013):
    ast = 1 / (1 + zs)
    k1 = [0.56 + 0.005 * i for i in range(29)]                      # 0.56 .. 0.70 a_star
    e1 = sorted({fz(1 / (k * ast) - 1) for k in k1} | {fz(zend)}, key=float, reverse=True)
    mids = [fz(1 / (0.5 * (1 / (1 + float(a)) + 1 / (1 + float(b)))) - 1) for a, b in zip(e1, e1[1:])]
    e2 = sorted(set(e1) | set(mids), key=float, reverse=True)
    first_extra = 1 / (1 + float(max(set(e2) - set(e1), key=float)))  # earliest (largest z) L2-only epoch
    a_end = 1 / (1 + zend)
    a = lambda j: A0 * (a_end / A0) ** (j / PMSTEPS)
    jm = max(j for j in range(PMSTEPS) if a(j) < first_extra)
    # the hook after PM step j sees the field just past a(j - 1): j = jm + 1 is before the extra output, jm + 2 after
    return e1, e2, jm + 1, jm + 2, first_extra


def read_ck(path):
    with open(path, 'rb') as f:
        assert f.read(8) == b'KZCK0002'
        u = np.frombuffer(f.read(32), '<u8'); s = np.frombuffer(f.read(48), '<f8')
        csv = f.read(int(np.frombuffer(f.read(8), '<u8')[0])).decode()
        out = dict(out=int(u[0]), k=int(u[1]), j=int(u[2]), a=float(s[2]), pm_a=float(s[3]), csv=csv)
        for name, dt in (('chi', '<f8'), ('pi', '<f8'), ('g', '<f4'), ('d0', '<f4'), ('d1', '<f4'), ('x', '<f4'),
                         ('p', '<f4'), ('pm_g', '<f4')):
            n = int(np.frombuffer(f.read(8), '<u8')[0])
            out[name] = np.frombuffer(f.read(n * np.dtype(dt).itemsize), dt)
        assert f.read(8) == b'KZCKEND!'
    return out


def ck(a, b):
    A, B = read_ck(a), read_ck(b)
    print(f'{a}: PM step {A["j"]}, field a {A["a"]!r}, k {A["k"]}, output index {A["out"]}')
    print(f'{b}: PM step {B["j"]}, field a {B["a"]!r}, k {B["k"]}, output index {B["out"]}')
    for name in ('chi', 'pi', 'x', 'p', 'd0', 'd1'):
        d = np.abs(A[name].astype(np.float64) - B[name].astype(np.float64))
        print(f'  {name}: bitwise {np.array_equal(A[name], B[name])}, cells differing {int((d > 0).sum())}, max |diff| {d.max():.3e}')


def compare(R1, R2, tag, ft, l1, scored, dom_path, setting, lseed, lc, box):
    sys.path.insert(0, __file__.rsplit('/', 1)[0])
    import chance_baseline as cb
    import flood_symm as fs
    n = round(np.load(dom_path, mmap_mode='r').shape[0])
    rows, a1 = [], {}
    for z in l1.split(','):
        f = lambda R, kind, dt: np.fromfile(f'{R}/fields/{tag}/{kind}_{ft}_z{z}.{"i8" if kind == "chi" else "f32"}', dt)
        c1, c2 = f(R1, 'chi', np.int8), f(R2, 'chi', np.int8)
        e1, e2 = f(R1, 'eps', '<f4'), f(R2, 'eps', '<f4')
        d = np.abs(c1.astype(int) - c2.astype(int))
        cf = []
        for R, c in ((R1, c1), (R2, c2)):
            m = fs.measured(e1.reshape(n, n, n).astype(np.float64), c.reshape(n, n, n).astype(np.float64) / 100)
            cf.append((float(m['cm'].mean()), int(m['pieces_cond'])))
            if m['cm'].any() and R not in a1:
                a1[R] = (z, 1 / (1 + float(z)))
        rows.append((z, bool(np.array_equal(e1, e2)), int((d > 0).sum()), int(d.max()), cf[0], cf[1]))
    print('| z | a | eps equal | chi cells differing (of n^3) | max \\|delta chi\\| (int8 steps) | condensed fraction L1 | L2 | condensed pieces L1 | L2 |')
    print('|---|---|---|---|---|---|---|---|---|')
    for z, ee, nd, mx, c1, c2 in rows:
        print(f'| {z} | {1 / (1 + float(z)):.5f} | {ee} | {nd} ({nd / n**3:.2e}) | {mx} | {c1[0]:.6f} | {c2[0]:.6f} | {c1[1]} | {c2[1]} |')
    print(f'\na_1 (first L1 epoch with a condensed site): L1 {a1.get(R1)}, L2 {a1.get(R2)}')
    dom = np.load(dom_path)
    mc = math.ceil(8 * float(lc) / (float(box) / n) - 1e-9)
    offs = cb.offsets(n, mc, 200, zlib.crc32(f'{setting},{lseed},{scored}'.encode()))
    for name, R in (('L1', R1), ('L2', R2)):
        eps = np.fromfile(f'{R}/fields/{tag}/eps_{ft}_z{scored}.f32', '<f4').reshape(n, n, n).astype(np.float64)
        chi = np.fromfile(f'{R}/fields/{tag}/chi_{ft}_z{scored}.i8', np.int8).reshape(n, n, n).astype(np.float64) / 100
        m, settled = cb.parts(eps, chi)
        p = cb.purity(m['dm'], settled, m['sgn'], dom)
        pc, sd = cb.chance(m['dm'], settled, m['sgn'], dom, offs)
        sk, zz = cb.stats(p, pc, sd)
        print(f'flood skill at z {scored}, {name}: purity {p:.6f}, chance {pc:.6f} ± {sd:.6f} (sd, 200 shifts), skill {sk:.6f}')


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'lists':
        e1, e2, jb, ja, fe = lists(float(sys.argv[2]))
        print(','.join(e1), ','.join(e2), jb, ja)
    elif cmd == 'ck':
        ck(sys.argv[2], sys.argv[3])
    else:
        compare(*sys.argv[2:13])
