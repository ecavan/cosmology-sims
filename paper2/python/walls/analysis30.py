# Redacted copy: machine names, IP addresses and home paths replaced (2 lines). sha256 of the original: 4767553f78d875665c4a371612fe4301e660becb409abbc034672696159b5d1a
"""FU30 (PREDICTIONS_30.md; exploratory, no readings): flood and mode ARI skill against blocks under other block definitions,
on existing kept data only. Reuses analysis28e (blocks, shares, pred_scores) and the analysis28e/28c inputs, unchanged.
    analysis30.py SETTING SEED OUT     -> OUT/f30_<s>_l<seed>.json
Variants:
  t24, t28, t32 : all 32 runs, eligible = settled in >= 24 / 28 / 32 of 32
  r0_15, r16_31 : runs 0-15 or 16-31 only (16-run sign vectors), eligible = settled in >= 14 of those 16 runs
                  (the same fraction as 28/32)
Inputs: seeds 31-33 as analysis28e.run (FU27 ~/runs_p2/pm27/kept, X3 flood cache md5-checked, ~/runs_p2/pm24mode mode maps);
seeds 301-312 as analysis28c.run (~/runs_p2/pm28/kept, maps sha256-checked against r256ae/C/manifest_maps_*.txt).
Chance: the same 200 offsets, crc32("<setting>,<seed>,<z>"), mc = ceil(8 L_C / dx).
"""
import glob, hashlib, json, math, os, sys, zlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis28e as e  # noqa: E402
import analysis28c as c28  # noqa: E402
import analysis27 as a27  # noqa: E402
import chance_baseline as cb  # noqa: E402

H = os.path.expanduser('~'); N = 256; K = 32
VARIANTS = {'t24': (range(32), 24), 't28': (range(32), 28), 't32': (range(32), 32),
            'r0_15': (range(16), 14), 'r16_31': (range(16, 32), 14)}


def load(s, l):
    lc, rs, box, z = a27.LINE[s]
    if l < 100:
        sign, settled, flood = a27.load(s, l)                                  # flood md5 checked (PREDICTIONS_27)
        mode = np.load(f'{H}/pm24mode/{s}/mode_{s}_l{l}_z{z}.npy')
        return sign, settled, {'flood': flood.reshape(N, N, N), 'mode': mode}
    Kd = f'{H}/pm28/kept/{s}/l{l}'; M = f'{Kd}/maps'; n3 = N ** 3
    want = {}
    for f in glob.glob(f'{c28.MAN}/manifest_maps_*.txt'):
        for line in open(f):
            p, _, h = line.split(); want[p] = h
    fl = glob.glob(f'{M}/dom_*_A_z{float(z)}.npy'); assert len(fl) == 1, fl
    files = {'flood': fl[0], 'mode': f'{M}/mode.npy'}
    for p in files.values():
        assert hashlib.sha256(open(p, 'rb').read()).hexdigest() == want[p], f'sha256 mismatch {p}'
    sign = np.stack([np.fromfile(f'{Kd}/sign_n{k}.i8', np.int8) for k in range(K)])
    settled = np.stack([np.unpackbits(np.fromfile(f'{Kd}/settled_n{k}.bits', np.uint8))[:n3].astype(bool) for k in range(K)])
    return sign, settled, {k: np.load(p).reshape(N, N, N) for k, p in files.items()}


def variant(sign, settled, runs, thr, maps, offs):
    r = list(runs); elig = settled[r].sum(0) >= thr
    blk, cnt, U = e.blocks(sign[r][:, elig].T)
    sites = np.unravel_index(np.flatnonzero(elig), (N, N, N))
    return dict(runs=[r[0], r[-1]], threshold=thr, eligible_sites=int(elig.sum()), a=e.shares(cnt),
                b={k: e.pred_scores(P, sites, blk, offs) for k, P in maps.items()})


def run(s, l):
    lc, rs, box, z = a27.LINE[s]
    sign, settled, maps = load(s, l)
    mc = math.ceil(8 * float(lc) / (float(box) / N) - 1e-9)
    offs = cb.offsets(N, mc, 200, zlib.crc32(f'{s},{l},{z}'.encode()))
    return dict(setting=s, lseed=l, z=z, v={k: variant(sign, settled, r, t, maps, offs) for k, (r, t) in VARIANTS.items()})


if __name__ == '__main__':
    s, l, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; os.makedirs(out, exist_ok=True)
    json.dump(run(s, l), open(f'{out}/f30_{s}_l{l}.json', 'w'), indent=1)
