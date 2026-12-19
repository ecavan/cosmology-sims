"""Follow-up 8 (PREDICTIONS_8.md), parts A and B, from saved outputs only: for every cached flood prediction
(RUNS/cache/<dir>/dom_<tag>_A_z<z>.npy) with its saved field, the measured and predicted domain sizes in the condensed
region, N90, the small-domain share, factor-2 size bins, and the rms / skewness of the smoothed density contrast at the
field's epoch (RUNS/dumps/<dir>, linear in a, as match_breaking.stats_at).
    domains_n90.py OUT_PREFIX WORKERS RUNNAME=RUNSDIR [RUNNAME=RUNSDIR ...]
Writes OUT_PREFIX_n90.csv (one row per landscape and epoch) and OUT_PREFIX_bins.csv.
"""
import csv, glob, os, re, sys
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'flood'))
import flood_symm as fs  # noqa: E402

N = 256
ZS = os.environ.get('KZ_ZSTAR', '-0.3')  # z_star of the run (file tags)
SCALE = {'0.5': 'S', '1': 'control', '2': 'A', '4': 'L'}


def n90(v):
    """smallest number of the largest domains holding >= 90% of the total volume of these domains"""
    if v.size == 0:
        return 0
    c = np.cumsum(np.sort(v)[::-1])
    return int(np.searchsorted(c, 0.9 * c[-1] - 1e-9) + 1)


def bins(v):
    k = np.floor(np.log2(v / 8)).astype(int)
    return [(8 * 2 ** b, int((k == b).sum()), float(v[k == b].sum() / v.sum())) for b in range(int(k.max()) + 1)] if v.size else []


def job(args):
    run, runs, d, z = args
    lc, box, l = re.match(r'lc([\d.]+)_rs[\d.]+_box(\d+)_l(\d+)', d).groups()
    tag = f'n256_box{box}_lc{lc}_zs{ZS}_l{l}_noise0'
    fz = '0' if float(z) == 0 else f'{float(z):g}'
    chi = np.fromfile(f'{runs}/fields/{d}/chi_{tag}_z{fz}.i8', np.int8).reshape(N, N, N).astype(np.float64) / 100
    eps = np.fromfile(f'{runs}/fields/{d}/eps_{tag}_z{fz}.f32', '<f4').reshape(N, N, N).astype(np.float64)
    dom = np.load(f'{runs}/cache/{d}/dom_{tag}_A_z{z}.npy')
    m = fs.measured(eps, chi)
    cm = m['cm']
    vm = m['dom_sizes'].astype(float)
    ps = np.bincount(dom[cm].ravel())[1:] if cm.any() else np.zeros(0, int)
    vp = ps[ps >= 8].astype(float)
    ncond = int(cm.sum())
    small = 64  # (2 L_C)^3 in sites: dx = L_C / 2 at every scale
    # density contrast at the epoch
    dd = fs.DensityDumps(f'{runs}/dumps/{d}', N)
    a = round(1 / (1 + float(z)), 6)
    i = min(int(np.searchsorted(dd.a, a, side='right')) - 1, len(dd.a) - 2)
    w = min((a - dd.a[i]) / (dd.a[i + 1] - dd.a[i]), 1.0)
    dl = (1 - w) * dd.grid(i).astype(np.float64) + w * dd.grid(i + 1).astype(np.float64) - 1.0
    mu, sd = dl.mean(), dl.std()
    row = dict(run=run, scale=SCALE[lc], lseed=int(l), z=float(z), a=a, lc=float(lc), box=int(box),
               cond_sites=ncond, broken_frac=m['broken_frac'], pieces_cond=m['pieces_cond'],
               meas_domains=int(vm.size), pred_domains_cond=int(vp.size),
               meas_n90=n90(vm), pred_n90=n90(vp),
               meas_cover=float(vm.sum() / ncond) if ncond else float('nan'),
               pred_cover=float(vp.sum() / ncond) if ncond else float('nan'),
               meas_small_share=float((vm < small).mean()) if vm.size else float('nan'),
               meas_small_vol_share=float(vm[vm < small].sum() / vm.sum()) if vm.size else float('nan'),
               pred_small_share=float((vp < small).mean()) if vp.size else float('nan'),
               pred_small_vol_share=float(vp[vp < small].sum() / vp.sum()) if vp.size else float('nan'),
               meas_largest_share=float(vm.max() / vm.sum()) if vm.size else float('nan'),
               pred_largest_share=float(vp.max() / vp.sum()) if vp.size else float('nan'),
               delta_rms=float(np.sqrt((dl * dl).mean())), delta_skew=float(((dl - mu) ** 3).mean() / sd ** 3))
    b = [dict(run=run, scale=SCALE[lc], lseed=int(l), z=float(z), kind=k, v_lo_sites=lo, count=c, vol_share=s)
         for k, v in (('measured', vm), ('predicted', vp)) for lo, c, s in bins(v)]
    return row, b


def _check():
    assert n90(np.array([90., 5, 5])) == 1 and n90(np.array([50., 40, 10])) == 2 and n90(np.array([10.] * 10)) == 9
    assert n90(np.zeros(0)) == 0
    assert bins(np.array([8., 15, 16, 100])) == [(8, 2, 23 / 139), (16, 1, 16 / 139), (32, 0, 0.0), (64, 1, 100 / 139)]


if __name__ == '__main__':
    _check()
    out, workers = sys.argv[1], int(sys.argv[2])
    jobs = []
    for spec in sys.argv[3:]:
        run, runs = spec.split('=', 1)
        runs = os.path.expanduser(runs)
        for p in sorted(glob.glob(f'{runs}/cache/*/dom_*_A_z*.npy')):
            d = os.path.basename(os.path.dirname(p))
            jobs.append((run, runs, d, re.search(r'_A_z(-?[\d.]+)\.npy$', p).group(1)))
    print(len(jobs), 'jobs', flush=True)
    rows, brows = [], []
    with Pool(workers) as pool:
        for r, b in pool.imap_unordered(job, jobs):
            rows.append(r); brows += b
            print(r['run'], r['scale'], r['lseed'], r['z'], r['meas_n90'], r['pred_n90'], round(r['delta_rms'], 3), flush=True)
    rows.sort(key=lambda r: (r['run'], r['scale'], r['z'], r['lseed']))
    for name, rr in (('n90', rows), ('bins', brows)):
        with open(f'{out}_{name}.csv', 'w', newline='') as f:
            wr = csv.DictWriter(f, list(rr[0])); wr.writeheader(); wr.writerows(rr)
