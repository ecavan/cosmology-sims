"""Follow-up 11 (PREDICTIONS_11.md) per landscape: measured condensation epoch, onset a_c by bisection over the density
grids, N_u and v90 at a_m.
    run11.py test3                     test 3 (32^3 crop of C seed 4 at a_m, LOBPCG vs shift-invert)
    run11.py time                      time one lambda_0 solve and one N_u solve on C seed 4
    run11.py one SETTING SEED OUTDIR   one landscape -> OUTDIR/k_SETTING_lSEED.csv
"""
import csv, glob, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'flood'))
import flood_symm as fs  # noqa: E402
import cond_scan as cs  # noqa: E402
import linstab as ls  # noqa: E402

H = os.path.expanduser('~')
SET = {'S': (f'{H}/pm256f/runs', 0.5, 0.5, 64, '-0.3'), 'C': (f'{H}/pm256e/runs', 1, 1, 128, '-0.3'),
       'A': (f'{H}/pm256e/runs', 2, 2, 256, '-0.3'), 'L': (f'{H}/pm256f/runs', 4, 4, 512, '-0.3'),
       'P2a': (f'{H}/pm256i/P2a/runs', 1, 2, 128, '-0.3'), 'P2b': (f'{H}/pm256j/P2b/runs', 2, 1, 256, '-0.3'),
       'P1a': (f'{H}/pm256j/P1a/runs', 1, 1, 128, '0.5'), 'P1b': (f'{H}/pm256j/P1b/runs', 1, 1, 128, '1.5'),
       'P3a': (f'{H}/pm256j/P3a/runs', 2, 2, 256, '0.5'), 'P3b': (f'{H}/pm256j/P3b/runs', 2, 2, 256, '1.5')}
fmt = lambda v: f'{v:g}'
N = 256


def lattice_f(box, lc):
    """dx^2 mu^2 with mu^2 = 1/(2 L_C^2), dx = box/N (FU22); exactly 0.125 when dx = L_C/2"""
    return (float(box) / N / float(lc)) ** 2 / 2


def setup(s, l):
    runs, lc, rs, box, zs = SET[s]
    tag = f'lc{fmt(lc)}_rs{fmt(rs)}_box{box}_l{l}'
    zl = sorted({float(p.split('_z')[-1][:-3]) for p in glob.glob(f'{runs}/fields/{tag}/chi_*.i8')}, reverse=True)
    dd = fs.DensityDumps(f'{runs}/dumps/{tag}', N)
    ast = 1 / (1 + float(zs))
    f = lattice_f(box, lc)  # dx^2 mu^2 = (dx/L_C)^2 / 2; 1/8 at dx = L_C/2 (every setting before FU22)
    Vof = lambda a: (a * a * f) * dd.eps(a, ast, 30.0)
    return runs, lc, rs, box, zs, tag, zl, dd, Vof


def zstr(z):
    return '0' if z == 0 else f'{z:g}'


def condensation(s, l):
    runs, lc, rs, box, zs, tag, zl, dd, Vof = setup(s, l)
    prev = None
    for z in zl:  # increasing a
        r = cs.job((runs, fmt(lc), fmt(rs), box, zs, l, zstr(z)))
        if r['cond_frac'] > 0.01:
            return r, prev
        prev = r
    return None, prev


def lam0(V, X0=None, k=2):
    w, X, res = ls.lowest(V, k=k, X0=X0, tol=1e-6)
    return w[0], X


def onset(Vof, dd, a_m):
    """a_c by bisection over the grids then 6 bisections in a; returns (a_c, status, n_solves)"""
    A = [a for a in dd.a[:-1]] + [dd.a[-1] * (1 - 1e-9)]  # the last grid is evaluated just inside its bracket
    ns = [0]; X = [None]
    def f(a):
        ns[0] += 1; w, X[0] = lam0(Vof(a), X[0]); return w
    hi = min(int(np.searchsorted(A, a_m, side='left')), len(A) - 1)
    if f(A[0]) < 0:
        return A[0], 'before data', ns[0]
    if f(A[hi]) >= 0:
        lo = hi
        while hi < len(A) - 1:  # later grids: doubling then bisection
            hi = min(len(A) - 1, lo + 2 * max(1, hi - lo))
            if f(A[hi]) < 0:
                break
            lo = hi
        else:
            return float('nan'), 'no onset', ns[0]
    else:
        lo = 0
    while hi - lo > 1:
        mid = (lo + hi) // 2
        lo, hi = (mid, hi) if f(A[mid]) >= 0 else (lo, mid)
    a0, a1 = A[lo], A[hi]
    for _ in range(6):
        am = 0.5 * (a0 + a1)
        a0, a1 = (am, a1) if f(am) >= 0 else (a0, am)
    return 0.5 * (a0 + a1), 'ok', ns[0]


