"""Follow-up 12 (PREDICTIONS_12.md), analysis on saved grids and fields.
    run12.py B SETTING SEED OUT   part B: same-site and full-coverage skill, mode partition vs flood -> OUT/b_*.csv
    run12.py A SETTING SEED OUT   part A: G = int sqrt(-lambda_0) d eta from a_c to a_m (follow-up 11 rows) -> OUT/g_*.csv
    run12.py Dg SETTING SEED OUT  part D: Delta G between the amp 1e-2 and amp 1e-8 condensation epochs -> OUT/dg_*.csv
Reuses run11 (setup, local_counts), linstab.lowest, flood_symm (measured, spread, Background) and chance_baseline.
"""
import csv, math, os, sys, time, zlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'flood'))
import flood_symm as fs  # noqa: E402
import chance_baseline as cb  # noqa: E402
import linstab as ls  # noqa: E402
import run11 as r11  # noqa: E402

H = os.path.expanduser('~'); N = 256; RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'results', 'pm_recipe')
# part B: scored epoch, run with fields + flood cache, chance CSV (for the shift seeds)
BEP = {'S': (f'{H}/pm256f/runs', '0.1', 'r256g/chance_S.csv'), 'C': (f'{H}/pm256g/runs', '-0.013', 'r256g/chance_control.csv'),
       'A': (f'{H}/pm256g/runs', '-0.117', 'r256g/chance_A.csv'), 'L': (f'{H}/pm256f/runs', '-0.2', 'r256f/chance_L_r256f.csv'),
       'P2a': (f'{H}/pm256i/P2a/runs', '-0.112', 'r256i/P2a/chance_P2a.csv'), 'P2b': (f'{H}/pm256j/P2b/runs', '-0.054', 'r256j/P2b/chance_P2b.csv')}
THR = [-0.9, -0.8, -0.7, -0.6, -0.5, -0.4, -0.3, -0.2, -0.1]


