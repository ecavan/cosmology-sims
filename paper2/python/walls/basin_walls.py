"""Follow-up 9 part E (PREDICTIONS_9.md): basin-sign walls, per landscape-epoch with a saved field and flood cache.

Each predicted basin (flood label) gets the majority measured sign of its settled condensed sites in the deep region
(as the purity of flood_symm.compare); basins without such a site get no sign. Predicted wall set P = deep-region sites
with a face neighbour (periodic) in a different basin, both signed, of opposite sign. Measured walls = condensed
sign-change links (at the lower site, as compare's wall_near).
  share_m = measured wall links within 3 sites of P;  share_p = sites of P in the condensed region with a measured-wall
  site within 3 sites. Baseline: the same with the basin map rolled by NSHIFT periodic offsets (each component >= 8 L_C,
  chance_baseline.offsets), majority signs recomputed after each roll.
Also per landscape-epoch: broken fraction, rms / skewness of the smoothed density contrast at the epoch (own grids,
linear in a), largest measured / predicted domain share of the condensed volume (>= 8 sites).
    basin_walls.py OUT_CSV WORKERS NSHIFT RUNNAME=RUNSDIR:ZSTAR [...]       basin_walls.py --selftest
"""
import csv, glob, math, os, re, sys, zlib
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'flood'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flood_symm as fs  # noqa: E402
from common import dilate_periodic  # noqa: E402
from chance_baseline import offsets, parts  # noqa: E402

N, R = 256, 3


def signs(dom, w, sgn):
    """majority sign per label (+1 / -1, 0 = no site), over the sites w"""
    nd = int(dom.max()) + 1
    pos = np.bincount(dom[w], weights=sgn[w].astype(float), minlength=nd); tot = np.bincount(dom[w], minlength=nd)
    s = np.where(pos * 2 >= tot, 1, -1).astype(np.int8); s[tot == 0] = 0; s[0] = 0
    return s


def pred_set(dom, dm, s):
    inm = dm & (dom > 0); sd = s[dom]; P = np.zeros(dom.shape, bool)
    for ax in range(3):
        pair = inm & np.roll(inm, -1, ax) & (dom != np.roll(dom, -1, ax)) & (sd * np.roll(sd, -1, ax) == -1)
        P |= pair | np.roll(pair, 1, ax)
    return P


def meas_links(cm, sgn):
    wl = [cm & np.roll(cm, -1, ax) & (sgn != np.roll(sgn, -1, ax)) for ax in range(3)]
    ws = np.zeros(cm.shape, bool)
    for ax, x in enumerate(wl):
        ws |= x | np.roll(x, 1, ax)
    return wl, ws


def shares(dom, dm, cm, w, sgn, wl, near_w):
    P = pred_set(dom, dm, signs(dom, w, sgn))
    nl = sum(int(x.sum()) for x in wl)
    nearp = dilate_periodic(P, R) if P.any() else P
    sm = sum(int((x & nearp).sum()) for x in wl) / nl if nl else float('nan')
    pc = P & cm
    sp = float((pc & near_w).sum() / pc.sum()) if pc.any() else float('nan')
    return sm, sp, int(P.sum()), int(pc.sum())