def local_counts(V, a, thr_eps=(-0.5, -0.6, -0.7, -0.8, -0.9), margin=1, maxcomp=200_000, cap=64, f=0.125):
    """Certified lower bound N_D <= N_u: H restricted (Dirichlet) to the connected components of
    dilate({eps < thr}, margin) is block diagonal (distinct components are not face-adjacent), and restriction to a
    subspace raises every eigenvalue (min-max), so the sum of the components' negative eigenvalue counts is <= N_u.
    thr: the first of thr_eps whose largest component has <= maxcomp sites. Returns (N_D capped, thr, vectors)."""
    import scipy.sparse as sp, scipy.sparse.linalg as sla
    from common import label_periodic, dilate_periodic
    n = V.shape[0]; eps = V / (a * a * f)
    for thr in thr_eps:
        lab, k = label_periodic(dilate_periodic(eps < thr, margin))
        sz = np.bincount(lab.ravel())
        if k == 0 or sz[1:].max() <= maxcomp:
            break
    else:
        return None, thr, []
    order = np.argsort(lab.ravel(), kind='stable'); starts = np.concatenate([[0], np.cumsum(sz)])
    import scipy.ndimage as ndi
    flatV = V.ravel(); nd = 0; vecs = []
    shifts = [np.array(d) for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
    depth = ndi.minimum(V, lab, np.arange(1, k + 1))
    for c in np.argsort(depth) + 1:  # deepest first; stop at the cap
        if nd >= cap:
            break
        idx = order[starts[c]:starts[c + 1]]; m = idx.size  # ascending flat indices
        if m < 2:
            continue
        coords = np.array(np.unravel_index(idx, V.shape)).T
        rows, cols = [], []
        for d in shifts:
            nb = np.ravel_multi_index(((coords + d) % n).T, V.shape)
            j = np.minimum(np.searchsorted(idx, nb), m - 1); ok = idx[j] == nb
            rows.append(np.flatnonzero(ok)); cols.append(j[ok])
        rows, cols = np.concatenate(rows), np.concatenate(cols)
        Hm = sp.coo_matrix((-np.ones(rows.size), (rows, cols)), shape=(m, m))
        Hm = (Hm + Hm.T + sp.diags(6.0 + flatV[idx])).tocsr()
        need = cap - nd + 1  # an exact count up to the cap
        if m <= 400:
            w, U = np.linalg.eigh(Hm.toarray())
        else:
            v0 = np.random.default_rng(0).standard_normal(m)  # FU23: fixed start vector (ARPACK's own is random)
            w, U = sla.eigsh(Hm, k=1, which='SA', tol=1e-10, v0=v0)
            if w[0] < 0 and m > 3:
                kk = min(m - 2, 4)
                while True:
                    w, U = sla.eigsh(Hm, k=kk, which='SA', tol=1e-10, v0=v0)
                    if w.max() >= 0 or kk >= min(m - 2, need):
                        break
                    kk = min(m - 2, need, 4 * kk)
        neg = np.flatnonzero(w < 0)
        nd += neg.size
        for j in neg:
            vecs.append((float(w[j]), idx, U[:, j].copy()))
    vecs.sort(key=lambda t: t[0])
    return min(nd, cap), thr, vecs


def unstable(V, a):
    """N_u: certified lower bound N_D from local Dirichlet problems; if N_D >= 64 then N_u >= 64. Otherwise a global
    block LOBPCG (block N_D + 8, at most 72) started from the local eigenvectors, counting negatives among the lowest 64."""
    nd, thr, vecs = local_counts(V, a)
    if nd is not None and nd >= 64:
        return dict(N_u=64, N_u_capped=True, N_D=nd, thr=thr, method='certified >= 64 (local Dirichlet)')
    k = min(72, (nd or 0) + 8)
    X0 = None
    if vecs:
        X0 = np.zeros((V.size, min(k, len(vecs))))
        for i, (_, idx, u) in enumerate(vecs[:k]):
            X0[idx, i] = u
    w, X, res = ls.lowest(V, k=k, X0=X0, tol=1e-6, maxiter=200)
    m = min(k, 64); nneg = int((w[:m] < 0).sum())
    return dict(N_u=max(nneg, nd or 0), N_u_capped=nneg >= 64, N_D=nd, thr=thr, method=f'global LOBPCG block {k}',
                lobpcg_negative=nneg, max_res=float(res[:m].max()))


def one(s, l, out):
    t0 = time.time()
    runs, lc, rs, box, zs, tag, zl, dd, Vof = setup(s, l)
    cr, rp = condensation(s, l)
    row = dict(setting=s, lseed=l, lc=lc, rs=rs, box=box, zstar=zs)
    if cr is None:
        row.update(status_m='never condensed in saved epochs')
    else:
        a_m = cr['a']; d = a_m - rp['a'] if rp else float('nan')
        row.update(z_m=cr['z'], a_m=a_m, spacing=d, censored=rp is None, broken_frac=cr['broken_frac'],
                   cond_frac=cr['cond_frac'], delta_rms=cr['delta_rms'], eps_min=cr['eps_min'])
        a_c, st, ns = onset(Vof, dd, a_m)
        row.update(a_c=a_c, onset_status=st, lag=(a_m - a_c) / d if rp and st == 'ok' else float('nan'), onset_solves=ns)
        t1 = time.time()
        V = Vof(a_m); w, X, res = ls.lowest(V, k=2, tol=1e-6)
        dx2 = (lc / 2) ** 2
        row.update(lambda0=w[0] / dx2, lambda0_lat=w[0], v90=ls.v90(X[:, 0]), res0=float(res[0]))
        nd, thr, _ = local_counts(V, a_m)
        row.update(N_D=nd, N_D_thr=thr, N_u_ge64_certified=nd is not None and nd >= 64, t_am_s=round(time.time() - t1))
    row['t_total_s'] = round(time.time() - t0)
    with open(f'{out}/k_{s}_l{l}.csv', 'w', newline='') as f:
        wr = csv.DictWriter(f, list(row)); wr.writeheader(); wr.writerow(row)
    print(row, flush=True)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'test3':
        import scipy.sparse as sp, scipy.sparse.linalg as sla
        cr, rp = condensation('C', 4)
        runs, lc, rs, box, zs, tag, zl, dd, Vof = setup('C', 4)
        V = Vof(cr['a'])
        i, j, k = np.unravel_index(np.argmin(V), V.shape)  # crop around the deepest site
        c = [np.arange(x - 16, x + 16) % N for x in (i, j, k)]
        Vc = np.ascontiguousarray(V[np.ix_(*c)]); n = 32
        w, X, res = ls.lowest(Vc, k=16, tol=1e-9, maxiter=2000)
        I = sp.identity(n)
        D = sp.diags([2 * np.ones(n), -np.ones(n - 1), -np.ones(n - 1)], [0, 1, -1], format='lil'); D[0, n - 1] = -1; D[n - 1, 0] = -1
        D = D.tocsr()
        Hs = (sp.kron(sp.kron(D, I), I) + sp.kron(sp.kron(I, D), I) + sp.kron(sp.kron(I, I), D) + sp.diags(Vc.ravel())).tocsc()
        ws = np.sort(sla.eigsh(Hs, k=16, sigma=float(Vc.min()) - 1.0, which='LM', tol=1e-12)[0])
        dx2 = (lc / 2) ** 2
        diff = np.abs(w - ws).max() / dx2
        print(f'test 3: C seed 4 at a_m = {cr["a"]}, 32^3 crop around the deepest site: lowest 16 (physical units)')
        print('  LOBPCG      ', np.round(w / dx2, 9).tolist())
        print('  shift-invert', np.round(ws / dx2, 9).tolist())
        print(f'  max |diff| = {diff:.2e} (required < 1e-6); negative: {(w < 0).sum()} vs {(ws < 0).sum()}')
        assert diff < 1e-6
    elif cmd == 'time':
        cr, rp = condensation('C', 4)
        runs, lc, rs, box, zs, tag, zl, dd, Vof = setup('C', 4)
        print('a_m', cr['a'], 'prev', rp and rp['a'], 'grids', len(dd.a), flush=True)
        V = Vof(cr['a'])
        t = time.time(); w, X = lam0(V); print(f'lambda_0 solve (k=2, cold): {time.time() - t:.1f} s, w {w}', flush=True)
        V2 = Vof(cr['a'] * 0.98)
        t = time.time(); w2, X = lam0(V2, X); print(f'lambda_0 solve (k=2, warm): {time.time() - t:.1f} s, w {w2}', flush=True)
        for k in (8, 24, 72):
            t = time.time(); w, X, res = ls.lowest(V, k=k, tol=1e-6)
            print(f'block {k}: {time.time() - t:.1f} s, negative {(w < 0).sum()}, max res {res.max():.1e}', flush=True)
    elif cmd == 'one':
        one(sys.argv[2], int(sys.argv[3]), sys.argv[4])
    elif cmd == 'nu':  # phase 2: global N_u at a_m (from the phase-1 row), warm-started from the local eigenvectors
        s, l, out = sys.argv[2], int(sys.argv[3]), sys.argv[4]
        r = next(csv.DictReader(open(f'{out}/k_{s}_l{l}.csv')))
        t0 = time.time(); V = setup(s, l)[-1](float(r['a_m']))
        u = unstable(V, float(r['a_m'])); u.update(setting=s, lseed=l, t_nu_s=round(time.time() - t0))
        with open(f'{out}/nu_{s}_l{l}.csv', 'w', newline='') as f:
            wr = csv.DictWriter(f, list(u)); wr.writeheader(); wr.writerow(u)
        print(u, flush=True)
