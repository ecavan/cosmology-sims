# Redacted copy: machine names, IP addresses and home paths replaced (1 lines). sha256 of the original: 050c59605bcfa17cce8120795f2d8374b4fa2edc1ec608a0bc903f45b4d77733
"""FU28 confirmatory (PREDICTIONS_28C.md): Part E's scoring on Part C seeds 301-304. analysis28e.py is imported unchanged
(sha256 82015999...); only the inputs differ:
  sign/settled from ~/runs_p2/pm28/kept/<s>/l<l>; flood, mode, B1, B2 from ~/runs_p2/pm28/kept/<s>/l<l>/maps (sha256-checked against the
  Part C maps manifests; B1/B2 there are score24.b1/b2 of the map run's scored eps, saved by fu28c_driver.sh because that
  eps was scratch); chance offsets seeded crc32("<setting>,<seed>,<z>") (no chance CSV exists for these seeds).
    analysis28c.py SETTING SEED OUT                  -> OUT/c28_<s>_l<seed>.json
    analysis28c.py --readings DIR                    -> C1-C5 table from DIR/c28_*.json
"""
import glob, hashlib, json, math, os, sys, zlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis28e as e  # noqa: E402
import analysis27 as a27  # noqa: E402
import chance_baseline as cb  # noqa: E402

H = os.path.expanduser('~'); N = 256; K = 32
MAN = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'results', 'pm_recipe', 'r256ae', 'C')


def run(s, l):
    lc, rs, box, z = a27.LINE[s]
    Kd = f'{H}/pm28/kept/{s}/l{l}'; M = f'{Kd}/maps'; n3 = N ** 3
    want = {}
    for f in glob.glob(f'{MAN}/manifest_maps_*.txt'):
        for line in open(f):
            p, _, h = line.split(); want[p] = h
    fl = glob.glob(f'{M}/dom_*_A_z{float(z)}.npy'); assert len(fl) == 1, fl
    files = {'flood': fl[0], 'mode': f'{M}/mode.npy', 'B1': f'{M}/B1.npy', 'B2': f'{M}/B2.npy'}
    for p in files.values():
        assert hashlib.sha256(open(p, 'rb').read()).hexdigest() == want[p], f'sha256 mismatch {p}'
    sign = np.stack([np.fromfile(f'{Kd}/sign_n{k}.i8', np.int8) for k in range(K)])
    settled = np.stack([np.unpackbits(np.fromfile(f'{Kd}/settled_n{k}.bits', np.uint8))[:n3].astype(bool) for k in range(K)])
    elig = settled.sum(0) >= 28
    blk, cnt, U = e.blocks(sign[:, elig].T)
    merged = e.merge_single_linkage(U)[blk]
    out = dict(setting=s, lseed=l, z=z, eligible_sites=int(elig.sum()), a=e.shares(cnt),
               c=e.shares(np.bincount(merged)), distinct_vectors=int(U.shape[0]))
    mc = math.ceil(8 * float(lc) / (float(box) / N) - 1e-9)
    offs = cb.offsets(N, mc, 200, zlib.crc32(f'{s},{l},{z}'.encode()))
    sites = np.unravel_index(np.flatnonzero(elig), (N, N, N))
    out['b'] = {k: e.pred_scores(np.load(p).reshape(N, N, N), sites, blk, offs) for k, p in files.items()}
    return out


def ms(x):
    x = np.asarray(x, float); return float(x.mean()), float(x.std(ddof=1) / math.sqrt(x.size)) if x.size > 1 else float('nan'), int(x.size)


def readings(R):
    """R: list of result dicts. Returns dict of C1-C5: (holds, detail)"""
    sk = lambda d, k: d['b'][k]['ari_skill'] if k in d['b'] else float('nan')
    sca = [d for d in R if d['setting'] in 'SCA']; L = [d for d in R if d['setting'] == 'L']
    out = {}
    f = [sk(d, 'flood') for d in sca]
    out['C1'] = (len(f) == 12 and all(v >= 0.30 for v in f), f'flood >= 0.30 in {sum(v >= 0.30 for v in f)}/{len(f)}')
    c2 = [sk(d, 'flood') > sk(d, 'B1') and sk(d, 'flood') > sk(d, 'B2') for d in R]
    out['C2'] = (len(R) == 16 and all(c2), f'flood > B1 and > B2 in {sum(c2)}/{len(R)}')
    d3 = [sk(d, 'flood') - sk(d, 'mode') for d in sca if math.isfinite(sk(d, 'mode'))]
    m, se, n = ms(d3); w = sum(v > 0 for v in d3)
    out['C3'] = (w >= 10 and m > 2 * se, f'flood > mode in {w}/{n}; mean paired diff {m:.4f} +- {se:.4f} (n {n})')
    d4 = [sk(d, 'mode') - sk(d, 'flood') for d in L if math.isfinite(sk(d, 'mode'))]
    m, se, n = ms(d4); w = sum(v > 0 for v in d4)
    out['C4'] = (w == len(L) == n == 4 and m > 2 * se, f'mode > flood in {w}/{n}; mean paired diff {m:.4f} +- {se:.4f} (n {n}); '
                 'a sign test at n 4 cannot go below p = 0.0625')
    f5 = [sk(d, 'flood') for d in L]
    out['C5'] = (len(f5) == 4 and all(v >= 0.10 for v in f5), f'flood >= 0.10 in {sum(v >= 0.10 for v in f5)}/{len(f5)}')
    return out


def _selftest():
    mk = lambda s, l, fl, mo, b: dict(setting=s, lseed=l, b={'flood': {'ari_skill': fl}, 'mode': {'ari_skill': mo},
                                                            'B1': {'ari_skill': b}, 'B2': {'ari_skill': b}})
    R = [mk(s, l, 0.5 + 0.01 * l, 0.3, 0.0) for s in 'SCA' for l in range(4)] + [mk('L', l, 0.2, 0.4 + 0.01 * l, 0.0) for l in range(4)]
    r = readings(R)
    assert all(r[c][0] for c in r), r
    R[0]['b']['flood']['ari_skill'] = 0.29; assert not readings(R)['C1'][0] and readings(R)['C3'][0]
    R[-1]['b']['mode']['ari_skill'] = 0.1; assert not readings(R)['C4'][0]
    print('analysis28c selftest PASS')


if __name__ == '__main__':
    if sys.argv[1] == '--selftest':
        _selftest()
    elif sys.argv[1] == '--readings':
        R = [json.load(open(f)) for f in sorted(glob.glob(f'{sys.argv[2]}/c28_*.json'))]
        for c, (h, t) in readings(R).items():
            print(f'{c}: {"holds" if h else "fails"} ({t})')
    else:
        s, l, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; os.makedirs(out, exist_ok=True)
        json.dump(run(s, l), open(f'{out}/c28_{s}_l{l}.json', 'w'), indent=1)