def job(a):
    run, runs, d, z, zstar, nshift = a
    lc, rs, box, l = re.match(r'lc([\d.]+)_rs([\d.]+)_box(\d+)_l(\d+)', d).groups()
    ft = f'n{N}_box{box}_lc{lc}_zs{zstar}_l{l}_noise0'
    fz = '0' if float(z) == 0 else f'{float(z):g}'
    chi = np.fromfile(f'{runs}/fields/{d}/chi_{ft}_z{fz}.i8', np.int8).reshape(N, N, N).astype(np.float64) / 100
    eps = np.fromfile(f'{runs}/fields/{d}/eps_{ft}_z{fz}.f32', '<f4').reshape(N, N, N).astype(np.float64)
    dom = np.load(f'{runs}/cache/{d}/dom_{ft}_A_z{z}.npy')
    m, settled = parts(eps, chi)
    dm, cm, sgn = m['dm'], m['cm'], m['sgn']
    w = settled & dm & (dom > 0)
    wl, ws = meas_links(cm, sgn)
    near_w = dilate_periodic(ws, R) if ws.any() else ws
    sm, sp, npset, npc = shares(dom, dm, cm, w, sgn, wl, near_w)
    mc = math.ceil(8 * float(lc) / (float(box) / N) - 1e-9)
    bm, bp, bc = [], [], []
    for o in offsets(N, mc, nshift, zlib.crc32(f'E,{run},{l},{z}'.encode())):
        dr = np.roll(dom, o, axis=(0, 1, 2))
        x, y, _, c = shares(dr, dm, cm, settled & dm & (dr > 0), sgn, wl, near_w)
        bm.append(x); bp.append(y); bc.append(c)
    bm, bp = np.array(bm), np.array(bp)
    vm = m['dom_sizes'].astype(float)
    ps = np.bincount(dom[cm].ravel()) if cm.any() else np.zeros(1, int)
    vp = ps[1:][ps[1:] >= 8].astype(float)
    dd = fs.DensityDumps(f'{runs}/dumps/{d}', N)
    a = round(1 / (1 + float(z)), 6)
    i = min(int(np.searchsorted(dd.a, a, side='right')) - 1, len(dd.a) - 2)
    wt = min((a - dd.a[i]) / (dd.a[i + 1] - dd.a[i]), 1.0)
    dl = (1 - wt) * dd.grid(i).astype(np.float64) + wt * dd.grid(i + 1).astype(np.float64) - 1.0
    mu, sd = dl.mean(), dl.std()
    zz = lambda s, b: (s - np.nanmean(b)) / np.nanstd(b, ddof=1) if np.isfinite(b).sum() > 1 and np.nanstd(b, ddof=1) > 0 else float('nan')
    return dict(run=run, lc=float(lc), rs=float(rs), box=int(box), zstar=float(zstar), lseed=int(l), z=float(z),
                broken_frac=m['broken_frac'], pieces_cond=m['pieces_cond'], cond_frac=float(cm.mean()),
                meas_wall_links=sum(int(x.sum()) for x in wl), pred_set_sites=npset, pred_set_cond_sites=npc, base_pred_set_cond_sites=float(np.mean(bc)) if bc else float('nan'),
                share_m=sm, base_m=float(np.nanmean(bm)) if np.isfinite(bm).any() else float('nan'),
                sd_m=float(np.nanstd(bm, ddof=1)) if np.isfinite(bm).sum() > 1 else float('nan'), z_m=zz(sm, bm),
                share_p=sp, base_p=float(np.nanmean(bp)) if np.isfinite(bp).any() else float('nan'),
                sd_p=float(np.nanstd(bp, ddof=1)) if np.isfinite(bp).sum() > 1 else float('nan'), z_p=zz(sp, bp),
                nshift=nshift, min_shift_cells=mc,
                largest_meas_share=float(vm.max() / vm.sum()) if vm.size else float('nan'),
                largest_pred_share=float(vp.max() / vp.sum()) if vp.size else float('nan'),
                delta_rms=float(np.sqrt((dl * dl).mean())), delta_skew=float(((dl - mu) ** 3).mean() / sd ** 3))


def selftest():
    """two slabs of opposite sign: P sits on the two planes between basins, every measured wall is on it"""
    n = 32
    dom = np.ones((n, n, n), np.int64); dom[:, :, n // 2:] = 2
    sgn = dom == 1
    dm = cm = np.ones((n, n, n), bool)
    s = signs(dom, cm, sgn)
    assert list(s) == [0, 1, -1]
    P = pred_set(dom, dm, s)
    assert P.sum() == 4 * n * n and P[:, :, [0, n // 2 - 1, n // 2, n - 1]].all()
    wl, ws = meas_links(cm, sgn)
    sm, sp, _, _ = shares(dom, dm, cm, cm, sgn, wl, dilate_periodic(ws, R))
    assert sm == 1.0 and sp == 1.0
    same = np.ones_like(dom); same[:, :, :4] = 2  # predicted boundary 12 planes away from the true one
    s2 = signs(same, cm, sgn); assert list(s2) == [0, -1, 1]  # basin 1 is x >= 4: 12 of 28 planes positive
    sm2, _, _, _ = shares(same, dm, cm, cm, sgn, wl, dilate_periodic(ws, R))
    assert 0 < sm2 < 1, sm2
    print('selftest OK')


if __name__ == '__main__':
    if sys.argv[1:] == ['--selftest']:
        selftest(); sys.exit()
    out, workers, nshift = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    jobs = []
    for spec in sys.argv[4:]:
        run, rest = spec.split('=', 1); runs, zstar = rest.rsplit(':', 1); runs = os.path.expanduser(runs)
        for p in sorted(glob.glob(f'{runs}/cache/*/dom_*_A_z*.npy')):
            d = os.path.basename(os.path.dirname(p))
            if not d.startswith('lc'):
                continue
            jobs.append((run, runs, d, re.search(r'_A_z(-?[\d.]+)\.npy$', p).group(1), zstar, nshift))
    print(len(jobs), 'jobs', flush=True)
    rows = []
    with Pool(workers) as pool:
        for r in pool.imap_unordered(job, jobs):
            rows.append(r)
            print(r['run'], r['lseed'], r['z'], f"share_m {r['share_m']:.3f}/{r['base_m']:.3f} share_p {r['share_p']:.3f}/{r['base_p']:.3f}", flush=True)
            with open(out + '.partial', 'a') as f:
                f.write(repr(r) + '\n')
    rows.sort(key=lambda r: (r['run'], r['z'], r['lseed']))
    with open(out, 'w', newline='') as f:
        wr = csv.DictWriter(f, list(rows[0])); wr.writeheader(); wr.writerows(rows)
