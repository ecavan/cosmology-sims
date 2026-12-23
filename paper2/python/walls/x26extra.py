"""FU26 Part X approved extra (PREDICTIONS_26 deviation note, 2026-12-21; no mark), reads only.
    x26extra.py SET SEED OUT [--offsets]  -> OUT/xe26_<set>_l<seed>.csv
Per landscape: broken sites; per sign (chi >= 0, chi < 0): broken sites of that sign, the number of X-domains, the
largest X-domain's size, and its share = largest / broken sites of that sign. With --offsets (the cross-check
landscapes): for flood, B1 and B2, the number of the 200 offsets whose ARI is defined (finite), by score24.ari on the same
sites as score26x.
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score24 as s24  # noqa: E402
import score25 as s25  # noqa: E402
import score26x as x  # noqa: E402

if __name__ == '__main__':
    s, l, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; os.makedirs(out, exist_ok=True)
    M = s25.load(s, l)
    chi = np.fromfile(*x._chi_path(s, l)).reshape(M['n'], M['n'], M['n']).astype(np.float64) / 100
    eps = M['eps']; dom, sign = x.x_domains(eps, chi)
    sz = np.bincount(dom.ravel())
    r = dict(setting=s, lseed=l, z=M['z'], broken_sites=int((eps < 0).sum()), x_domains=int(dom.max()))
    for nm, sg, msk in (('pos', 1, chi >= 0), ('neg', -1, chi < 0)):
        nb = int(((eps < 0) & msk).sum()); ids = np.flatnonzero(sign == sg)
        big = int(sz[ids].max()) if ids.size else 0
        r.update({f'{nm}_broken_sites': nb, f'{nm}_x_domains': int(ids.size), f'{nm}_largest': big,
                  f'{nm}_largest_share': big / nb if nb else float('nan')})
    k = int(np.argmax(sz[1:]) + 1) if dom.max() > 0 else 0
    r.update(largest_x_domain=int(sz[k]) if k else 0, largest_x_domain_sign=int(sign[k]) if k else 0)
    if '--offsets' in sys.argv:
        for nm, P in (('flood', M['flood']), ('B1', s24.b1(eps)), ('B2', s24.b2(eps))):
            site = (dom > 0) & (P > 0)
            d = sum(math.isfinite(s24.ari(np.roll(P, o, axis=(0, 1, 2))[site], dom[site])) for o in M['offs'])
            r[f'{nm}_offsets_defined'] = int(d)
    s25.write(f'{out}/xe26_{s}_l{l}.csv', [r])
