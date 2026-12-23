"""FU29 readings (PREDICTIONS_29.md): analysis28c.readings with the counts as parameters (coordinator's ruling (b), (c)).
    readings29.py DIR                         -> C1-C5 on DIR/c28_*.json; counts = all landscapes present,
                                                 C3 needs ceil(14/18 * n_SCA) wins
    readings29.py DIR N_SCA N_ALL N_L C3MIN   -> explicit counts (FU28C: 12 16 4 10)
The per-landscape JSONs come from analysis28c.py, unchanged.
"""
import glob, json, math, sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analysis28c import ms  # noqa: E402


def readings(R, n_sca, n_all, n_l, c3min):
    sk = lambda d, k: d['b'][k]['ari_skill'] if k in d['b'] else float('nan')
    sca = [d for d in R if d['setting'] in 'SCA']; L = [d for d in R if d['setting'] == 'L']
    out = {}
    f = [sk(d, 'flood') for d in sca]
    out['C1'] = (len(f) == n_sca and all(v >= 0.30 for v in f), f'flood >= 0.30 in {sum(v >= 0.30 for v in f)}/{len(f)}')
    c2 = [sk(d, 'flood') > sk(d, 'B1') and sk(d, 'flood') > sk(d, 'B2') for d in R]
    out['C2'] = (len(R) == n_all and all(c2), f'flood > B1 and > B2 in {sum(c2)}/{len(R)}')
    d3 = [sk(d, 'flood') - sk(d, 'mode') for d in sca if math.isfinite(sk(d, 'mode'))]
    m, se, n = ms(d3); w = sum(v > 0 for v in d3)
    out['C3'] = (w >= c3min and m > 2 * se, f'flood > mode in {w}/{n}; mean paired diff {m:.4f} +- {se:.4f} (n {n})')
    d4 = [sk(d, 'mode') - sk(d, 'flood') for d in L if math.isfinite(sk(d, 'mode'))]
    m, se, n = ms(d4); w = sum(v > 0 for v in d4)
    out['C4'] = (w == len(L) == n == n_l and m > 2 * se, f'mode > flood in {w}/{n}; mean paired diff {m:.4f} +- {se:.4f} (n {n}); '
                 f'a sign test at n {n} cannot go below p = {0.5 ** n:.4g}' + (' (one-sided)' if n_l != 4 else ''))
    f5 = [sk(d, 'flood') for d in L]
    out['C5'] = (len(f5) == n_l and all(v >= 0.10 for v in f5), f'flood >= 0.10 in {sum(v >= 0.10 for v in f5)}/{len(f5)}')
    return out


def text(r):
    return '\n'.join(f'{c}: {"holds" if h else "fails"} ({t})' for c, (h, t) in r.items())


if __name__ == '__main__':
    R = [json.load(open(f)) for f in sorted(glob.glob(f'{sys.argv[1]}/c28_*.json'))]
    if len(sys.argv) == 6:
        a = [int(x) for x in sys.argv[2:6]]
    else:
        nsca = sum(d['setting'] in 'SCA' for d in R)
        a = [nsca, len(R), sum(d['setting'] == 'L' for d in R), math.ceil(14 / 18 * nsca - 1e-9)]
    print(f'# counts: n_SCA {a[0]}, n_all {a[1]}, n_L {a[2]}, C3 needs {a[3]} wins')
    print(text(readings(R, *a)))
