"""FU30 tables (PREDICTIONS_30.md; exploratory, no readings) from r256ae/F30/f30_*.json, plus the t28 consistency check
against the committed Part E (r256ae/E), FU28C (r256ae/C28) and FU29 (r256ae/C29) JSONs.  python tables30.py > F30_tables.md"""
import json, math, os
import numpy as np

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'results', 'pm_recipe', 'r256ae')
V = ['t24', 't28', 't32', 'r0_15', 'r16_31']; G = {'31-33': (31, 32, 33), '301-312': (301, 302, 303, 304, 307, 308, 309, 310, 311, 312)}
R = {}
for s in 'SCAL':
    for l in sum(G.values(), ()):
        p = f'{D}/F30/f30_{s}_l{l}.json'
        if os.path.exists(p):
            R[(s, l)] = json.load(open(p))


def ms(x):
    x = np.array(x, float); n = x.size
    return f'{x.mean():.4f} ± {x.std(ddof=1) / math.sqrt(n):.4f} (n {n})' if n > 1 else f'{x.mean():.4f} (n 1)'


print('# FU30 tables (PREDICTIONS_30.md; exploratory, NO readings)\n')
print(f'Landscapes scored: {len(R)} of 52.\n')
print('## Per setting and seed group: ARI skill, mean ± SE (n)\n')
print('| set | seeds | predictor | ' + ' | '.join(V) + ' |'); print('|' + '---|' * (3 + len(V)))
for s in 'SCAL':
    for g, seeds in G.items():
        for k in ('flood', 'mode'):
            row = [ms([R[(s, l)]['v'][v]['b'][k]['ari_skill'] for l in seeds if (s, l) in R]) for v in V]
            print(f'| {s} | {g} | {k} | ' + ' | '.join(row) + ' |')
print('\n## Per setting and seed group: eligible sites and blocks, mean ± SE (n)\n')
print('| set | seeds | quantity | ' + ' | '.join(V) + ' |'); print('|' + '---|' * (3 + len(V)))
for s in 'SCAL':
    for g, seeds in G.items():
        for q, f in (('eligible sites', lambda v: v['eligible_sites']), ('blocks', lambda v: v['a']['blocks'])):
            print(f'| {s} | {g} | {q} | ' + ' | '.join(ms([f(R[(s, l)]['v'][v]) for l in seeds if (s, l) in R]) for v in V) + ' |')
print('\n## Per landscape: flood / mode ARI skill\n')
print('| set | seed | ' + ' | '.join(V) + ' |'); print('|' + '---|' * (2 + len(V)))
for (s, l), d in R.items():
    print(f'| {s} | {l} | ' + ' | '.join(f"{d['v'][v]['b']['flood']['ari_skill']:.4f} / {d['v'][v]['b']['mode']['ari_skill']:.4f}" for v in V) + ' |')
print('\n## t28 consistency check (same definition as Part E / FU28C / FU29; equal floats expected)\n')
ok = bad = 0; miss = []
for (s, l), d in R.items():
    src = f'{D}/E/e28_{s}_l{l}.json' if l < 100 else (f'{D}/C28/c28_{s}_l{l}.json' if l < 305 else f'{D}/C29/c28_{s}_l{l}.json')
    c = json.load(open(src))
    for k in ('flood', 'mode'):
        a, b = d['v']['t28']['b'][k], c['b'][k]
        same = all(a[q] == b[q] for q in ('ari', 'ari_chance', 'ari_skill', 'sites', 'labels', 'offsets_defined'))
        ok += same; bad += not same
        if not same:
            miss.append(f'{s}{l} {k}')
    if d['v']['t28']['eligible_sites'] != c['eligible_sites'] or d['v']['t28']['a'] != c['a']:
        bad += 1; miss.append(f'{s}{l} blocks')
print(f'equal: {ok}; different: {bad}' + (f' ({", ".join(miss)})' if miss else ''))
