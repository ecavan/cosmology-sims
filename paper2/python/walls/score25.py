"""Follow-up 25 item 2 (PREDICTIONS_25.md): boundary score of a predictor on pairs of neighbouring measured sign domains,
and item 1's no-mark ARI skill at 512^3.

    score25.py SET SEED OUT          -> OUT/s25_<set>_l<seed>.csv (one row per predictor)
    score25.py ari SET SEED OUT      -> OUT/a25_<set>_l<seed>.csv (flood ARI skill against measured domains)
SET: S, C, A, L (seeds 31-50), A_51, L_51 (51-70), A3s (71-90), C512 (101-140, n = 512).
Definitions are those of PREDICTIONS_25 item 2; see test_score25.py for the unit checks.
"""
import csv, math, os, sys, time, zlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'flood'))
import chance_baseline as cb  # noqa: E402
import score24 as s24  # noqa: E402

H = os.path.expanduser('~'); RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'results', 'pm_recipe')
# set: (runs root, L_C, R_s, box, n, scored z, prefix in mode file names, mode dir or None, chance CSV (relative; {l} = seed))
SETS = {
    'S': (f'{H}/pm256s/x3/S/runs', 0.5, 0.5, 64, 256, '0.1', 'S', f'{H}/pm24mode/S', 'r256s/x3/chance_S.csv'),
    'C': (f'{H}/pm256s/x3/C/runs', 1, 1, 128, 256, '-0.013', 'C', f'{H}/pm24mode/C', 'r256s/x3/chance_C.csv'),
    'A': (f'{H}/pm256s/x3/A/runs', 2, 2, 256, 256, '-0.117', 'A', f'{H}/pm24mode/A', 'r256s/x3/chance_A.csv'),
    'L': (f'{H}/pm256s/x3/L/runs', 4, 4, 512, 256, '-0.2', 'L', f'{H}/pm24mode/L', 'r256s/x3/chance_L.csv'),
    'A_51': (f'{H}/pm256y/A/runs', 2, 2, 256, 256, '-0.117', 'A', f'{H}/pm24mode/A_51', 'r256y/chance_A.csv'),
    'L_51': (f'{H}/pm256y/L/runs', 4, 4, 512, 256, '-0.2', 'L', f'{H}/pm24mode/L_51', 'r256y/chance_L.csv'),
    'A3s': (f'{H}/pm256z/A3s/runs', 3, 3, 384, 256, '-0.17', 'A3s', f'{H}/pm24mode/A3s', 'r256z/chance_A3s.csv'),
    'C512': (f'{H}/pm512c/C/runs', 1, 1, 128, 512, '-0.013', None, None, 'r256aa/item3/C512/chance_l{l}.csv'),
}
fmt = lambda v: f'{v:g}'


def dil(m):
    """one periodic face dilation"""
    o = m.copy()
    for ax in range(m.ndim):
        o |= np.roll(m, 1, ax); o |= np.roll(m, -1, ax)
    return o


def neighbour_pairs(meas, gap):
    """PREDICTIONS_25 rule: (i) L1 distance <= 2, or (ii) a face path of <= 8 steps whose interior sites are gap sites"""
    K = int(meas.max()); pairs = set()
    for k in range(1, K + 1):
        a = meas == k
        r1 = dil(dil(a))
        R = a.copy()
        for _ in range(7):
            R |= dil(R) & gap
        r2 = dil(R)
        for j in np.unique(meas[r1 | r2]):
            if j > 0 and j != k:
                pairs.add((min(k, j), max(k, j)))
    return np.array(sorted(pairs), dtype=np.int64).reshape(-1, 2)


def majorities(vals, dom, K):
    """majority label per domain 1..K from the predictor values at the domain sites; ties to the smallest label; -1 = none"""
    w = vals > 0
    d, v = dom[w], vals[w].astype(np.int64)
    maj = np.full(K + 1, -1, np.int64)
    if d.size == 0:
        return maj
    uv, vi = np.unique(v, return_inverse=True)              # compact labels, ascending
    cnt = np.bincount(d * uv.size + vi, minlength=(K + 1) * uv.size).reshape(K + 1, uv.size)
    has = cnt.sum(1) > 0
    maj[has] = uv[np.argmax(cnt[has], axis=1)]               # argmax takes the first (smallest label) on ties
    return maj


def shares(pairs, sign, maj):
    a, b = pairs[:, 0], pairs[:, 1]
    inc = (maj[a] >= 0) & (maj[b] >= 0); opp = sign[a] != sign[b]; diff = maj[a] != maj[b]
    no, ns = int((inc & opp).sum()), int((inc & ~opp).sum())
    so = float(diff[inc & opp].mean()) if no else float('nan'); ss = float((~diff[inc & ~opp]).mean()) if ns else float('nan')
    return so, ss, no, ns, int((~inc).sum())


