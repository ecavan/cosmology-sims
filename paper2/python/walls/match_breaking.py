"""Follow-up 7 step 1 (landscape only): broken fraction against a from the existing symm density grids, and the epoch
a_match where the seed-mean broken fraction reaches a target.

Broken fraction at a = fraction of sites with eps < 0, eps from flood_symm.DensityDumps.eps (the flood's own
interpolation of the --dumpdens grids, z_star = -0.3, cap 30). The grids are 1 + delta of the smoothed density the field
sees, so delta = grid - 1 at a_match (linear in a between grids, as DensityDumps).
  match_breaking.py OUT_PREFIX TARGET WORKERS NAME:RUNS:LC:RS:BOX [NAME:RUNS:LC:RS:BOX ...]
Writes OUT_PREFIX_curve.csv (seed-mean broken fraction on each scale's grid epochs), OUT_PREFIX_match.csv (per scale:
max reachable, a_match for TARGET and for the common fallback) and OUT_PREFIX_landscape.csv (per landscape at a_match).
"""
import csv, os, sys
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'flood'))
import flood_symm as fs  # noqa: E402

N = 256; A_STAR = 1 / (1 + float(os.environ.get('KZ_ZSTAR', '-0.3')));  # z_star from KZ_ZSTAR, default -0.3
CAP = 30.0; SEEDS = [int(s) for s in os.environ.get("KZ_SEEDS", "4,5,6,7,8,9,10").split(",")]  # default seeds 4-10


def dumps(runs, lc, rs, box, l):
    return fs.DensityDumps(f'{os.path.expanduser(runs)}/dumps/lc{lc}_rs{rs}_box{box}_l{l}', N)


def bf_at(args):
    runs, lc, rs, box, l, avals = args
    dd = dumps(runs, lc, rs, box, l)
    return [float((dd.eps(a, A_STAR, CAP) < 0).mean()) for a in avals]


def stats_at(args):
    runs, lc, rs, box, l, a = args
    dd = dumps(runs, lc, rs, box, l)
    i = min(int(np.searchsorted(dd.a, a, side='right')) - 1, len(dd.a) - 2)
    w = min((a - dd.a[i]) / (dd.a[i + 1] - dd.a[i]), 1.0)
    d = (1 - w) * dd.grid(i).astype(np.float64) + w * dd.grid(i + 1).astype(np.float64) - 1.0
    m, s = d.mean(), d.std()
    first = float((dd.eps(dd.a[0], A_STAR, CAP) < 0).mean())
    return dict(lseed=l, a=a, broken_frac=float((dd.eps(a, A_STAR, CAP) < 0).mean()), delta_mean=m,
                delta_rms=float(np.sqrt((d * d).mean())), delta_skew=float(((d - m) ** 3).mean() / s ** 3),
                first_grid_a=dd.a[0], broken_at_first_grid=first)


def mean_bf(pool, sc, avals):
    name, runs, lc, rs, box = sc
    per = pool.map(bf_at, [(runs, lc, rs, box, l, avals) for l in SEEDS])
    return np.array(per)  # seeds x a


def solve(pool, sc, target, lo, hi):
    """bisection on the seed-mean broken fraction (monotonic in a), 30 steps"""
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        if mean_bf(pool, sc, [mid])[:, 0].mean() < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


if __name__ == '__main__':
    out, target, workers = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
    scales = [tuple(s.split(':')) for s in sys.argv[4:]]
    pool = Pool(workers)
    grids = {sc[0]: dumps(sc[1], *sc[2:], 4).a for sc in scales}
    with open(f'{out}_curve.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['scale', 'a', 'z', 'n', 'mean_broken_frac', 'se'])
        top = {}
        for sc in scales:
            av = grids[sc[0]]; b = mean_bf(pool, sc, av)
            for j, a in enumerate(av):
                w.writerow([sc[0], a, 1 / a - 1, b.shape[0], b[:, j].mean(), b[:, j].std(ddof=1) / np.sqrt(b.shape[0])])
            top[sc[0]] = (av[-1], b[:, -1].mean())
            print(sc[0], 'grids a', av[0], '..', av[-1], 'mean broken', round(b[:, 0].mean(), 4), '..', round(b[:, -1].mean(), 4), flush=True)
    common = min(v[1] for v in top.values())
    reach = all(v[1] >= target for v in top.values())
    use = target if reach else common
    print(f'target {target}: reached by all scales: {reach}; common highest = {common:.4f}; using {use:.4f}', flush=True)
    rows = []
    with open(f'{out}_match.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['scale', 'last_grid_a', 'mean_broken_at_last_grid', 'target', 'used_target', 'a_match', 'z_match'])
        for sc in scales:
            av = grids[sc[0]]
            a_m = av[-1] if top[sc[0]][1] <= use else solve(pool, sc, use, av[0], av[-1])
            w.writerow([sc[0], top[sc[0]][0], top[sc[0]][1], target, use, a_m, 1 / a_m - 1])
            print(sc[0], 'a_match', a_m, 'z_match', 1 / a_m - 1, flush=True)
            for r in pool.map(stats_at, [(sc[1], *sc[2:], l, a_m) for l in SEEDS]):
                rows.append(dict(scale=sc[0], **r))
    with open(f'{out}_landscape.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)
