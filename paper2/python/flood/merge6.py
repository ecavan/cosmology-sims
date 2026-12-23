"""merge6.py: random-sign merge of predicted domains and the wall area implied by the predicted map (run 6, B).

1. Merge (as results/figures/merged_domains.py): predicted domains (flood labels, >= 8 sites) are adjacent if a
   lattice link joins them. Each gets an independent random sign; same-sign neighbours merge. Per draw: largest
   merged domain's share of the predicted volume, share of the largest two, volume-weighted size sum(V^2)/sum(V) as
   an equivalent diameter (6 V / pi)^(1/3), number of merged domains with diameter >= 20 (Mpc/h for symm, lattice
   units for the toy). Mean and SD over draws.
2. Wall area from the map, inside the condensed region: B = links joining two different predicted domains;
   W = measured sign-change links (wall_links_condensed). Ratios W / (0.5 B) and W / (q B), q = measured share of
   adjacent predicted-domain pairs with opposite majority sign (majority over the condensed sites of each domain,
   pairs where both domains have >= 8 condensed sites). Also the share of B that carries a measured wall.

    python3 merge6.py symm --eps E.f32 --chi C.i8 --n N --box B --dom DOM.npy --label L --out OUT.csv
    python3 merge6.py toy OUT.csv FLOOD_CACHE FIELD_ROOT...   (tau_Q 1024, hold 1600, n192; every noise draw)
"""
import csv, glob, hashlib, os, pickle, re, sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

DRAWS = 200


def edges_of(dom, minsize=8):
    """compact labels of predicted domains >= minsize, their volumes (sites) and unique adjacent pairs"""
    size = np.bincount(dom.ravel())
    keep = np.flatnonzero(size >= minsize); keep = keep[keep > 0]
    idx = -np.ones(size.size, np.int64); idx[keep] = np.arange(keep.size)
    pa, pb = [], []
    for ax in range(3):
        a, b = dom, np.roll(dom, -1, ax)
        m = (a != b) & (idx[a] >= 0) & (idx[b] >= 0)
        pa.append(idx[a[m]]); pb.append(idx[b[m]])
    pa, pb = np.concatenate(pa), np.concatenate(pb)
    e = np.unique(np.stack([np.minimum(pa, pb), np.maximum(pa, pb)], 1), axis=0) if pa.size else np.zeros((0, 2), int)
    return idx, size[keep], e


def merge_draw(vol, e, signs):
    """merged volumes for one sign assignment"""
    k = vol.size
    same = signs[e[:, 0]] == signs[e[:, 1]] if len(e) else np.zeros(0, bool)
    g = coo_matrix((np.ones(int(same.sum())), (e[same, 0], e[same, 1])), shape=(k, k))
    _, comp = connected_components(g, directed=False)
    return np.bincount(comp, weights=vol)


def merge_stats(dom, dx, draws=DRAWS, seed=0):
    _, vol, e = edges_of(dom)
    vol = vol * dx ** 3
    if vol.size == 0:
        return dict(n_pred=0, n_edges=0)
    rng = np.random.default_rng(seed); tot = vol.sum(); out = []
    for _ in range(draws):
        mv = np.sort(merge_draw(vol, e, rng.integers(0, 2, vol.size)))[::-1]
        d = (6 * mv / np.pi) ** (1 / 3)
        out.append((mv[0] / tot, mv[:2].sum() / tot, (6 * (mv ** 2).sum() / mv.sum() / np.pi) ** (1 / 3),
                    int((d >= 20).sum()), mv.size))
    a = np.array(out, float)
    r = dict(n_pred=int(vol.size), n_edges=int(len(e)))
    for j, k in enumerate(('m_top1', 'm_top2', 'm_vw_deq', 'm_n_ge20', 'm_n')):
        r[k] = float(a[:, j].mean()); r[k + '_sd'] = float(a[:, j].std())
    return r


