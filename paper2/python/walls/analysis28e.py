"""FU28 Part E (PREDICTIONS_28.md; exploratory, no readings): blocks of identical 32-run sign vectors on the FU27 kept data.
    analysis28e.py SETTING SEED OUT     -> OUT/e28_<s>_l<seed>.json
(a) block count and largest-1/3/10 shares; (b) flood, mode, B1, B2 vs the blocks: ARI, chance (200 offsets, undefined
offsets left out and counted), ARI skill, purity skill, number of labels; (c) single-linkage merge at <= 1 differing run.
"""
import csv, json, math, os, sys, zlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis27 as a27  # noqa: E402
import chance_baseline as cb  # noqa: E402
import score24 as s24  # noqa: E402

H = os.path.expanduser('~'); N = 256; K = 32
RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'results', 'pm_recipe')


def blocks(V):
    """V: (n_sites, 32) int8 sign vectors -> block label per site (0..nb-1), counts, distinct vectors"""
    V = np.ascontiguousarray(V); key = V.view(np.dtype((np.void, V.shape[1]))).ravel()
    _, first, inv, cnt = np.unique(key, return_index=True, return_inverse=True, return_counts=True)
    return inv.ravel(), cnt, V[first]


def merge_single_linkage(U):
    """connected components of distinct vectors linked when they differ in <= 1 entry"""
    nv, L = U.shape; lab = np.arange(nv)
    groups = []
    for r in range(L):
        W = U.copy(); W[:, r] = 9
        key = np.ascontiguousarray(W).view(np.dtype((np.void, L))).ravel()
        groups.append(np.unique(key, return_inverse=True)[1].ravel())
    while True:
        old = lab.copy()
        for g in groups:
            gm = np.full(g.max() + 1, nv, np.int64); np.minimum.at(gm, g, lab); lab = np.minimum(lab, gm[g])
        while True:                    # pointer jumping to the root
            nl = lab[lab]
            if np.array_equal(nl, lab):
                break
            lab = nl
        if np.array_equal(lab, old):
            return np.unique(lab, return_inverse=True)[1].ravel()


def shares(cnt):
    c = np.sort(np.asarray(cnt))[::-1]; t = c.sum()
    return dict(blocks=int(c.size), top1=float(c[:1].sum() / t), top3=float(c[:3].sum() / t), top10=float(c[:10].sum() / t))


def purity(p, b):
    _, pi = np.unique(p, return_inverse=True); nb = int(b.max()) + 1
    _, cnt = np.unique(pi.astype(np.int64) * nb + b, return_counts=True)
    keys = np.unique(pi.astype(np.int64) * nb + b)
    best = np.zeros(pi.max() + 1, np.int64); np.maximum.at(best, keys // nb, cnt)
    return float(best.sum() / p.size)


def pred_scores(P, sites, blk, offs, n=N):
    z, y, x = sites; vals = P[z, y, x]; m = vals > 0
    b = blk[m]; zz, yy, xx = z[m], y[m], x[m]
    a0 = s24.ari(vals[m], b); p0 = purity(vals[m], b)
    flat = P.ravel(); ca, cp = [], []
    for o in offs:
        v = flat[((zz - o[0]) % n) * n * n + ((yy - o[1]) % n) * n + ((xx - o[2]) % n)]
        a = s24.ari(v, b)
        if math.isfinite(a):
            ca.append(a)
        cp.append(purity(v, b))
    c = float(np.mean(ca)) if ca else float('nan'); pc = float(np.mean(cp))
    return dict(sites=int(m.sum()), labels=int(np.unique(vals[m]).size), ari=a0, ari_chance=c, offsets_defined=len(ca),
                ari_skill=(a0 - c) / (1 - c) if c < 1 else float('nan'), purity=p0, purity_chance=pc,
                purity_skill=(p0 - pc) / (1 - pc) if pc < 1 else float('nan'))


def run(s, l):
    lc, rs, box, z = a27.LINE[s]
    sign, settled, flood = a27.load(s, l)                       # flood md5 checked (PREDICTIONS_27)
    elig = settled.sum(0) >= 28
    V = sign[:, elig].T
    blk, cnt, U = blocks(V)
    merged = merge_single_linkage(U)[blk]
    out = dict(setting=s, lseed=l, z=z, eligible_sites=int(elig.sum()), a=shares(cnt),
               c=shares(np.bincount(merged)), distinct_vectors=int(U.shape[0]))
    fmt = lambda v: f'{v:g}'
    tag = f'lc{fmt(lc)}_rs{fmt(rs)}_box{box}_l{l}'; ft = f'n256_box{box}_lc{fmt(lc)}_zs-0.3_l{l}_noise0'
    runs = f'{H}/pm256s/x3/{s}/runs'
    eps = np.fromfile(f'{runs}/fields/{tag}/eps_{ft}_z{z}.f32', '<f4').reshape(N, N, N).astype(np.float64)
    maps = {'flood': flood.reshape(N, N, N), 'mode': np.load(f'{H}/pm24mode/{s}/mode_{s}_l{l}_z{z}.npy'),
            'B1': s24.b1(eps), 'B2': s24.b2(eps)}
    crow = next(r for r in csv.DictReader(open(f'{RES}/r256s/x3/chance_{s}.csv')) if int(r['lseed']) == l and float(r['z']) == float(z))
    mc = math.ceil(8 * float(lc) / (float(box) / N) - 1e-9)
    offs = cb.offsets(N, mc, 200, zlib.crc32(f"{crow['setting']},{l},{crow['z']}".encode()))
    sites = np.unravel_index(np.flatnonzero(elig), (N, N, N))
    out['b'] = {k: pred_scores(P, sites, blk, offs) for k, P in maps.items()}
    return out


if __name__ == '__main__':
    s, l, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; os.makedirs(out, exist_ok=True)
    json.dump(run(s, l), open(f'{out}/e28_{s}_l{l}.json', 'w'), indent=1)
