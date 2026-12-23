"""Follow-up 26 Part X (PREDICTIONS_26.md; exploratory, no readings): measured domains without the settled cut.
    score26x.py SET SEED OUT   -> OUT/x26_<set>_l<seed>.csv (one row per predictor)
X-domains: face-connected periodic one-sign components of chi over the broken sites (eps < 0), >= 8 sites.
Contacts: unordered pairs of opposite-sign X-domains that are face neighbours somewhere; also the number of such links.
ARI skill of flood, mode, B1, B2 on the X-domain sites with P > 0, chance from the same 200 offsets (score24.ari_skill).
"""
import os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score24 as s24  # noqa: E402
import score25 as s25  # noqa: E402
from common import label_periodic  # noqa: E402


def x_domains(eps, chi, minsize=8):
    out = np.zeros(eps.shape, np.int32); sign = [0]; nxt = 0
    for s in (True, False):
        lab, k = label_periodic((eps < 0) & ((chi >= 0) == s))
        if k == 0:
            continue
        sz = np.bincount(lab.ravel()); keep = np.flatnonzero(sz >= minsize); keep = keep[keep > 0]
        remap = np.zeros(k + 1, np.int32); remap[keep] = np.arange(nxt + 1, nxt + 1 + keep.size); nxt += keep.size
        out = np.where(lab > 0, remap[lab], out); sign += [1 if s else -1] * keep.size
    return out, np.array(sign, np.int8)


def contacts(dom, sign):
    """opposite-sign X-domain pairs that touch (face, periodic), and the number of such links"""
    pairs = set(); links = 0
    for ax in range(dom.ndim):
        a = dom; b = np.roll(dom, -1, ax)
        m = (a > 0) & (b > 0) & (a != b)
        aa, bb = a[m], b[m]; opp = sign[aa] != sign[bb]
        links += int(opp.sum())
        lo, hi = np.minimum(aa[opp], bb[opp]), np.maximum(aa[opp], bb[opp])
        pairs |= set(zip(lo.tolist(), hi.tolist()))
    return len(pairs), links


def run(s, l):
    t0 = time.time(); M = s25.load(s, l)
    chi = np.fromfile(*_chi_path(s, l)).reshape(M['n'], M['n'], M['n']).astype(np.float64) / 100
    dom, sign = x_domains(M['eps'], chi); K = int(dom.max())
    npair, nlink = contacts(dom, sign)
    preds = {'flood': M['flood'], 'mode': M['mode'], 'B1': s24.b1(M['eps']), 'B2': s24.b2(M['eps'])}
    rows = []
    for k, P in preds.items():
        r = dict(setting=s, lseed=l, z=M['z'], x_domains=K, x_opp_contact_pairs=npair, x_opp_contact_links=nlink, predictor=k)
        if P is None:
            rows.append(dict(r, available=0)); continue
        site = (dom > 0) & (P > 0)
        a0, c, sk, ns = s24.ari_skill(P, dom, site, M['offs'])
        rows.append(dict(r, available=1, sites=ns, ari=a0, ari_chance=c, ari_skill=sk))
    for r in rows:
        r['t_s'] = round(time.time() - t0)
    return rows


def _chi_path(s, l):
    runs, lc, rs, box, n, z, *_ = s25.SETS[s]
    tag = f'lc{s25.fmt(lc)}_rs{s25.fmt(rs)}_box{box}_l{l}'; ft = f'n{n}_box{box}_lc{s25.fmt(lc)}_zs-0.3_l{l}_noise0'
    return f'{runs}/fields/{tag}/chi_{ft}_z{z}.i8', np.int8


if __name__ == '__main__':
    s, l, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; os.makedirs(out, exist_ok=True)
    s25.write(f'{out}/x26_{s}_l{l}.csv', run(s, l))
