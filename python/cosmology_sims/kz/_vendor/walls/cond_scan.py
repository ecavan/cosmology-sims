"""Follow-up 10 (PREDICTIONS_10.md): condensed fraction etc. per landscape at every saved epoch, and the scored epoch.
    cond_scan.py OUT_PREFIX RUNS LC RS BOX ZSTAR SEEDS(4,5,..) ZLIST(z1,z2,.. in increasing a) WORKERS
Writes OUT_PREFIX_scan.csv (one row per landscape and epoch) and OUT_PREFIX_choice.csv; prints the choice line."""
import csv, os, sys
import statistics as st
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'flood'))
import flood_symm as fs  # noqa: E402

N, TARGET, TOL = 256, 0.39, 0.03


def job(a):
    runs, lc, rs, box, zs, l, z = a
    tag, ft = f'lc{lc}_rs{rs}_box{box}_l{l}', f'n256_box{box}_lc{lc}_zs{zs}_l{l}_noise0'
    fz = '0' if float(z) == 0 else f'{float(z):g}'
    chi = np.fromfile(f'{runs}/fields/{tag}/chi_{ft}_z{fz}.i8', np.int8).reshape(N, N, N).astype(np.float64) / 100
    eps = np.fromfile(f'{runs}/fields/{tag}/eps_{ft}_z{fz}.f32', '<f4').reshape(N, N, N).astype(np.float64)
    m = fs.measured(eps, chi)
    av = round(1 / (1 + float(z)), 6)
    drms = float('nan')  # follow-up 14: runs without density dumps report delta_rms as nan
    if os.path.isdir(f'{runs}/dumps/{tag}') and os.listdir(f'{runs}/dumps/{tag}'):
        dd = fs.DensityDumps(f'{runs}/dumps/{tag}', N)
        i = min(int(np.searchsorted(dd.a, av, side='right')) - 1, len(dd.a) - 2)
        w = min((av - dd.a[i]) / (dd.a[i + 1] - dd.a[i]), 1.0)
        dl = (1 - w) * dd.grid(i).astype(np.float64) + w * dd.grid(i + 1).astype(np.float64) - 1.0
        drms = float(np.sqrt((dl * dl).mean()))
    return dict(lseed=int(l), z=float(z), a=av, broken_frac=m['broken_frac'], cond_frac=float(m['cm'].mean()),
                pieces_cond=m['pieces_cond'], delta_rms=drms, eps_min=float(eps.min()),
                eps_lt_m03=float((eps < -0.3).mean()))


def choose(zs, means):
    """zs, means in increasing a -> (status, z, mean); first epoch within TOL of TARGET"""
    for z, m in zip(zs, means):
        if abs(m - TARGET) <= TOL:
            return 'scored', z, m
        if m > TARGET + TOL:
            return 'overshoot', z, m
    k = int(np.argmax(means))
    return 'does not condense', zs[k], means[k]


def _check():
    assert choose(['1', '0.5'], [0.1, 0.37]) == ('scored', '0.5', 0.37)
    assert choose(['1', '0.5'], [0.1, 0.5]) == ('overshoot', '0.5', 0.5)
    assert choose(['1', '0.5', '0'], [0.1, 0.3, 0.2]) == ('does not condense', '0.5', 0.3)


if __name__ == '__main__':
    _check()
    out, runs, lc, rs, box, zs = sys.argv[1:7]
    seeds, zl, workers = sys.argv[7].split(','), sys.argv[8].split(','), int(sys.argv[9])
    with Pool(workers) as p:
        rows = p.map(job, [(runs, lc, rs, box, zs, l, z) for z in zl for l in seeds])
    with open(f'{out}_scan.csv', 'w', newline='') as f:
        wr = csv.DictWriter(f, list(rows[0])); wr.writeheader(); wr.writerows(rows)
    means = [st.mean(r['cond_frac'] for r in rows if r['z'] == float(z)) for z in zl]
    status, z, m = choose(zl, means)
    with open(f'{out}_choice.csv', 'w') as f:
        f.write('status,z,seed_mean_cond_frac\n' + f'{status},{z},{m}\n')
    print('CHOICE', status, z, m, flush=True)