def wall_stats(dom, cm, sgn):
    """B, W, the share of B carrying a wall, and q (opposite majority sign of adjacent predicted domains)"""
    B = Bw = W = 0
    for ax in range(3):
        nb = np.roll(dom, -1, ax); both = cm & np.roll(cm, -1, ax)
        flip = sgn != np.roll(sgn, -1, ax)
        bl = both & (dom > 0) & (nb > 0) & (dom != nb)
        B += int(bl.sum()); Bw += int((bl & flip).sum()); W += int((both & flip).sum())
    nd = int(dom.max()) + 1
    c = cm & (dom > 0)
    pos = np.bincount(dom[c], weights=sgn[c].astype(float), minlength=nd); tot = np.bincount(dom[c], minlength=nd)
    maj = pos * 2 >= tot; ok = tot >= 8
    idx, _, e = edges_of(np.where(cm, dom, 0))
    inv = np.flatnonzero(idx >= 0)  # compact -> original label
    if len(e):
        A, Bn = inv[e[:, 0]], inv[e[:, 1]]; sel = ok[A] & ok[Bn]
        q = float((maj[A] != maj[Bn])[sel].mean()) if sel.any() else float('nan')
    else:
        q = float('nan')
    return dict(B=B, W=W, B_wall_share=Bw / B if B else float('nan'), q=q,
                W_over_halfB=W / (0.5 * B) if B else float('nan'),
                W_over_qB=W / (q * B) if B and q > 0 else float('nan'))


def append(out, row):
    new = not os.path.exists(out)
    with open(out, 'a', newline='') as f:
        w = csv.DictWriter(f, list(row))
        if new:
            w.writeheader()
        w.writerow(row)
    print(row, flush=True)


def main_symm(argv):
    import argparse
    import flood_symm as fs
    p = argparse.ArgumentParser()
    for k, t in [('eps', str), ('chi', str), ('n', int), ('box', float), ('dom', str), ('label', str), ('out', str)]:
        p.add_argument('--' + k, type=t)
    o = p.parse_args(argv)
    n = o.n
    chi = np.fromfile(o.chi, dtype=np.int8).reshape(n, n, n).astype(np.float64) / 100
    eps = np.fromfile(o.eps, dtype='<f4').reshape(n, n, n).astype(np.float64)
    m = fs.measured(eps, chi); dom = np.load(o.dom).astype(np.int64)
    append(o.out, dict(model='symm', label=o.label, **merge_stats(dom, o.box / n), **wall_stats(dom, m['cm'], m['sgn'])))


def main_toy(argv):
    from common import measure
    import domvol
    out, cache, roots = argv[0], argv[1], argv[2:]
    N = 192; LAND = {"aec063eb": 1, "c2bfd794": 2, "08bb645b": 3}
    done = {r['label'] for r in csv.DictReader(open(out))} if os.path.exists(out) else set()
    floods = {}
    for root in roots:
        for d in sorted(glob.glob(root + '/*/')):
            gfs = glob.glob(d + 'g_n192_ell8_*.f32')
            if not gfs:
                continue
            h = hashlib.md5(open(gfs[0], 'rb').read()).hexdigest()[:8]
            if h not in LAND:
                continue
            g = None
            for pf in sorted(glob.glob(d + 'phi_n192_ell8_*_tq1024*_h1600.i8')):
                c, noise = re.search(r'_c(-?[0-9.]+)_tq1024(?:_noise(\d+))?_h1600', pf).groups()
                cf = float(c); label = f'toy_l{LAND[h]}_c{cf:g}_noise{noise or 0}'
                if label in done or cf not in (-1.5, -1.0, -0.5):
                    continue
                if g is None:
                    g = np.fromfile(gfs[0], dtype='<f4').reshape(N, N, N).astype(np.float64)
                if (h, cf) not in floods:
                    floods[(h, cf)] = pickle.load(open(f'{cache}/flood_{h}_c{cf}.pkl', 'rb')).astype(np.int64)
                dom = floods[(h, cf)]
                phi = np.fromfile(pf, dtype=np.int8).reshape(N, N, N).astype(np.float64) / 100
                m = measure(g, phi, cf)
                ms_ = domvol.stats(domvol.measured_labels(m['cm'], phi), m['cm'], m['sgn'], 1.0)  # measured, as step 3
                meas = {f'meas_{k}': v for k, v in ms_.items() if k in ('n_dom', 'top1', 'top2', 'vw_deq', 'n_ge20')}
                append(out, dict(model='toy', label=label, **merge_stats(dom, 1.0), **wall_stats(dom, m['cm'], m['sgn']),
                                 **meas))
                done.add(label)


if __name__ == '__main__':
    {'symm': main_symm, 'toy': main_toy}[sys.argv[1]](sys.argv[2:])
