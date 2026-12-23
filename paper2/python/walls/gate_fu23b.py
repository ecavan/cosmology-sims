# Redacted copy: machine names, IP addresses and home paths replaced (2 lines). sha256 of the original: 63650516aba21b1b4d5aac7be9c4d2c6f870a46035bd3318e19d3f59e13bbaba
"""Follow-up 23b gates B1 and B2 (PREDICTIONS_23b.md, "Gates B1, B2 and item 2"). The solver is not changed.

    gate_fu23b.py B1 OUT              torus cases x seeds 0, 1, 2 -> OUT/b1.csv
    gate_fu23b.py B2 SETTING SEED OUT [WORKERS]   real landscape (X3 runs in ~/runs_p2/pm256s/x3) -> OUT/b2_<setting>_l<seed>.csv

"The production call" for one component = the eigen lines of run11.local_counts (FU23 code in ~/runs_p2/pm256z/repo: v0 =
default_rng(0).standard_normal(m), eigsh 'SA' tol 1e-10, k = 1 then 4, 16, 64, ... capped at 512 and at need, dense eigh
for m <= 400), with need = 4001 (part B's cap 4000 + 1). prod_count() below is those lines verbatim; a consistency check
sums prod_count over the components in local_counts' order with its cap and compares with local_counts' own N_D.
"""
import csv, os, sys
import numpy as np
import scipy.sparse as sp, scipy.sparse.linalg as sla
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run11 as r11  # noqa: E402
import test_fu23_lattice as t  # noqa: E402

CAP = 4000