def score_pred(P, sites, dom, pairs, sign, K, offs):
    n = P.shape[0]; z, y, x = sites
    maj = majorities(P[z, y, x], dom, K)
    so, ss, no, ns, ex = shares(pairs, sign, maj)
    raw = (so + ss) / 2 - 0.5
    flat = P.ravel(); ch = []
    for o in offs:                                            # np.roll(P, o)[x] = P[x - o]
        idx = ((z - o[0]) % n) * n * n + ((y - o[1]) % n) * n + ((x - o[2]) % n)
        so2, ss2, _, _, _ = shares(pairs, sign, majorities(flat[idx], dom, K))
        if math.isfinite(so2) and math.isfinite(ss2):
            ch.append((so2 + ss2) / 2 - 0.5)
    chance = float(np.mean(ch)) if ch else float('nan')
    return dict(s_opp=so, s_same=ss, n_opp=no, n_same=ns, excluded=ex, raw=raw, chance=chance, n_chance=len(ch),
                score=raw - chance)


def load(s, l):
    runs, lc, rs, box, n, z, pre, mdir, chf = SETS[s]
    tag = f'lc{fmt(lc)}_rs{fmt(rs)}_box{box}_l{l}'; ft = f'n{n}_box{box}_lc{fmt(lc)}_zs-0.3_l{l}_noise0'
    eps = np.fromfile(f'{runs}/fields/{tag}/eps_{ft}_z{z}.f32', '<f4').reshape(n, n, n).astype(np.float64)
    chi = np.fromfile(f'{runs}/fields/{tag}/chi_{ft}_z{z}.i8', np.int8).reshape(n, n, n).astype(np.float64) / 100
    flood = np.load(f'{runs}/cache/{tag}/dom_{ft}_A_z{float(z)}.npy')
    mode = np.load(f'{mdir}/mode_{pre}_l{l}_z{z}.npy') if mdir else None
    crow = next(r for r in csv.DictReader(open(f'{RES}/{chf.format(l=l)}')) if int(r['lseed']) == l and float(r['z']) == float(z))
    mc = math.ceil(8 * float(lc) / (float(box) / n) - 1e-9)
    offs = cb.offsets(n, mc, 200, zlib.crc32(f"{crow['setting']},{l},{crow['z']}".encode()))
    m, settled = cb.parts(eps, chi)
    return dict(eps=eps, dm=m['dm'], settled=settled, sgn=m['sgn'], flood=flood, mode=mode, offs=offs, z=z, n=n,
                label=crow['setting'])


def boundary(s, l):
    t0 = time.time(); M = load(s, l)
    meas = s24.measured_domains(M['settled'], M['sgn']); K = int(meas.max())
    sites = np.nonzero(meas > 0); dom = meas[sites].astype(np.int64)
    sign = np.zeros(K + 1, np.int8); sign[dom] = np.where(M['sgn'][sites], 1, -1)
    gap = (M['eps'] < 0) & (meas == 0)
    pairs = neighbour_pairs(meas, gap); tp = time.time() - t0
    preds = {'flood': M['flood'], 'mode': M['mode'], 'B1': s24.b1(M['eps']), 'B2': s24.b2(M['eps'])}
    opp_all = int((sign[pairs[:, 0]] != sign[pairs[:, 1]]).sum()) if len(pairs) else 0
    rows = []
    for k, P in preds.items():
        base = dict(setting=s, lseed=l, z=M['z'], n=M['n'], label=M['label'], domains=K, pairs=len(pairs),
                    pairs_opp=opp_all, pairs_same=len(pairs) - opp_all, predictor=k)
        if P is None:
            rows.append(dict(base, available=0)); continue
        rows.append(dict(base, available=1, **score_pred(P, sites, dom, pairs, sign, K, M['offs'])))
    for r in rows:
        r['t_pairs_s'] = round(tp); r['t_s'] = round(time.time() - t0)
    return rows


def ari_row(s, l):
    t0 = time.time(); M = load(s, l)
    meas = s24.measured_domains(M['settled'], M['sgn'])
    site = M['dm'] & M['settled'] & (meas > 0) & (M['flood'] > 0)
    a0, c, sk, ns = s24.ari_skill(M['flood'], meas, site, M['offs'])
    return [dict(setting=s, lseed=l, z=M['z'], n=M['n'], sites=ns, ari=a0, ari_chance=c, ari_skill=sk, t_s=round(time.time() - t0))]


def write(path, rows):
    keys = []
    for r in rows:
        keys += [k for k in r if k not in keys]
    with open(path, 'w', newline='') as fh:
        w = csv.DictWriter(fh, keys); w.writeheader(); w.writerows(rows)


if __name__ == '__main__':
    if sys.argv[1] == 'ari':
        s, l, out = sys.argv[2], int(sys.argv[3]), sys.argv[4]; os.makedirs(out, exist_ok=True)
        write(f'{out}/a25_{s}_l{l}.csv', ari_row(s, l)); sys.exit(0)
    s, l, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; os.makedirs(out, exist_ok=True)
    rows = boundary(s, l); write(f'{out}/s25_{s}_l{l}.csv', rows)
    for r in rows:
        if r.get('available'):
            print(f"{s} l{l} {r['predictor']}: s_opp {r['s_opp']:.12g} s_same {r['s_same']:.12g} score {r['score']:.12g} "
                  f"(pairs {r['pairs']}, opp {r['n_opp']}, same {r['n_same']}, excluded {r['excluded']}, raw {r['raw']:.12g}, "
                  f"chance {r['chance']:.12g}, n_chance {r['n_chance']})", flush=True)