def write(out, pre, s, l, row):
    with open(f'{out}/{pre}_{s}_l{l}.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, list(row)); w.writeheader(); w.writerow(row)
    print(row, flush=True)


def skill_on(site, settled, sgn, dom, offs):
    """purity on the fixed site set (deep & labelled set), and its baseline with the label map rolled"""
    p = cb.purity(site, settled, sgn, dom)
    pcs = np.array([cb.purity(site, settled, sgn, np.roll(dom, o, axis=(0, 1, 2))) for o in offs])
    pc = pcs.mean(); return p, pc, (p - pc) / (1 - pc) if pc < 1 else float('nan')


def part_b(s, l, out):
    t0 = time.time()
    runs, z, chf = BEP[s]; _, lc, rs, box, zs = r11.SET[s]
    r11.SET[s] = (runs, lc, rs, box, zs); st = r11.setup(s, l); tag = st[5]
    a = round(1 / (1 + float(z)), 6); V = st[-1](a)
    nd, thr, vecs = r11.local_counts(V, a, cap=4000, f=r11.lattice_f(box, lc))
    mode = np.zeros(V.size, np.int32); best = np.zeros(V.size)
    for i, (_, idx, u) in enumerate(vecs, 1):
        au = np.abs(u); win = au > best[idx]; mode[idx[win]] = i; best[idx[win]] = au[win]
    mode = mode.reshape(V.shape)
    ft = f'n256_box{box}_lc{r11.fmt(lc)}_zs{zs}_l{l}_noise0'
    eps = np.fromfile(f'{runs}/fields/{tag}/eps_{ft}_z{z}.f32', '<f4').reshape(N, N, N).astype(np.float64)
    chi = np.fromfile(f'{runs}/fields/{tag}/chi_{ft}_z{z}.i8', np.int8).reshape(N, N, N).astype(np.float64) / 100
    flood = np.load(f'{runs}/cache/{tag}/dom_{ft}_A_z{float(z)}.npy')
    m, settled = cb.parts(eps, chi); dm, sgn, cm = m['dm'], m['sgn'], m['cm']
    # shift seeds exactly as the chance CSV that scored this landscape
    crow = next(r for r in csv.DictReader(open(f'{RES}/{chf}')) if int(r['lseed']) == l and float(r['z']) == float(z))
    mc = math.ceil(8 * float(lc) / (float(box) / N) - 1e-9)
    offs = cb.offsets(N, mc, 200, zlib.crc32(f"{crow['setting']},{l},{crow['z']}".encode()))
    site = dm & (mode > 0)
    pf, cf, sf = skill_on(site, settled, sgn, flood, offs)
    pm, cmo, sm = skill_on(site, settled, sgn, mode, offs)
    grown = mode.copy()
    for t in THR:
        fs.spread(grown, cm & (eps < t))
    if os.environ.get('KZ_SAVE_MODE'):  # FU24 item 1b: output only, the full-coverage mode label map
        sd = os.environ['KZ_SAVE_MODE']; os.makedirs(sd, exist_ok=True)
        np.save(f'{sd}/mode_{s}_l{l}_z{z}.npy', grown)
    pff, cff, sff = skill_on(dm, settled, sgn, flood, offs)   # site set dm: as chance_baseline.job
    pgm, cgm, sgm = skill_on(dm, settled, sgn, grown, offs)
    row = dict(setting=s, lseed=l, z=z, modes=len(vecs), thr=thr, deep_sites=int(dm.sum()), same_sites=int(site.sum()),
               same_settled=int((site & settled).sum()), cm_sites=int(cm.sum()),
               grown_cm_share=float((cm & (grown > 0)).sum() / max(cm.sum(), 1)),
               same_flood_purity=pf, same_flood_chance=cf, same_flood_skill=sf,
               same_mode_purity=pm, same_mode_chance=cmo, same_mode_skill=sm,
               full_flood_purity=pff, full_flood_chance=cff, full_flood_skill=sff, csv_flood_skill=float(crow['skill']),
               full_mode_purity=pgm, full_mode_chance=cgm, full_mode_skill=sgm, t_s=round(time.time() - t0))
    write(out, 'b', s, l, row)


def lam(Vof, a, X):
    w, X, res = ls.lowest(Vof(a), k=2, X0=X, tol=1e-6); return w[0], X


def growth(Vof, dd, a_lo, a_hi, lam_lo, dx2, X=None):
    """G = int sqrt(-lambda_0) d eta from a_lo to a_hi (physical units), PREDICTIONS_12 A; lam_lo = lambda_0 at a_lo
    (0 at a_c). Points: a_lo, density grids in (a_lo, a_hi), a_hi; midpoints where sqrt(-lambda) changes by > 1.5x."""
    bg = fs.Background()
    pts = [a_lo] + [a for a in dd.a if a_lo < a < a_hi] + [a_hi]
    L = {a_lo: lam_lo}; ns = 0
    for a in pts[1:]:
        L[a], X = lam(Vof, a, X); ns += 1
    q = lambda a: math.sqrt(max(0.0, -L[a]) / dx2)
    for _ in range(3):
        add = [0.5 * (p0 + p1) for p0, p1 in zip(pts, pts[1:])
               if min(q(p0), q(p1)) > 0 and max(q(p0), q(p1)) / min(q(p0), q(p1)) > 1.5]
        if not add:
            break
        for a in add:
            L[a], X = lam(Vof, a, X); ns += 1
        pts = sorted(set(pts) | set(add))
    G = 0.0
    for i, (p0, p1) in enumerate(zip(pts, pts[1:])):
        de = bg.deta(p0, p1)
        G += (2 / 3) * q(p1) * de if (i == 0 and L[p0] == 0.0) else 0.5 * (q(p0) + q(p1)) * de
    return G, ns, pts, L, X


def part_a(s, l, out):
    t0 = time.time()
    k = next(csv.DictReader(open(f'{RES}/r256k/k_{s}_l{l}.csv')))
    row = dict(setting=s, lseed=l, censored=k.get('censored'), onset_status=k.get('onset_status'))
    if k.get('onset_status') != 'ok':
        row.update(G=float('nan')); write(out, 'g', s, l, row); return
    st = r11.setup(s, l); dd, Vof = st[7], st[8]; lc = st[1]; dx2 = (lc / 2) ** 2
    a_c, a_m = float(k['a_c']), float(k['a_m'])
    G, ns, pts, L, _ = growth(Vof, dd, a_c, a_m, 0.0, dx2)
    row.update(a_c=a_c, a_m=a_m, G=G, solves=ns, points=len(pts), eta_span=fs.Background().deta(a_c, a_m),
               lambda0_am=L[a_m] / dx2, t_s=round(time.time() - t0))
    write(out, 'g', s, l, row)


def part_dg(s, l, out):
    """Delta G between the amp 1e-2 and amp 1e-8 condensation epochs (part D), on the amp 1e-2 run's density grids"""
    t0 = time.time(); lc = 1; dx2 = 0.25
    ep = {amp: next(r for r in csv.DictReader(open(f'{RES}/r256l/{s}_a{amp}/epochs.csv')) if int(r['lseed']) == l)
          for amp in ('1e-2', '1e-8')}
    row = {'setting': s, 'lseed': l, 'a_m_1e-2': ep['1e-2']['a_m'], 'a_m_1e-8': ep['1e-8']['a_m']}
    if not ep['1e-2']['a_m'] or not ep['1e-8']['a_m']:
        row.update(dG=float('nan')); write(out, 'dg', s, l, row); return
    _, _, rs, box, zs = r11.SET[s]
    tag = f'lc{lc}_rs{r11.fmt(rs)}_box{box}_l{l}'
    dd = fs.DensityDumps(f'{H}/pm256l/{s}_a1e-2/runs/dumps/{tag}', N); ast = 1 / 0.7
    Vof = lambda a: (a * a / 8.0) * dd.eps(a, ast, 30.0)
    a0, a1 = float(ep['1e-2']['a_m']), float(ep['1e-8']['a_m'])
    l0, X = lam(Vof, a0, None)
    G, ns, pts, L, _ = growth(Vof, dd, a0, a1, l0, dx2, X) if a1 > a0 else (0.0, 0, [a0], {a0: l0}, None)
    row.update(dG=G, ratio_to_ln1e6=G / math.log(1e6), lambda0_a0=l0 / dx2, solves=ns + 1, t_s=round(time.time() - t0))
    write(out, 'dg', s, l, row)


def part_a1(s, l, out):
    """exploratory E2: G from a_c to a_1 = first follow-up 10 saved epoch with any condensed site (r256j c_scan)"""
    t0 = time.time()
    k = next(csv.DictReader(open(f'{RES}/r256k/k_{s}_l{l}.csv')))
    sc = sorted((r for r in csv.DictReader(open(f'{RES}/r256l/E2_{s}_a1e-4/c_scan.csv')) if int(r['lseed']) == l), key=lambda r: float(r['a']))
    first = next((r for r in sc if float(r['cond_frac']) > 0), None)
    row = dict(setting=s, lseed=l, censored=k.get('censored'), a_c=k.get('a_c'), a_m=k.get('a_m'),
               a_1=first['a'] if first else '', cond_at_a1=first['cond_frac'] if first else '',
               first_scan_a=sc[0]['a'] if sc else '')
    if k.get('onset_status') != 'ok' or not first or first is sc[0]:
        row.update(G1=float('nan'), note='no onset' if k.get('onset_status') != 'ok' else 'a_1 is the first scanned epoch (censored)' if first else 'never condensed in scan')
        write(out, 'g2', s, l, row); return
    st = r11.setup(s, l); dd, Vof = st[7], st[8]; lc = st[1]; dx2 = (lc / 2) ** 2
    a_c, a_1 = float(k['a_c']), float(first['a'])
    if a_1 <= a_c:
        row.update(G1=0.0, note='a_1 <= a_c'); write(out, 'g2', s, l, row); return
    G, ns, pts, L, _ = growth(Vof, dd, a_c, a_1, 0.0, dx2)
    row.update(G1=G, solves=ns, lambda0_a1=L[a_1] / dx2, note='', t_s=round(time.time() - t0))
    write(out, 'g2', s, l, row)


def unstable_volume(eps, a):
    """E4: share of all sites in deep pieces (eps < -0.1) whose Dirichlet problem has a negative lowest eigenvalue"""
    import scipy.sparse as sp, scipy.sparse.linalg as sla, scipy.ndimage as ndi
    from common import label_periodic
    V = (a * a / 8.0) * eps; n = V.shape[0]
    lab, k = label_periodic(eps < -0.1)
    sz = np.bincount(lab.ravel()); order = np.argsort(lab.ravel(), kind='stable'); starts = np.concatenate([[0], np.cumsum(sz)])
    flatV = V.ravel(); vol = 0; nun = 0; big = 0; bigvol = 0
    depth = ndi.minimum(V, lab, np.arange(1, k + 1))
    for c in range(1, k + 1):
        m = int(sz[c])
        if m < 2 or depth[c - 1] >= 0:
            continue
        idx = order[starts[c]:starts[c + 1]]
        if m == 2:  # quick exact: 2x2
            w0 = np.linalg.eigvalsh(np.array([[6 + flatV[idx[0]], -1.0], [-1.0, 6 + flatV[idx[1]]]]))[0]
            if w0 < 0:
                vol += m; nun += 1
            continue
        coords = np.array(np.unravel_index(idx, V.shape)).T
        rows, cols = [], []
        for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
            nb = np.ravel_multi_index(((coords + np.array(d)) % n).T, V.shape)
            j = np.minimum(np.searchsorted(idx, nb), m - 1); ok = idx[j] == nb
            rows.append(np.flatnonzero(ok)); cols.append(j[ok])
        rows, cols = np.concatenate(rows), np.concatenate(cols)
        Hm = sp.coo_matrix((-np.ones(rows.size), (rows, cols)), shape=(m, m))
        Hm = (Hm + Hm.T + sp.diags(6.0 + flatV[idx])).tocsr()
        if m <= 400:
            w0 = np.linalg.eigvalsh(Hm.toarray())[0]
        elif m <= 200_000:
            w0 = sla.eigsh(Hm, k=1, which='SA', tol=1e-8)[0][0]
        else:
            big += 1; bigvol += m
            x = -flatV[idx].clip(max=0) + 1e-3
            w, X = sla.lobpcg(Hm, x.reshape(-1, 1), M=sp.diags(1.0 / (6.0 + flatV[idx].clip(min=-5.9))), largest=False, tol=1e-6, maxiter=300)
            v = X[:, 0]; w0 = float(v @ (Hm @ v) / (v @ v))  # Rayleigh quotient: < 0 certifies instability
        if w0 < 0:
            vol += m; nun += 1
    return vol / V.size, nun, big, bigvol / V.size


def part_u(s, l, out):
    """E4: U(a) against the condensed fraction at saved epochs around a_m (E1 amp 1e-4 runs for C/P2a, E2 for P1/P3)"""
    t0 = time.time(); _, lc, rs, box, zs = r11.SET[s]
    src = 'E1' if s in ('C', 'P2a') else 'E2'
    runs = f'{H}/pm256l/{src}_{s}_a1e-4/runs'; tag = f'lc{r11.fmt(lc)}_rs{r11.fmt(rs)}_box{box}_l{l}'
    ft = f'n256_box{box}_lc{r11.fmt(lc)}_zs{zs}_l{l}_noise0'
    sc = sorted((r for r in csv.DictReader(open(f'{RES}/r256l/{src}_{s}_a1e-4/c_scan.csv')) if int(r['lseed']) == l), key=lambda r: float(r['a']))
    im = next((i for i, r in enumerate(sc) if float(r['cond_frac']) > 0.01), len(sc) - 1)
    sel = sc[max(0, im - 6): im + 3]
    rows = []
    for r in sel:
        z = '0' if float(r['z']) == 0 else f"{float(r['z']):g}"
        eps = np.fromfile(f'{runs}/fields/{tag}/eps_{ft}_z{z}.f32', '<f4').reshape(N, N, N).astype(np.float64)
        U, nun, big, bigvol = unstable_volume(eps, float(r['a']))
        rows.append(dict(setting=s, lseed=l, source=src, a=float(r['a']), z=z, cond_frac=float(r['cond_frac']),
                         U=U, unstable_pieces=nun, big_pieces=big, big_vol=bigvol, a_m=float(sc[im]['a']),
                         first_scan_a=float(sc[0]['a'])))
        print(rows[-1], flush=True)
    with open(f'{out}/u_{s}_l{l}.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)
    print('t', round(time.time() - t0), flush=True)


if __name__ == '__main__':
    cmd, s, l, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
    os.makedirs(out, exist_ok=True)
    {'B': part_b, 'A': part_a, 'Dg': part_dg, 'A1': part_a1, 'U': part_u}[cmd](s, l, out)