def prod_count(Hm, m, need, v0seed=0, double=False):
    """run11.local_counts' per-component count (double=False), or the same call with k and ncv doubled (B2 (b))."""
    if m <= 400 and not double:
        w = np.linalg.eigh(Hm.toarray())[0]
        return int((w < 0).sum()), float(w.min())
    v0 = np.random.default_rng(v0seed).standard_normal(m)
    kx = 2 if double else 1
    nc = (lambda k: min(m, 2 * max(2 * (k // kx) + 1, 20))) if double else (lambda k: None)
    w, U = sla.eigsh(Hm, k=1 * kx, which='SA', tol=1e-10, v0=v0, ncv=nc(1 * kx))
    if w[0] < 0 and m > 3:
        kk = min(m - 2, 4 * kx)
        while True:
            w, U = sla.eigsh(Hm, k=kk, which='SA', tol=1e-10, v0=v0, ncv=nc(kk))
            if w.max() >= 0 or kk >= min(m - 2, need * kx, 512 * kx):
                break
            kk = min(m - 2, need * kx, 4 * kk, 512 * kx)
    return int((w < 0).sum()), float(w.min())


def components(V, a, f, thr_eps=(-0.5, -0.6, -0.7, -0.8, -0.9), margin=1, maxcomp=200_000):
    """run11.local_counts' components and matrices, in its order (deepest first): yields (m, Hm)."""
    from common import label_periodic, dilate_periodic
    import scipy.ndimage as ndi
    n = V.shape[0]; eps = V / (a * a * f)
    for thr in thr_eps:
        lab, k = label_periodic(dilate_periodic(eps < thr, margin))
        sz = np.bincount(lab.ravel())
        if k == 0 or sz[1:].max() <= maxcomp:
            break
    else:
        return thr, []
    order = np.argsort(lab.ravel(), kind='stable'); starts = np.concatenate([[0], np.cumsum(sz)])
    flatV = V.ravel(); out = []
    shifts = [np.array(d) for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
    depth = ndi.minimum(V, lab, np.arange(1, k + 1))
    for c in np.argsort(depth) + 1:
        idx = order[starts[c]:starts[c + 1]]; m = idx.size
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
        out.append((m, (Hm + Hm.T + sp.diags(6.0 + flatV[idx])).tocsr()))
    return thr, out


def b1(out):
    os.makedirs(out, exist_ok=True); rows = []
    for name, (box, lc, a) in t.CASES.items():
        f = r11.lattice_f(box, lc)
        for seed in (0, 1, 2):
            eps = -0.9 + 0.05 * np.random.default_rng(seed).standard_normal((t.n,) * 3)
            V = (a * a * f) * eps
            nd, thr, vecs = r11.local_counts(V, a, cap=CAP, f=f)
            thr2, comps = components(V, a, f)
            one = len(comps) == 1 and comps[0][0] == t.n ** 3
            wd = np.linalg.eigvalsh(comps[0][1].toarray()) if one else np.array([np.nan])
            dense = int((wd < 0).sum()); lam_d = float(wd.min()); lam_p = min(w for w, _, _ in vecs) if vecs else float('nan')
            m1 = one and nd == dense; m2 = one and abs(lam_p - lam_d) <= 1e-8 * abs(lam_d)
            rows.append(dict(case=name, seed=seed, eps_min=float(eps.min()), eps_max=float(eps.max()), thr=thr,
                             one_component=one, nd=nd, dense=dense, lam_prod=lam_p, lam_dense=lam_d,
                             mark_count=m1, mark_lowest=m2))
            print(rows[-1], flush=True)
    with open(f'{out}/b1.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); w.writerows(rows)
    ok = all(r['mark_count'] and r['mark_lowest'] for r in rows)
    print('B1', 'PASS' if ok else 'FAIL'); return ok


def _job(arg):
    i, m, Hm, s = arg
    if m <= 5000:
        p, _ = prod_count(Hm, m, CAP + 1)
        wd = np.linalg.eigvalsh(Hm.toarray())
        return dict(comp=i, m=m, part='a', prod=p, check=int((wd < 0).sum()), check_seed='dense')
    p, _ = prod_count(Hm, m, CAP + 1)
    return [dict(comp=i, m=m, part='b', prod=p, check=prod_count(Hm, m, CAP + 1, v0seed=sd, double=True)[0],
                 check_seed=sd) for sd in (0, 1, 2)]


def b2(s, l, out, workers=6):
    from multiprocessing import Pool
    os.makedirs(out, exist_ok=True)
    X3 = {'A': ('/pm256s/x3/A/runs', 2, 2, 256, '-0.117'), 'L': ('/pm256s/x3/L/runs', 4, 4, 512, '-0.2')}
    runs, lc, rs, box, z = X3[s]
    r11.SET[s] = (os.path.expanduser('~') + runs, lc, rs, box, '-0.3')
    st = r11.setup(s, l); a = round(1 / (1 + float(z)), 6); V = st[-1](a); f = r11.lattice_f(box, lc)
    nd_lc, thr_lc, _ = r11.local_counts(V, a, cap=CAP, f=f)          # the production call, as part B
    thr, comps = components(V, a, f)
    # consistency: production counts summed in local_counts' order with its cap reproduce its N_D
    tot = 0
    for m, Hm in comps:
        if tot >= CAP:
            break
        tot += prod_count(Hm, m, CAP - tot + 1)[0]
    with Pool(workers) as pool:
        res = pool.map(_job, [(i, m, Hm, None) for i, (m, Hm) in enumerate(comps)], chunksize=1)
    rows = []
    for r in res:
        rows += r if isinstance(r, list) else [r]
    with open(f'{out}/b2_{s}_l{l}.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); w.writerows(rows)
    a_rows = [r for r in rows if r['part'] == 'a']; b_rows = [r for r in rows if r['part'] == 'b']
    bad_a = [r for r in a_rows if r['prod'] != r['check']]; bad_b = [r for r in b_rows if r['prod'] != r['check']]
    summ = dict(setting=s, lseed=l, z=z, thr=thr, thr_local_counts=thr_lc, components=len(comps),
                comps_a=len(a_rows), comps_b=len(b_rows) // 3, nd_total_a=sum(r['prod'] for r in a_rows),
                nd_dense_a=sum(r['check'] for r in a_rows),
                nd_total_b=sum(r['prod'] for r in b_rows) // 3 if b_rows else 0,
                nd_local_counts=nd_lc, nd_consistency=min(tot, CAP), consistent=min(tot, CAP) == nd_lc,
                mismatch_a=len(bad_a), mismatch_b=len(bad_b),
                mismatch_detail=';'.join(f"c{r['comp']}(m{r['m']},{r['part']},{r['check_seed']}):{r['prod']}vs{r['check']}"
                                         for r in bad_a + bad_b)[:2000])
    with open(f'{out}/b2_{s}_l{l}_summary.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, list(summ)); w.writeheader(); w.writerow(summ)
    print(summ, flush=True)
    ok = not bad_a and not bad_b and summ['consistent']
    print('B2', s, l, 'PASS' if ok else 'FAIL'); return ok


if __name__ == '__main__':
    if sys.argv[1] == 'B1':
        sys.exit(0 if b1(sys.argv[2]) else 1)
    sys.exit(0 if b2(sys.argv[2], int(sys.argv[3]), sys.argv[4], int(sys.argv[5]) if len(sys.argv) > 5 else 6) else 1)
