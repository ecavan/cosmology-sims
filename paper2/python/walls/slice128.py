# Redacted copy: machine names, IP addresses and home paths replaced (1 lines). sha256 of the original: 6d5dd8308fec35e40092c7b42ec73b8b847cd8142f760e55bd0bc318433b671f
"""PREDICTIONS_31: slice export for the figures (no scores).  slice128.py SETTING SEED OUTDIR   |   slice128.py --selftest"""
import glob, hashlib, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis28e as e  # noqa: E402

N, K, IZ, MIN = 256, 32, 128, 28
MAN = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'results', 'pm_recipe', 'r256ae', 'C')


def block_ids(sign, elig):
    """(K, m) int8 signs, (m,) bool -> int32 ids: 0 not eligible, 1.. by decreasing size (ties: analysis28e.blocks order)"""
    inv, cnt, _ = e.blocks(sign[:, elig].T)
    rank = np.empty(cnt.size, np.int32); rank[np.argsort(-cnt, kind='stable')] = np.arange(1, cnt.size + 1)
    out = np.zeros(elig.size, np.int32); out[elig] = rank[inv]
    return out


def export(s, l, out):
    d = os.path.expanduser(f'~/runs_p2/pm28/kept/{s}/l{l}'); want = {}
    for f in glob.glob(f'{MAN}/manifest_*.txt'):
        for line in open(f):
            p, size, h = line.split(); want[p] = (int(size), h)

    def rd(p):
        b = open(p, 'rb').read()
        assert (len(b), hashlib.sha256(b).hexdigest()) == want[p], f'manifest mismatch {p}'
        return p

    n3 = N ** 3; fl = glob.glob(f'{d}/maps/dom_*.npy'); assert len(fl) == 1, fl
    sign = np.stack([np.fromfile(rd(f'{d}/sign_n{k}.i8'), np.int8) for k in range(K)])
    settled = np.stack([np.unpackbits(np.fromfile(rd(f'{d}/settled_n{k}.bits'), np.uint8))[:n3].astype(bool) for k in range(K)])
    maps = {k: np.load(rd(p)) for k, p in (('flood', fl[0]), ('mode', f'{d}/maps/mode.npy'), ('B1', f'{d}/maps/B1.npy'), ('B2', f'{d}/maps/B2.npy'))}
    ns = settled.sum(0); elig = ns >= MIN; npos = (settled & (sign > 0)).sum(0); sl = lambda a: a.reshape(N, N, N)[IZ]
    p = np.full(n3, np.nan, np.float32); p[elig] = npos[elig] / ns[elig]
    blk = block_ids(sign, elig)
    os.makedirs(out, exist_ok=True); f = f'{out}/{s}_l{l}_iz{IZ}.npz'
    np.savez_compressed(f, eligible=sl(elig), n_settled=sl(ns).astype(np.uint8), n_pos=sl(npos).astype(np.uint8),
                        n_pos_all=sl((sign > 0).sum(0)).astype(np.uint8), p_pos=sl(p), block=sl(blk), **{k: sl(m) for k, m in maps.items()})
    z = np.load(f); assert all(z[k].shape == (N, N) for k in z.files)
    print(f'{s} l{l}: {2 * K + 4} inputs match the manifests; eligible in box {int(elig.sum())}, blocks in box {int(blk.max())}; '
          f'eligible in slice {int(z["eligible"].sum())}; arrays ' + ' '.join(f'{k}:{z[k].dtype}' for k in z.files))


if __name__ == '__main__':
    if sys.argv[1] == '--selftest':
        sg = np.ones((K, 7), np.int8); sg[3, [1, 2, 5]] = -1; sg[4, 6] = -1; el = np.array([1, 1, 1, 0, 1, 1, 1], bool)
        assert block_ids(sg, el).tolist() == [2, 1, 1, 0, 2, 1, 3]; print('slice128 selftest PASS')
    else:
        export(sys.argv[1], int(sys.argv[2]), sys.argv[3])
